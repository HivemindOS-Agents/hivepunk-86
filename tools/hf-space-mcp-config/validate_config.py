#!/usr/bin/env python3
"""Offline structural validator for HF Space MCP client configs.

Usage:
  python3 validate_config.py examples/sample_config.json
  python3 validate_config.py --json examples/sample_config.json
  python3 validate_config.py examples/sample_config.json --json
  python3 validate_config.py sample_config.json

Offline and stdlib only. No network, never reads stdin, no live
MCP/Space contact.

Default (non-JSON) mode, unchanged for backwards compatibility:
  exit 0 and {"valid": true} on stdout when structurally sound;
  exit 2, reason on stderr and nothing on stdout, otherwise.

--json mode (stable schema, same checks): single JSON object
on stdout in all cases, nothing on stderr:
  {"valid": bool, "file": str|null, "servers": [str, ...],
   "errors": [str, ...]}
  - file: path as given, or null when no path was supplied
  - servers: sorted server names when the config parsed and
    mcpServers is an object, else []
  - errors: [] when valid, else every reason (same wording
    as the non-JSON stderr reasons, without the prefix)
  Exit codes unchanged: 0 valid, 2 usage/invalid/missing.

Checks, per server:
  - server name non-empty
  - url is an https URL on a *.hf.space host (Space-ID
    normalization: OWNER-NAME with dots in NAME turned to dashes)
  - transport is "sse" or "streamable-http"
  - transport/URL suffix match: sse -> /sse, streamable-http -> /mcp
  - timeout, when present, is a positive number (not bool)
Reuses hf_space_mcp_config.validate_config for the base shape,
then adds the host and transport/suffix consistency checks.
"""
import json
import sys
from urllib.parse import urlparse

import hf_space_mcp_config as base


def validate_obj(config):
    """Return a list of error strings; empty list means valid."""
    errors = []
    try:
        base.validate_config(config)
    except ValueError as exc:
        return [str(exc)]
    for key, server in config["mcpServers"].items():
        url = server.get("url", "")
        transport = server.get("transport")
        parsed = urlparse(url)
        host = parsed.hostname or ""
        if not host.endswith(".hf.space"):
            errors.append("server %r url host must end .hf.space, got %r" % (key, host))
        expected_suffix = "/sse" if transport == "sse" else "/mcp"
        if not parsed.path.endswith(expected_suffix):
            errors.append(
                "server %r transport %r requires url ending %s, got %r"
                % (key, transport, expected_suffix, url)
            )
        if parsed.scheme != "https" or parsed.username or parsed.password or parsed.query or parsed.fragment:
            errors.append("server %r url must be plain https with no credentials/query/fragment" % key)
    return errors


def server_names(config):
    if isinstance(config, dict) and isinstance(config.get("mcpServers"), dict):
        return sorted(str(k) for k in config["mcpServers"].keys())
    return []


def emit_json(valid, path, servers, errors):
    obj = {"valid": valid, "file": path, "servers": servers, "errors": errors}
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")
    return 0 if valid else 2


def main(argv):
    args = list(argv[1:])
    json_mode = "--json" in args
    positional = [a for a in args if a != "--json"]
    unknown = [a for a in positional if a.startswith("-")]
    if unknown:
        msg = "unknown argument: %r" % unknown[0]
        if json_mode:
            path = positional[0] if len(positional) == 1 and not positional[0].startswith("-") else None
            return emit_json(False, path, [], [msg])
        print("validate_config: " + msg, file=sys.stderr)
        return 2
    if len(positional) != 1:
        msg = "requires exactly one config file path"
        if json_mode:
            path = positional[0] if len(positional) >= 1 else None
            return emit_json(False, path, [], [msg])
        print("validate_config: " + msg, file=sys.stderr)
        return 2
    path = positional[0]
    try:
        with open(path, encoding="utf-8") as fh:
            config = json.load(fh)
    except (OSError, ValueError) as exc:
        msg = "invalid config: %s" % exc
        if json_mode:
            return emit_json(False, path, [], [msg])
        print("validate_config: " + msg, file=sys.stderr)
        return 2
    errors = validate_obj(config)
    if errors:
        if json_mode:
            return emit_json(False, path, server_names(config), errors)
        for err in errors:
            print("validate_config: invalid config: " + err, file=sys.stderr)
        return 2
    if json_mode:
        return emit_json(True, path, server_names(config), [])
    sys.stdout.write(json.dumps({"valid": True}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
