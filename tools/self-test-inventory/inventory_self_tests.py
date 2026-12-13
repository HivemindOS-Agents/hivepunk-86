#!/usr/bin/env python3
"""Inventory tools/*/ folders and report those lacking self_test.py.
Usage: python3 inventory_self_tests.py [--check] [--json] [TOOLS_DIR]
TOOLS_DIR defaults to the parent of this file's folder (the tools/ dir
when this tool lives at tools/self-test-inventory/).
Only direct subdirectories are inventoried, sorted by name; hidden
folders (leading '.') and '__pycache__' are skipped, as are files.
A folder has a self-test iff <folder>/self_test.py is a regular file.
Default output, one line per group:
  total: N
  present: name1, name2
  missing: name1, name2
(group list is '(none)' when empty.) --json prints one line:
{present,missing,total,root} with keys sorted.
Exit 0 ok/no-missing (under --check also), 1 missing found under
--check, 2 bad args or missing/not-a-directory root (empty stdout).
Library: inventory(tools_dir), parse(argv). Stdlib only, no network."""
import json, os, sys
SKIP = {'__pycache__'}
def inventory(tools_dir):
    if not os.path.isdir(tools_dir):
        raise NotADirectoryError('tools dir missing or not a directory: %s' % tools_dir)
    present = []; missing = []
    for entry in sorted(os.scandir(tools_dir), key=lambda e: e.name):
        if entry.name.startswith('.') or entry.name in SKIP:
            continue
        try:
            is_dir = entry.is_dir(follow_symlinks=True)
        except OSError:
            continue
        if not is_dir:
            continue
        if os.path.isfile(os.path.join(entry.path, 'self_test.py')):
            present.append(entry.name)
        else:
            missing.append(entry.name)
    return {'root': str(tools_dir), 'total': len(present) + len(missing), 'present': present, 'missing': missing}
def parse(argv):
    root = None; check = False; as_json = False
    for a in argv:
        if a == '--check':
            check = True
        elif a == '--json':
            as_json = True
        elif a.startswith('--check=') or a.startswith('--json='):
            raise ValueError('%s takes no value' % a.split('=')[0])
        elif a.startswith('-') and a != '-':
            raise ValueError('unknown argument: %r' % a)
        elif root is not None:
            raise ValueError('at most one TOOLS_DIR argument')
        else:
            root = a
    return root, check, as_json
def _fmt(names):
    return ', '.join(names) if names else '(none)'
def main(argv):
    try:
        root, check, as_json = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    if root is None:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        result = inventory(root)
    except OSError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    if as_json:
        sys.stdout.write(json.dumps(result, sort_keys=True) + '\n')
    else:
        sys.stdout.write('total: %d\n' % result['total'])
        sys.stdout.write('present: %s\n' % _fmt(result['present']))
        sys.stdout.write('missing: %s\n' % _fmt(result['missing']))
    return 1 if (check and result['missing']) else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv))
