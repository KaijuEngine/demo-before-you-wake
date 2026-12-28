"""Capture matched theatre render passes. Run against a private project copy only."""
import argparse, json, subprocess
from pathlib import Path
from minerals import run

def check(editor,root):
    root,editor=Path(root).resolve(),Path(editor).resolve()
    output=root/'Evidence'/'Native'/'theatre'
    output.mkdir(parents=True,exist_ok=False)
    get="""local s=kaiju.stage.current()
local n=s:get('Nikos'):describe()
return {spawn=n.position,rotation=n.rotation,weight=s:get('Sounding weight'):describe().position}"""
    place="""local s=kaiju.stage.current()
local p=kaiju.params()
local function v(a) return vec3(a[1],a[2],a[3]) end
s:get('Nikos'):set{position=v(p.spawn),rotation=v(p.rotation)}
s:get('Sounding weight'):set{position=v(p.weight)}
s:save()
return true"""
    original=run(editor,root,get,{})['value']
    isolated=dict(spawn=[14.84,1.6,-20.61],rotation=[0,180,0],weight=[14.84,.46,-18.82])
    try:
        run(editor,root,place,isolated,True)
        cmd=[editor,'test',Path(__file__).with_name('theatre_test.lua'),'--project',root,
             '--launch','--checkpoints',output/'frames','--update-checkpoints']
        r=subprocess.run(cmd,cwd=editor.parent,capture_output=True,encoding='utf-8',errors='replace')
        if r.returncode:
            raise RuntimeError(r.stdout[-1600:]+r.stderr[-1600:])
        views=json.loads(r.stdout.strip().splitlines()[-1])['value']
    finally:
        run(editor,root,place,original,True)
    restored=run(editor,root,get,{})['value']
    assert original==restored
    report=dict(before=original,isolatedSpawn=isolated['spawn'],relocatedWeight=isolated['weight'],
                restored=restored,views=views)
    (output/'diagnostics.json').write_text(json.dumps(report,indent=2)+'\n')
    for name,v in views.items():
        print(name,v['state']['sync'],v['rays']['dispatched'])
    high,base=views['morning'],views['morning-raster']
    assert high['state']['sync'] and not views['idle']['state']['sync']
    assert high['rays']['dispatched'] and not base['rays']['dispatched']
    assert high['view']==base['view']
    print('Inspect the counterweight and map under',output/'frames')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root',help='Disposable game copy')
    check(**vars(p.parse_args()))
