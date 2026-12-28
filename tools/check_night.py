"""Lighting inspection from the pump gallery, on a private project copy only."""
import argparse, json, subprocess
from pathlib import Path
from minerals import run

def check(editor,root):
    root,editor=Path(root).resolve(),Path(editor).resolve()
    output=root/'Evidence'/'Native'/'night'
    output.mkdir(parents=True,exist_ok=False)
    get='return kaiju.stage.current():get("Nikos"):describe().position'
    place="""local s=kaiju.stage.current()
local e=s:get("Nikos")
local q=kaiju.params().point
e:set{position=vec3(q[1],q[2],q[3])}
s:save()
return e:describe().position"""
    original=run(editor,root,get,{})['value']
    try:
        origin=run(editor,root,place,dict(point=[5.28,1.6,-30]),True)['value']
        test=[editor,'test',Path(__file__).with_name('night_test.lua'),'--project',root,
              '--launch','--checkpoints',output/'frames','--update-checkpoints']
        r=subprocess.run(test,cwd=editor.parent,capture_output=True,encoding='utf-8',errors='replace')
        if r.returncode:
            raise RuntimeError(r.stdout[-1600:]+r.stderr[-1600:])
        views=json.loads(r.stdout.strip().splitlines()[-1])['value']
    finally:
        run(editor,root,place,dict(point=original),True)
    restored=run(editor,root,get,{})['value']
    assert original==restored
    report=dict(savedSpawn=original,isolatedSpawn=origin,restored=restored,views=views)
    (output/'diagnostics.json').write_text(json.dumps(report,indent=2)+'\n')
    for name,v in views.items():
        state=v['state']
        print(name,state['eye'],state['lit'],state['revealed'],state['quality'],v['shadows']['cached'])
        assert state['lit']==(name!='cold')
        assert state['revealed']==(name in ('aligned','valve','raster','low'))
    assert views['low']['state']['quality']==0
    assert views['valve']['rays']['dispatched'] and not views['raster']['rays']['dispatched']
    assert views['valve']['view']['position']==views['raster']['view']['position']
    print('Inspect the silhouettes under',output/'frames')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root',help='Disposable game copy')
    check(**vars(p.parse_args()))

