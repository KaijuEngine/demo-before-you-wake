"""Build the sanctuary's deterministic travertine and patina atlases.

Dependencies: Python 3, NumPy, Pillow. Run only against the closed project.
"""
import argparse, json, subprocess
from pathlib import Path

import numpy as np
from PIL import Image

def surfaces():
    # Bake the analytic diffuse return encoded by the face normals in craft.py.
    # The scene is in linear light. The indirect source is warm sunlit limestone.
    strength=.53*.76*.68*np.arange(16).reshape(4,4)/15
    bounce=np.repeat(np.repeat(strength,32,axis=0),32,axis=1)
    yield 'Return',bounce[:,:,None]*np.array([1,.887,.746])
    rng=np.random.default_rng(291302)
    n=256
    y,x=np.mgrid[:n,:n]/n
    def noise(a,b,x=x,y=y):
        grid=rng.standard_normal((b,a))
        u,v=x*a,y*b
        i,j=np.floor(u).astype(int),np.floor(v).astype(int)
        u,v=u-i,v-j
        u,v=u*u*(3-2*u),v*v*(3-2*v)
        def row(t):
            return grid[t%b,i%a]*(1-u)+grid[t%b,(i+1)%a]*u
        return row(j)*(1-v)+row(j+1)*v
    def plate(bronze):
        large=noise(4,6)
        small=noise(22,18)
        grains=noise(79,105)
        warp=y+large*.014+small*.004
        band=noise(11,74,x,warp)
        pores=np.clip((grains-.94)*1.1,0,1)*np.clip(.24+band*.4,0,1)
        grit=rng.standard_normal(x.shape)
        height=grains*.032+grit*.024-pores*.32+band*.056
        if bronze:
            etch=noise(6,160,x,y+small*.0012)
            height=height*.63+etch*.042
            stain=np.clip(.09+.15*large+.15*small+.035*grains,0,1)
            grain=.975+grit*.037+etch*.069+height-pores*.27
            oxidised=np.array([.37,.06,.006])
        else:
            stain=np.clip(.11-.08*large+.08*small+.15*band,0,1)
            grain=.965+height+large*.031+small*.037-pores*.25
            oxidised=np.array([.07,.13,.18])
        stone=grain[:,:,None]*(1-stain[:,:,None]*oxidised)
        dy,dx=np.gradient(height)
        v=np.stack((-dx,-dy,np.full_like(dx,.81)),axis=2)
        normal=.5+.5*v/np.linalg.norm(v,axis=2,keepdims=True)
        return stone,normal
    for key in ('Calcite','Patina'):
        value,normal=plate(key=='Patina')
        yield key,np.tile(value,(4,4,1))
        yield key+'Relief',np.tile(normal,(4,4,1))

def run(k,root,code,args,write=False):
    script=['run',code] if isinstance(code,Path) else ['eval',code]
    cmd=[k,*script,'--project',root,'--params',json.dumps(args)]
    if write:
        cmd.append('--allow-save')
    proc=subprocess.run(cmd,cwd=k.parent,capture_output=True,encoding='utf-8',errors='replace')
    if proc.returncode:
        raise RuntimeError(proc.stdout+proc.stderr)
    return json.loads(proc.stdout.strip().splitlines()[-1])

def main(editor,root):
    k,root=Path(editor).resolve(),Path(root).resolve()
    manifest=root/'Content'/'.kaiju.json'
    # On a finished project these names hold the newer Gilding sources.
    # Refuse before writing to Imports, leaving both copies untouched.
    if (root/'Content'/'CalcitePores.png').exists():
        raise SystemExit('The Studio palette already uses the updated maps. Run gilding.py with --skip-lighting.')
    maps={}
    for key,pixels in surfaces():
        name=key+'.png'
        source=root/'Imports'/name
        Image.fromarray(np.rint(np.clip(pixels,0,1)*255).astype('uint8')).save(source)
        saved=root/'Content'/name
        if saved.exists():
            if saved.read_bytes()!=source.read_bytes():
                raise ValueError('Existing texture differs: '+name)
            maps[key]=json.loads(manifest.read_text())['files'][name]['id']
            continue
        args=dict(source='Imports/'+name)
        plan=run(k,root,'return kaiju.assets.plan_import(kaiju.params())',args)['value']
        print(key,plan,flush=True)
        if plan['kind']!='Texture' or plan.get('dependencies') or plan['path']!='Content/'+name:
            raise ValueError('Unexpected image import')
        result=run(k,root,'return kaiju.assets.import(kaiju.params())',dict(args,revision=plan['revision']),True)
        maps[key]=result['action']['id']
    records={}
    for kind in ('Travertine','Myrtle','Bronze'):
        path='Content/'+kind+'.material'
        args=dict(kind=kind,path=path,maps=maps)
        data=run(k,root,Path(__file__).with_suffix('.lua'),args,True)['value']
        profile=run(k,root,'local m=kaiju.material;local d=m.open{path=kaiju.params().path};assert(m.validate{}.valid);return {id=d.id,revision=d.revision,profile=m.profile{}}',args)['value']
        if data['id']!=profile['id'] or profile['revision']!=data['revision']:
            raise ValueError('Material changed after saving')
        shader=json.loads((root/path).read_bytes())['Program']['RaySurface']
        records[kind]=profile
        print(kind,profile['id'],profile['profile']['instructions'],'ops',profile['profile']['textureSamples'],'samples',list(shader.keys()),flush=True)
    (root/'Evidence'/'minerals.json').write_text(json.dumps(dict(maps=maps,records=records),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    main(**vars(p.parse_args()))
