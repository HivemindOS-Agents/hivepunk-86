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
MANY="import sys\nfor i in range(1,6): print('many%d'%i)\nsys.exit(1)\n"
LONG_LINE='0123456789ABCDEFGHIJ'
LONG="import sys; print('0123456789ABCDEFGHIJ'); print('short'); sys.exit(1)\n"
MARKER='FAIL zfail: ... truncated (3 more lines)'
CHAR_MARKER='FAIL zlong: 01234... truncated (15 more chars)'
check('parse defaults', m.parse([])==(None,False,False,False,120,False,None,None))
check('parse diff json quiet timeout', m.parse(['--run-self-tests','--diff','--json','--quiet','--timeout','2'])==(None,True,True,True,2,True,None,None))
check('parse max-lines space', m.parse(['--max-lines','3'])[6]==3)
check('parse max-lines = form', m.parse(['--diff','--max-lines=7'])==(None,False,True,False,120,False,7,None))
check('parse max-chars space', m.parse(['--max-chars','5'])[7]==5)
check('parse max-chars = form + max-lines', m.parse(['--diff','--max-lines','2','--max-chars=9'])==(None,False,True,False,120,False,2,9))
check('parse root', m.parse(['/tmp/x','--diff'])[0]=='/tmp/x')
for bad in (['--diff=x'],['--json=x'],['--quiet='],['--bogus'],['--timeout'],['--timeout=0'],['--timeout=abc'],['-x'],['a','b'],['--max-lines'],['--max-lines='],['--max-lines','0'],['--max-lines=0'],['--max-lines','-1'],['--max-lines=-2'],['--max-lines','abc'],['--max-lines','2.5'],['--max-lines=1.5'],['--max-lines',''],['--max-lines',' 2'],['--max-chars'],['--max-chars='],['--max-chars','0'],['--max-chars=0'],['--max-chars','-1'],['--max-chars=-2'],['--max-chars','abc'],['--max-chars','2.5'],['--max-chars=1.5'],['--max-chars',''],['--max-chars',' 2'],['--max-chars','2 ']):
    try: m.parse(bad); okc=False
    except ValueError: okc=True
    check('parse rejects %r'%(bad,),okc)
check('failing_lines pass empty', m.failing_lines({'name':'a','status':'pass','stdout':'x','stderr':''})==[])
check('failing_lines fail', m.failing_lines({'name':'a','status':'fail','stdout':'bad\n','stderr':'err\n'})==['FAIL a: bad','FAIL a: err'])
check('failing_lines missing synth', m.failing_lines({'name':'a','status':'missing','stdout':'','stderr':''})==['FAIL a: missing self_test.py'])
_res={'name':'a','status':'fail','stdout':'l1\nl2\nl3\nl4\n','stderr':''}
check('failing_lines cap2 + marker', m.failing_lines(_res,2)==['FAIL a: l1','FAIL a: l2','FAIL a: ... truncated (2 more lines)'])
check('failing_lines cap1 singular marker', m.failing_lines(_res,3)[-1]=='FAIL a: ... truncated (1 more line)')
check('failing_lines cap >= len no marker', m.failing_lines(_res,4)==['FAIL a: l1','FAIL a: l2','FAIL a: l3','FAIL a: l4'] and m.failing_lines(_res,99)==m.failing_lines(_res,4))
check('failing_lines no cap default', m.failing_lines(_res)==['FAIL a: l1','FAIL a: l2','FAIL a: l3','FAIL a: l4'])
for badcap in (0,-1,2.5,'2',True):
    try: m.failing_lines(_res,badcap); okc=False
    except ValueError: okc=True
    check('failing_lines rejects cap %r'%(badcap,),okc)
_long={'name':'zlong','status':'fail','stdout':LONG_LINE+'\nshort\n','stderr':''}
check('failing_lines char cap5 + marker, short line untouched', m.failing_lines(_long,None,5)==['FAIL zlong: 01234... truncated (15 more chars)','FAIL zlong: short'])
check('failing_lines char cap singular', m.failing_lines(_long,None,19)[0]=='FAIL zlong: 0123456789ABCDEFGHI... truncated (1 more char)')
check('failing_lines char cap == len no marker', m.failing_lines(_long,None,20)[0]=='FAIL zlong: '+LONG_LINE)
check('failing_lines char cap > len no marker', m.failing_lines(_long,None,99)==m.failing_lines(_long))
check('failing_lines char cap missing/timeout synth', m.failing_lines({'name':'a','status':'missing','stdout':'','stderr':''},None,7)==['FAIL a: missing... truncated (14 more chars)'] and m.failing_lines({'name':'a','status':'timeout','stdout':'','stderr':''},None,3)==['FAIL a: tim... truncated (4 more chars)'])
check('failing_lines chars+lines compose', m.failing_lines(_long,1,5)==['FAIL zlong: 01234... truncated (15 more chars)','FAIL zlong: ... truncated (1 more line)'])
for badcap in (0,-1,2.5,'5',True):
    try: m.failing_lines(_long,None,badcap); okc=False
    except ValueError: okc=True
    check('failing_lines rejects max_chars %r'%(badcap,),okc)
with tempfile.TemporaryDirectory() as td:
    good=os.path.join(td,'good'); os.makedirs(good); tool(good,'alpha',PASS); tool(good,'beta',PASS)
    mixed=os.path.join(td,'mixed'); os.makedirs(mixed); tool(mixed,'apass',PASS); tool(mixed,'bfail',FAIL); tool(mixed,'cmissing',None); tool(mixed,'dslow',SLOW)
    many=os.path.join(td,'many'); os.makedirs(many); tool(many,'apass',PASS); tool(many,'zfail',MANY)
    longs=os.path.join(td,'longs'); os.makedirs(longs); tool(longs,'apass',PASS); tool(longs,'zlong',LONG)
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
    check('json diff mixed exit1 failing lines per-tool', r.returncode==1 and p and p['diff'] is True and p['exit_code']==1 and p.get('max_lines') is None and p.get('max_chars') is None and by.get('bfail',{}).get('output_lines')==['FAIL bfail: child bad','FAIL bfail: expected 1 got 2'] and by.get('apass',{}).get('output_lines')==[] and by.get('cmissing',{}).get('output_lines')==['FAIL cmissing: missing self_test.py'])
    r=cli(['--json','--run-self-tests','--diff',good]); p=jload(r); check('json diff good exit0', r.returncode==0 and p and p['ok'] is True and all(t.get('output_lines')==[] for t in p['tools']))
    r=cli(['--quiet','--run-self-tests','--diff','--timeout','1',mixed]); check('quiet+diff failure only failing lines', r.returncode==1 and r.stdout.startswith('FAIL bfail: child bad') and 'self_test=' not in r.stdout and 'child ok' not in r.stdout)
    r=cli(['--quiet','--run-self-tests','--diff',good]); check('quiet+diff success silent exit0', r.returncode==0 and r.stdout=='')
    r=cli(['--quiet','--json','--run-self-tests','--diff','--timeout','1',mixed]); p=jload(r); check('quiet+json+diff failure parseable with lines', r.returncode==1 and p and p['quiet'] is True and {t['name']:t for t in p['tools']}.get('bfail',{}).get('output_lines'))
    r=cli(['--quiet','--json','--run-self-tests','--diff',good]); check('quiet+json+diff success silent', r.returncode==0 and r.stdout=='')
    r=cli(['--quiet',good]); check('quiet scan success silent', r.returncode==0 and r.stdout=='')
    r=cli(['--run-self-tests',empty]); check('run empty exit1', r.returncode==1)
    r=cli(['--run-self-tests','--diff',many]); check('no cap by default shows all 5, no marker', r.returncode==1 and all(('FAIL zfail: many%d'%i) in r.stdout for i in range(1,6)) and 'truncated' not in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-lines','2',many]); check('plain cap2 shows 2 + marker, hides rest', r.returncode==1 and 'FAIL zfail: many1\nFAIL zfail: many2\n'+MARKER in r.stdout and 'many3' not in r.stdout and 'many5' not in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-lines=5',many]); check('cap == lines no marker', r.returncode==1 and 'FAIL zfail: many5' in r.stdout and 'truncated' not in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-lines','99',many]); check('cap > lines no marker', r.returncode==1 and 'FAIL zfail: many5' in r.stdout and 'truncated' not in r.stdout)
    r=cli(['--json','--run-self-tests','--diff','--max-lines','2',many]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('json cap2 embeds capped lines + marker', r.returncode==1 and p and p.get('max_lines')==2 and by.get('zfail',{}).get('output_lines')==['FAIL zfail: many1','FAIL zfail: many2',MARKER] and by.get('apass',{}).get('output_lines')==[])
    r=cli(['--json','--run-self-tests','--diff',many]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('json no cap max_lines null all lines', r.returncode==1 and p and p.get('max_lines') is None and len(by.get('zfail',{}).get('output_lines',[]))==5)
    r=cli(['--quiet','--run-self-tests','--diff','--max-lines','2',many]); check('quiet+diff cap2 only capped lines + marker', r.returncode==1 and r.stdout=='FAIL zfail: many1\nFAIL zfail: many2\n'+MARKER+'\n' and 'self_test=' not in r.stdout)
    r=cli(['--quiet','--json','--run-self-tests','--diff','--max-lines=1',many]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('quiet+json+diff cap1 parseable capped', r.returncode==1 and p and p.get('max_lines')==1 and by.get('zfail',{}).get('output_lines')==['FAIL zfail: many1','FAIL zfail: ... truncated (4 more lines)'])
    r=cli(['--quiet','--run-self-tests','--diff','--max-lines','2',good]); check('quiet+diff cap success silent', r.returncode==0 and r.stdout=='')
    # --max-chars regressions on the long-line fixture
    r=cli(['--run-self-tests','--diff',longs]); check('no char cap by default shows full line, no marker', r.returncode==1 and ('FAIL zlong: '+LONG_LINE+'\n') in r.stdout and 'truncated' not in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-chars','5',longs]); check('plain char cap5 + marker, hides tail, short line kept', r.returncode==1 and CHAR_MARKER+'\nFAIL zlong: short' in r.stdout and '56789ABCDEF' not in r.stdout and 'more chars' in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-chars=20',longs]); check('char cap == len no marker', r.returncode==1 and ('FAIL zlong: '+LONG_LINE+'\n') in r.stdout and 'truncated' not in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-chars','99',longs]); check('char cap > len no marker', r.returncode==1 and ('FAIL zlong: '+LONG_LINE+'\n') in r.stdout and 'truncated' not in r.stdout)
    r=cli(['--run-self-tests','--diff','--max-chars','19',longs]); check('char cap19 singular marker', r.returncode==1 and 'ABCDEFGHI... truncated (1 more char)' in r.stdout)
    r=cli(['--json','--run-self-tests','--diff','--max-chars','5',longs]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('json char cap5 embeds capped line + marker', r.returncode==1 and p and p.get('max_chars')==5 and p.get('max_lines') is None and by.get('zlong',{}).get('output_lines')==[CHAR_MARKER,'FAIL zlong: short'] and by.get('apass',{}).get('output_lines')==[])
    r=cli(['--json','--run-self-tests','--diff',longs]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('json no char cap max_chars null full line', r.returncode==1 and p and p.get('max_chars') is None and by.get('zlong',{}).get('output_lines')==['FAIL zlong: '+LONG_LINE,'FAIL zlong: short'])
    r=cli(['--quiet','--run-self-tests','--diff','--max-chars','5',longs]); check('quiet+diff char cap5 only capped lines', r.returncode==1 and r.stdout==CHAR_MARKER+'\nFAIL zlong: short\n' and 'self_test=' not in r.stdout and '56789' not in r.stdout)
    r=cli(['--quiet','--json','--run-self-tests','--diff','--max-chars=5',longs]); p=jload(r); by={t['name']:t for t in p['tools']} if p else {}
    check('quiet+json+diff char cap5 parseable capped', r.returncode==1 and p and p.get('max_chars')==5 and by.get('zlong',{}).get('output_lines')==[CHAR_MARKER,'FAIL zlong: short'])
    r=cli(['--run-self-tests','--diff','--max-lines','1','--max-chars','5',longs]); check('plain lines+chars compose', r.returncode==1 and CHAR_MARKER+'\nFAIL zlong: ... truncated (1 more line)' in r.stdout and 'FAIL zlong: short' not in r.stdout)
    r=cli(['--quiet','--run-self-tests','--diff','--max-chars','5',good]); check('quiet+diff char cap success silent', r.returncode==0 and r.stdout=='')
    r=cli(['--run-self-tests',longs]); check('char cap needs diff: hidden without diff', r.returncode==1 and '01234' not in r.stdout)
    missing=os.path.join(td,'nope')
    for args,code in [([missing],2),(['--json',missing],2),(['--run-self-tests',missing],1),(['--run-self-tests','--diff',missing],1),(['--quiet','--json',missing],2),(['--run-self-tests','--diff','--max-lines','2',missing],1),(['--run-self-tests','--diff','--max-chars','5',missing],1),(['--max-chars','5',missing],2)]:
        r=cli(args); check('missing root %r exit%d empty stdout'%(args,code), r.returncode==code and r.stdout=='')
    for args in (['--bogus','--diff'],['--diff=x',good],['--json=x'],['--quiet=x',good],['--diff',good,'extra'],['--timeout=0','--diff',good],['--max-lines'],['--max-lines=',good],['--max-lines','0','--diff',good],['--max-lines=0','--diff',good],['--max-lines','-1','--diff',good],['--max-lines','abc','--diff',good],['--max-lines','2.5','--diff',good],['--max-lines','0','--json',good],['--max-lines','x','--quiet','--json','--run-self-tests','--diff',good],['--max-chars'],['--max-chars=',good],['--max-chars','0','--diff',good],['--max-chars=0','--diff',good],['--max-chars','-1','--diff',good],['--max-chars=-2','--diff',good],['--max-chars','abc','--diff',good],['--max-chars','2.5','--diff',good],['--max-chars','1.5','--quiet','--run-self-tests','--diff',good],['--max-chars','0','--json',good],['--max-chars','x','--quiet','--json','--run-self-tests','--diff',good],['--max-chars',' 5','--diff',good],['--max-lines','2','--max-chars','0','--diff',good]):
        r=cli(args); check('bad args %r exit2 empty stdout'%(args,), r.returncode==2 and r.stdout=='')
if fails: print('FAILED: '+', '.join(fails)); sys.exit(1)
print('all checks passed')
