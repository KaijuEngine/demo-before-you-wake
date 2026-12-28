"""Publish and verify Krene's prepared sources under existing IDs.
For an existing project database with the source material families in place.
"""
from pathlib import Path
import argparse,json,subprocess,sys
import refresh,convert_imports

def publish(k,root,only):
    root,k=Path(root).resolve(),Path(k).resolve()
    content=root/'Content'
    recipes=json.loads((root/'tools'/'meshes.json').read_bytes())
    def manifest():
        return json.loads((content/'.kaiju.json').read_bytes())['files']
    assigned={}
    groups=only or [f.stem for f in (root/'Imports').glob('*.glb') if f.stem!='Marble']
    families=dict(Capparis='foliage',Capstan='metal',Meridian='metal',Maps='tile',Figarium='foliage',Wilding='foliage',Tides='stream',Relics='metal')
    for group in groups:
        path=group+'.glb'
        seed=families.get(group,'stone')
        if (content/path).exists():
            refresh.refresh(k,root,[path])
        else:
            print('Import',path,flush=True)
            subprocess.run([sys.executable,root/'tools'/'imports.py',k,'--prepared',group.lower()],cwd=k.parent,check=True)
        convert_imports.convert(k,root,seed,path)
        item=manifest()[path]
        for m in item['mesh']['Submeshes']:
            asset=item['id']+'#mesh='+m['Key']
            if m['Name'] in assigned and assigned[m['Name']]!=asset:raise ValueError('Ambiguous '+m['Name'])
            assigned[m['Name']]=asset
    recipes.update(assigned)
    (root/'tools'/'meshes.json').write_text(json.dumps(recipes,indent=2)+'\n',encoding='utf8')
    print('Verified',len(assigned),'parts from',len(groups),'models',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('groups',nargs='*')
    p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[1])
    q=p.parse_args()
    publish(q.editor,q.project,q.groups)




