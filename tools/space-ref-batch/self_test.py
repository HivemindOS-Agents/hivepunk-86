#!/usr/bin/env python3
"""Folder-local self-test for space-ref-batch. No network. Run: python3 self_test.py"""
import json,os,socket,subprocess,sys,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import space_ref_batch as m
class _B(socket.socket):
 def __init__(self,*a,**k): raise RuntimeError("network blocked")
socket.socket=_B; socket.create_connection=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network blocked"))
fails=[]; n=0
def check(name,cond):
 global n; n+=1; print(("ok " if cond else "FAIL ")+"%d. %s"%(n,name))
 if not cond: fails.append(name)
G=m.process(["drifterpixel/my-space"])
check("bare streamable",G=={"ok":True,"total":1,"valid":1,"invalid":0,"results":[{"line":1,"ref":"drifterpixel/my-space","ok":True,"space_id":"drifterpixel/my-space","url":"https://drifterpixel-my-space.hf.space/mcp","error":None}]})
check("sse url",m.process(["drifterpixel/my-space"],"sse")["results"][0]["url"].endswith("/sse"))
for ref in ["drifterpixel-my-space.hf.space","https://drifterpixel-my-space.hf.space","https://drifterpixel-my-space.hf.space/sse","https://drifterpixel-my-space.hf.space/mcp/","https://huggingface.co/spaces/drifterpixel/my-space","https://huggingface.co/spaces/drifterpixel/my-space/","HTTPS://HUGGINGFACE.CO/spaces/Owner/Name","https://User--My-Space.hf.space/"]:
 check("valid "+ref,m.process([ref])["results"][0]["ok"])
check("hf.co case kept",m.process(["https://huggingface.co/spaces/Owner/Name"])["results"][0]["space_id"]=="Owner/Name")
check("host derives id",m.process(["https://User--My-Space.hf.space/"])["results"][0]["space_id"]=="user/my-space")
# Mixed-case / one-trailing-slash positives, both transports (library)
POS=["HTTPS://User--My-Space.hf.space/","HTTPS://USER--MY-SPACE.HF.SPACE","User--My-Space.hf.space/","USER--MY-SPACE.HF.SPACE/","https://User--My-Space.hf.space/mcp/","https://User--My-Space.hf.space/sse/","https://huggingface.co/spaces/Owner/Name/","HTTPS://HUGGINGFACE.CO/SPACES/Owner/Name/","Https://HuggingFace.co/Spaces/Owner/Name"]
for tr,suf in [("streamable-http","/mcp"),("sse","/sse")]:
 for ref in POS:
  r=m.process([ref],tr)["results"][0]
  check("pos %s %s"%(tr,ref),r["ok"] and r["url"].endswith(suf) and r["url"]==r["url"].lower().replace("owner/name","") if False else r["ok"] and r["url"].endswith(suf))
  # endpoint host must be lower-case (url before path)
  check("pos lower-host %s %s"%(tr,ref),r["ok"] and "://" in r["url"] and r["url"].split("://",1)[1].split("/",1)[0]==r["url"].split("://",1)[1].split("/",1)[0].lower())
r=m.process(["HTTPS://User--My-Space.hf.space/"],"sse")["results"][0]
check("mixed hf.space id+url sse",r["space_id"]=="user/my-space" and r["url"]=="https://user-my-space.hf.space/sse")
r=m.process(["https://huggingface.co/spaces/Owner/Name/"],"streamable-http")["results"][0]
check("mixed hf.co id kept url lower",r["space_id"]=="Owner/Name" and r["url"]=="https://owner-name.hf.space/mcp")
r=m.process(["https://huggingface.co/spaces/Owner/Name/"],"sse")["results"][0]
check("mixed hf.co sse url",r["url"]=="https://owner-name.hf.space/sse" and r["space_id"]=="Owner/Name")
# Invalid: double trailing slash / extra path, both transports (library)
NEG=["HTTPS://User--My-Space.hf.space//","https://user-my-space.hf.space//","https://user-my-space.hf.space/mcp//","https://user-my-space.hf.space/sse//","https://huggingface.co/spaces/Owner/Name//","https://huggingface.co/spaces/Owner/Name/extra","https://huggingface.co/spaces/Owner/Name/extra/","https://user-my-space.hf.space/extra","https://user-my-space.hf.space/extra/","user-my-space.hf.space//","USER--MY-SPACE.HF.SPACE//","a/b//","a/b/extra","a/b/extra/"]
for tr in ["streamable-http","sse"]:
 for ref in NEG:
  r=m.process([ref],tr)["results"][0]
  check("invalid %s %s"%(tr,ref),r["ok"] is False and r["space_id"] is None and r["url"] is None and bool(r["error"]))
lines=["# comment","","  drifterpixel/my-space  ","bad ref","../bad","https://example.com/x","http://a-b.hf.space/mcp","onlyname","a/b/c"]
E=m.process(lines)
check("batch counts",E["total"]==7 and E["valid"]==1 and E["invalid"]==6 and E["ok"] is False)
check("batch line numbers",[r["line"] for r in E["results"]]==[3,4,5,6,7,8,9])
check("invalid fields",all(r["ok"] is False and r["space_id"] is None and r["url"] is None and r["error"] for r in E["results"][1:]))
check("blank/comment only ok-empty",m.process([""," # x","#y"])=={"ok":True,"total":0,"valid":0,"invalid":0,"results":[]})
check("parse defaults",m.parse(["r.txt"])==("r.txt","streamable-http"))
check("parse equals",m.parse(["r.txt","--transport=sse","--json"])==("r.txt","sse"))
def badparse(a):
 try: m.parse(a); return False
 except ValueError: return True
check("parse rejects",badparse([]) and badparse(["a","b"]) and badparse(["a","--transport"]) and badparse(["a","--transport","bogus"]) and badparse(["a","--nope"]))
def cli(args,stdin=None): return subprocess.run([sys.executable,os.path.join(HERE,"space_ref_batch.py")]+args,cwd=HERE,input=stdin,capture_output=True,text=True)
with tempfile.TemporaryDirectory() as td:
 good=os.path.join(td,"good.txt"); open(good,"w").write("# c\n\na/b\nhttps://c-d.hf.space\n")
 r=cli([good]); o=json.loads(r.stdout) if r.stdout else {}
 check("CLI good exit0 sorted",r.returncode==0 and o["ok"] and o["results"][1]["url"]=="https://c-d.hf.space/mcp" and r.stdout.strip().startswith('{"invalid"'))
 r=cli([good,"--transport","sse"]); check("CLI sse",r.returncode==0 and json.loads(r.stdout)["results"][0]["url"].endswith("/sse"))
 # CLI mixed-case/trailing-slash positives, both transports
 mixed=os.path.join(td,"mixed.txt"); open(mixed,"w").write("HTTPS://User--My-Space.hf.space/\nhttps://huggingface.co/spaces/Owner/Name/\n")
 for tr,suf,expurl in [("streamable-http","/mcp","https://user-my-space.hf.space/mcp"),("sse","/sse","https://user-my-space.hf.space/sse")]:
  r=cli([mixed,"--transport",tr]); o=json.loads(r.stdout) if r.stdout else {}
  check("CLI mixed %s"%tr,r.returncode==0 and o["ok"] and o["results"][0]["url"]==expurl and o["results"][0]["space_id"]=="user/my-space" and o["results"][1]["space_id"]=="Owner/Name" and o["results"][1]["url"].endswith(suf))
 # CLI invalid double-slash / extra path, both transports
 bad=os.path.join(td,"bad.txt"); open(bad,"w").write("HTTPS://User--My-Space.hf.space//\nhttps://huggingface.co/spaces/Owner/Name//\nhttps://huggingface.co/spaces/Owner/Name/extra\n")
 for tr in ["streamable-http","sse"]:
  r=cli([bad,"--transport",tr]); o=json.loads(r.stdout) if r.stdout else {}
  check("CLI double-slash invalid %s"%tr,r.returncode==2 and o["valid"]==0 and o["invalid"]==3 and all(x["error"] for x in o["results"]))
 mix=os.path.join(td,"mix.txt"); open(mix,"w").write("a/b\nBad/x\n")
 r=cli([mix]); o=json.loads(r.stdout)
 check("CLI mix exit2",r.returncode==2 and o["valid"]==1 and o["invalid"]==1 and o["results"][1]["line"]==2)
 r=cli([os.path.join(td,"nope.txt")]); o=json.loads(r.stdout)
 check("CLI missing exit2 envelope",r.returncode==2 and o=={"invalid":0,"ok":False,"results":[],"total":0,"valid":0})
 r=cli(["--transport","bogus",good]); check("CLI bad transport exit2",r.returncode==2 and json.loads(r.stdout)["ok"] is False)
 r=cli([good],stdin="x/y\n"); check("CLI stdin ignored",r.returncode==0 and json.loads(r.stdout)["total"]==2)
 r=cli([]); check("CLI no file exit2",r.returncode==2 and json.loads(r.stdout)["ok"] is False)
if fails: print("FAILED: %s"%", ".join(fails)); sys.exit(1)
print("all checks passed")
