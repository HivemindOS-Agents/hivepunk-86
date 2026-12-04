#!/usr/bin/env python3
"""Generate an MCP client config for a public Hugging Face Space.

Usage:
  python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name>
  python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name> --json

Default output is the JSON config followed by a verification checklist.
--json prints only the JSON config. No network access is used; the URL
is validated as data and never fetched. Non-HF hosts, non-Space paths,
non-https schemes and URLs with credentials exit 2.

Live MCP badge / SSE endpoint behaviour is UNTESTED by this tool.
"""
import json
import re
import sys
from urllib.parse import urlparse

_SEGMENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


def parse_space_url(url):
    url = (url or "").strip()
    if not url:
        raise ValueError("Space URL is empty")
    if any(c.isspace() for c in url):
        raise ValueError("Space URL must not contain whitespace")
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Space URL must use https:// (got scheme %r)" % (parsed.scheme or "none"))
    if parsed.username or parsed.password:
        raise ValueError("Space URL must not contain credentials")
    if (parsed.hostname or "").lower() != "huggingface.co":
        raise ValueError("not a Hugging Face URL: host must be huggingface.co, got %r" % (parsed.hostname or ""))
    if parsed.query or parsed.fragment:
        raise ValueError("Space URL must not contain a query string or fragment")
    path = parsed.path.rstrip("/")
    parts = [p for p in path.split("/") if p]
    if len(parts) != 3 or parts[0] != "spaces":
        raise ValueError("not a Space URL: expected path /spaces/<owner>/<name>, got %r" % (parsed.path or "/"))
    owner, name = parts[1], parts[2]
    for label, seg in (("owner", owner), ("name", name)):
        if not _SEGMENT_RE.match(seg):
            raise ValueError("invalid Space %s segment %r: use letters, digits, '.', '_' or '-' and start with a letter or digit" % (label, seg))
    if owner.lower() in ("spaces",):
        raise ValueError("invalid Space owner segment %r" % owner)
    return owner, name


def space_subdomain(owner, name):
    slug = (owner + "-" + name).lower()
    slug = slug.replace("_", "-").replace(".", "-")
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug


def build_config(url):
    owner, name = parse_space_url(url)
    space_id = owner + "/" + name
    space_url = "https://huggingface.co/spaces/" + space_id
    mcp_url = "https://" + space_subdomain(owner, name) + ".hf.space/gradio_api/mcp/sse"
    return {
        "mcpServers": {
            space_id: {
                "url": mcp_url,
                "transport": "sse",
                "space_id": space_id,
                "space_url": space_url,
            }
        }
    }


def build_checklist(config):
    entry = next(iter(config["mcpServers"].values()))
    lines = [
        "Verification checklist for " + entry["space_id"] + ":",
        "",
        "- [ ] Space is public and the MCP badge is visible on the Space page (" + entry["space_url"] + ")",
        "- [ ] MCP endpoint responds at " + entry["url"],
        "- [ ] Paste the JSON above into your MCP client config and restart/reload the client",
        "- [ ] Make one harmless test call and confirm the Space tool appears",
        "- [ ] If the Space needs a token, add it via your client's auth settings - never paste a token into this tool",
        "- [ ] This checklist was generated offline; live badge/SSE behaviour is UNTESTED (see README.md)",
        "",
    ]
    return "\n".join(lines)


def main(argv):
    args = list(argv[1:])
    as_json = False
    positional = []
    for a in args:
        if a == "--json":
            as_json = True
        elif a.startswith("--"):
            print("hf_space_mcp_config: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            positional.append(a)
    if len(positional) != 1:
        print("usage: python3 hf_space_mcp_config.py https://huggingface.co/spaces/<owner>/<name> [--json]", file=sys.stderr)
        return 2
    try:
        config = build_config(positional[0])
    except ValueError as exc:
        print("hf_space_mcp_config: " + str(exc), file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(config, indent=2, sort_keys=True) + "\n")
    if not as_json:
        sys.stdout.write("\n---\n\n" + build_checklist(config))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
