"""Use a local, read-only headless session to set explicit Studio orbit views."""
from pathlib import Path
import base64, json, subprocess, sys

k=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[1]
out=root/'Evidence'
proc=None
n=0
def ask(method,params,reply=True):
    global n
    n+=1
    request=dict(jsonrpc='2.0',method=method,params=params)
    if reply: request['id']=n
    proc.stdin.write(json.dumps(request).encode()+b'\n')
    proc.stdin.flush()
    if not reply: return
    while line:=proc.stdout.readline():
        msg=json.loads(line)
        if msg.get('id')!=n: continue
        if 'error' in msg: raise RuntimeError(msg['error'])
        return msg['result']
    raise RuntimeError('Kaiju headless session ended')

def call(name,**args):
    result=ask('tools/call',dict(name=name,arguments=args))
    if result.get('isError'): raise RuntimeError(str(result)[:560])
    for block in result['content']:
        if block['type']=='image': return base64.b64decode(block['data'])
    text=result['content'][0]['text']
    return json.loads(text)
    
def work():
    ask('initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='Water views',version='1')))
    ask('notifications/initialized',{},False)
    session=call('inspect',query='session')
    print(session['mode'],session['project']['root'],flush=True)
    (out/'WaterSession.json').write_text(json.dumps(session,indent=2)+'\n')

    assert session['mode']=='headless' and Path(session['project']['root'])==root
    assert {'material','material.capture','capture'}<=set(session['capabilities'])
    call('help',query='project.validate')
    check=call('execute',script='return kaiju.project.validate()')['value']
    assert check['valid']
    (out/'WaterAuthoring.json').write_text(json.dumps(check,indent=2)+'\n')
    info=call('help',query='material.preview')
    print(str(info)[:115],flush=True)
    meshes=json.loads((root/'tools/meshes.json').read_bytes())
    for name,part,eye,look in [('Salt','pelagos',[14,9,18],[10,0,1]),('Spring','plume',[3.65,-.14,4.4],[0,-.78,1.56]),
                          ('Windward','springpool',[3.6,1.9,3.1],[0,0,0]),('Flecks','sunlace',[1.7,-3.6,1.7],[0,-.25,0])]:
        script="""local p=kaiju.params()
        local m=kaiju.material
        local d=m.open{path=p.path}
        assert(m.validate{}.valid)
        m.preview{mesh=p.mesh}
        return d.id"""
        reply=call('execute',script=script,params=dict(mesh=meshes[part],path='Content/'+name+'.material'))
        frame=call('capture',target='studio',eye=eye,lookAt=look,time=1.45,ground=False)
        assert frame.startswith(b'\x89PNG')
        print(name,len(frame),flush=True)
        (out/('Orbit-'+name+'.png')).write_bytes(frame)

if __name__=='__main__':
    out.mkdir(exist_ok=True)
    proc=subprocess.Popen([k,'mcp','--project',root,'--transport','stdio'],
                          cwd=k.parent,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    try:
        work()
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)

