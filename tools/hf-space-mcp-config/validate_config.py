#!/usr/bin/env python3
"""Offline structural validator for HF Space MCP client configs.

Usage:
  python3 validate_config.py examples/sample_config.json
  python3 validate_config.py sample_config.json

Offline and stdlib only. No network, never reads stdin, no live
MCP/Space contact. Exit 0 and {"valid": true} on stdout when the
config is structurally sound; exit 2, reason on stderr and nothing
on stdout, otherwise.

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


def main(argv):
    if len(argv) != 2:
        print("validate_config: requires exactly one config file path", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            config = json.load(fh)
    except (OSError, ValueError) as exc:
        print("validate_config: invalid config: %s" % exc, file=sys.stderr)
        return 2
    errors = validate_obj(config)
    if errors:
        for err in errors:
            print("validate_config: invalid config: " + err, file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps({"valid": True}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
