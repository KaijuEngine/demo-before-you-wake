"""Try converted import defaults on their actual Stage meshes, without saving Main."""
from pathlib import Path
import json,subprocess,sys

editor,root=[Path(p).resolve() for p in sys.argv[1:3]]
out=root/'Evidence/Defaults'
out.mkdir(exist_ok=True,parents=True)
assets=json.loads((root/'Content/.kaiju.json').read_bytes())['files']
parts=json.loads((root/'tools/meshes.json').read_bytes())
layout=json.loads((root/'build/layout.json').read_bytes())
owners={}
for e in layout:
    name=e['part']
    if name in parts:
        group=parts[name].split('#')[0]
        owners.setdefault(group,[]).append(e['name'])
preferred=['Grille runner','Caper blossom','Yellow flag','Ten minutes','Noria','Hammered bell','Fluted capital','Enamel workbench','Fresh water return','Ione / stonemason']
choices={}
unplaced=[]
for path,asset in assets.items():
    if not path.endswith('_mat.material'):continue
    possible=owners.get(asset.get('group'),[])
    if not possible:
        unplaced.append(path)
        continue
    subject=next((e for e in preferred if e in possible),possible[0])
    choices[subject]=dict(path='Content/'+path,id=asset['id'])
# Generated floor pieces in Lumen.glb are substituted after placement.
for entry in layout:
    if entry['name']=='Ashlar' and 'Lumen_lithos000_mat.material' in unplaced:
        path='Lumen_lithos000_mat.material'
        unplaced.remove(path)
        choices[entry['name']]=dict(path='Content/'+path,id=assets[path]['id'])
        break
sample="Marble import sample"
if 'Marble_block_mat.material' in unplaced:
    path='Marble_block_mat.material'
    unplaced.remove(path)
    choices[sample]=dict(path='Content/'+path,id=assets[path]['id'],mesh=assets['Marble.glb']['id']+'#mesh=block')
script="""local s,p,m=kaiju.stage.current(),kaiju.params(),kaiju.material
local result={}
for name,v in pairs(p.choices) do
    local e
    if v.mesh then
        e=s:create('mesh',{name=name,mesh=v.mesh,material=s:get('Fluted capital'):describe().material,position=vec3(1,1,10)})
    else
        e=s:get(name)
    end
    local old=e:describe()
    local d=m.open{path=v.path}
    assert(d.id==v.id and m.validate{}.valid,name)
    m.apply{entity=name,path=v.path}
    local n=e:describe()
    assert(n.material==d.id and n.mesh==old.mesh,name)
    result[name]={path=v.path,mesh=n.mesh,original=old.material,material=n.material,revision=d.revision,shader=n.shader}
end
return result"""
def run(script,choices,capture=False):
    cmd=[editor,'eval',script,'--project',root,'--params',json.dumps(dict(choices=choices))]
    if capture:
        cmd+=['--camera','Nikos','--target','production','--width','1440','--height','810','--out',out/'Assigned.png']
    r=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',cwd=editor.parent)
    if r.returncode:raise RuntimeError((r.stderr+r.stdout)[-1300:])
    return json.loads(r.stdout.strip().splitlines()[-1])['value']
trial=run(script,choices,True)
check=run("""local s,p=kaiju.stage.current(),kaiju.params()
local r={}
for name,v in pairs(p.choices) do
    if v.mesh then
        assert(#s:find(name)==0)
        r[name]='sample removed'
    else
        local x=s:get(name):describe()
        r[name]=x.material
    end
end
return r""",choices)
for name,obj in trial.items():assert check[name]==('sample removed' if name==sample else obj['original']),name
(out/'placements.json').write_text(json.dumps(dict(applied=trial,reopened=check,unplaced=unplaced),indent=2))
print('Previewed',len(trial),'conversions. Unplaced',unplaced,'Reopened final materials',len(check)-int(sample in check))


