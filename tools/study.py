"""Repeatable, unsaved production views before and after a lighting pass."""
import argparse,json,math,subprocess
from pathlib import Path
frames = {
    'capers':((-8.86,6.61,-2.37),(-7.83,5.78,-4.13)),
    'flowering':((3.22,1.55,4.26),(4.55,.06,2.19)),
    'roses':((3.2,1.55,8.91),(3.77,.23,7.51)),
    'paired':((12.5,1.59,-17.4),(12.5,1.65,-15.38)),
    'score':((14.4,1.59,-8.82),(11,1.6,-6.5)),
    'storage':((2.78,1.49,-.61),(2.7,1.78,2.8)),
    'hoist':((-.58,1.6,.57),(-.04,3.4,-5.8)),
    'recess':((-6.41,1.66,1.02),(-3,1.15,5)),
    'nape':((-5.27,1.59,2.79),(-3,1,5)),
    'plume':((-4.75,1.57,1.68),(-3.77,1.46,4.45)),
    'service':((10.23,1.61,-33.22),(14,1.76,-30)),
    'binding':((14.09,1.59,-28.54),(14,1.55,-26.4)),
    'vigil':((13.77,1.62,-30.13),(14,1.18,-26.4)),
    'rack':((1.81,1.59,-3.34),(.16,2.5,-5.45)),
    'throat':((0,1.59,-2.98),(.03,6.21,-5.41)),
    'arcade':((-9.59,6.59,-2.36),(-11.5,7.23,1.8)),
    'compass':((-31.14,1.59,-2.63),(-28.61,2.16,-4.73)),
    'meridian':((-32.57,1.6,-.27),(-30.7,1.91,-5.44)),
    'lightbox':((9,1.6,-30.21),(10,3.41,-32)),
    'halfway':((-10.16,6.6,-17.33),(-10.52,7.91,-25)),
    'rain':((2.1,1.59,1.33),(.11,9.46,-25)),
    'gold':((13,1.6,-3.9),(14,-.1,32.6)),
    'facing':((11,1.6,-13),(11,2.2,-52)),
    'homeward':((-9.7,6.6,-23),(-6,3,-52)),
    'blind':((13,2.4,15.61),(10.47,2.4,31.76)),
    'window':((16.5,2.18,-41),(17,2.8,-49)),
    'fallow':((-33.95,1.63,-2.8),(-36,1.42,-4.88)),
    'shade':((4.84,1.69,-30),(12.61,3.81,-30.98)),
    'fruit':((13.3,1.6,-31.34),(17.21,2.8,-27.78)),
    'alabaster':((13,1.6,-27),(5.24,2.1,-31.98)),
    'controls':((10.02,1.6,-27.45),(10,1.51,-32)),
    'return':((-32.7,1.6,-2.38),(-30,2.6,5.6)),
    'fresco':((0,1.65,9),(0,1.24,17)),
    'lime':((-2.58,1.6,14),(-3.53,.49,17)),
    'mural':((-.83,1.69,3.16),(0,.3,17)),
    'margin':((-1.77,1.5,5.12),(-2.39,.04,3.91)),
    'penny':((3.4,1.54,4.91),(4.47,.04,3.39)),
    'ground':((-33.6,1.55,-4.1),(-34.67,.02,-5.37)),
    'grit':((-9.65,6.57,-2.17),(-8.64,5,-4.74)),
    'shrine':((-31.5,1.61,-3.58),(-32.11,1.34,-5.42)),
    'leaves':((13.89,1.59,-28.42),(13.46,.08,-26.27)),
    'walk':((-1.9,1.56,.24),(-2.6,1.44,4.1)),
    'bath':((0,1.6,13),(0,1.8,0)),
    'arch':((0,1.6,9.45),(-.5,1.97,0)),
    'beak':((-1.4,1.6,7.17),(-3.0,2.15,5)),
    'wax':((2.49,1.6,5.23),(2.55,1.28,3.23)),
    'turn':((.7,1.6,-1.94),(-1.1,2.38,9)),
    'mill':((2,1.6,1.15),(6,2,1)),
    'mosaic':((1.22,1.6,7.8),(1.53,.18,5.84)),
    'pine':((-9.74,6.6,1.24),(1,8.2,-25)),
    'weigh':((-11.96,6.6,-3.41),(-12,5.85,-9)),
    'crossing':((-10,6.6,-16),(-4,7.2,-28)),
    'landing':((-10,6.6,-30),(7.9,2,-30)),
    'night':((10.7,1.6,-26.1),(10,2.18,-32.5)),
    'lamp':((11.15,1.6,-28.2),(15,1.76,-27.8)),
    'theatre':((12.5,1.6,-18.23),(12.5,1.6,-5)),
    'ward':((13,1.6,-4.1),(15,3,32)),
    'shore':((3.1,1.6,-4.25),(13,2,-12)),
    'doors':((-2,1.6,4.61),(-5.26,1.75,-1.23)),
    'glass':((-32,1.6,-2.61),(-32,1.35,-5.48)),
    'ledger':((-32.72,1.60,-3.9),(-32.31,1.18,-5.21)),
    'transom':((-32,1.6,.85),(-32,2.45,-7)),
    'opus':((-10,6.6,-2.04),(-10,5,-3.62)),
    'watch':((5.25,13,27.5),(0,3,-8)),
}
def run(editor,root,output,keys,width=1280):
    editor=Path(editor).resolve()
    root=Path(root).resolve()
    output=root/'Evidence'/output
    output.mkdir(parents=True,exist_ok=True)
    for name in (keys or frames):
        eye,target=frames[name]
        dx,dy,dz=[t-s for s,t in zip(eye,target)]
        params=dict(eye=eye,pitch=math.degrees(math.atan2(dy,math.hypot(dx,dz))),yaw=math.degrees(math.atan2(-dx,-dz)))
        script="""local p=kaiju.params()
local e=kaiju.stage.current():get('Nikos')
e:set{position=vec3(p.eye[1],p.eye[2],p.eye[3]),rotation=vec3(p.pitch,p.yaw,0)}
return e:describe().position"""
        r=subprocess.run([editor,'eval',script,'--camera','Nikos','--project',root,'--target','production','--width',str(width),'--height',str(width*9//16),'--params',json.dumps(params),'--out',output/(name+'.png')],cwd=editor.parent,capture_output=True,text=True,encoding='utf-8',errors='replace')
        if r.returncode:raise RuntimeError(name+' '+r.stderr[-1300:]+' '+r.stdout[-1200:])
        doc=json.loads(r.stdout.strip().splitlines()[-1])
        assert max(abs(a-b) for a,b in zip(doc['value'],eye))<.0001
        print(name,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('output')
    p.add_argument('keys',nargs='*')
    p.add_argument('--root',default=Path(__file__).resolve().parents[1])
    p.add_argument('--width',type=int,default=1280)
    run(**vars(p.parse_args()))








