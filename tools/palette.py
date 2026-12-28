"""Open, validate, profile and evaluate both ends of every Material Studio response."""
import argparse,json
from pathlib import Path
from minerals import run
source="""local params,m=kaiju.params(),kaiju.material
local result={}
for _,path in ipairs(params.paths) do
    local d=m.open{path=path}
    assert(d.path==path and m.validate{}.valid,path)
    local p=m.profile{}
    local e={id=d.id,revision=d.revision,controls={},responses={},instructions=p.instructions,instanceBytes=p.instanceBytes}
    for _,input in ipairs(d.source.document.parameters) do
        e.controls[#e.controls+1]=input.id
    end
    for _,input in ipairs(d.source.responses) do
        local key=input.id
        local r=m.response_states{states={{name='zero',inputs={[key]=0}},{name='one',inputs={[key]=1}}}}
        e.responses[key]=r.states
    end
    result[path]=e
end
return result"""

def check(editor,root):
    editor,root=Path(editor).resolve(),Path(root).resolve()
    paths=sorted(p.relative_to(root).as_posix() for p in (root/'Content').rglob('*.material'))
    output=root/'Evidence'/'Palette.json'
    output.parent.mkdir(exist_ok=True)
    proof={}
    for i in range(0,len(paths),5):
        targets=paths[i:i+5]
        rows=run(editor,root,source,dict(paths=targets))['value']
        assert sorted(rows)==targets
        for name,row in rows.items():
            assert row['controls'] and row['responses'],name
            for key,(low,high) in row['responses'].items():
                assert low['parameters']!=high['parameters'],(name,key)
            proof[name]=row
        print(len(proof),'of',len(paths),'validated through Studio',flush=True)
        output.write_text(json.dumps(proof,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    check(**vars(p.parse_args()))

