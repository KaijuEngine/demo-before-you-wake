"""Round-trip a Travertine control and sample wetness in Studio.

Use only in a disposable project copy with a closed editor. Captures an
imported column; pass --mesh to study a different representative model.
"""
from pathlib import Path
import argparse, json, subprocess
from materials import invoke

def test(editor,root,mesh):
    editor,root=Path(editor).resolve(),Path(root).resolve()
    captures=root/'Evidence'
    captures.mkdir(exist_ok=True)
    def state():
        details=invoke(editor,root,'stone','inspect')['value']
        control=next(p for p in details['controls'] if p['id']=='bounce')
        return dict(id=details['id'],revision=details['revision'],bounce=control['default'][0])
    before=state()
    trial=.15 if before['bounce']>.5 else 1.0
    try:
        invoke(editor,root,'stone','tune',param='bounce',value=trial)
        changed=state()
        assert abs(changed['bounce']-trial)<.001 and changed['revision']!=before['revision']
        assert changed['id']==before['id']
    finally:
        invoke(editor,root,'stone','tune',param='bounce',value=before['bounce'])
    restored=state()
    assert restored==before
    log=dict(before=before,reopened=changed,restored=restored)
    if mesh:
        log['mesh']=mesh
    print(log,flush=True)
    (captures/'studio-roundtrip.json').write_text(json.dumps(log,indent=2)+'\n')
    if mesh:
        invoke(editor,root,'stone','preview',mesh=mesh)

        lua="""local m=kaiju.material
local d=m.open{path="Content/Travertine.material"}
local sample=m.audition{input="wetness",value=1}
m.preview{mesh=kaiju.params().mesh,revision=d.revision}
return sample.parameters"""
        subprocess.run([editor,'eval',lua,'--project',root,'--params',json.dumps(dict(mesh=mesh)),
                        '--target','studio','--out',captures/'stone-wet.png'],
                       cwd=editor.parent,check=True,stdout=subprocess.DEVNULL)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    p.add_argument('--mesh')
    test(**vars(p.parse_args()))



