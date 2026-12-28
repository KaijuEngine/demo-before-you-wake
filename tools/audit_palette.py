"""Reopen the saved Studio sources and cross-check shader controls on Stage."""
from pathlib import Path
import argparse, json
from minerals import run

CHECK="""local m=kaiju.material
local d=m.open{path=kaiju.params().path}
local p=m.profile{}
assert(m.validate{}.valid)
local response=d.source.responses[1].id
local sample=m.response_states{states={{name='low',inputs={[response]=0}},{name='mid',inputs={[response]=.5}},{name='high',inputs={[response]=1}}}}
local controls={}
for _,v in ipairs(d.source.document.parameters) do controls[#controls+1]=v.id end
return {id=d.id,revision=d.revision,response=response,states=sample.states,controls=controls,instructions=p.instructions,samples=p.textureSamples}
"""
STAGE="""local s=kaiju.stage.current()
local placements={}
for _,e in ipairs(s:query{kind="mesh",limit=10000}) do
    local row=e:describe()
    local id=row.material
    local item=placements[id] or {count=0,models={},example=row.name,shader=row.shader}
    item.count=item.count+1
    item.models[row.mesh]=(item.models[row.mesh] or 0)+1
    placements[id]=item
end
return placements
"""

def audit(editor,root):
    root,editor=Path(root).resolve(),Path(editor).resolve()
    report={}
    for f in sorted((root/'Content').rglob('*.material')):
        path=f.relative_to(root).as_posix()
        source=run(editor,root,CHECK,dict(path=path))['value']
        asset=json.loads(f.read_bytes())
        assert asset['ContentID']==source['id'],path
        assert source['states'][0]['parameters']!=source['states'][2]['parameters'],path
        source['path']=path
        source['raySurface']=bool(asset['Program'].get('RaySurface'))
        report[source['id']]=source
    placement=run(editor,root,STAGE,{})['value']
    for ident,entry in placement.items():
        if ident not in report:
            raise ValueError(f'Untracked material {ident} on {entry["example"]}')
        details=report[ident]
        assert set(entry['shader'])<=set(details['controls']),details['path']
        details['stage']=entry
    (root/'Evidence'/'palette-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Opened',len(report),'Studio documents, checked',len(placement),'assigned graphs on',
          sum(entry['count'] for entry in placement.values()),'saved mesh entities.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    audit(**vars(p.parse_args()))

