#!/usr/bin/env python3
"""Build and validate MCP client configs from HF Space references.

Offline, stdlib only; no network, never reads stdin.

Accepted references (build mode):
  - bare Space ID:        owner/name
  - bare hf.space host:   owner-name.hf.space
  - https URL on *.hf.space host, path '', '/', '/sse' or '/mcp'
    (optional trailing slash on those paths)
  - https://huggingface.co/spaces/owner/name (optional trailing slash)
URL scheme/host case is normalized (case-insensitive); exactly one
trailing slash is stripped before validation, so a double trailing
slash or an extra path segment is invalid. Owner/name case from a
huggingface.co URL path is kept as given (endpoint host is
lower-cased); owner/name derived from a *.hf.space host is
lower-cased with the host. Bare owner/name must be lowercase.
Full https URLs must have no credentials, query, fragment, or
non-443 port.

Usage:
  python3 space_mcp_config_from_ref.py REF [--transport sse|streamable-http] [--json]
  python3 space_mcp_config_from_ref.py --validate CONFIG.json [--json]
  python3 space_mcp_config_from_ref.py --validate=CONFIG.json [--json]

Build output is always one JSON envelope on stdout:
  success: {"ok": true, "config": {"mcpServers": {NAME: {"url": ENDPOINT, "transport": TRANSPORT}}}}
  failure: {"ok": false, "error": "..."}
Exit 0 on success, 2 on any invalid input.

Validate output is always:
  {"ok": bool, "valid": bool, "file": PATH, "servers": [NAME, ...], "errors": ["...", ...]}
Exit 0 when valid, 2 otherwise. Validation checks, per server in
mcpServers: entry is an object, url is https on a valid *.hf.space
host with path /sse or /mcp (optional trailing slash, no
credentials/query/fragment/non-443 port), and any declared
transport is sse/streamable-http matching the path
(sse -> /sse, streamable-http -> /mcp). A missing transport is
accepted if the path is /sse or /mcp.

Endpoints: sse -> https://OWNER-SLUG.hf.space/sse
           streamable-http -> https://OWNER-SLUG.hf.space/mcp
"""
import json
import re
import sys
from urllib.parse import urlparse

SEG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
SEG_RE_ANYCASE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
HOST_SEG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
HF_SPACE_SUFFIX = ".hf.space"
TRANSPORTS = ("sse", "streamable-http")
DEFAULT_TRANSPORT = "streamable-http"
TRANSPORT_PATH = {"sse": "/sse", "streamable-http": "/mcp"}
VALIDATE_PATHS = ("/sse", "/mcp", "/sse/", "/mcp/")


def _check_segment(value, what, allow_upper=False):
    pattern = SEG_RE_ANYCASE if allow_upper else SEG_RE
    hint = "letters/digits/./-/_" if allow_upper else "lowercase letters/digits/./-/_"
    if not pattern.match(value) or value in (".", "..") or ".." in value:
        raise ValueError("%s must be %s starting alphanumeric, got %r" % (what, hint, value))
    return value


def validate_space_id(space_id):
    if not isinstance(space_id, str) or not space_id.strip():
        raise ValueError("space id must be a non-empty string")
    text = space_id.strip()
    if text != text.lower():
        raise ValueError("space id must be lowercase: %r" % space_id)
    parts = text.split("/")
    if len(parts) != 2:
        raise ValueError("space id must be OWNER/NAME, got %r" % space_id)
    return _check_segment(parts[0], "owner"), _check_segment(parts[1], "name")


def host_for(owner, name):
    return "%s-%s.hf.space" % (owner.lower(), name.lower().replace(".", "-"))


def space_id_from_host(host):
    if not isinstance(host, str) or not host:
        raise ValueError("host must be a non-empty string")
    lowered = host.strip().lower()
    if not lowered.endswith(HF_SPACE_SUFFIX):
        raise ValueError("host must end .hf.space, got %r" % host)
    prefix = lowered[: -len(HF_SPACE_SUFFIX)]
    if not prefix or "." in prefix:
        raise ValueError("host prefix before .hf.space must be OWNER-NAME with no dot, got %r" % host)
    if "--" in prefix:
        owner, slug = prefix.split("--", 1)
        slug = slug.replace("--", "-")
    elif "-" in prefix:
        owner, slug = prefix.split("-", 1)
    else:
        raise ValueError("host must be OWNER-NAME.hf.space, got %r" % host)
    if not HOST_SEG_RE.match(owner):
        raise ValueError("owner in host must start alphanumeric then letters/digits/-/_, got %r" % owner)
    if not HOST_SEG_RE.match(slug):
        raise ValueError("name slug in host must start alphanumeric then letters/digits/-/_, got %r" % slug)
    return owner, slug


def normalize_ref(ref):
    if not isinstance(ref, str) or not ref.strip():
        raise ValueError("reference must be a non-empty string")
    text = ref.strip()
    if any(ch.isspace() for ch in text):
        raise ValueError("reference must not contain whitespace: %r" % ref)
    if "://" in text:
        parsed = urlparse(text)
        if parsed.scheme.lower() != "https":
            raise ValueError("url must use https, got %r" % parsed.scheme)
        if parsed.username or parsed.password:
            raise ValueError("url must have no credentials")
        if parsed.query:
            raise ValueError("url must have no query")
        if parsed.fragment:
            raise ValueError("url must have no fragment")
        try:
            port = parsed.port
        except ValueError:
            raise ValueError("url has an invalid port")
        if port not in (None, 443):
            raise ValueError("url port must be absent or 443, got %r" % port)
        host = (parsed.hostname or "").lower()
        if not host:
            raise ValueError("url must have a host")
        raw_path = parsed.path or ""
        if raw_path.endswith("//"):
            raise ValueError("url path must not end with a double slash, got %r" % raw_path)
        path = raw_path
        if len(path) > 1 and path.endswith("/"):
            path = path[:-1]
        elif path == "/":
            path = ""
        if host == "huggingface.co":
            parts = path.split("/")
            if len(parts) != 4 or parts[0] != "" or parts[1].lower() != "spaces" or not parts[2] or not parts[3]:
                raise ValueError("huggingface.co url path must be /spaces/OWNER/NAME, got %r" % raw_path)
            owner = _check_segment(parts[2], "owner", allow_upper=True)
            name = _check_segment(parts[3], "name", allow_upper=True)
        elif host.endswith(HF_SPACE_SUFFIX):
            if path not in ("", "/sse", "/mcp"):
                raise ValueError("hf.space url path must be '', '/', '/sse' or '/mcp', got %r" % raw_path)
            owner, name = space_id_from_host(host)
            _check_segment(name, "name"); _check_segment(owner, "owner")
        else:
            raise ValueError("url host must be *.hf.space or huggingface.co, got %r" % host)
    elif text.lower().endswith(HF_SPACE_SUFFIX) or text.endswith("/"):
        if text.endswith("/") and not text.endswith("//"):
            text = text[:-1]
        if text.lower().endswith(HF_SPACE_SUFFIX):
            if "/" in text or "?" in text or "#" in text or "@" in text or ":" in text:
                raise ValueError("bare host must be OWNER-NAME.hf.space with no path/port/credentials, got %r" % ref)
            owner, name = space_id_from_host(text)
        else:
            owner, name = validate_space_id(text)
        _check_segment(name, "name"); _check_segment(owner, "owner")
    else:
        owner, name = validate_space_id(text)
    space_id = "%s/%s" % (owner, name)
    host = host_for(owner, name)
    return {"space_id": space_id, "owner": owner, "name": name, "host": host,
            "sse": "https://%s/sse" % host, "streamable_http": "https://%s/mcp" % host}


def validate_transport(transport):
    if transport not in TRANSPORTS:
        raise ValueError("transport must be 'sse' or 'streamable-http', got %r" % (transport,))
    return transport


def build_config(ref, transport=DEFAULT_TRANSPORT):
    validate_transport(transport)
    info = normalize_ref(ref)
    endpoint = info["sse"] if transport == "sse" else info["streamable_http"]
    return {"ok": True, "config": {"mcpServers": {info["name"]: {"url": endpoint, "transport": transport}}}}


def _validate_envelope(path, servers, errors):
    valid = not errors
    return {"ok": valid, "valid": valid, "file": path, "servers": list(servers), "errors": list(errors)}


def validate_data(data, path=""):
    errors = []
    servers = []
    if not isinstance(data, dict):
        errors.append("top level must be a JSON object")
        return _validate_envelope(path, servers, errors)
    if "mcpServers" not in data:
        errors.append("missing mcpServers object")
        return _validate_envelope(path, servers, errors)
    mcp = data["mcpServers"]
    if not isinstance(mcp, dict):
        errors.append("mcpServers must be an object")
        return _validate_envelope(path, servers, errors)
    if not mcp:
        errors.append("mcpServers must not be empty")
        return _validate_envelope(path, servers, errors)
    servers = sorted(mcp.keys(), key=lambda x: str(x))
    for name in servers:
        label = "server %r" % (name,)
        if not isinstance(name, str) or not name:
            errors.append("%s: name must be a non-empty string" % label)
            continue
        entry = mcp[name]
        if not isinstance(entry, dict):
            errors.append("%s: entry must be an object" % label)
            continue
        url = entry.get("url")
        url_path = None
        if not isinstance(url, str) or not url:
            errors.append("%s: url must be a non-empty string" % label)
        else:
            parsed = urlparse(url)
            if parsed.scheme.lower() != "https":
                errors.append("%s: url must use https, got %r" % (label, parsed.scheme))
            elif parsed.username or parsed.password:
                errors.append("%s: url must have no credentials" % label)
            elif parsed.query:
                errors.append("%s: url must have no query" % label)
            elif parsed.fragment:
                errors.append("%s: url must have no fragment" % label)
            else:
                try:
                    port = parsed.port
                except ValueError:
                    errors.append("%s: url has an invalid port" % label)
                    port = None
                if port not in (None, 443):
                    errors.append("%s: url port must be absent or 443, got %r" % (label, port))
                host = (parsed.hostname or "").lower()
                if not host.endswith(HF_SPACE_SUFFIX):
                    errors.append("%s: url host must be *.hf.space, got %r" % (label, host))
                else:
                    try:
                        owner, slug = space_id_from_host(host)
                        _check_segment(owner, "owner"); _check_segment(slug, "name")
                    except ValueError as exc:
                        errors.append("%s: %s" % (label, exc))
                raw_path = parsed.path or ""
                if raw_path not in VALIDATE_PATHS:
                    errors.append("%s: url path must be /sse or /mcp, got %r" % (label, raw_path))
                    url_path = None
                else:
                    url_path = raw_path[:-1] if raw_path.endswith("/") else raw_path
        if "transport" in entry:
            transport = entry["transport"]
            if transport not in TRANSPORTS:
                errors.append("%s: transport must be 'sse' or 'streamable-http', got %r" % (label, transport))
            elif url_path is not None and TRANSPORT_PATH[transport] != url_path:
                errors.append("%s: transport %r does not match url path %r (expected %r)" % (label, transport, url_path, TRANSPORT_PATH[transport]))
    return _validate_envelope(_file_label(path), servers, errors)


def _file_label(p):
    return p if isinstance(p, str) else ""


def validate_file(path):
    label = path if isinstance(path, str) else ""
    if not isinstance(path, str) or not path:
        return _validate_envelope(label, [], ["file path must be a non-empty string"])
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return _validate_envelope(label, [], ["file not found: %s" % path])
    except OSError as exc:
        return _validate_envelope(label, [], ["cannot read file %s: %s" % (path, exc.strerror or exc)])
    except UnicodeDecodeError as exc:
        return _validate_envelope(label, [], ["file is not valid UTF-8: %s" % exc])
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return _validate_envelope(label, [], ["invalid JSON: %s" % exc])
    return validate_data(data, label)


def _emit(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")
    return 0 if obj.get("ok") else 2


def _validate_file_from_argv(argv):
    args = list(argv)
    for i, a in enumerate(args):
        if a.startswith("--validate="):
            return a[len("--validate="):]
        if a == "--validate" and i + 1 < len(args):
            return args[i + 1]
    return ""


def parse_structured(argv):
    args = list(argv)
    transport = DEFAULT_TRANSPORT
    transport_given = False
    validate_file_arg = None
    validate_given = False
    positional = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            i += 1
        elif a == "--validate":
            if validate_given:
                raise ValueError("--validate given more than once")
            validate_given = True
            if i + 1 >= len(args):
                raise ValueError("--validate requires a config file path")
            validate_file_arg = args[i + 1]; i += 2
        elif a.startswith("--validate="):
            if validate_given:
                raise ValueError("--validate given more than once")
            validate_given = True
            validate_file_arg = a[len("--validate="):]; i += 1
            if not validate_file_arg:
                raise ValueError("--validate requires a config file path")
        elif a == "--transport":
            if i + 1 >= len(args):
                raise ValueError("--transport requires a value")
            transport = args[i + 1]; transport_given = True; i += 2
        elif a.startswith("--transport="):
            transport = a[len("--transport="):]; transport_given = True; i += 1
        elif a.startswith("-"):
            raise ValueError("unknown argument: %r" % a)
        else:
            positional.append(a); i += 1
    if validate_given:
        if positional:
            raise ValueError("--validate takes no Space reference")
        if transport_given:
            raise ValueError("--transport cannot be used with --validate")
        if not validate_file_arg:
            raise ValueError("--validate requires a config file path")
        return {"mode": "validate", "file": validate_file_arg, "transport": None}
    if len(positional) != 1:
        raise ValueError("requires exactly one Space reference (owner/name, *.hf.space host, or https URL)")
    validate_transport(transport)
    return {"mode": "ref", "ref": positional[0], "transport": transport, "file": None}


def parse_args(argv):
    parsed = parse_structured(argv)
    if parsed["mode"] != "ref":
        raise ValueError("--validate mode requires --validate, not a Space reference")
    return parsed["ref"], parsed["transport"]


def main(argv):
    args = argv[1:]
    is_validate = any(a == "--validate" or a.startswith("--validate=") for a in args)
    try:
        parsed = parse_structured(args)
        if parsed["mode"] == "validate":
            return _emit(validate_file(parsed["file"]))
        return _emit(build_config(parsed["ref"], parsed["transport"]))
    except ValueError as exc:
        if is_validate:
            return _emit(_validate_envelope(_validate_file_from_argv(args), [], [str(exc)]))
        return _emit({"ok": False, "error": str(exc)})


if __name__ == "__main__":
    sys.exit(main(sys.argv))
