#!/usr/bin/env python3
"""Folder-alone self-test. Stdlib/temp fixtures only, sockets blocked.
Does not depend on the real tools/ tree: synthetic fixtures are built
in a temporary directory, so this passes with only this folder present."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inventory_self_tests as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0
def check(name, cond):
    global n; n += 1; print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, 'inventory_self_tests.py')] + args, cwd=HERE, capture_output=True, text=True)
def mktool(root, name, has_test=True, test_is_dir=False):
    d = os.path.join(root, name); os.makedirs(d)
    if test_is_dir:
        os.makedirs(os.path.join(d, 'self_test.py'))
    elif has_test:
        open(os.path.join(d, 'self_test.py'), 'w').write('# fixture\n')
    else:
        open(os.path.join(d, 'README.md'), 'w').write('# fixture\n')
    return d
try:
    m.inventory(os.path.join(HERE, 'no-such-tools-dir'))
    check('missing root raises', False)
except OSError:
    check('missing root raises', True)
try:
    m.parse(['--bogus'])
    check('parse bad arg raises', False)
except ValueError:
    check('parse bad arg raises', True)
check('parse defaults', m.parse([]) == (None, False, False))
check('parse flags+root', m.parse(['--check', '--json', 'some/dir']) == ('some/dir', True, True))
with tempfile.TemporaryDirectory() as td:
    tools = os.path.join(td, 'tools'); os.makedirs(tools)
    r = m.inventory(tools)
    check('empty root', r['total'] == 0 and r['present'] == [] and r['missing'] == [] and r['root'] == tools)
    # Created out of alphabetical order on purpose: output must be sorted.
    mktool(tools, 'zeta', has_test=False)
    mktool(tools, 'alpha', has_test=True)
    mktool(tools, 'mid', test_is_dir=True)  # self_test.py as a directory = missing
    mktool(tools, '.hidden', has_test=False)  # skipped
    mktool(tools, '__pycache__', has_test=False)  # skipped
    open(os.path.join(tools, 'loose-file.py'), 'w').write('x\n')  # file ignored
    inner = mktool(tools, 'alpha', has_test=True) if False else os.path.join(tools, 'alpha')
    os.makedirs(os.path.join(inner, 'nested'), exist_ok=True)
    open(os.path.join(inner, 'nested', 'deep.py'), 'w').write('x\n')  # nested ignored
    r = m.inventory(tools)
    check('sorted present', r['present'] == ['alpha'])
    check('sorted missing incl dir-self_test', r['missing'] == ['mid', 'zeta'])
    check('total counts direct dirs only', r['total'] == 3)
    r2 = m.inventory(tools)
    check('deterministic repeat', r == r2)
    proc = cli([tools])
    check('cli report exit0 exact', proc.returncode == 0 and proc.stdout == 'total: 3\npresent: alpha\nmissing: mid, zeta\n')
    proc = cli(['--check', tools])
    check('cli --check missing exit1 same report', proc.returncode == 1 and proc.stdout == 'total: 3\npresent: alpha\nmissing: mid, zeta\n')
    proc = cli(['--json', '--check', tools])
    try: obj = json.loads(proc.stdout)
    except ValueError: obj = None
    check('cli --json --check exit1 object', proc.returncode == 1 and obj is not None and obj == {'missing': ['mid', 'zeta'], 'present': ['alpha'], 'root': tools, 'total': 3})
    proc = cli(['--bogus', tools])
    check('cli bad arg exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
    proc = cli([tools, tools])
    check('cli two roots exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
    proc = cli([os.path.join(td, 'nope')])
    check('cli missing root exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
    proc = cli([os.path.join(tools, 'loose-file.py')])
    check('cli non-dir root exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
    clean = os.path.join(td, 'clean-tools'); os.makedirs(clean)
    mktool(clean, 'only', has_test=True)
    proc = cli(['--check', clean])
    check('cli --check clean exit0', proc.returncode == 0 and 'missing: (none)' in proc.stdout)
    proc = cli(['--json=1', clean])
    check('cli --json=value exit2', proc.returncode == 2 and proc.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
