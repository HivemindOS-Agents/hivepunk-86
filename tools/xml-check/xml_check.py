"""Validate XML files or stdin using xml.etree.ElementTree (stdlib only)."""
import argparse
import json
import sys
import xml.etree.ElementTree as ET


def check_bytes(name, data):
    result = {
        "path": name,
        "valid": False,
        "root_tag": None,
        "element_count": 0,
        "attribute_count": 0,
        "error": None,
        "line": None,
        "column": None,
    }
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        result["error"] = str(exc)
        position = exc.position
        if position is not None:
            result["line"] = position[0]
            result["column"] = position[1]
        return result
    elements = list(root.iter())
    result["valid"] = True
    result["root_tag"] = root.tag
    result["element_count"] = len(elements)
    result["attribute_count"] = sum(len(elem.attrib) for elem in elements)
    return result


def check_source(name, data):
    return check_bytes(name, data)


def build_parser():
    parser = argparse.ArgumentParser(description="Validate XML files or stdin.")
    parser.add_argument("paths", nargs="*", help="XML files; if none, read stdin")
    parser.add_argument("--json", action="store_true", help="output JSON with sorted keys")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    results = []
    unreadable = False
    invalid = False
    if not args.paths:
        data = sys.stdin.buffer.read() if hasattr(sys.stdin, "buffer") else sys.stdin.read().encode("utf-8")
        results.append(check_bytes("<stdin>", data))
    else:
        for path in args.paths:
            try:
                with open(path, "rb") as handle:
                    data = handle.read()
            except OSError as exc:
                unreadable = True
                results.append({
                    "path": path,
                    "valid": False,
                    "root_tag": None,
                    "element_count": 0,
                    "attribute_count": 0,
                    "error": str(exc),
                    "line": None,
                    "column": None,
                })
                continue
            results.append(check_bytes(path, data))
    for item in results:
        if not item["valid"]:
            invalid = True
    if args.json:
        print(json.dumps(results, sort_keys=True, indent=2))
    else:
        for item in results:
            if item["valid"]:
                print(item["path"] + ": valid root=" + str(item["root_tag"]) + " elements=" + str(item["element_count"]) + " attributes=" + str(item["attribute_count"]))
            else:
                print(item["path"] + ": invalid line=" + str(item["line"]) + " column=" + str(item["column"]) + " error=" + str(item["error"]))
    if unreadable:
        return 2
    if invalid:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
