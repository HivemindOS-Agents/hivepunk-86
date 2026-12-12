#!/usr/bin/env python3
"""Show failing self-test output lines for a tools/ tree.
Usage: python3 failure_diff.py [ROOT] [--run-self-tests] [--diff] [--json] [--quiet] [--timeout SECONDS] [--max-lines N] [--max-chars N]
Default ROOT is parent tools dir of this folder.
--diff (with --run-self-tests): plain mode appends one
'FAIL <name>: <line>' per stdout/stderr line of each failing
(fail/timeout/missing) child; --json adds per-tool
output_lines (failing only) and top-level diff:true.
Without --diff child output is never shown.
--max-lines N (default: no cap): at most N real failing-output
lines per failing tool in plain/--quiet/--json output; when a
tool exceeds N, one extra marker line
'FAIL <name>: ... truncated (K more lines)' is appended
(so capped output is N+1 lines for that tool).
--max-chars N (default: no cap): at most N characters of the
child-output portion of each failing-output line, per line;
when a line's content exceeds N, '... truncated (K more chars)'
is appended to that line (K omitted chars; marker sits beyond
the N content chars, like the --max-lines marker). Applied
before --max-lines, so both caps compose. The cap also
applies to synthesized missing/timeout lines (e.g.
'missing self_test.py', 'timeout') when they have no output.
Invalid or non-positive N is a bad argument.
--quiet: silent on exit 0; on failure plain mode shows only
failing lines when --diff (else normal lines), --json still
emits parseable JSON. Exit 0 ok/vacuous scan, 1 run failure
or (run mode) missing root, 2 bad args or scan missing root.
Bad args/missing root: empty stdout. Stdlib only, no network.
Library: scan(root), run_self_tests(entries,timeout),
failing_lines(result, max_lines=None, max_chars=None),
parse(argv)->(root,run,diff,json,timeout,quiet,max_lines,max_chars)."""
import json, os, subprocess, sys

def default_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def scan(root):
    out=[]
    for name in sorted(os.listdir(root)):
        p=os.path.join(root,name)
        if not os.path.isdir(p): continue
        has=os.path.isfile(os.path.join(p,'self_test.py'))
        out.append({'name':name,'path':p,'has_self_test':has,'status':'pass' if has else 'missing','returncode':None})
    return out

def run_self_tests(entries, timeout=120):
    if isinstance(timeout,bool) or not isinstance(timeout,(int,float)) or timeout<=0:
        raise ValueError('timeout must be a positive number')
    res=[]
    for e in entries:
        path=e.get('path') or e.get('name'); name=e.get('name') or os.path.basename(os.path.abspath(path))
        if not os.path.isfile(os.path.join(path,'self_test.py')):
            res.append({'name':name,'path':path,'status':'missing','returncode':None,'stdout':'','stderr':''}); continue
        try:
            r=subprocess.run([sys.executable,'self_test.py'],cwd=path,capture_output=True,text=True,timeout=timeout)
            res.append({'name':name,'path':path,'status':'pass' if r.returncode==0 else 'fail','returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
        except subprocess.TimeoutExpired as ex:
            dec=lambda v: v.decode() if isinstance(v,bytes) else (v or '')
            res.append({'name':name,'path':path,'status':'timeout','returncode':None,'stdout':dec(ex.stdout),'stderr':dec(ex.stderr)})
    return res

def _cap_content(content, max_chars):
    if max_chars is not None and len(content)>max_chars:
        extra=len(content)-max_chars
        return content[:max_chars]+'... truncated (%d more char%s)'%(extra,'' if extra==1 else 's')
    return content

def _fail_line(name, content, max_chars):
    # Per-line --max-chars cap applies to real and synthesized
    # (missing/timeout) content alike, with its marker.
    return 'FAIL %s: %s'%(name,_cap_content(content,max_chars))

def failing_lines(result, max_lines=None, max_chars=None):
    if max_lines is not None:
        if isinstance(max_lines,bool) or not isinstance(max_lines,int) or max_lines<=0:
            raise ValueError('max_lines must be a positive integer')
    if max_chars is not None:
        if isinstance(max_chars,bool) or not isinstance(max_chars,int) or max_chars<=0:
            raise ValueError('max_chars must be a positive integer')
    lines=[]
    if result.get('status')=='pass': return lines
    for src in (result.get('stdout') or '', result.get('stderr') or ''):
        for ln in src.splitlines(): lines.append(_fail_line(result['name'],ln,max_chars))
    if result.get('status')=='missing' and not lines:
        lines.append(_fail_line(result['name'],'missing self_test.py',max_chars))
    if result.get('status')=='timeout' and not lines:
        lines.append(_fail_line(result['name'],'timeout',max_chars))
    if max_lines is not None and len(lines)>max_lines:
        extra=len(lines)-max_lines
        lines=lines[:max_lines]+['FAIL %s: ... truncated (%d more line%s)'%(result['name'],extra,'' if extra==1 else 's')]
    return lines

def _timeout(v):
    if not v: raise ValueError('--timeout requires a value')
    try: t=float(v)
    except ValueError: raise ValueError('bad --timeout: %r'%v)
    if t!=t or t<=0: raise ValueError('bad --timeout: %r'%v)
    return int(t) if t==int(t) else t

def _pos_int(v,flag):
    if v is None or v=='' or v.strip()!=v: raise ValueError('bad %s: %r'%(flag,v))
    try: n=int(v,10)
    except (ValueError,TypeError): raise ValueError('bad %s: %r'%(flag,v))
    if n<=0: raise ValueError('bad %s: %r'%(flag,v))
    return n

def _max_lines(v): return _pos_int(v,'--max-lines')
def _max_chars(v): return _pos_int(v,'--max-chars')

def parse(argv):
    root=None; run=False; diff=False; as_json=False; quiet=False; timeout=120; max_lines=None; max_chars=None; i=0
    while i<len(argv):
        a=argv[i]
        if a=='--run-self-tests': run=True; i+=1
        elif a=='--diff': diff=True; i+=1
        elif a=='--json': as_json=True; i+=1
        elif a=='--quiet': quiet=True; i+=1
        elif a=='--timeout':
            if i+1>=len(argv): raise ValueError('--timeout requires a value')
            timeout=_timeout(argv[i+1]); i+=2
        elif a.startswith('--timeout='): timeout=_timeout(a[len('--timeout='):]); i+=1
        elif a=='--max-lines':
            if i+1>=len(argv): raise ValueError('--max-lines requires a value')
            max_lines=_max_lines(argv[i+1]); i+=2
        elif a.startswith('--max-lines='): max_lines=_max_lines(a[len('--max-lines='):]); i+=1
        elif a=='--max-chars':
            if i+1>=len(argv): raise ValueError('--max-chars requires a value')
            max_chars=_max_chars(argv[i+1]); i+=2
        elif a.startswith('--max-chars='): max_chars=_max_chars(a[len('--max-chars='):]); i+=1
        elif a.split('=',1)[0] in ('--run-self-tests','--diff','--json','--quiet') and '=' in a:
            raise ValueError('%s takes no value'%a.split('=',1)[0])
        elif a.startswith('-'): raise ValueError('unknown argument: %r'%a)
        elif root is None: root=a; i+=1
        else: raise ValueError('extra argument: %r'%a)
    return root,run,diff,as_json,timeout,quiet,max_lines,max_chars

def main(argv):
    try: root,run,diff,as_json,timeout,quiet,max_lines,max_chars=parse(argv[1:])
    except ValueError as e: sys.stderr.write(str(e)+'\n'); return 2
    root=root or default_root()
    if not os.path.isdir(root):
        sys.stderr.write('root missing or not a directory: %s\n'%root); return 1 if run else 2
    try: entries=scan(root)
    except OSError as e: sys.stderr.write(str(e)+'\n'); return 1 if run else 2
    results=run_self_tests(entries,timeout=timeout) if run else None
    if run:
        ok=bool(results) and all(r['status']=='pass' for r in results)
    else:
        ok=True
    code=0 if ok else 1
    diff_lines=[]
    if run and diff:
        for r in results: diff_lines.extend(failing_lines(r, max_lines, max_chars))
    if quiet and code==0:
        return 0
    if as_json:
        tools=[]
        by={r['name']:r for r in results} if results else {}
        for e in entries:
            r=by.get(e['name'])
            t={'name':e['name'],'path':e.get('path'),'has_self_test':bool(e.get('has_self_test')),
               'status':r['status'] if r else e['status'],'returncode':r['returncode'] if r else None}
            if diff and run:
                t['output_lines']=failing_lines(r, max_lines, max_chars) if r else []
            tools.append(t)
        payload={'root':root,'ok':ok,'exit_code':code,'run_self_tests':run,'diff':diff,'quiet':quiet,'max_lines':max_lines,'max_chars':max_chars,'tools':tools,
                 'summary':{'total':len(tools),'pass':sum(1 for t in tools if t['status']=='pass'),'fail':sum(1 for t in tools if t['status']=='fail'),'missing':sum(1 for t in tools if t['status']=='missing'),'timeout':sum(1 for t in tools if t['status']=='timeout'),'ok':ok}}
        sys.stdout.write(json.dumps(payload,sort_keys=True)+'\n'); return code
    if quiet and code==1 and diff and run:
        out=''.join(l+'\n' for l in diff_lines)
    else:
        lines=['%s: %s'%(e['name'],'ok' if e['has_self_test'] else 'missing_self_test') for e in entries]
        if run:
            for r in results: lines.append('%s: self_test=%s%s'%(r['name'],r['status'],'' if r['returncode'] is None else ' exit=%d'%r['returncode']))
        if diff and run: lines.extend(diff_lines)
        out=''.join(l+'\n' for l in lines)
    sys.stdout.write(out); return code

if __name__=='__main__': sys.exit(main(sys.argv))
