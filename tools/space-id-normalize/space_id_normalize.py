#!/usr/bin/env python3
"""Normalize a Hugging Face Space reference and round-trip it.

Accepts, offline and stdlib only (no network, never reads stdin):
  - bare Space ID:        owner/name
  - bare hf.space host:   owner-name.hf.space
  - https URL on *.hf.space host, path '', '/', '/sse' or '/mcp'
    (optional trailing slash on those paths)
  - https://huggingface.co/spaces/owner/name (optional trailing slash)

Full https URLs must have no credentials, no query, no fragment,
and no port other than 443.

Canonical Space ID is owner/name. The hf.space host is
owner-SLUG.hf.space where SLUG is NAME with '.' replaced by '-'.
Host parsing splits on the FIRST '-': text before it is OWNER,
the rest is SLUG (so dashes in NAME survive, dots in NAME come
back as dashes -- the documented lossy step in the round-trip).

Endpoints derived for every valid input:
  sse:             https://OWNER-SLUG.hf.space/sse
  streamable-http: https://OWNER-SLUG.hf.space/mcp

Usage:
  python3 space_id_normalize.py REF
  python3 space_id_normalize.py --json REF
  python3 space_id_normalize.py REF --json

Default mode: key: value lines on stdout, exit 0; on failure a
reason on stderr, nothing on stdout, exit 2.
--json mode: one stable JSON object on stdout in all cases,
nothing on stderr, exit codes unchanged:
  {"ok": bool, "input": str|null, "space_id": str|null,
   "owner": str|null, "name": str|null, "host": str|null,
   "space_url": str|null, "sse": str|null,
   "streamable_http": str|null, "errors": [str, ...]}
"""
import json
import re
import sys
from urllib.parse import urlparse

SEG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
HOST_SEG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
HF_SPACE_SUFFIX = ".hf.space"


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
    owner = _check_segment(parts[0], "owner")
    name = _check_segment(parts[1], "name")
    return owner, name


def host_for(owner, name):
    return "%s-%s.hf.space" % (owner, name.replace(".", "-"))


def space_id_from_host(host):
    """OWNER-SLUG.hf.space -> (owner, slug-as-name). No dot in prefix."""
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
    """Return dict with canonical fields for any accepted ref form."""
    if not isinstance(ref, str) or not ref.strip():
        raise ValueError("reference must be a non-empty string")
    text = ref.strip()
    if any(ch.isspace() for ch in text):
        raise ValueError("reference must not contain whitespace: %r" % ref)
    owner = name = None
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
            # A name recovered from a host already had dots turned to
            # dashes; re-validate it as a bare segment for consistency.
            _check_segment(name, "name")
            _check_segment(owner, "owner")
        else:
            raise ValueError("url host must be *.hf.space or huggingface.co, got %r" % host)
    elif text.endswith(HF_SPACE_SUFFIX) or text.lower().endswith(HF_SPACE_SUFFIX):
        # Bare host form. Uppercase is accepted here (DNS is
        # case-insensitive) and canonicalized to lowercase.
        if "/" in text or "?" in text or "#" in text or "@" in text or ":" in text:
            raise ValueError("bare host must be OWNER-NAME.hf.space with no path/port/credentials, got %r" % ref)
        owner, name = space_id_from_host(text)
        _check_segment(name, "name")
        _check_segment(owner, "owner")
    else:
        owner, name = validate_space_id(text)
    space_id = "%s/%s" % (owner, name)
    host = host_for(owner, name)
    return {
        "ok": True,
        "input": ref,
        "space_id": space_id,
        "owner": owner,
        "name": name,
        "host": host,
        "space_url": "https://huggingface.co/spaces/%s" % space_id,
        "sse": "https://%s/sse" % host,
        "streamable_http": "https://%s/mcp" % host,
        "errors": [],
    }


def round_trip(ref):
    """Normalize, then re-normalize each derived form; all must agree
    on space_id. Returns the first canonical dict."""
    first = normalize_ref(ref)
    for derived in (first["space_id"], first["host"], first["sse"], first["streamable_http"], first["space_url"]):
        again = normalize_ref(derived)
        if again["space_id"] != first["space_id"]:
            raise ValueError("round-trip mismatch: %r -> %r, %r -> %r" % (ref, first["space_id"], derived, again["space_id"]))
        if again["sse"] != first["sse"] or again["streamable_http"] != first["streamable_http"]:
            raise ValueError("round-trip endpoint mismatch for %r" % derived)
    return first


def _failure(ref, message):
    return {
        "ok": False, "input": ref, "space_id": None, "owner": None,
        "name": None, "host": None, "space_url": None, "sse": None,
        "streamable_http": None, "errors": [message],
    }


def _emit_json(obj):
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")
    return 0 if obj["ok"] else 2


def main(argv):
    args = list(argv[1:])
    json_mode = "--json" in args
    positional = [a for a in args if a != "--json"]
    ref = positional[0] if len(positional) == 1 and not positional[0].startswith("-") else None
    if len(positional) != 1 or positional[0].startswith("-"):
        msg = "requires exactly one Space reference (owner/name, *.hf.space host, or https URL)"
        if json_mode:
            return _emit_json(_failure(ref, msg))
        print("space_id_normalize: " + msg, file=sys.stderr)
        return 2
    try:
        obj = round_trip(ref)
    except ValueError as exc:
        if json_mode:
            return _emit_json(_failure(ref, str(exc)))
        print("space_id_normalize: " + str(exc), file=sys.stderr)
        return 2
    if json_mode:
        return _emit_json(obj)
    for key in ("space_id", "owner", "name", "host", "space_url", "sse", "streamable_http"):
        sys.stdout.write("%s: %s\n" % (key, obj[key]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
