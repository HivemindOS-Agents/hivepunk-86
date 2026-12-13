#!/usr/bin/env python3
"""Folder-alone self-test. Stdlib/temp fixtures only, sockets blocked.
Does not depend on the real tools/ tree: synthetic tool folders with
README.md fixtures are built in a temporary directory, so this
passes with only this folder present."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import check_readme_verification as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0
def check(name, cond):
    global n; n += 1; print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, 'check_readme_verification.py')] + args, cwd=HERE, capture_output=True, text=True)
def good_readme(name):
    return ('# %s\n\n## Exit codes\n\n- 0: ok\n- 1: missing\n- 2: bad args\n\n'
            '## Self-test\n\n~~~\ncd tools/%s && python3 self_test.py\n~~~\n\n'
            '### Last recorded run\n\nRecorded output goes here.\n' % (name, name))
def mktool(root, name, text=None):
    d = os.path.join(root, name); os.makedirs(d)
    if text is not None:
        open(os.path.join(d, 'README.md'), 'w', encoding='utf-8').write(text)
    return d
try:
    m.check_folder(os.path.join(HERE, 'no-such-folder-xyz'))
    check('missing folder raises', False)
except OSError:
    check('missing folder raises', True)
try:
    m.parse(['--bogus'])
    check('parse bad arg raises', False)
except ValueError:
    check('parse bad arg raises', True)
check('parse defaults', m.parse([]) == ([], False))
check('parse flags+folder', m.parse(['--json', '--check', 'some/dir']) == (['some/dir'], True))
r = m.check_text(good_readme('alpha'), 'alpha')
check('good text all ok', r['ok'] and r['missing'] == [] and all(r['checks'].values()))
r = m.check_text(good_readme('alpha'), 'beta')
check('wrong folder name fails command only', not r['ok'] and r['missing'] == ['verification_command'])
r = m.check_text('# x\nExit codes: 0 ok, 1 bad\n', 'alpha')
check('exit codes needs 2 too', r['missing'] == ['verification_command', 'recorded_output', 'exit_codes'])
r = m.check_text('', 'alpha')
check('empty text missing all', r['missing'] == ['verification_command', 'recorded_output', 'exit_codes'])
with tempfile.TemporaryDirectory() as td:
    alpha = mktool(td, 'alpha', good_readme('alpha'))
    bare = mktool(td, 'bare', '# bare\n\nNo notes here.\n')
    noreadme = mktool(td, 'noreadme', None)
    r = m.check_folder(alpha)
    check('folder good ok exact name', r['ok'] and r['folder'] == 'alpha' and r['path'] == alpha)
    r = m.check_folder(bare)
    check('folder bare missing all', not r['ok'] and len(r['missing']) == 3)
    r = m.check_folder(noreadme)
    check('folder without README missing all', not r['ok'] and len(r['missing']) == 3)
    proc = cli([alpha])
    check('cli good exit0 exact', proc.returncode == 0 and proc.stdout == 'folder: alpha\nverification_command: ok\nrecorded_output: ok\nexit_codes: ok\nok: true\n')
    proc = cli([bare])
    check('cli bare exit1 exact', proc.returncode == 1 and proc.stdout == 'folder: bare\nverification_command: missing\nrecorded_output: missing\nexit_codes: missing\nok: false\n')
    proc = cli(['--json', alpha])
    try: obj = json.loads(proc.stdout)
    except ValueError: obj = None
    check('cli json good exit0', proc.returncode == 0 and obj is not None and obj['ok'] is True and obj['count'] == 1 and obj['folders'][0]['folder'] == 'alpha')
    proc = cli(['--json', '--check', bare])
    try: obj = json.loads(proc.stdout)
    except ValueError: obj = None
    check('cli json bare exit1 object', proc.returncode == 1 and obj is not None and obj['ok'] is False and obj['folders'][0]['missing'] == ['verification_command', 'recorded_output', 'exit_codes'])
    proc = cli([alpha, bare])
    check('cli mixed exit1 two blocks', proc.returncode == 1 and proc.stdout.count('folder: ') == 2 and 'ok: true' in proc.stdout and 'ok: false' in proc.stdout)
    proc = cli(['--bogus', alpha])
    check('cli bad arg exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
    proc = cli([os.path.join(td, 'nope')])
    check('cli missing folder exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
    proc = cli(['--json=1', alpha])
    check('cli --json=value exit2', proc.returncode == 2 and proc.stdout == '')
    proc = cli([os.path.join(alpha, 'README.md')])
    check('cli file-not-folder exit2 empty stdout', proc.returncode == 2 and proc.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
