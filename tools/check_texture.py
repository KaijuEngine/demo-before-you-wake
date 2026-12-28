"""Exercise the Kaiju Content texture inspector in an isolated copy."""
from pathlib import Path
import argparse,json
from minerals import run

def check(editor,root):
    root,editor=Path(root).resolve(),Path(editor).resolve()
    ident=json.loads((root/'Content'/'.kaiju.json').read_text())['files']['Return.png']['id']
    def inspect():
        return run(editor,root,'local p=kaiju.params();return {asset=kaiju.assets.get(p.id),texture=kaiju.texture.meta(p)}',dict(id=ident))['value']
    def edit(value):
        return run(editor,root,'return kaiju.assets.set_texture_filter(kaiju.params())',dict(id=ident,mode=value),True)['action']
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
    proof=dict(before=before,save=update,changed=changed,restore=restore,restored=restored)
    (root/'Evidence'/'texture-roundtrip.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('Diffuse return texture filter', initial,trial,initial)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    check(**vars(p.parse_args()))

