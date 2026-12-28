"""Install the engraved cover, pause and letter designs through Kaiju UI Studio.
Use only on an intentionally replaceable copy with the project closed.
"""
import json, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
editor = Path(sys.argv[1]).resolve()
panel = root/'Content'/'UI'
source = root/'Imports'/'Vellum'
source.mkdir(parents=True,exist_ok=True)

def call(lua,save=False):
    cmd = [str(editor),'eval',lua,'--project',str(root)]
    if save:
        cmd.append('--allow-save')
    r = subprocess.run(cmd,capture_output=True,encoding='utf-8')
    if r.returncode:
        raise RuntimeError(f'{r.stdout}\n{r.stderr}')
    return json.loads(r.stdout)

def install_svg(name,xml):
    filename = name+'.svg'
    src = source/filename
    dst = panel/filename
    src.write_bytes(xml.encode('utf-8'))
    if dst.exists():
        # The SVG is the actual project asset. Editing the original artwork
        # in place leaves UI Studio references intact across revisions.
        if src.read_bytes() != dst.read_bytes():
            dst.write_bytes(src.read_bytes())
        return json.loads((panel/'.kaiju.json').read_bytes())['files'][filename]['id']
    arg = f'local a={{source="Imports/Vellum/{filename}",path="Content/UI/{filename}"}}\n'
    spec = call(arg+'return kaiju.assets.plan_import(a)')['value']
    assert spec['kind']=='SVG' and not spec.get('dependencies') and spec['size'] <= 16*1024*1024, spec
    result = call(arg + 'a.revision="'+spec['revision']+'"\nreturn kaiju.assets.import(a)',True)
    return result['action']['id']

from vellum_art import artwork
ids = {k:install_svg(k,v) for k,v in artwork().items()}
print(ids,flush=True)
if '--art' in sys.argv:
    sys.exit(0)
from vellum_screens import screens
for name,markup in screens(ids).items():
    path = root/'tools'/('ui_'+name.lower()+'.lua')
    code = path.read_text(encoding='utf-8')
    left, original = code.split('local source=[==[',1)
    original,right = original.split(']==]',1)
    path.write_text(left+'local source=[==['+markup.strip()+']==]'+right,encoding='utf-8')
if '--preview' not in sys.argv:
    subprocess.run([sys.executable,str(root/'tools'/'ui_install.py'),str(editor),'--replace'],check=True)

