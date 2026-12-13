#!/usr/bin/env python3
"""Folder-alone self-test. Stdlib/temp/symlink fixtures only, sockets blocked."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import normalize_tmp_paths as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0; SECRETS = []
def check(name, cond):
    global n
    for s in SECRETS: name = name.replace(s, '<tmp>')
    n += 1; print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args, inp=None):
    return subprocess.run([sys.executable, os.path.join(HERE, 'normalize_tmp_paths.py')] + args, cwd=HERE, capture_output=True, text=True, input=inp)
BS = chr(92)
check('posix generic', m.normalize('/tmp/tmpAbC123/good') == '<tmp>/good')
check('private+var tmp', m.normalize('/private/tmp/tmpQ9/f /var/tmp/tmpZ1/f') == '<tmp>/f <tmp>/f')
check('mac var folders', m.normalize('/var/folders/xx/yy/T/tmpAb1/f') == '<tmp>/f')
win = 'C:' + BS + 'Users' + BS + 'x' + BS + 'AppData' + BS + 'Local' + BS + 'Temp' + BS + 'tmpAbC1' + BS + 'good'
check('windows Temp tmp prefix', m.normalize(win) == '<tmp>' + BS + 'good')
check('bare Windows Temp tmp prefix', m.normalize('Temp' + BS + 'tmpX9' + BS + 'f') == '<tmp>' + BS + 'f')
check('idempotent posix+windows', m.normalize(m.normalize('/tmp/tmpZZ/a ' + win)) == m.normalize('/tmp/tmpZZ/a ' + win))
check('after-root collapse', m.normalize('<tmp>/tmpAbC/f') == '<tmp>/f')
check('empty/None safe', m.normalize('') == '' and m.normalize(None) == '')
r = cli([], inp='/tmp/tmpStdin1/x\n')
check('cli stdin to stdout', r.returncode == 0 and r.stdout == '<tmp>/x\n')
r = cli(['--check'], inp='<tmp>/x\n')
check('cli stdin --check clean exit0 silent', r.returncode == 0 and r.stdout == '')
r = cli(['--check'], inp='/tmp/tmpStdin1/x\n')
check('cli stdin --check dirty exit1 silent', r.returncode == 1 and r.stdout == '')
r = cli(['--json', '--check'], inp='/tmp/tmpStdin1/x\n')
try: obj = json.loads(r.stdout)
except ValueError: obj = None
check('cli stdin --json --check', r.returncode == 1 and obj is not None and obj['changed'] == ['-'] and obj['written'] is False)
r = cli(['--bogus'])
check('cli bad arg exit2 empty stdout', r.returncode == 2 and r.stdout == '')
r = cli(['--check', '--write'], inp='x')
check('cli check+write exit2', r.returncode == 2 and r.stdout == '')
with tempfile.TemporaryDirectory() as td:
    real = os.path.join(td, 'realroot'); os.makedirs(real)
    link = os.path.join(td, 'linkroot')
    try: os.symlink(real, link, target_is_directory=True)
    except (OSError, NotImplementedError): link = None
    SECRETS.extend([td, real] + ([link] if link else []))
    if link:
        check('realpath root via symlink spelling', m.normalize(link + '/sub/f', [link]) == '<tmp>/sub/f')
        check('realpath root via real spelling', m.normalize(real + '/sub/f', [link]) == '<tmp>/sub/f')
        check('realpath gettempdir candidate expands', set(m._expand([link])) >= {os.path.abspath(link), os.path.realpath(link)})
    p = os.path.join(td, 'in.txt'); open(p, 'w', encoding='utf-8').write('at /tmp/tmpFile1/good\n')
    r = cli(['--check', p])
    check('cli file --check dirty untouched', r.returncode == 1 and r.stdout == '' and 'tmpFile1' in open(p).read())
    r = cli(['--write', p])
    check('cli file --write', r.returncode == 0 and open(p).read() == 'at <tmp>/good\n')
    r = cli(['--json', '--check', p])
    try: obj = json.loads(r.stdout)
    except ValueError: obj = None
    check('cli file --json --check clean', r.returncode == 0 and obj is not None and obj['changed'] == [] and obj['files'] == [p])
    r = cli([os.path.join(td, 'nope.txt')])
    check('cli missing file exit2 empty stdout', r.returncode == 2 and r.stdout == '')
    r = cli(['--write'])
    check('cli --write without file exit2', r.returncode == 2 and r.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
