from pathlib import Path
import subprocess,json,sys,importlib
from craft import glb
root=Path(__file__).resolve().parents[1]
def editor(code):
    r=subprocess.run([sys.argv[1],'eval',code,'--project',str(root),'--allow-save'],capture_output=True,encoding='utf8')
    if r.returncode:raise RuntimeError(r.stdout+r.stderr)
    return json.loads(r.stdout)
def run(key):
    path='Imports/'+key.title()+'.glb'
    if '--prepared' in sys.argv:
        raw=(root/path).read_bytes()
        parts=[m['name'] for m in json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])['meshes']]
    else:
        parts=importlib.import_module(key).build()
        glb(root/path,parts)
    file=root/'tools/meshes.json'
    ids=json.loads(file.read_text()) if file.exists() else {}
    assert not (root/'Content'/Path(path).name).exists(), 'use plan_reimport for existing meshes'
    args="local a={source='"+path+"'};"
    plan=editor(args+"return kaiju.assets.plan_import(a)")['value']
    print(plan,flush=True)
    assert plan['kind']=='Mesh' and plan['size']<85000000 and not plan['dependencies']
    asset=editor(args+"a.revision='"+plan['revision']+"';return kaiju.assets.import(a)")['action']
    for sub in asset['mesh']['Submeshes']:
        assert sub['Name'] in parts
        ids[sub['Name']]=asset['id']+'#mesh='+sub['Key']
    file.write_text(json.dumps(ids,indent=2))
if __name__=='__main__':
    for key in sys.argv[2:]:
        if key!="--prepared":run(key)



