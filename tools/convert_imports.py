"""Upgrade stock, texture-free GLB default materials to independent Studio graphs.

Run on the CLOSED game after imports. Preserves the mesh group and material UUID.
"""
import argparse
import json
from pathlib import Path
import subprocess

from materials import FILES

OPEN = """local m,p=kaiju.material,kaiju.params()
local a=m.open{id=p.id,compact=true}
assert(a.id==p.id and a.path==p.path)
assert(m.validate{}.valid)
local info=m.profile{}
if p.save then m.save{revision=a.revision} end
return {revision=a.revision,instance=info.instanceBytes,instructions=info.instructions}
"""

def studio(editor,root,asset,path,save=False):
    params=json.dumps(dict(id=asset,path=path,save=save))
    cmd=[editor,'eval',OPEN,'--project',root,'--params',params]
    if save:
        cmd.append('--allow-save')
    r=subprocess.run(cmd,cwd=editor.parent,capture_output=True,encoding='utf-8',errors='replace')
    if r.returncode:
        raise RuntimeError(r.stdout+r.stderr)
    return json.loads(r.stdout.strip().splitlines()[-1])['value']

def convert(editor,root,key='stone',group=None):
    root,editor=Path(root).resolve(),Path(editor).resolve()
    content=root/'Content'
    manifest=json.loads((content/'.kaiju.json').read_text())['files']
    seed=json.loads((content/(FILES[key]+'.material')).read_bytes())['Studio']
    targets={v['id'] for k,v in manifest.items() if k.lower().endswith('.glb') and (not group or group==k)}
    notes=root/'Evidence'/'converted-materials.json'
    report=json.loads(notes.read_text()) if notes.exists() else {}
    for name,v in manifest.items():
        if not name.lower().endswith('.material') or v.get('group') not in targets:
            continue
        path=content/name
        original=path.read_bytes()
        native=json.loads(original)
        if native.get('Studio'):
            continue
        if (native.get('Textures') or native.get('Shader')!='basic.shader' or
            native.get('ShaderPipeline')!='basic.shaderpipeline' or native.get('ContentID')!=v['id']):
            raise ValueError(f'Inspect {name} and preserve its maps before converting')
        print('Converting',name,v['id'],'from',native['Shader'],'to',key,flush=True)
        # Studio cannot open a native document without a source graph. Attach only
        # editable source, then let Material Studio compile all runtime variants.
        seeded=dict(native,Studio=seed)
        path.write_text(json.dumps(seeded,indent=2),encoding='utf-8')
        try:
            saved=studio(editor,root,v['id'],'Content/'+name,True)
            reopened=studio(editor,root,v['id'],'Content/'+name)
            cooked=json.loads(path.read_bytes())
            if (not cooked.get('Program') or cooked['ContentID']!=v['id'] or
                reopened!=saved):
                raise RuntimeError(f'Failed to round-trip {name}')
        except Exception:
            path.write_bytes(original)
            raise
        report[name]=dict(original=native,source=key,**reopened)
        notes.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    p.add_argument('--key',choices=list(FILES),default='stone')
    p.add_argument('--group',help='Exact GLB filename, including .glb')
    convert(**vars(p.parse_args()))

