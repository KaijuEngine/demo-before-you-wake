"""Run the Stage component edit through two native Play sessions on a closed, disposable copy."""
import argparse, json, subprocess, sys
from pathlib import Path
from minerals import run

def trial(editor,root):
    editor,root=Path(editor).resolve(),Path(root).resolve()
    out=root/'Evidence'/'Grille'
    out.mkdir(parents=True,exist_ok=False)
    read="""local e=kaiju.stage.current():get("Sluice grille")
local x=e:describe()
return {id=e.id,settings=x.components["byw.device"],pos=x.position}"""
    set_field="""local s=kaiju.stage.current()
local e=s:get("Sluice grille")
local f=e:describe().components["byw.device"]
f.Speed=kaiju.params().value
e.components={["byw.device"]=f}
s:save("Main")
return e:describe().components["byw.device"].Speed"""
    def read_disk():return run(editor,root,read,{})['value']
    def edit(value):
        result=run(editor,root,set_field,dict(value=value),True)
        assert abs(result['value']-value)<1e-5,result
        r=read_disk()
        assert abs(r['settings']['Speed']-value)<1e-5,r
        return r
    def play(label):
        dest=out/label
        subprocess.run([sys.executable,root/'Playtest'/'run.py',editor,dest,'--stop','bath'],cwd=root,check=True)
        frame=json.loads((dest/'bath'/'checkpoints.json').read_text())['pressure']
        return dict(tick=frame['tick'],pos=frame['entities']['Sluice grille']['position'])
    log={'initial':read_disk()}
    initial=log['initial']['settings']['Speed']
    save=lambda:(out/'proof.json').write_text(json.dumps(log,indent=2)+'\n')
    save()
    try:
        log['changed']=edit(2*initial)
        save()
        log['double']=play('Double')
    finally:
        log['restored']=edit(initial)
        save()
    log['normal']=play('Normal')
    save()
    assert log['initial']==log['restored']
    a,b=log['double'],log['normal']
    y=log['initial']['pos'][1]
    ratio=(a['pos'][1]-y)/(b['pos'][1]-y)
    print('Reopened Stage Speed, doubling / restoring',initial,2*initial,initial)
    print('Play',a,b,'ratio',ratio)
    assert a['tick']==b['tick'] and abs(ratio-2)<.001

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    trial(**vars(p.parse_args()))

