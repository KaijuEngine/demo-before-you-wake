"""Named fixed-angle production checks inside the private Stage."""
from pathlib import Path
import json, subprocess, math, sys
k=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[1]
out=root/'Evidence'/sys.argv[2]
out.mkdir(exist_ok=True)
shots={
 'mistral':((-10,6.6,-6),(-21,-4,-21)),
 'sunset':((-21,7,-6),(-41,-4,-28)),
 'eastwide':((6.7,1.6,2.4),(25,-3.2,8)),
 'entry':((0,1.6,13),(-.4,1.57,3)),
 'jet':((.5,1.6,9),(-2.35,1.46,5.6)),
 'pool':((-.4,1.6,9),(-.66,.15,7)),
 'shore':((-4,6.25,-5),(-17,1,-32)),
 'sea':((-8,5.7,-8),(-22,1,-32)),
 'weir':((1.5,9,-18),(1.65,9.4,-25)),
 'glass':((1,2.3,8),(.3,4.97,10.3)),
 'sun':((-10,7,-8),(-16,5,-15)),
 'east':((4,1.6,5),(27,-2,11)),
 'mill':((3,1.6,4),(5.8,2,1)),
 'floor':((.7,1.6,12),(-1,.25,10)),
 'reverse':((-4.5,1.6,3),(-1,1.35,7)),
}
for name in sys.argv[3:]:
    eye,look=shots[name]
    dx,dy,dz=[b-a for a,b in zip(eye,look)]
    t=math.atan2(dy,math.hypot(dx,dz))
    a=math.atan2(-dx,-dz)
    pitch=math.degrees(math.atan2(math.sin(t),math.cos(a)*math.cos(t)))
    yaw=math.degrees(math.asin(math.sin(a)*math.cos(t)))
    roll=math.degrees(math.atan2(-math.sin(a)*math.sin(t),math.cos(a)))
    lua="""local p=kaiju.params()
    local e=kaiju.stage.current():get('Nikos')
    e:set{position=vec3(p.eye[1],p.eye[2],p.eye[3]),rotation=vec3(p.pitch,p.yaw,p.roll)}
    return e:describe().position"""
    args=[k,'eval',lua,'--camera','Nikos','--target','production','--width','1120','--height','630','--project',root,
        '--params',json.dumps(dict(eye=eye,pitch=pitch,yaw=yaw,roll=roll)),'--out',out/(name+'.png')]
    proc=subprocess.run(args,capture_output=True,cwd=k.parent,text=True,encoding='utf8',errors='replace')
    if proc.returncode:
        print(proc.stdout[-1100:]+proc.stderr[-1100:])
        raise SystemExit(proc.returncode)
    print(name,flush=True)


