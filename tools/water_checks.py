"""Authoring checks on a disposable copy. Run only with the editor closed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, json, subprocess, sys
from craft import glb
import tides, refresh
from minerals import run


def texture(k,root,name):
    key=json.loads((root/'Content/.kaiju.json').read_bytes())['files'][name+'.png']['id']
    def inspect():
        code='local p=kaiju.params();return {asset=kaiju.assets.get(p.id),texture=kaiju.texture.meta(p)}'
        return run(k,root,code,dict(id=key))['value']
    def save(value):
        return run(k,root,'return kaiju.assets.set_texture_filter(kaiju.params())',dict(id=key,mode=value),True)['action']
    before=inspect()
    mode=before['asset']['filterMode']
    alt='Nearest' if mode!='Nearest' else 'Linear'
    try:
        save(alt)
        changed=inspect()
        assert changed['asset']['filterMode']==alt
    finally:
        save(mode)
    restored=inspect()
    assert before==restored
    print(name,mode,alt,mode,flush=True)
    return dict(before=before,changed=changed,restored=restored)


def mesh(k,root):
    def read():
        return run(k,root,"local e=kaiju.stage.current():get('Flying water');return kaiju.stage.bounds{id=e.id}",{})['value']
    def replace():
        refresh.refresh(k,root,['Tides'])
    src=root/'Imports/Tides.glb'
    assert src.read_bytes()==(root/'Content/Tides.glb').read_bytes()
    original=src.read_bytes()
    source=tides.build()
    m=source['plume']
    with TemporaryDirectory() as tmp:
        sample=Path(tmp)/'Tides.glb'
        glb(sample,source)
        assert sample.read_bytes()==original
        m.p=[[x,y*1.24,z] for x,y,z in m.p]
        glb(sample,source)
        before=read()
        try:
            src.write_bytes(sample.read_bytes())
            replace()
            changed=read()
            assert abs(changed['size'][1]-before['size'][1]*1.24)<.0001
        finally:
            src.write_bytes(original)
            replace()
        restored=read()
        assert before==restored
    print('Plume height',*[s['size'][1] for s in (before,changed,restored)],flush=True)
    return dict(before=before,changed=changed,restored=restored)


def main(editor,project,all_assets=False):
    k,root=Path(editor).resolve(),Path(project).resolve()
    out=root/'Evidence'
    out.mkdir(exist_ok=True)
    results={}
    if all_assets:
        for name in ('Brine','Runlets'):
            results[name]=texture(k,root,name)
        results['Tides']=mesh(k,root)
        (out/'TideSources.json').write_text(json.dumps(results,indent=2)+'\n')
    subprocess.run([sys.executable,root/'tools/water_views.py',k],cwd=k.parent,check=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('editor')
    ap.add_argument('project')
    ap.add_argument('--all-assets',action='store_true')
    main(**vars(ap.parse_args()))

