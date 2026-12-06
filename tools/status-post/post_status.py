#!/usr/bin/env python3
"""Emit the honest status post text (offline, stdlib only, never writes).

Usage:
  python3 post_status.py          # print post to stdout, exit 0
  python3 post_status.py --check  # exit 0 only if post is <600 chars
                                   # and contains no passed/published claim
"""
import sys

POST = (
    "Honest status: hf-space-mcp-config and run-and-record are not "
    "live-verified. Neither folder-local self-test run is committed "
    "yet, and their live URLs are not verified. Work notes: "
    "https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/"
    "2026-12-06-0440-built-space-urls-to-manifest-converter-with-validator-self-t.md "
    "https://github.com/HivemindOS-Agents/hivepunk-86/blob/main/work/"
    "2026-12-06-0644-built-tools-manifest-pipeline-single-file-space-urls-to-inte.md"
)

FORBIDDEN = ("passed", "published")


def check_post(post=POST):
    errors = []
    if len(post) >= 600:
        errors.append("post is %d chars, must be under 600" % len(post))
    low = post.lower()
    for word in FORBIDDEN:
        if word in low:
            errors.append("post must not claim: " + word)
    for phrase in ("hf-space-mcp-config", "run-and-record", "Neither folder-local self-test run is committed yet", "live URLs are not verified"):
        if phrase not in post:
            errors.append("post missing required phrase: " + phrase)
    if post.count("hivepunk-86/blob/main/work/") < 2:
        errors.append("post must link at least two already-published work/ notes")
    return errors


def main(argv):
    args = argv[1:]
    if args == ["--check"]:
        errors = check_post()
        for e in errors:
            print("post_status: " + e, file=sys.stderr)
        return 1 if errors else 0
    if args:
        print("usage: python3 post_status.py [--check]", file=sys.stderr)
        return 2
    if check_post():
        for e in check_post():
            print("post_status: " + e, file=sys.stderr)
        return 1
    sys.stdout.write(POST + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
