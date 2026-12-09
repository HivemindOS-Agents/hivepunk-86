#!/usr/bin/env python3
"""Build and validate MCP client config for a Hugging Face Space.

Usage:
  python3 hf_space_mcp_config.py --space OWNER/NAME [--transport sse|streamable-http] [--name NAME] [--timeout SECONDS]
  python3 hf_space_mcp_config.py validate CONFIG.json
  python3 hf_space_mcp_config.py validate --json CONFIG.json
  python3 hf_space_mcp_config.py validate CONFIG.json --json

Offline and stdlib only. No network, never reads stdin.
Prints the config JSON to stdout. Exit 0 on success, 2 on
usage/invalid input (reason on stderr, nothing on stdout).

Validate --json mode (stable schema, same checks, exit unchanged):
single JSON object on stdout in all cases, nothing on stderr:
  {"valid": bool, "file": str|null, "servers": [str, ...],
   "errors": [str, ...]}
Without --json, validate output is unchanged: exit 0 and
{"valid": true} on stdout, exit 2 reason on stderr otherwise.
"""
import json
import re
import sys

TRANSPORTS = ("sse", "streamable-http")
_SEG = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
DEFAULT_TIMEOUT = 30


def validate_space_id(space_id):
    if not isinstance(space_id, str) or not space_id.strip():
        raise ValueError("space id must be a non-empty string")
    parts = space_id.strip().split("/")
    if len(parts) != 2:
        raise ValueError("space id must be OWNER/NAME")
    owner, name = parts
    for part in parts:
        if not _SEG.match(part) or part in (".", ".."):
            raise ValueError("space id segments must be lowercase letters, digits, dot, hyphen, underscore")
    return owner, name


def space_host(space_id):
    owner, name = validate_space_id(space_id)
    slug = name.replace(".", "-")
    return "https://%s-%s.hf.space" % (owner, slug)


def space_url(space_id, transport):
    if transport not in TRANSPORTS:
        raise ValueError("transport must be one of: %s" % ", ".join(TRANSPORTS))
    host = space_host(space_id)
    return host + ("/sse" if transport == "sse" else "/mcp")


def validate_timeout(timeout):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number")
    return float(timeout)


def build_config(space_id, transport="sse", name=None, timeout=DEFAULT_TIMEOUT):
    owner, space_name = validate_space_id(space_id)
    if transport not in TRANSPORTS:
        raise ValueError("transport must be one of: %s" % ", ".join(TRANSPORTS))
    timeout = validate_timeout(timeout)
    server_name = name if name is not None else space_name
    if not isinstance(server_name, str) or not server_name.strip():
        raise ValueError("server name must be a non-empty string")
    url = space_url(space_id, transport)
    server = {"url": url, "transport": transport, "timeout": timeout}
    return {"mcpServers": {server_name.strip(): server}}


def validate_config(config):
    if not isinstance(config, dict) or "mcpServers" not in config:
        raise ValueError("config must be an object with mcpServers")
    servers = config["mcpServers"]
    if not isinstance(servers, dict) or not servers:
        raise ValueError("mcpServers must be a non-empty object")
    for key, server in servers.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("server names must be non-empty strings")
        if not isinstance(server, dict):
            raise ValueError("each server must be an object")
        url = server.get("url")
        if not isinstance(url, str) or not url.startswith("https://") or not url.endswith(("/sse", "/mcp")):
            raise ValueError("server %r url must be an https URL ending /sse or /mcp" % key)
        if server.get("transport") not in TRANSPORTS:
            raise ValueError("server %r transport must be one of: %s" % (key, ", ".join(TRANSPORTS)))
        if "timeout" in server:
            validate_timeout(server["timeout"])
    return True


def parse_args(argv):
    args = list(argv)
    if args and args[0] == "validate":
        rest = args[1:]
        json_mode = "--json" in rest
        positional = [a for a in rest if a != "--json"]
        if len(positional) != 1 or any(a.startswith("-") for a in positional):
            raise ValueError("validate requires exactly one file path")
        return ("validate", positional[0], json_mode)
    space = None
    transport = "sse"
    name = None
    timeout = DEFAULT_TIMEOUT
    i = 0
    while i < len(args):
        opt = args[i]
        if opt in ("--space", "--transport", "--name", "--timeout"):
            if i + 1 >= len(args):
                raise ValueError(opt + " requires a value")
            val = args[i + 1]
            if opt == "--space":
                space = val
            elif opt == "--transport":
                transport = val
            elif opt == "--name":
                name = val
            else:
                try:
                    timeout = float(val)
                except ValueError:
                    raise ValueError("--timeout must be a number")
            i += 2
        elif opt.startswith("--") and "=" in opt:
            key, _, val = opt[2:].partition("=")
            if key == "space":
                space = val
            elif key == "transport":
                transport = val
            elif key == "name":
                name = val
            elif key == "timeout":
                try:
                    timeout = float(val)
                except ValueError:
                    raise ValueError("--timeout must be a number")
            else:
                raise ValueError("unknown argument: %r" % opt)
            i += 1
        else:
            raise ValueError("unknown argument: %r" % opt)
    if space is None:
        raise ValueError("--space OWNER/NAME is required")
    return ("generate", space, transport, name, timeout)


def _server_names(config):
    if isinstance(config, dict) and isinstance(config.get("mcpServers"), dict):
        return sorted(str(k) for k in config["mcpServers"].keys())
    return []


def _emit_json(valid, path, servers, errors):
    obj = {"valid": valid, "file": path, "servers": servers, "errors": errors}
    sys.stdout.write(json.dumps(obj, sort_keys=True) + "\n")
    return 0 if valid else 2


def main(argv):
    json_mode = False
    validate_path = None
    try:
        parsed = parse_args(argv[1:])
    except ValueError as exc:
        raw = list(argv[1:])
        if raw and raw[0] == "validate" and "--json" in raw:
            pos = [a for a in raw[1:] if a != "--json" and not a.startswith("-")]
            return _emit_json(False, pos[0] if len(pos) == 1 else None, [], [str(exc)])
        print("hf_space_mcp_config: " + str(exc), file=sys.stderr)
        return 2
    if parsed[0] == "validate":
        _, validate_path, json_mode = parsed
        config = None
        try:
            with open(validate_path, encoding="utf-8") as fh:
                config = json.load(fh)
            validate_config(config)
        except (OSError, ValueError) as exc:
            msg = "invalid config: %s" % exc
            if json_mode:
                return _emit_json(False, validate_path, _server_names(config), [msg])
            print("hf_space_mcp_config: " + msg, file=sys.stderr)
            return 2
        if json_mode:
            return _emit_json(True, validate_path, _server_names(config), [])
        sys.stdout.write(json.dumps({"valid": True}) + "\n")
        return 0
    _, space, transport, name, timeout = parsed
    try:
        config = build_config(space, transport=transport, name=name, timeout=timeout)
        validate_config(config)
    except ValueError as exc:
        print("hf_space_mcp_config: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(config, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
