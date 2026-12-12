#!/usr/bin/env python3
"""Run a folder's self_test.py alone and record/check its output.
Usage: python3 selftest_output.py [FOLDER] [--check] [--json] [--timeout SECONDS]
Default FOLDER is this file's folder. Writes FOLDER/SELFTEST_OUTPUT.md with
the child's combined stdout/stderr, exit code and status.

Temp-path normalisation: before rendering, known temp roots (the target
folder and its ancestors down to tempfile.gettempdir(), gettempdir()
itself, and any roots passed explicitly) and generic tmp prefixes
(/tmp/tmp*, also under /private/tmp) in child output are replaced with
<tmp>, in both run_folder() and render(). Idempotent, so a child that
prints its own absolute temp path yields a reproducible file that can
pass a fresh --check.

--check: writes nothing; exit 0 only if file matches a fresh run.
--json: one-line JSON {folder,exit_code,passed,output_file,child_exit_code,
status,check,written}; exit codes unchanged; bad args/missing folder exit 2
with empty stdout (no JSON), error on stderr.
Exit 0 pass/fresh-check, 1 child fail/timeout/missing or stale/missing check,
2 bad args/missing folder. Stdlib only, no network, stdin inherited.
Library: normalize(text, roots=None), run_folder(folder, timeout, roots=None),
render(result, roots=None), parse(argv)->(folder,check,timeout,as_json)."""
import json, os, re, subprocess, sys, tempfile
TICK3 = chr(96) * 3
OUT_NAME = 'SELFTEST_OUTPUT.md'
TEST_NAME = 'self_test.py'
_TMP_RE = re.compile(r'(?:/private)?/tmp/tmp[^\s/\'"]*')
def normalize(text, roots=None):
    if not text:
        return text or ''
    cand = []
    for r in (roots or []):
        if r:
            cand.append(os.path.abspath(str(r)))
    cand.append(tempfile.gettempdir())
    for root in sorted(set(cand), key=len, reverse=True):
        if root and root != os.sep:
            text = text.replace(root, '<tmp>')
    return _TMP_RE.sub('<tmp>', text)
def _roots_for(folder, roots=None):
    out = list(roots or [])
    if not folder:
        out.append(tempfile.gettempdir()); return out
    f = os.path.abspath(folder)
    tmp = os.path.abspath(tempfile.gettempdir())
    out.append(f)
    # Ancestors only down to (and including) the temp dir, so a temp
    # fixture root such as /tmp/tmpXXX is a known root without ever
    # replacing broad prefixes like /home.
    while f != tmp and f != os.path.dirname(f):
        f = os.path.dirname(f)
        out.append(f)
        if f == tmp:
            break
    out.append(tmp)
    return out
def _timeout(v):
    if not v:
        raise ValueError('--timeout requires a value')
    try:
        t = float(v)
    except ValueError:
        raise ValueError('bad --timeout: %r' % v)
    if t != t or t <= 0:
        raise ValueError('bad --timeout: %r' % v)
    return int(t) if t == int(t) else t
def run_folder(folder, timeout=120, roots=None):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0 or timeout != timeout:
        raise ValueError('timeout must be a positive number')
    if not os.path.isdir(folder):
        raise ValueError('folder missing or not a directory: %s' % folder)
    entry = os.path.join(folder, TEST_NAME)
    if not os.path.isfile(entry):
        return {'exit_code': 1, 'output': '(missing self_test.py)\n', 'status': 'missing'}
    known = _roots_for(folder, roots)
    try:
        r = subprocess.run([sys.executable, TEST_NAME], cwd=folder, capture_output=True, text=True, timeout=timeout)
        return {'exit_code': r.returncode, 'output': normalize((r.stdout or '') + (r.stderr or ''), known), 'status': 'pass' if r.returncode == 0 else 'fail'}
    except subprocess.TimeoutExpired as ex:
        dec = lambda v: v.decode() if isinstance(v, bytes) else (v or '')
        out = normalize(dec(ex.stdout) + dec(ex.stderr), known) + '(timeout after %gs)\n' % timeout
        return {'exit_code': 1, 'output': out, 'status': 'timeout'}
def render(result, roots=None):
    out = normalize(result['output'] or '', roots)
    if out and not out.endswith('\n'):
        out += '\n'
    return ('# SELFTEST_OUTPUT\n\nCommand (run alone in this folder): `python3 self_test.py`\n'
            'Exit: %d\nStatus: %s\n\n' % (result['exit_code'], result['status']) + TICK3 + '\n' + out + TICK3 + '\n')
def parse(argv):
    folder = None; check = False; as_json = False; timeout = 120; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--check': check = True; i += 1
        elif a == '--json': as_json = True; i += 1
        elif a == '--timeout':
            if i + 1 >= len(argv): raise ValueError('--timeout requires a value')
            timeout = _timeout(argv[i + 1]); i += 2
        elif a.startswith('--timeout='): timeout = _timeout(a[len('--timeout='):]); i += 1
        elif a.startswith('--check') and '=' in a: raise ValueError('--check takes no value')
        elif a.startswith('--json') and '=' in a: raise ValueError('--json takes no value')
        elif a.startswith('-'): raise ValueError('unknown argument: %r' % a)
        elif folder is None: folder = a; i += 1
        else: raise ValueError('extra argument: %r' % a)
    return folder, check, timeout, as_json
def default_folder():
    return os.path.dirname(os.path.abspath(__file__))
def _emit_json(folder, result, code, output_file, check, written):
    payload = {'folder': folder, 'exit_code': code, 'passed': code == 0, 'output_file': output_file, 'child_exit_code': result['exit_code'], 'status': result['status'], 'check': bool(check), 'written': bool(written)}
    sys.stdout.write(json.dumps(payload, sort_keys=True) + '\n')
def main(argv):
    try: folder, check, timeout, as_json = parse(argv[1:])
    except ValueError as e: sys.stderr.write(str(e) + '\n'); return 2
    folder = folder or default_folder()
    if not os.path.isdir(folder):
        sys.stderr.write('folder missing or not a directory: %s\n' % folder); return 2
    try: result = run_folder(folder, timeout=timeout)
    except (ValueError, OSError) as e: sys.stderr.write(str(e) + '\n'); return 2
    text = render(result, _roots_for(folder))
    out_path = os.path.join(folder, OUT_NAME)
    if check:
        try: current = open(out_path, encoding='utf-8').read()
        except OSError: current = None
        code = 0 if current == text else 1
        if as_json: _emit_json(folder, result, code, out_path, True, False)
        return code
    try:
        with open(out_path, 'w', encoding='utf-8') as fh: fh.write(text)
    except OSError as e: sys.stderr.write(str(e) + '\n'); return 2
    code = 0 if result['exit_code'] == 0 else 1
    if as_json: _emit_json(folder, result, code, out_path, False, True)
    else: sys.stdout.write(text)
    return code
if __name__ == '__main__':
    sys.exit(main(sys.argv))
