#!/usr/bin/env python3
"""Run a folder's self_test.py alone and record/check its exact output.
Usage: python3 selftest_output.py [FOLDER] [--check] [--timeout SECONDS]
Default FOLDER is this file's folder. Writes FOLDER/SELFTEST_OUTPUT.md
containing the exact combined stdout/stderr of
`python3 self_test.py` run inside FOLDER, plus its exit code.
--check: writes nothing; exit 0 only if SELFTEST_OUTPUT.md already
matches a fresh run byte-for-byte, else exit 1.
Exit 0: child passed (write) or committed output is fresh (--check).
Exit 1: child failed/timed out/missing, or --check found stale/missing file.
Exit 2: bad args or missing/not-a-directory FOLDER (empty stdout).
Stdlib only, no network, stdin never read.
Library: run_folder(folder, timeout), render(folder, result),
parse(argv)->(folder, check, timeout)."""
import os, subprocess, sys
TICK3 = chr(96) * 3
OUT_NAME = 'SELFTEST_OUTPUT.md'
TEST_NAME = 'self_test.py'

def run_folder(folder, timeout=120):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0 or timeout != timeout:
        raise ValueError('timeout must be a positive number')
    if not os.path.isdir(folder):
        raise ValueError('folder missing or not a directory: %s' % folder)
    entry = os.path.join(folder, TEST_NAME)
    if not os.path.isfile(entry):
        return {'exit_code': 1, 'output': '(missing self_test.py)\n', 'status': 'missing'}
    try:
        r = subprocess.run([sys.executable, TEST_NAME], cwd=folder, capture_output=True, text=True, timeout=timeout)
        return {'exit_code': r.returncode, 'output': (r.stdout or '') + (r.stderr or ''), 'status': 'pass' if r.returncode == 0 else 'fail'}
    except subprocess.TimeoutExpired as ex:
        dec = lambda v: v.decode() if isinstance(v, bytes) else (v or '')
        out = dec(ex.stdout) + dec(ex.stderr) + '(timeout after %gs)\n' % timeout
        return {'exit_code': 1, 'output': out, 'status': 'timeout'}

def render(result):
    out = result['output']
    if out and not out.endswith('\n'):
        out += '\n'
    return ('# SELFTEST_OUTPUT\n\n'
            'Command (run alone in this folder): `python3 self_test.py`\n'
            'Exit: %d\nStatus: %s\n\n' % (result['exit_code'], result['status'])
            + TICK3 + '\n' + out + TICK3 + '\n')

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

def parse(argv):
    folder = None; check = False; timeout = 120; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--check':
            check = True; i += 1
        elif a == '--timeout':
            if i + 1 >= len(argv):
                raise ValueError('--timeout requires a value')
            timeout = _timeout(argv[i + 1]); i += 2
        elif a.startswith('--timeout='):
            timeout = _timeout(a[len('--timeout='):]); i += 1
        elif a.startswith('--check') and '=' in a:
            raise ValueError('--check takes no value')
        elif a.startswith('-'):
            raise ValueError('unknown argument: %r' % a)
        elif folder is None:
            folder = a; i += 1
        else:
            raise ValueError('extra argument: %r' % a)
    return folder, check, timeout

def default_folder():
    return os.path.dirname(os.path.abspath(__file__))

def main(argv):
    try:
        folder, check, timeout = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    folder = folder or default_folder()
    if not os.path.isdir(folder):
        sys.stderr.write('folder missing or not a directory: %s\n' % folder); return 2
    try:
        result = run_folder(folder, timeout=timeout)
    except (ValueError, OSError) as e:
        sys.stderr.write(str(e) + '\n'); return 2
    text = render(result)
    if check:
        path = os.path.join(folder, OUT_NAME)
        try:
            current = open(path, encoding='utf-8').read()
        except OSError:
            return 1
        return 0 if current == text else 1
    try:
        with open(os.path.join(folder, OUT_NAME), 'w', encoding='utf-8') as fh:
            fh.write(text)
    except OSError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    sys.stdout.write(text)
    return 0 if result['exit_code'] == 0 else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv))
