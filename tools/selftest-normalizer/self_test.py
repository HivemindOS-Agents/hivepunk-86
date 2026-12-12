#!/usr/bin/env python3
"""Folder-alone self-test. Stdlib/temp fixtures only, network blocked."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import selftest_normalizer as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0; TEMP_ROOT = None
def check(name, cond):
    global n
    if TEMP_ROOT: name = name.replace(TEMP_ROOT, '<tmp>')
    n += 1; print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, 'selftest_normalizer.py')] + args, cwd=HERE, capture_output=True, text=True)
def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
def cli_json(args):
    r = cli(args)
    try: obj = json.loads(r.stdout) if len(r.stdout.strip().splitlines()) == 1 else None
    except ValueError: obj = None
    return r, obj
T3 = chr(96) * 3
PASS_SRC = "import os; print(os.getcwd()); print('/tmp/tmpAbC123xyz/good'); print('all checks passed')\n"
FAIL_SRC = "import sys,os; print(os.getcwd()); print('oops', file=sys.stderr); sys.exit(3)\n"
SLOW_SRC = "import time; time.sleep(5)\n"
EXPECTED = ('# SELFTEST_OUTPUT\n\nCommand (run alone in this folder): `python3 self_test.py`\nExit: 0\nStatus: pass\n\n' + T3 + '\n<tmp>/good\n<tmp>/good\nall checks passed\n' + T3 + '\n')
check('parse defaults', m.parse([]) == (None, False, 120, False))
check('parse all forms', m.parse(['--check', '--json', '--timeout=2', '/tmp/x']) == ('/tmp/x', True, 2, True))
for bad in (['--bogus'], ['--json=x'], ['--check=x'], ['a', 'b'], ['--timeout=0'], ['--timeout=nan']):
    try: m.parse(bad); okc = False
    except ValueError: okc = True
    check('parse rejects %r' % (bad,), okc)
check('normalize known root', m.normalize('/tmp/td9/good x', ['/tmp/td9']) == '<tmp>/good x')
check('normalize generic tmp prefix', m.normalize('at /tmp/tmpAbC123xyz/f and /private/tmp/tmpQ9/f done') == 'at <tmp>/f and <tmp>/f done')
check('normalize idempotent', m.normalize(m.normalize('/tmp/tmpZZ1/a')) == '<tmp>/a')
check('normalize empty/None safe', m.normalize('') == '' and m.normalize(None) == '')
check('render normalizes output', m.render({'exit_code': 0, 'status': 'pass', 'output': 'hi /tmp/tmpAbC1/x\n'}, ['/tmp/tmpAbC1']) == '# SELFTEST_OUTPUT\n\nCommand (run alone in this folder): `python3 self_test.py`\nExit: 0\nStatus: pass\n\n' + T3 + '\nhi <tmp>/x\n' + T3 + '\n')
check('render adds trailing newline', m.render({'exit_code': 0, 'status': 'pass', 'output': 'no-nl'}).endswith('no-nl\n' + T3 + '\n'))
for badt in (0, -1, '2', True, float('nan')):
    try: m.run_folder(HERE, timeout=badt); okc = False
    except ValueError: okc = True
    check('run_folder rejects timeout %r' % (badt,), okc)
with tempfile.TemporaryDirectory() as td:
    TEMP_ROOT = td
    good = os.path.join(td, 'good'); write(os.path.join(good, 'self_test.py'), PASS_SRC)
    res = m.run_folder(good)
    check('run_folder pass output temp-normalised', res == {'exit_code': 0, 'output': '<tmp>/good\n<tmp>/good\nall checks passed\n', 'status': 'pass'} and td not in res['output'])
    check('render of real pass exact', m.render(res, m._roots_for(good)) == EXPECTED)
    bad = os.path.join(td, 'bad'); write(os.path.join(bad, 'self_test.py'), FAIL_SRC)
    res = m.run_folder(bad)
    check('run_folder fail exit3 normalised stderr kept', res['exit_code'] == 3 and res['status'] == 'fail' and 'oops' in res['output'] and td not in res['output'] and '<tmp>' in res['output'])
    slow = os.path.join(td, 'slow'); write(os.path.join(slow, 'self_test.py'), SLOW_SRC)
    res = m.run_folder(slow, timeout=1)
    check('run_folder timeout', res['exit_code'] == 1 and res['status'] == 'timeout' and '(timeout after 1s)' in res['output'])
    empty = os.path.join(td, 'empty'); os.makedirs(empty)
    res = m.run_folder(empty)
    check('run_folder missing self_test', res == {'exit_code': 1, 'output': '(missing self_test.py)\n', 'status': 'missing'})
    r = cli([good]); outp = os.path.join(good, 'SELFTEST_OUTPUT.md')
    check('cli write pass exact deterministic file+stdout', r.returncode == 0 and open(outp).read() == EXPECTED and r.stdout == EXPECTED)
    r = cli(['--check', good])
    check('cli --check fresh exit0 silent (reproducible despite temp path)', r.returncode == 0 and r.stdout == '')
    r2 = cli([good])
    check('cli second write byte-identical', r2.returncode == 0 and open(outp).read() == EXPECTED)
    r, obj = cli_json(['--json', '--check', good])
    check('json check fresh', r.returncode == 0 and obj is not None and obj['passed'] is True and obj['check'] is True and obj['written'] is False and obj['output_file'] == outp)
    write(outp, EXPECTED + 'tampered\n')
    r = cli(['--check', good])
    check('cli --check stale exit1 untouched', r.returncode == 1 and open(outp).read().endswith('tampered\n'))
    os.remove(outp)
    r, obj = cli_json(['--json', bad])
    check('json write fail exit1 child3', r.returncode == 1 and obj is not None and obj['child_exit_code'] == 3 and obj['passed'] is False and td not in open(os.path.join(bad, 'SELFTEST_OUTPUT.md')).read())
    r = cli([os.path.join(td, 'nope')])
    check('cli missing folder exit2 empty stdout', r.returncode == 2 and r.stdout == '')
    r, obj = cli_json(['--json=x', good])
    check('json bad arg exit2 empty stdout', r.returncode == 2 and r.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
