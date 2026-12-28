"""Frame a temporary Stage camera from recorded Play poses, without saving."""
import argparse, json, math, subprocess
from pathlib import Path

def compare(editor,root):
    editor,root=Path(editor).resolve(),Path(root).resolve()
    destination=root/'Evidence'/'Stage'
    destination.mkdir(exist_ok=True)
    for run,frame,label in [
        ('sanctuary','bath-rays','bath'),('sanctuary','cascade-rays','cascade'),
        ('night','valve','valve'),('theatre','morning','morning')]:
        src=root/'Evidence'/'Native'/run
        play=json.loads((src/'diagnostics.json').read_text(encoding='utf-8-sig'))['views'][frame]
        checkpoint=json.loads((src/'frames'/'checkpoints.json').read_text())[frame]
        c=play.get('view')
        eye,target=(c['position'],c['lookAt']) if c else (play['eye'],play['target'])
        dx,dy,dz=[t-s for s,t in zip(eye,target)]
        pitch=math.degrees(math.atan2(dy,math.hypot(dx,dz)))
        yaw=math.degrees(math.atan2(-dx,-dz))
        lua="""local p=kaiju.params()
local e=kaiju.stage.current():get('Nikos')
e:set{position=vec3(p.eye[1],p.eye[2],p.eye[3]),rotation=vec3(p.pitch,p.yaw,0)}
return e:describe().position"""
        params=dict(eye=eye,pitch=pitch,yaw=yaw)
        print(label,params,flush=True)
        cmd=[editor,'eval',lua,'--camera','Nikos','--target','production',
             '--width',str(checkpoint['width']),'--height',str(checkpoint['height']),
             '--project',root,'--params',json.dumps(params),'--out',destination/(label+'.png')]
        result=subprocess.run(cmd,cwd=editor.parent,text=True,capture_output=True,encoding='utf-8',errors='replace')
        if result.returncode:
            raise RuntimeError(result.stdout[-1000:]+result.stderr[-1000:])
        stage=json.loads(result.stdout.strip().splitlines()[-1])
        assert all(abs(a-b)<1e-4 for a,b in zip(eye,stage['value']))
        output=dict(playFrame=run+'/frames/'+frame+'.png',pose=params,playCamera=checkpoint['camera'],stage=stage)
        (destination/(label+'.json')).write_text(json.dumps(output,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    compare(**vars(p.parse_args()))
