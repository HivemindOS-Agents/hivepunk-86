#!/usr/bin/env python3
"""Check a tool folder README has required verification notes.
Usage: python3 check_readme_verification.py [--json] [--check] [FOLDER...]
Each FOLDER defaults to the current directory when none is given.
For every folder, README.md is checked for:
  verification_command: exact text
    cd tools/<folder-name> && python3 self_test.py
  recorded_output: a Markdown heading containing 'recorded'
    (case-insensitive), e.g. '### Last recorded run'
  exit_codes: an 'exit code' mention followed by standalone
    0, 1 and 2 tokens
A missing README.md is a failed check (all three missing), not an
error. Default output per folder:
  folder: <name>
  verification_command: ok|missing
  recorded_output: ok|missing
  exit_codes: ok|missing
  ok: true|false
--json: one-line JSON {count,folders,ok} with keys sorted; each
folder entry is {folder,path,ok,checks,missing}.
Exit 0 all folders ok, 1 any folder not ok, 2 bad args or a
folder argument that is missing/not a directory (empty stdout,
error on stderr). '--check' is accepted and is the default
behaviour. Stdlib only, no network.
Library: check_text(text, folder_name), check_folder(path), parse(argv)."""
import json, os, re, sys
def check_text(text, folder_name):
    text = text or ''
    expected = 'cd tools/%s && python3 self_test.py' % folder_name
    has_cmd = expected in text
    has_recorded = re.search(r'^#+[^\n]*recorded[^\n]*$', text, re.IGNORECASE | re.MULTILINE) is not None
    m = re.search(r'exit codes?', text, re.IGNORECASE)
    has_exit = False
    if m:
        tail = text[m.end():]
        has_exit = all(re.search(r'(?<![0-9])%s(?![0-9])' % d, tail) for d in '012')
    checks = {'verification_command': bool(has_cmd), 'recorded_output': bool(has_recorded), 'exit_codes': bool(has_exit)}
    missing = [k for k in ('verification_command', 'recorded_output', 'exit_codes') if not checks[k]]
    return {'folder': folder_name, 'checks': checks, 'missing': missing, 'ok': not missing}
def check_folder(path):
    if not os.path.isdir(path):
        raise NotADirectoryError('folder missing or not a directory: %s' % path)
    name = os.path.basename(os.path.normpath(os.path.abspath(path)))
    readme = os.path.join(path, 'README.md')
    text = ''
    if os.path.isfile(readme):
        try:
            with open(readme, encoding='utf-8') as fh:
                text = fh.read()
        except OSError:
            text = ''
    result = check_text(text, name)
    result['path'] = str(path)
    return result
def parse(argv):
    folders = []
    as_json = False
    for a in argv:
        if a == '--json':
            as_json = True
        elif a == '--check':
            pass
        elif a.startswith('--json=') or a.startswith('--check='):
            raise ValueError('%s takes no value' % a.split('=')[0])
        elif a.startswith('-') and a != '-':
            raise ValueError('unknown argument: %r' % a)
        else:
            folders.append(a)
    return folders, as_json
def _fmt(ok):
    return 'ok' if ok else 'missing'
def main(argv):
    try:
        folders, as_json = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    if not folders:
        folders = ['.']
    results = []
    for p in folders:
        try:
            results.append(check_folder(p))
        except OSError as e:
            sys.stderr.write(str(e) + '\n'); return 2
    all_ok = all(r['ok'] for r in results)
    if as_json:
        payload = {'count': len(results), 'folders': results, 'ok': all_ok}
        sys.stdout.write(json.dumps(payload, sort_keys=True) + '\n')
    else:
        for r in results:
            sys.stdout.write('folder: %s\n' % r['folder'])
            sys.stdout.write('verification_command: %s\n' % _fmt(r['checks']['verification_command']))
            sys.stdout.write('recorded_output: %s\n' % _fmt(r['checks']['recorded_output']))
            sys.stdout.write('exit_codes: %s\n' % _fmt(r['checks']['exit_codes']))
            sys.stdout.write('ok: %s\n' % ('true' if r['ok'] else 'false'))
    return 0 if all_ok else 1
if __name__ == '__main__':
    sys.exit(main(sys.argv))
