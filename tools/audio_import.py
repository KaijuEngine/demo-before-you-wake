import subprocess,json,sys
from pathlib import Path
def rpc(method,params,notify=False):
    global count
    count+=1
    msg={"jsonrpc":"2.0","method":method,"params":params}
    if not notify: msg["id"]=count
    process.stdin.write(json.dumps(msg)+"\n")
    process.stdin.flush()
    if notify: return
    while True:
        ln=process.stdout.readline()
        if not ln: raise RuntimeError("MCP server quit")
        if not ln.strip().startswith("{"): continue
        data=json.loads(ln)
        if data.get("id")!=count: continue
        if "error" in data: raise ValueError(data)
        return data["result"]
def call(name,**args):
    reply=rpc("tools/call",{"name":name,"arguments":args})
    if reply.get("isError"): raise ValueError(reply)
    return json.loads(reply["content"][0]["text"])
root=Path(__file__).resolve().parents[1]
count=0
process=subprocess.Popen([sys.argv[1],"mcp","--project",str(root),"--allow-save"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf8")
try:
    rpc("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"sanctuary-sound","version":"1"}})
    rpc("notifications/initialized",{},True)
    session=call("inspect",query="session")
    assert session["mode"]=="headless" and Path(session["project"]["root"]).resolve()==root
    assert {"assets","save"} <= set(session["capabilities"])
    call("help",query="assets.import")
    index=root/"Content/Audio/.kaiju.json"
    fields={}
    for src in sorted((root/"Imports/Audio").glob("*.wav")):
        dst=root/"Content/Audio"/src.name
        if dst.exists():
            if src.read_bytes()!=dst.read_bytes():
                raise RuntimeError(f"Different file at {dst}. Review and reimport in Content before retrying.")
            fields[src.stem]=json.loads(index.read_text())["files"][src.name]["id"]
            continue
        result=call("execute",script="""
          local p=kaiju.params()
          local r=kaiju.assets.plan_import{source=p.source,path=p.path}
          assert(r.kind=='Sound' and r.path==p.path and r.source==p.source and r.size==p.bytes and #r.dependencies==0)
          return kaiju.assets.import{source=r.source,path=r.path,revision=r.revision}
        """,params={"path":dst.relative_to(root).as_posix(),"source":src.relative_to(root).as_posix(),"bytes":src.stat().st_size})
        fields[src.stem]=result["action"]["id"]
        print(src.stem,fields[src.stem],flush=True)
    (root/"tools/audio_fields.json").write_text(json.dumps(fields,indent=2))
finally:
    process.stdin.close()
    process.wait(timeout=15)
