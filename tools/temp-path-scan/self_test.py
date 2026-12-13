#!/usr/bin/env python3
"""Folder-alone self-test. Stdlib/temp fixtures only, sockets blocked."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import temp_path_scan as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0
def check(name, cond):
    global n; n += 1; print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args, inp=None):
    return subprocess.run([sys.executable, os.path.join(HERE, 'temp_path_scan.py')] + args, cwd=HERE, capture_output=True, text=True, input=inp)
BS = chr(92)
leaks = m.scan_text('a /tmp/tmpAbC1/good\nb clean\n')
check('posix leak line1', len(leaks) == 1 and leaks[0]['line'] == 1 and leaks[0]['text'] == '/tmp/tmpAbC1')
check('clean no leaks', m.scan_text('at <tmp>/good\nplain text\n') == [])
check('mac var folders', [x['text'] for x in m.scan_text('/var/folders/xx/yy/T/tmpAb1/f')] == ['/var/folders/xx/yy/T/tmpAb1'])
win = 'C:' + BS + 'Users' + BS + 'x' + BS + 'Temp' + BS + 'tmpZ9' + BS + 'f'
check('windows Temp tmp', [x['text'] for x in m.scan_text(win)] == ['C:' + BS + 'Users' + BS + 'x' + BS + 'Temp' + BS + 'tmpZ9'])
check('private and var tmp', len(m.scan_text('/private/tmp/tmpQ9/f /var/tmp/tmpZ1/f')) == 2)
check('leftover <tmp>/tmp flagged', len(m.scan_text('<tmp>/tmpLeft1/f')) == 1)
check('empty safe', m.scan_text('') == [] and m.scan_text(None) == [])
r = cli([], inp='x /tmp/tmpStdin1/y\n')
check('cli stdin leak exit1', r.returncode == 1 and '-:1:' in r.stdout and 'tmpStdin1' in r.stdout)
r = cli([], inp='clean\n')
check('cli stdin clean exit0 silent', r.returncode == 0 and r.stdout == '')
r = cli(['--json'], inp='x /tmp/tmpStdin1/y\n')
try: obj = json.loads(r.stdout)
except ValueError: obj = None
check('cli stdin --json leak', r.returncode == 1 and obj is not None and obj['count'] == 1 and obj['leaks'][0]['source'] == '-' and obj['files'] == ['-'])
r = cli(['--json'], inp='clean\n')
try: obj = json.loads(r.stdout)
except ValueError: obj = None
check('cli stdin --json clean', r.returncode == 0 and obj is not None and obj['count'] == 0 and obj['leaks'] == [])
r = cli(['--bogus'])
check('cli bad arg exit2 empty stdout', r.returncode == 2 and r.stdout == '')
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, 'log.txt'); open(p, 'w', encoding='utf-8').write('at /tmp/tmpFile1/good\n')
    r = cli([p])
    check('cli file leak exit1', r.returncode == 1 and 'log.txt:1:' in r.stdout)
    check('cli file untouched', 'tmpFile1' in open(p).read())
    p2 = os.path.join(td, 'clean.txt'); open(p2, 'w', encoding='utf-8').write('at <tmp>/good\n')
    r = cli(['--json', p2])
    try: obj = json.loads(r.stdout)
    except ValueError: obj = None
    check('cli file --json clean', r.returncode == 0 and obj is not None and obj['files'] == [p2] and obj['count'] == 0)
    r = cli([os.path.join(td, 'nope.txt')])
    check('cli missing file exit2 empty stdout', r.returncode == 2 and r.stdout == '')
    r = cli(['--root'])
    check('cli --root without value exit2', r.returncode == 2 and r.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
