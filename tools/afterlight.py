"""Unsaved A/B studies of a heliostat raking the glaze above the recovery gate."""
from pathlib import Path
import study,math,json,sys,subprocess
root=Path(__file__).resolve().parents[1]
script="""local p=kaiju.params()
local s=kaiju.stage.current()
local e=s:get('Nikos')
e:set{position=vec3(p.eye[1],p.eye[2],p.eye[3]),rotation=vec3(p.pitch,p.yaw,0)}
s:get('Quiet light'):delete()
s:create('light',{name='Sky well',position=vec3(-32,3.2,-4),fields={Type=1,Intensity=p.ambient,Range=6,Diffuse={.74,.87,1},CastsShadows=false}})
if p.power>0 then
 local fields={Type=2,Intensity=p.power,Range=6,Diffuse={1,.71,.29},Cutoff=p.inner,OuterCutoff=p.outer,
    Constant=1,Linear=.085,Quadratic=.032,CastsShadows=p.shadow,ShadowPriority=7}
 local a=p.where
 local l=s:create('light',{name='Glancing light',position=vec3(a[1],a[2],a[3]),rotation=vec3(p.tilt,p.steer,p.roll),fields=fields})
end
return e:describe().position"""

def sweep(editor,output='Balance',keys=('shrine','transom','ledger')):
    out=root/'Evidence'/output
    out.mkdir(parents=True,exist_ok=True)
    for name in keys:
        eye,target=study.frames[name]
        dx,dy,dz=[t-s for s,t in zip(eye,target)]
        for tag,position,power,inner,outer,ambient,tilt,steer in [
            ('rim',(-28.8,2.15,-5.22),15,.9987,.9944,1.0,0,0),
            ('bloom',(-28.8,2.42,-5.22),17,.999,.995,.88,0,0),
            ('spring',(-28.8,2.12,-5.22),19,.998,.992,.6,0,0),
            ('tilt',(-28.8,2.29,-4.76),24,.998,.994,1.15,21,0),
            ('angle',(-28.8,2.29,-4.76),21,.998,.994,1.21,0,-7)]:
            path=out/(name+'-'+tag+'.png')
            roll=math.degrees(math.atan2(-32.435-position[0],position[1]-1.106))
            params=dict(eye=eye,pitch=math.degrees(math.atan2(dy,math.hypot(dx,dz))),yaw=math.degrees(math.atan2(-dx,-dz)),ambient=ambient,tilt=tilt,steer=steer,roll=roll,where=position,power=power,inner=inner,outer=outer,shadow=True)
            r=subprocess.run([editor,'eval',script,'--camera','Nikos','--project',root,'--target','production','--width','1280','--height','720','--params',json.dumps(params),'--out',path],cwd=editor.parent,capture_output=True,text=True,encoding='utf-8',errors='replace')
            if r.returncode:raise RuntimeError(name+' '+r.stderr[-1300:]+' '+r.stdout[-1200:])
            print(name,tag,roll,flush=True)
if __name__=='__main__':
    sweep(Path(sys.argv[1]).resolve())


