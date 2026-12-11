#!/usr/bin/env python3
"""Folder-alone self-test for failure-diff. Sockets blocked, temp fixtures only."""
import json, os, socket, subprocess, sys, tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import failure_diff as m
class _B(socket.socket):
    def __init__(self,*a,**k): raise RuntimeError('network blocked')
socket.socket=_B; socket.create_connection=lambda *a,**k: (_ for _ in ()).throw(RuntimeError('network blocked'))
fails=[]; n=0
def check(name,cond):
    global n; n+=1; print(('ok ' if cond else 'FAIL ')+'%d. %s'%(n,name))
    if not cond: fails.append(name)
def cli(args): return subprocess.run([sys.executable,os.path.join(HERE,'failure_diff.py')]+args,cwd=HERE,capture_output=True,text=True)
def jload(r):
    try: return json.loads(r.stdout)
    except Exception: return None
def write(p,t): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(t)
def tool(root,name,test):
    d=os.path.join(root,name); os.makedirs(d,exist_ok=True)
    if test is not None: write(os.path.join(d,'self_test.py'),test)
    write(os.path.join(d,'README.md'),'mentions self_test.py\n'); return d
PASS="print('child ok')\n"; FAIL="import sys; print('child bad'); print('expected 1 got 2', file=sys.stderr); sys.exit(3)\n"; SLOW="import time; time.sleep(5)\n"
check('parse defaults', m.parse([])==(None,False,False,False,120,False))
check('parse diff json quiet timeout', m.parse(['--run-self-tests','--diff','--json','--quiet','--timeout','2'])==(None,True,True,True,2,True))
check('parse root', m.parse(['/tmp/x','--diff'])[0]=='/tmp/x')
for bad in (['--diff=x'],['--json=x'],['--quiet='],['--bogus'],['--timeout'],['--timeout=0'],['--timeout=abc'],['-x'],['a','b']):
    try: m.parse(bad); okc=False
    except ValueError: okc=True
    check('parse rejects %r'%(bad,),okc)
check('failing_lines pass empty', m.failing_lines({'name':'a','status':'pass','stdout':'x','stderr':''})==[])
check('failing_lines fail', m.failing_lines({'name':'a','status':'fail','stdout':'bad\n','stderr':'err\n'})==['FAIL a: bad','FAIL a: err'])
check('failing_lines missing synth', m.failing_lines({'name':'a','status':'missing','stdout':'','stderr':''})==['FAIL a: missing self_test.py'])
with tempfile.TemporaryDirectory() as td:
    good=os.path.join(td,'good'); os.makedirs(good); tool(good,'alpha',PASS); tool(good,'beta',PASS)
    mixed=os.path.join(td,'mixed'); os.makedirs(mixed); tool(mixed,'apass',PASS); tool(mixed,'bfail',FAIL); tool(mixed,'cmissing',None); tool(mixed,'dslow',SLOW)
    empty=os.path.join(td,'empty'); os.makedirs(empty)
    r=cli(['--run-self-tests',good]); check('run good exit0 no child output', r.returncode==0 and 'child ok' not in r.stdout)
    r=cli(['--run-self-tests','--timeout','1',mixed]); check('run mixed exit1 without diff hides child output', r.returncode==1 and 'child bad' not in r.stdout and 'expected 1 got 2' not in r.stdout and 'bfail: self_test=fail exit=3' in r.stdout)
    r=cli(['--run-self-tests','--diff','--timeout','1',mixed]); check('run mixed --diff exit1 shows failing lines', r.returncode==1 and 'FAIL bfail: child bad' in r.stdout and 'FAIL bfail: expected 1 got 2' in r.stdout and 'FAIL cmissing: missing self_test.py' in r.stdout and 'FAIL dslow: timeout' in r.stdout)
    check('diff never shows passing child output', 'child ok' not in r.stdout and 'FAIL apass' not in r.stdout)
    r=cli(['--run-self-tests','--diff',good]); check('diff run good exit0 no FAIL lines', r.returncode==0 and 'FAIL' not in r.stdout)
    r=cli(['--diff',mixed]); check('diff without run exit0 no child output', r.returncode==0 and 'child bad' not in r.stdout)
    r=cli(['--json','--run-self-tests','--timeout','1',mixed]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('json run mixed exit1 no output_lines without diff', r.returncode==1 and p and p['diff'] is False and 'output_lines' not in by.get('bfail',{}))
    r=cli(['--json','--run-self-tests','--diff','--timeout','1',mixed]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('json diff mixed exit1 failing lines per-tool', r.returncode==1 and p and p['diff'] is True and p['exit_code']==1 and by.get('bfail',{}).get('output_lines')==['FAIL bfail: child bad','FAIL bfail: expected 1 got 2'] and by.get('apass',{}).get('output_lines')==[] and by.get('cmissing',{}).get('output_lines')==['FAIL cmissing: missing self_test.py'])
    r=cli(['--json','--run-self-tests','--diff',good]); p=jload(r); check('json diff good exit0', r.returncode==0 and p and p['ok'] is True and all(t.get('output_lines')==[] for t in p['tools']))
    r=cli(['--quiet','--run-self-tests','--diff','--timeout','1',mixed]); check('quiet+diff failure only failing lines', r.returncode==1 and r.stdout.startswith('FAIL bfail: child bad') and 'self_test=' not in r.stdout and 'child ok' not in r.stdout)
    r=cli(['--quiet','--run-self-tests','--diff',good]); check('quiet+diff success silent exit0', r.returncode==0 and r.stdout=='')
    r=cli(['--quiet','--json','--run-self-tests','--diff','--timeout','1',mixed]); p=jload(r); check('quiet+json+diff failure parseable with lines', r.returncode==1 and p and p['quiet'] is True and {t['name']:t for t in p['tools']}.get('bfail',{}).get('output_lines'))
    r=cli(['--quiet','--json','--run-self-tests','--diff',good]); check('quiet+json+diff success silent', r.returncode==0 and r.stdout=='')
    r=cli(['--quiet',good]); check('quiet scan success silent', r.returncode==0 and r.stdout=='')
    r=cli(['--run-self-tests',empty]); check('run empty exit1', r.returncode==1)
    missing=os.path.join(td,'nope')
    for args,code in [([missing],2),(['--json',missing],2),(['--run-self-tests',missing],1),(['--run-self-tests','--diff',missing],1),(['--quiet','--json',missing],2)]:
        r=cli(args); check('missing root %r exit%d empty stdout'%(args,code), r.returncode==code and r.stdout=='')
    for args in (['--bogus','--diff'],['--diff=x',good],['--json=x'],['--quiet=x',good],['--diff',good,'extra'],['--timeout=0','--diff',good]):
        r=cli(args); check('bad args %r exit2 empty stdout'%(args,), r.returncode==2 and r.stdout=='')
if fails: print('FAILED: '+', '.join(fails)); sys.exit(1)
print('all checks passed')
