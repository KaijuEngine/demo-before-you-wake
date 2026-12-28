"""Create the breathing light shaft in Animation, then bind the named effect."""
import argparse
import json
from pathlib import Path
import subprocess

PATH = 'Content/Particles/SeaBreeze.kanim'
NEW = """
local a=kaiju.animation
local d=a.new{name='Sea breeze',duration=16,fps=30}
local edits={}
local function curve(prop,axis,values)
 for i,k in ipairs(values) do
  edits[#edits+1]={op='key',channel={property=prop,axis=axis,mode='relative'},
                    key={time=k[1],value=k[2],interpolation='auto'}}
 end
end
-- A light updraft catches the pollen. The trailing edge drifts back inland.
curve('position','y',{{0,0},{3,.22},{5,.18},{8,-.12},{12,-.03},{14,-.09},{16,0}})
curve('position','x',{{0,0},{3.5,.36},{8,.21},{12,-.19},{15,-.07},{16,0}})
curve('rotation','z',{{0,0},{3,-3},{5.5,-1},{10,2},{14,1.4},{16,0}})
edits[#edits+1]={op='marker',marker={time=3,name='Air rises'}}
edits[#edits+1]={op='marker',marker={time=8,name='Cool downdraft'}}
d=a.patch{revision=d.revision,operations=edits}
assert(math.abs(a.evaluate{time=3}.values[1].value-.22)<.001)
return a.save{path=kaiju.params().path}
"""
POSE = """
local a=kaiju.animation
local d=a.open{path=kaiju.params().path}
local pose=a.evaluate{time=3}
assert(#pose.values==3)
for _,track in ipairs(d.clip.tracks) do assert(track.mode=='relative') end
return {sample=pose.values[1].value,id=d.id,revision=d.revision}
"""
EDIT = """
local a=kaiju.animation
local p=kaiju.params()
local d=a.open{path=p.path}
a.patch{revision=d.revision, operations={{op='key',track=0,
 key={time=3,value=p.peak,interpolation='auto'}}}}
return a.save{}
"""
BIND = """
local p=kaiju.params()
local s=kaiju.stage.current()
local e=s:get(p.owner)
local prev=e:describe().components
assert(prev.effect and prev['byw.mist'] and prev['byw.mist'].Cue=='pollen','Select a pine pollen effect')
if prev.animationPlayer or prev.animationClip then
 assert(prev.animationClip and prev.animationClip.Clip==p.clip,'Existing player belongs to another clip')
else
 e.components={animationPlayer={Default='Breeze',Mode='loop',Speed=1,Autoplay=true},
               animationClip={Name='Breeze',Clip=p.clip}}
 local check=e:describe().components
 assert(check.effect.Id==prev.effect.Id and check['byw.mist'].Cue=='pollen')
 s:save()
end
return e:describe().components
"""

def author(editor,project,owner,verify=False):
    k=Path(editor).resolve()
    root=Path(project).resolve()
    def execute(script,save=False,**data):
        params=json.dumps(dict(path=PATH,owner=owner,**data))
        args=[k,'eval',script,'--project',root,'--params',params]
        if save:
            args.append('--allow-save')
        proc=subprocess.run(args,cwd=k.parent,capture_output=True,encoding='utf-8',errors='replace')
        if proc.returncode:
            raise RuntimeError(proc.stdout+proc.stderr)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    if not (root/PATH).exists():
        execute(NEW,save=True)
    pose=execute(POSE)['value']
    report={'owner':owner,'original':pose}
    if verify:
        try:
            execute(EDIT,save=True,peak=.41)
            report['changed']=execute(POSE)['value']
            assert abs(report['changed']['sample']-.41)<.001
        finally:
            execute(EDIT,save=True,peak=pose['sample'])
        report['restored']=execute(POSE)['value']
        assert abs(report['restored']['sample']-pose['sample'])<.001
    execute(BIND,save=True,clip=pose['id'])
    saved=execute("return kaiju.stage.current():get(kaiju.params().owner):describe().components")['value']
    assert saved['animationClip']['Clip']==pose['id']
    assert saved['effect']['Id'] and saved['byw.mist']['Cue']=='pollen'
    report['reopened']=saved
    print(report)
    out=root/'Evidence'
    out.mkdir(exist_ok=True)
    (out/'Breeze.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('editor')
    ap.add_argument('project')
    ap.add_argument('--owner',default='Air - pollen')
    ap.add_argument('--verify',action='store_true',help='Round-trip the updraft peak on an isolated test copy')
    author(**vars(ap.parse_args()))

