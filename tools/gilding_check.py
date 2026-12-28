"""Exercise the palette via Material Studio and the texture inspector.

Run in a disposable project copy with Kaiju closed. Each open, edit and save
uses its own editor process. Restores the original material source revisions.
"""
import argparse, json, subprocess
from pathlib import Path
from minerals import run

READ="""local p,m=kaiju.params(),kaiju.material
local d=m.open{path=p.path}
assert(m.validate{}.valid)
local result={}
for _,control in ipairs(d.source.document.parameters) do
    if control.id==p.control then result.value=control.default[1] end
end
assert(result.value~=nil)
result.id=d.id
result.revision=d.revision
result.response=d.source.responses[1].id
local profile=m.profile{}
result.instructions=profile.instructions
result.samples=profile.textureSamples
result.states=m.response_states{states={{name='minimum',inputs={[result.response]=0}},{name='maximum',inputs={[result.response]=1}}}}.states
return result"""
SET="""local p,m=kaiju.params(),kaiju.material
local d=m.open{path=p.path}
assert(d.id==p.id and d.revision==p.revision)
local r=m.patch{revision=d.revision,edits={{op='set',id=p.control,value=p.value}}}
assert(m.validate{}.valid)
m.save{revision=r.revision}
return {revision=r.revision}"""

def material(editor,root,name,control,value):
    args=dict(path='Content/'+name+'.material',control=control)
    def inspect():
        data=run(editor,root,READ,args)['value']
        assert data['states'][0]['parameters']!=data['states'][1]['parameters']
        return data
    def edit(data,val):
        payload=dict(args,id=data['id'],revision=data['revision'],value=val)
        return run(editor,root,SET,payload,True)['value']['revision']
    before=inspect()
    if abs(value-before['value'])<.01: value/=2
    changed=edit(before,value)
    try:
        after=inspect()
        assert before['id']==after['id']
        assert before['revision']!=changed==after['revision']
        assert abs(after['value']-value)<.0001
    finally:
        edit(dict(before,revision=changed),before['value'])
    restored=inspect()
    assert restored==before
    print(name,control,before['value'],'->',after['value'],'->',restored['value'],flush=True)
    return dict(control=control,before=before,reopened=after,restored=restored)

def texture(editor,root,name):
    ident=json.loads((root/'Content'/'.kaiju.json').read_bytes())['files'][name]['id']
    def inspect():
        return run(editor,root,'local p=kaiju.params();return {asset=kaiju.assets.get(p.id),meta=kaiju.texture.meta(p)}',dict(id=ident))['value']
    def edit(mode):
        return run(editor,root,'return kaiju.assets.set_texture_filter(kaiju.params())',dict(id=ident,mode=mode),True)['action']
    before=inspect()
    initial=before['asset']['filterMode']
    trial='Nearest' if initial!='Nearest' else 'Linear'
    try:
        update=edit(trial)
        changed=inspect()
        assert changed['asset']['filterMode']==trial
    finally:
        restore=edit(initial)
    restored=inspect()
    assert before==restored
    print(name,'sampling',initial,'->',trial,'->',initial,flush=True)
    return dict(before=before,save=update,reopened=changed,restore=restore,restored=restored)

def check(editor,root):
    editor,root=Path(editor).resolve(),Path(root).resolve()
    out=root/'Evidence'/'Gilding'
    out.mkdir(exist_ok=True,parents=True)
    def validate():
        cmd=[editor,'validate','--project',root]
        return json.loads(subprocess.check_output(cmd,cwd=editor.parent).decode('utf-8'))
    proof=dict(before=validate(),materials={},textures={})
    def save():
        (out/'studio-check.json').write_text(json.dumps(proof,indent=2)+'\n')
    for name,control,value in [('Travertine','bounce',.28),('Bronze','bounce',.34),
            ('Myrtle','bounce',.45),('Aether','level',.182),
            ('Opus','metallic',.11),('Hyalos','metallic',.15)]:
        if name in ('Opus','Hyalos') and not (root/'Content'/(name+'.material')).exists(): continue
        proof['materials'][name]=material(editor,root,name,control,value)
        save()
    for name in ['CalcitePores.png','Cirrus.png']:
        proof['textures'][name]=texture(editor,root,name)
        save()
    proof['after']=validate()
    save()
    print('Restored and validated.',out/'studio-check.json',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    check(**vars(p.parse_args()))
