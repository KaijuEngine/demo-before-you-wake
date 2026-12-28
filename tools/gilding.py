"""Refresh Mediterranean materials and Lighting via Kaiju. Run on a closed project."""
import argparse, hashlib, io, json, subprocess
from pathlib import Path
from PIL import Image
from gilding_fields import textures
from minerals import run

def digest(data): return hashlib.sha256(data).hexdigest()

def records(root):
    return json.loads((root/'Content'/'.kaiju.json').read_bytes())['files']

def texture(editor,root,name,a):
    """Register the imported source in place, preserving filter overrides and IDs."""
    filename=name+'.png'
    ingress=root/'Imports'/filename
    dest=root/'Content'/filename
    asset=records(root).get(filename,{}).get('id')
    source=ingress.read_bytes() if ingress.exists() else None
    previous=dest.read_bytes() if dest.exists() else None
    raw=io.BytesIO()
    Image.fromarray(a).save(raw,format='PNG',compress_level=7)
    data=raw.getvalue()
    if previous is not None and (source!=previous or asset is None):
        raise ValueError('Resolve source and saved texture conflict before baking '+filename)
    change='reuse'
    if previous!=data:
        change='in place' if previous else 'import'
        ingress.write_bytes(data)
        try:
            # assets.reimport handles GLBs only. For existing images, edit the
            # Content source and run Kaiju's in-place texture registration.
            if previous:
                dest.write_bytes(data)
            args=dict(source=('Content/' if previous else 'Imports/')+filename)
            plan=run(editor,root,'return kaiju.assets.plan_import(kaiju.params())',args)['value']
            if plan['kind']!='Texture' or plan.get('dependencies') or plan['path']!='Content/'+filename:
                raise RuntimeError('Unexpected texture import '+repr(plan))
            action=run(editor,root,'return kaiju.assets.import(kaiju.params())',
                       dict(args,revision=plan['revision']),True)['action']
            if asset and action['id']!=asset: raise ValueError('Source ID changed')
            asset=action['id']
        except Exception:
            if previous: dest.write_bytes(previous)
            if source: ingress.write_bytes(source)
            raise
    if dest.read_bytes()!=data or records(root)[filename]['id']!=asset:
        raise ValueError('Texture source or ID changed '+filename)
    read=run(editor,root,'return kaiju.assets.get(kaiju.params().id)',dict(id=asset))['value']
    assert read['kind']=='Texture' and read['id']==asset
    print(filename,change,a.shape[:2],asset,flush=True)
    return dict(id=asset,method=change,before=digest(previous) if previous else None,
                sha256=digest(data),size=len(data),dimensions=list(a.shape[:2]))

def material(editor,root,name,maps):
    path='Content/'+name+'.material'
    args=dict(kind=name,path=path,maps=maps,exists=(root/path).exists())
    out=run(editor,root,Path(__file__).with_suffix('.lua'),args,True)
    saved=out.get('action',{}).get('id',out.get('value',{}).get('id'))
    proof=run(editor,root,"""local p=kaiju.params()
local m=kaiju.material
local d=m.open{path=p.path}
assert(m.validate{}.valid)
local first=d.source.responses[1].id
local x=m.response_states{states={{name='minimum',inputs={[first]=0}},{name='maximum',inputs={[first]=1}}}}
local v=m.profile{}
return {id=d.id,revision=d.revision,instructions=v.instructions,samples=v.textureSamples,
    instanceBytes=v.instanceBytes,states=x.states}""",args)['value']
    raw=json.loads((root/path).read_bytes())
    assert raw['ContentID']==proof['id'] and (not saved or saved==proof['id'])
    assert proof['states'][0]['parameters']!=proof['states'][1]['parameters']
    if name!='Aether':
        ray=raw['Program']['RaySurface']
        assert ray['Base']['Texture'] and ray['Base']['Vertex']
        if name!='Myrtle':
            assert ray['Occlusion']['Texture'] and ray['Roughness']['Texture'] and ray['NormalMap']
    print(name,proof['id'],proof['samples'],'texture samples',proof['instructions'],'ops',flush=True)
    return proof

def main(editor,root,skip_textures,skip_lighting,skip_materials,skip_sky,bind,**_):
    k,root=Path(editor).resolve(),Path(root).resolve()
    proof=root/'Evidence'/'Gilding'
    proof.mkdir(exist_ok=True,parents=True)
    report=proof/'revisions.json'
    def save():
        report.write_text(json.dumps(data,indent=2)+'\n')
    data=json.loads(report.read_bytes()) if report.is_file() else dict(textures={},materials={})
    if not skip_textures:
        for key,a in textures():
            if key=='Cirrus' and skip_sky: continue
            data['textures'][key]=texture(k,root,key,a)
            save()
    maps={name[:-4]:v['id'] for name,v in records(root).items() if name.endswith('.png')}
    palette=root/'tools'/'materials.json'
    ids=json.loads(palette.read_bytes())
    if not skip_materials:
        for key,name in [('stone','Travertine'),('metal','Bronze'),('foliage','Myrtle'),('dome','Aether')]:
            if key=='dome' and skip_sky: continue
            revision=material(k,root,name,maps)
            if key in ids and ids[key]!=revision['id']: raise ValueError('Review ID change for '+name)
            data['materials'][name]=revision
            ids[key]=revision['id']
            save()
        palette.write_text(json.dumps(ids,indent=2)+'\n')
    if not skip_lighting:
        data['lighting']=run(k,root,Path(__file__).with_name('vespers.lua'),dict(save=True),True)['value']
        save()
    if bind:
        # For isolated pre-assembly previews only. Final placements belong
        # in sanctuary.py, which compiles the full Stage with the new IDs.
        code="""local s=kaiju.stage.current()
local p=kaiju.params()
local e=s:get('Attica')
if p.dome and e:describe().material~=p.dome then
   kaiju.material.apply{entity=e.id,id=p.dome}
end
s:get('Vespers'):set{fields={Diffuse={1,.694,.404},Intensity=5.2,Ambient={.084,.121,.193}}}
local id=e:describe().material
s:save()
return id"""
        data['bound']=run(k,root,code,dict(dome=ids.get('dome')),True)['value']
        save()
    subprocess.run([k,'validate','--project',root],cwd=k.parent,check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    for item in ('textures','materials','lighting','sky'):
        p.add_argument('--skip-'+item,action='store_true')
    p.add_argument('--bind',action='store_true',help='Also change Vespers and Attica in an isolated draft Stage')
    main(**vars(p.parse_args()))

