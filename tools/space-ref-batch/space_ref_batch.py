#!/usr/bin/env python3
"""Batch-validate HF Space refs from a file. Offline, stdlib only, no stdin.
Usage: python3 space_ref_batch.py REFS.txt [--transport sse|streamable-http] [--dedupe] [--json]
Each non-blank, non-#comment line is one ref: bare owner/name, OWNER-NAME.hf.space,
https://*.hf.space[/|/sse|/mcp], or https://huggingface.co/spaces/owner/name.
URL scheme/host case is normalized; exactly one trailing slash is stripped
before validation, so double trailing slashes/extra paths are invalid.
Owner/name case from a huggingface.co path is kept; endpoint host is lower-case.
Full https URLs must have no credentials/query/fragment/non-443 port.
With --dedupe, later valid refs whose normalized space_id, lower-cased,
already appeared are dropped (not the endpoint host, which is lossy:
'.' in a name becomes '-' there, aliasing distinct spaces).
Prints sorted JSON {ok,total,valid,invalid,skipped_duplicates,results:[{line,ref,ok,space_id,url,error}]}.
total counts kept results (valid+invalid); skipped_duplicates counts dropped dups.
Exit 0 if every counted (kept) line is valid (incl. empty file), else 2."""
import json, re, sys
from urllib.parse import urlparse
SEG=re.compile(r"^[a-z0-9][a-z0-9._-]*$"); SEGUC=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
HSEG=re.compile(r"^[a-z0-9][a-z0-9_-]*$"); SUF=".hf.space"; TPATH={"sse":"/sse","streamable-http":"/mcp"}
def seg(v,w,uc=False):
    if not (SEGUC if uc else SEG).match(v) or v in (".","..") or ".." in v: raise ValueError("%s invalid: %r"%(w,v))
    return v
def sid(t):
    if t!=t.lower(): raise ValueError("space id must be lowercase: %r"%t)
    p=t.split("/")
    if len(p)!=2: raise ValueError("space id must be OWNER/NAME, got %r"%t)
    return seg(p[0],"owner"),seg(p[1],"name")
def from_host(h):
    low=h.strip().lower()
    if not low.endswith(SUF): raise ValueError("host must end .hf.space, got %r"%h)
    pre=low[:-len(SUF)]
    if not pre or "." in pre: raise ValueError("host must be OWNER-NAME.hf.space, got %r"%h)
    if "--" in pre: o,s=pre.split("--",1); s=s.replace("--","-")
    elif "-" in pre: o,s=pre.split("-",1)
    else: raise ValueError("host must be OWNER-NAME.hf.space, got %r"%h)
    if not HSEG.match(o) or not HSEG.match(s): raise ValueError("host owner/name invalid: %r"%h)
    return o,s
def normalize(ref):
    if not isinstance(ref,str) or not ref.strip(): raise ValueError("reference must be non-empty")
    t=ref.strip()
    if any(c.isspace() for c in t): raise ValueError("reference must not contain whitespace: %r"%ref)
    if "://" in t:
        p=urlparse(t)
        if p.scheme.lower()!="https": raise ValueError("url must use https, got %r"%p.scheme)
        if p.username or p.password: raise ValueError("url must have no credentials")
        if p.query: raise ValueError("url must have no query")
        if p.fragment: raise ValueError("url must have no fragment")
        try: port=p.port
        except ValueError: raise ValueError("url has an invalid port")
        if port not in (None,443): raise ValueError("url port must be absent or 443, got %r"%port)
        host=(p.hostname or "").lower()
        if not host: raise ValueError("url must have a host")
        raw=p.path or ""
        if raw.endswith("//"): raise ValueError("url path must not end with double slash, got %r"%raw)
        path=raw[:-1] if len(raw)>1 and raw.endswith("/") else ("" if raw=="/" else raw)
        if host=="huggingface.co":
            parts=path.split("/")
            if len(parts)!=4 or parts[0]!="" or parts[1].lower()!="spaces" or not parts[2] or not parts[3]: raise ValueError("huggingface.co path must be /spaces/OWNER/NAME, got %r"%raw)
            o,n=seg(parts[2],"owner",True),seg(parts[3],"name",True)
        elif host.endswith(SUF):
            if path not in ("","/sse","/mcp"): raise ValueError("hf.space path must be '', '/', '/sse' or '/mcp', got %r"%raw)
            o,n=from_host(host)
        else: raise ValueError("url host must be *.hf.space or huggingface.co, got %r"%host)
    elif t.lower().endswith(SUF) or t.endswith("/"):
        if t.endswith("//"): raise ValueError("reference must not end with double slash: %r"%ref)
        if t.endswith("/"): t=t[:-1]
        if t.lower().endswith(SUF):
            if "/" in t or "?" in t or "#" in t or "@" in t or ":" in t: raise ValueError("bare host must be OWNER-NAME.hf.space, got %r"%ref)
            o,n=from_host(t)
        else: o,n=sid(t)
    else: o,n=sid(t)
    return "%s/%s"%(o,n), "%s-%s.hf.space"%(o.lower(),n.lower().replace(".","-"))
def process(lines, transport="streamable-http", dedupe=False):
    if transport not in TPATH: raise ValueError("transport must be 'sse' or 'streamable-http', got %r"%(transport,))
    results=[]; seen=set(); skipped=0
    for i,raw in enumerate(lines,1):
        ref=raw.strip()
        if not ref or ref.startswith("#"): continue
        try:
            s,host=normalize(ref)
            if dedupe:
                key=s.lower()  # normalized space_id, lower-cased; NOT the lossy endpoint host
                if key in seen: skipped+=1; continue
                seen.add(key)
            results.append({"line":i,"ref":ref,"ok":True,"space_id":s,"url":"https://%s%s"%(host,TPATH[transport]),"error":None})
        except ValueError as e:
            results.append({"line":i,"ref":ref,"ok":False,"space_id":None,"url":None,"error":str(e)})
    v=sum(1 for r in results if r["ok"])
    return {"ok":v==len(results),"total":len(results),"valid":v,"invalid":len(results)-v,"skipped_duplicates":skipped,"results":results}
def process_file(path,transport="streamable-http",dedupe=False):
    with open(path,encoding="utf-8") as f: return process(f.read().splitlines(),transport,dedupe)
def parse(argv):
    transport="streamable-http"; dedupe=False; pos=[]; i=0
    while i<len(argv):
        a=argv[i]
        if a=="--json": i+=1
        elif a=="--dedupe": dedupe=True; i+=1
        elif a=="--transport":
            if i+1>=len(argv): raise ValueError("--transport requires a value")
            transport=argv[i+1]; i+=2
        elif a.startswith("--transport="): transport=a[12:]; i+=1
        elif a.startswith("--dedupe="): raise ValueError("--dedupe takes no value")
        elif a.startswith("-"): raise ValueError("unknown argument: %r"%a)
        else: pos.append(a); i+=1
    if len(pos)!=1: raise ValueError("requires exactly one refs file")
    if transport not in TPATH: raise ValueError("transport must be 'sse' or 'streamable-http', got %r"%(transport,))
    return pos[0],transport,dedupe
def main(argv):
    try:
        path,transport,dedupe=parse(argv[1:])
        env=process_file(path,transport,dedupe)
    except FileNotFoundError:
        env={"ok":False,"total":0,"valid":0,"invalid":0,"skipped_duplicates":0,"results":[]}
    except (ValueError,OSError,UnicodeDecodeError):
        env={"ok":False,"total":0,"valid":0,"invalid":0,"skipped_duplicates":0,"results":[]}
    sys.stdout.write(json.dumps(env,sort_keys=True)+"\n")
    return 0 if env["ok"] else 2
if __name__=="__main__": sys.exit(main(sys.argv))
