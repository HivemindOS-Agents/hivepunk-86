#!/usr/bin/env python3
"""Folder-alone self-test for status-json. Sockets blocked, temp fixtures only."""
import json, os, socket, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import status_json as m
class _B(socket.socket):
    def __init__(self, *a, **k): raise RuntimeError('network blocked')
socket.socket = _B
socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails = []; n = 0
def check(name, cond):
    global n; n += 1
    print(('ok ' if cond else 'FAIL ') + '%d. %s' % (n, name))
    if not cond: fails.append(name)
def cli(args):
    return subprocess.run([sys.executable, os.path.join(HERE, 'status_json.py')] + args, cwd=HERE, capture_output=True, text=True)
def jload(r):
    try: return json.loads(r.stdout)
    except Exception: return None
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f: f.write(text)
def tool(root, name, test=None, readme=True, mention=True):
    d = os.path.join(root, name); os.makedirs(d, exist_ok=True)
    if test is not None: write(os.path.join(d, 'self_test.py'), test)
    if readme: write(os.path.join(d, 'README.md'), 'mentions self_test.py\n' if mention else 'no mention\n')
    return d
PASS = "print('child ok')\n"
FAIL = "import sys; print('child bad'); sys.exit(3)\n"
SLOW = "import time; time.sleep(5)\n"
# library regressions
check('parse defaults', m.parse([]) == (None, False, False, False, 120, False))
check('parse strict json', m.parse(['--strict', '--json']) == (None, True, False, True, 120, False))
check('parse run json timeout', m.parse(['--run-self-tests', '--json', '--timeout', '2']) == (None, False, True, True, 2, False))
check('parse quiet', m.parse(['--quiet', '--json']) == (None, False, False, True, 120, True))
check('parse quiet with root', m.parse(['--quiet', '/tmp/x']) == ('/tmp/x', False, False, False, 120, True))
check('parse root', m.parse(['/tmp/x', '--json'])[0] == '/tmp/x')
check('run_self_tests_ok empty is False', m.run_self_tests_ok([]) is False)
check('run_self_tests_ok all pass', m.run_self_tests_ok([{'status': 'pass'}]) is True)
check('run_self_tests_ok fail', m.run_self_tests_ok([{'status': 'pass'}, {'status': 'fail'}]) is False)
check('default root parent', m.default_root() == os.path.dirname(HERE))
for bad in (['--json=x'], ['--strict=x'], ['--run-self-tests=x'], ['--quiet=x'], ['--quiet='], ['--quiet=x', '--json'], ['--bogus'], ['--timeout'], ['--timeout='], ['--timeout=0'], ['--timeout=-1'], ['--timeout=abc'], ['extra1', 'extra2'], ['-x']):
    try:
        m.parse(bad); okc = False
    except ValueError:
        okc = True
    check('parse rejects %r' % (bad,), okc)
with tempfile.TemporaryDirectory() as td:
    good = os.path.join(td, 'good'); os.makedirs(good)
    tool(good, 'alpha', PASS)
    tool(good, 'beta', PASS)
    empty = os.path.join(td, 'empty'); os.makedirs(empty)
    mixed = os.path.join(td, 'mixed'); os.makedirs(mixed)
    tool(mixed, 'apass', PASS)
    tool(mixed, 'bfail', FAIL)
    tool(mixed, 'cmissing', None)
    tool(mixed, 'dslow', SLOW)
    tool(mixed, 'enomention', PASS, mention=False)
    # scan / strict library
    ents = m.scan(good)
    check('library scan good', len(ents) == 2 and m.strict_ok(ents) and all(e['status'] == 'pass' for e in ents))
    check('library format', m.format_entries(ents) == 'alpha: ok\nbeta: ok\n')
    ents_m = m.scan(mixed)
    check('library scan mixed statuses', {e['name']: e['status'] for e in ents_m} == {'apass': 'pass', 'bfail': 'pass', 'cmissing': 'missing', 'dslow': 'pass', 'enomention': 'fail'})
    check('library strict mixed fails', not m.strict_ok(ents_m) and m.strict_failures(ents_m) == ['cmissing', 'enomention'])
    tools, summary = m.summarise(ents_m, None, True, False)
    check('summarise scan', summary['total'] == 5 and summary['missing'] == 1 and summary['fail'] == 1 and summary['pass'] == 3 and summary['ok'] is False)
    # plain regressions
    r = cli([good]); check('CLI plain good exit0', r.returncode == 0 and r.stdout == 'alpha: ok\nbeta: ok\n')
    r = cli(['--strict', good]); check('CLI strict good exit0', r.returncode == 0 and 'alpha: ok' in r.stdout)
    r = cli(['--strict', mixed]); check('CLI strict mixed exit1 plain', r.returncode == 1 and 'cmissing: missing_self_test' in r.stdout)
    r = cli([empty]); check('CLI plain empty exit0 no output', r.returncode == 0 and r.stdout == '')
    r = cli(['--strict', empty]); check('CLI strict empty exit0', r.returncode == 0 and r.stdout == '')
    r = cli(['--run-self-tests', good]); check('CLI run good exit0 plain', r.returncode == 0 and 'alpha: self_test=pass exit=0' in r.stdout)
    r = cli(['--run-self-tests', empty]); check('CLI run empty exit1', r.returncode == 1)
    # JSON: plain/strict
    r = cli(['--json', good]); p = jload(r)
    check('json plain good exit0 parse', r.returncode == 0 and p and p['ok'] is True and p['exit_code'] == 0 and p['summary'] == {'total': 2, 'pass': 2, 'fail': 0, 'failing': 0, 'missing': 0, 'timeout': 0, 'strict_ok': True, 'run_ok': None, 'ok': True} and all(t['status'] == 'pass' for t in p['tools']))
    r = cli(['--json', '--strict', good]); p = jload(r); check('json strict good exit0', r.returncode == 0 and p and p['strict'] is True and p['exit_code'] == 0)
    r = cli(['--json', '--strict', mixed]); p = jload(r)
    check('json strict mixed exit1 parse statuses', r.returncode == 1 and p and p['ok'] is False and p['exit_code'] == 1 and {t['name']: t['status'] for t in p['tools']}['cmissing'] == 'missing' and {t['name']: t['status'] for t in p['tools']}['enomention'] == 'fail' and p['summary']['missing'] == 1)
    r = cli(['--json', mixed]); p = jload(r); check('json scan mixed exit0 parse ok (plain scan)', r.returncode == 0 and p and p['ok'] is True and p['exit_code'] == 0 and p['summary']['missing'] == 1 and p['summary']['fail'] == 1)
    r = cli(['--json', empty]); p = jload(r); check('json empty exit0 total0', r.returncode == 0 and p and p['tools'] == [] and p['summary']['total'] == 0)
    r = cli(['--json', '--strict', empty]); check('json strict empty exit0', r.returncode == 0 and jload(r) is not None)
    # JSON: run-self-tests (timeout=1 for slow)
    r = cli(['--json', '--run-self-tests', good]); p = jload(r)
    check('json run good exit0 all pass', r.returncode == 0 and p and p['run_self_tests'] is True and p['summary']['pass'] == 2 and p['summary']['run_ok'] is True and all(t['status'] == 'pass' and t['returncode'] == 0 for t in p['tools']))
    r = cli(['--json', '--run-self-tests', '--timeout', '1', mixed]); p = jload(r)
    by = {t['name']: t for t in p['tools']} if p else {}
    check('json run mixed exit1 statuses', r.returncode == 1 and p and p['exit_code'] == 1 and by.get('apass', {}).get('status') == 'pass' and by.get('bfail', {}).get('status') == 'fail' and by.get('bfail', {}).get('returncode') == 3 and by.get('cmissing', {}).get('status') == 'missing' and by.get('cmissing', {}).get('returncode') is None and by.get('dslow', {}).get('status') == 'timeout')
    check('json run mixed summary', p and p['summary']['timeout'] == 1 and p['summary']['missing'] == 1 and p['summary']['fail'] == 1 and p['summary']['failing'] == 3 and p['summary']['ok'] is False)
    r = cli(['--json', '--run-self-tests', empty]); p = jload(r); check('json run empty exit1 total0', r.returncode == 1 and p and p['summary']['total'] == 0 and p['summary']['run_ok'] is False)
    r = cli(['--json', '--run-self-tests', '--strict', good]); p = jload(r); check('json run+strict good exit0', r.returncode == 0 and p and p['ok'] is True)
    # --quiet: success silent plain and --json
    for args, label in [(['--quiet', good], 'plain'), (['--quiet', '--json', good], 'json plain'), (['--quiet', '--strict', good], 'strict'), (['--quiet', '--json', '--strict', good], 'json strict'), (['--quiet', '--run-self-tests', good], 'run'), (['--quiet', '--json', '--run-self-tests', good], 'json run'), (['--quiet', empty], 'empty plain'), (['--quiet', '--strict', empty], 'empty strict')]:
        r = cli(args); check('quiet %s success exit0 silent' % label, r.returncode == 0 and r.stdout == '')
    # plain scan mixed is exit 0 (not a failure) even though statuses include missing/fail
    r = cli(['--quiet', '--json', mixed]); check('quiet json scan mixed exit0 silent (plain scan)', r.returncode == 0 and r.stdout == '')
    # --quiet: failures still emit normal output (exit 1 cases are strict/run mixed)
    r = cli(['--quiet', '--strict', mixed]); check('quiet strict mixed exit1 plain output', r.returncode == 1 and 'cmissing: missing_self_test' in r.stdout)
    r = cli(['--quiet', '--json', '--strict', mixed]); p = jload(r); check('quiet json strict mixed exit1 parse', r.returncode == 1 and p and p['ok'] is False and p['exit_code'] == 1 and p.get('quiet') is True and p['summary']['missing'] == 1)
    r = cli(['--quiet', '--json', '--strict', mixed]); p = jload(r); check('quiet json scan/strict mixed exit1 parse', r.returncode == 1 and p and p['ok'] is False and p['exit_code'] == 1 and p.get('quiet') is True and {t['name']: t['status'] for t in p['tools']}['cmissing'] == 'missing' and {t['name']: t['status'] for t in p['tools']}['enomention'] == 'fail')
    r = cli(['--quiet', '--run-self-tests', '--timeout', '1', mixed]); check('quiet run mixed exit1 plain output', r.returncode == 1 and 'bfail: self_test=fail exit=3' in r.stdout and 'dslow: self_test=timeout' in r.stdout)
    r = cli(['--quiet', '--json', '--run-self-tests', '--timeout', '1', mixed]); p = jload(r); check('quiet json run mixed exit1 parse', r.returncode == 1 and p and p['exit_code'] == 1 and p['summary']['timeout'] == 1 and p['summary']['failing'] == 3)
    r = cli(['--quiet', '--run-self-tests', empty]); check('quiet run empty exit1', r.returncode == 1 and r.stdout == '')
    r = cli(['--quiet', '--json', '--run-self-tests', empty]); p = jload(r); check('quiet json run empty exit1 still emits', r.returncode == 1 and p and p['summary']['total'] == 0 and p['summary']['run_ok'] is False and p.get('quiet') is True)
    # exits 2 / 1 with empty stdout, even with --json / --quiet
    missing = os.path.join(td, 'no-such-root')
    for args, code in [(['--json', missing], 2), (['--json', '--strict', missing], 2), (['--json', '--run-self-tests', missing], 1), ([missing], 2), (['--quiet', missing], 2), (['--quiet', '--json', missing], 2), (['--quiet', '--json', '--run-self-tests', missing], 1), (['--quiet', '--run-self-tests', missing], 1)]:
        r = cli(args); check('missing root %r exit%d empty stdout' % (args, code), r.returncode == code and r.stdout == '')
    for args in (['--json', '--bogus'], ['--bogus'], ['--json=x'], ['--quiet=x'], ['--quiet=x', '--json', good], ['--json', '--quiet=x'], ['--quiet', '--bogus'], ['--strict=x', good], ['--run-self-tests=x'], ['--timeout=0', '--json', good], ['--timeout', '--json'], [good, 'extra'], ['--json', good, 'extra'], ['--quiet', good, 'extra']):
        r = cli(args); check('bad args %r exit2 empty stdout' % (args,), r.returncode == 2 and r.stdout == '')
if fails:
    print('FAILED: ' + ', '.join(fails)); sys.exit(1)
print('all checks passed')
