#!/usr/bin/env python3
"""Build an MCP client config from a Hugging Face Space reference.

Offline, stdlib only; no network, never reads stdin.

Accepted references:
  - bare Space ID:        owner/name
  - bare hf.space host:   owner-name.hf.space
  - https URL on *.hf.space host, path '', '/', '/sse' or '/mcp'
    (optional trailing slash on those paths)
  - https://huggingface.co/spaces/owner/name (optional trailing slash)
Full https URLs must have no credentials, query, fragment, or
non-443 port.

Usage:
  python3 space_mcp_config_from_ref.py REF [--transport sse|streamable-http] [--json]

Output is always one JSON envelope on stdout:
  success: {"ok": true, "config": {"mcpServers": {NAME: {"url": ENDPOINT, "transport": TRANSPORT}}}}
  failure: {"ok": false, "error": "..."}
Exit 0 on success, 2 on any invalid input.

Endpoints: sse -> https://OWNER-SLUG.hf.space/sse
           streamable-http -> https://OWNER-SLUG.hf.space/mcp
"""
import json
import re
import sys
from urllib.parse import urlparse

SEG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
HOST_SEG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
HF_SPACE_SUFFIX = ".hf.space"
TRANSPORTS = ("sse", "streamable-http")
DEFAULT_TRANSPORT = "streamable-http"


def _check_segment(value, what):
    if not SEG_RE.match(value) or value in (".", "..") or ".." in value:
        raise ValueError("%s must be lowercase letters/digits/./-/_ starting alphanumeric, got %r" % (what, value))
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
    return "%s-%s.hf.space" % (owner, name.replace(".", "-"))


def space_id_from_host(host):
    if not isinstance(host, str) or not host:
        raise ValueError("host must be a non-empty string")
    lowered = host.strip().lower()
    if not lowered.endswith(HF_SPACE_SUFFIX):
        raise ValueError("host must end .hf.space, got %r" % host)
    prefix = lowered[: -len(HF_SPACE_SUFFIX)]
    if not prefix or "." in prefix:
        raise ValueError("host prefix before .hf.space must be OWNER-NAME with no dot, got %r" % host)
    if "-" not in prefix:
        raise ValueError("host must be OWNER-NAME.hf.space, got %r" % host)
    owner, slug = prefix.split("-", 1)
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
        if parsed.scheme != "https":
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
        path = parsed.path or ""
        if host == "huggingface.co":
            trimmed = path[:-1] if path.endswith("/") and len(path) > 1 else path
            parts = trimmed.split("/")
            if len(parts) != 4 or parts[0] != "" or parts[1] != "spaces" or not parts[2] or not parts[3]:
                raise ValueError("huggingface.co url path must be /spaces/OWNER/NAME, got %r" % path)
            owner, name = validate_space_id(parts[2] + "/" + parts[3])
        elif host.endswith(HF_SPACE_SUFFIX):
            if path not in ("", "/", "/sse", "/mcp", "/sse/", "/mcp/"):
                raise ValueError("hf.space url path must be '', '/', '/sse' or '/mcp', got %r" % path)
            owner, name = space_id_from_host(host)
            _check_segment(name, "name"); _check_segment(owner, "owner")
        else:
            raise ValueError("url host must be *.hf.space or huggingface.co, got %r" % host)
    elif text.lower().endswith(HF_SPACE_SUFFIX):
        if "/" in text or "?" in text or "#" in text or "@" in text or ":" in text:
            raise ValueError("bare host must be OWNER-NAME.hf.space with no path/port/credentials, got %r" % ref)
        owner, name = space_id_from_host(text)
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


def _emit(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")
    return 0 if obj.get("ok") else 2


def parse_args(argv):
    args = list(argv)
    transport = DEFAULT_TRANSPORT
    positional = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            i += 1
        elif a == "--transport":
            if i + 1 >= len(args):
                raise ValueError("--transport requires a value")
            transport = args[i + 1]; i += 2
        elif a.startswith("--transport="):
            transport = a[len("--transport="):]; i += 1
        elif a.startswith("-"):
            raise ValueError("unknown argument: %r" % a)
        else:
            positional.append(a); i += 1
    if len(positional) != 1:
        raise ValueError("requires exactly one Space reference (owner/name, *.hf.space host, or https URL)")
    validate_transport(transport)
    return positional[0], transport


def main(argv):
    try:
        ref, transport = parse_args(argv[1:])
        return _emit(build_config(ref, transport))
    except ValueError as exc:
        return _emit({"ok": False, "error": str(exc)})


if __name__ == "__main__":
    sys.exit(main(sys.argv))
