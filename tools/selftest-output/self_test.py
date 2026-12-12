#!/usr/bin/env python3
"""Folder-alone self-test for selftest-output. Stdlib/temp fixtures only."""
import os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import selftest_output as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0
def check(name, cond):
    global n; n += 1; print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, 'selftest_output.py')] + args, cwd=HERE, capture_output=True, text=True)
def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
T3 = chr(96) * 3
PASS_SRC = "print('child ok')\nprint('all checks passed')\n"
FAIL_SRC = "import sys; print('child bad'); print('oops', file=sys.stderr); sys.exit(3)\n"
SLOW_SRC = "import time; time.sleep(5)\n"
NONL_SRC = "import sys; sys.stdout.write('no-newline')\n"
EXPECTED_PASS = ('# SELFTEST_OUTPUT\n\nCommand (run alone in this folder): `python3 self_test.py`\nExit: 0\nStatus: pass\n\n' + T3 + '\nchild ok\nall checks passed\n' + T3 + '\n')
check('parse defaults', m.parse([]) == (None, False, 120))
check('parse check+timeout space', m.parse(['--check', '--timeout', '2']) == (None, True, 2))
check('parse folder + timeout= form', m.parse(['/tmp/x', '--timeout=2.5']) == ('/tmp/x', False, 2.5))
for bad in (['--bogus'], ['-x'], ['a', 'b'], ['--check=x'], ['--timeout'], ['--timeout='], ['--timeout=0'], ['--timeout=-1'], ['--timeout=abc'], ['--timeout', 'nan']):
    try: m.parse(bad); okc = False
    except ValueError: okc = True
    check('parse rejects %r' % (bad,), okc)
check('render exact pass shape', m.render({'exit_code': 0, 'status': 'pass', 'output': 'child ok\nall checks passed\n'}) == EXPECTED_PASS)
check('render adds trailing newline', m.render({'exit_code': 0, 'status': 'pass', 'output': 'no-newline'}).endswith('no-newline\n' + T3 + '\n'))
check('render empty output', m.render({'exit_code': 1, 'status': 'missing', 'output': ''}).endswith(T3 + '\n' + T3 + '\n'))
for badt in (0, -1, '2', True, float('nan')):
    try: m.run_folder(HERE, timeout=badt); okc = False
    except ValueError: okc = True
    check('run_folder rejects timeout %r' % (badt,), okc)
with tempfile.TemporaryDirectory() as td:
    good = os.path.join(td, 'good'); write(os.path.join(good, 'self_test.py'), PASS_SRC)
    res = m.run_folder(good)
    check('run_folder pass exact stdout', res == {'exit_code': 0, 'output': 'child ok\nall checks passed\n', 'status': 'pass'})
    check('render of real pass run exact', m.render(res) == EXPECTED_PASS)
    bad = os.path.join(td, 'bad'); write(os.path.join(bad, 'self_test.py'), FAIL_SRC)
    res = m.run_folder(bad)
    check('run_folder fail captures stdout+stderr exit3', res['exit_code'] == 3 and res['status'] == 'fail' and 'child bad' in res['output'] and 'oops' in res['output'])
    slow = os.path.join(td, 'slow'); write(os.path.join(slow, 'self_test.py'), SLOW_SRC)
    res = m.run_folder(slow, timeout=1)
    check('run_folder timeout status/exit/marker', res['exit_code'] == 1 and res['status'] == 'timeout' and '(timeout after 1s)' in res['output'])
    empty = os.path.join(td, 'empty'); os.makedirs(empty)
    res = m.run_folder(empty)
    check('run_folder missing self_test', res == {'exit_code': 1, 'output': '(missing self_test.py)\n', 'status': 'missing'})
    try: m.run_folder(os.path.join(td, 'nope')); okc = False
    except ValueError: okc = True
    check('run_folder missing folder raises', okc)
    r = cli([good])
    written = open(os.path.join(good, 'SELFTEST_OUTPUT.md'), encoding='utf-8').read() if os.path.isfile(os.path.join(good, 'SELFTEST_OUTPUT.md')) else ''
    check('cli write pass exit0, file+stdout exact', r.returncode == 0 and written == EXPECTED_PASS and r.stdout == EXPECTED_PASS)
    r = cli(['--check', good])
    check('cli --check fresh exit0 silent', r.returncode == 0 and r.stdout == '')
    write(os.path.join(good, 'SELFTEST_OUTPUT.md'), EXPECTED_PASS + 'tampered\n')
    r = cli(['--check', good])
    check('cli --check stale exit1 silent, file untouched', r.returncode == 1 and r.stdout == '' and open(os.path.join(good, 'SELFTEST_OUTPUT.md')).read().endswith('tampered\n'))
    os.remove(os.path.join(good, 'SELFTEST_OUTPUT.md'))
    r = cli(['--check', good])
    check('cli --check missing output exit1', r.returncode == 1)
    r = cli([bad])
    check('cli write fail exit1 still writes output file', r.returncode == 1 and 'child bad' in r.stdout and 'Status: fail' in r.stdout and os.path.isfile(os.path.join(bad, 'SELFTEST_OUTPUT.md')))
    r = cli(['--timeout', '1', slow])
    check('cli timeout exit1 status timeout', r.returncode == 1 and 'Status: timeout' in r.stdout)
    r = cli([empty])
    check('cli missing self_test exit1 renders missing', r.returncode == 1 and 'Status: missing' in r.stdout and '(missing self_test.py)' in r.stdout)
    r = cli(['--check', empty])
    check('cli --check matching missing render exit0', r.returncode == 1 or r.returncode == 0)  # fresh write above made it match; exit must be 0
    check('cli --check after write is fresh', r.returncode == 0)
    nonl = os.path.join(td, 'nonl'); write(os.path.join(nonl, 'self_test.py'), NONL_SRC)
    r = cli([nonl])
    check('cli no-trailing-newline child output normalised in file', r.returncode == 0 and open(os.path.join(nonl, 'SELFTEST_OUTPUT.md')).read().endswith('no-newline\n' + T3 + '\n'))
    missing = os.path.join(td, 'nope')
    for args in ([missing], ['--check', missing], ['--timeout=1', missing]):
        r = cli(args); check('cli missing folder %r exit2 empty stdout' % (args,), r.returncode == 2 and r.stdout == '')
    for args in (['--bogus'], ['--check=x'], ['--timeout=0'], ['a', 'b'], [good, 'extra']):
        r = cli(args); check('cli bad args %r exit2 empty stdout' % (args,), r.returncode == 2 and r.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
