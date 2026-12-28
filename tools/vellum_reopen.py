"""Round-trip the seal's painted outline in a disposable project via the native SVG source."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
editor=Path(sys.argv[1]).resolve()
ui=root/'Content'/'UI'
art=ui/'Porcelain.svg'
ident=json.loads((ui/'.kaiju.json').read_bytes())['files'][art.name]['id']
target=root/'Evidence'/'Interface'
target.mkdir(parents=True,exist_ok=True)

def call(*args):
    return json.loads(subprocess.check_output([str(editor),*args,'--project',str(root)]))

def reopen(name,content):
    # A new headless Content session and a new UI Studio session both reopen
    # the source. This proves the .kui reference survives the in-place edit.
    inspected=call('eval',f'return kaiju.assets.get("{ident}")')['value']
    assert inspected['svg'] and not inspected.get('importError'),inspected
    output=target/(name+'.png')
    result=call('run',str(root/'tools'/'ui_watch.lua'),'--params',json.dumps(dict(open=True)), '--out',str(output))
    assert result['value']['valid'] and not result['capture']['diagnostics'],result['capture']['diagnostics']
    assert art.read_bytes()==content
    return dict(asset=ident,svg=inspected['svg'],source=sha256(content).hexdigest(),
                image=sha256(output.read_bytes()).hexdigest(),screen=result['value']['revision'])

intended=art.read_bytes()
assert intended==(root/'Imports'/'Vellum'/art.name).read_bytes()
edition=intended.replace(b'#f9bf70',b'#28eec1').replace(b'#eb6335',b'#1dbbde').replace(b'#c63c22',b'#167eff')
assert intended!=edition
report={'before':reopen("seal-original",intended)}
try:
    art.write_bytes(edition)
    report['edited']=reopen("seal-alternate",edition)
finally:
    art.write_bytes(intended)
    report['restored']=reopen("seal-restored",intended)
assert report['before']==report['restored']
assert report['edited']['image'] != report['restored']['image']
(target/'seal-roundtrip.json').write_text(json.dumps(report,indent=2))
print('Changed sunlight to a blue-green glaze, confirmed rendered differences, restored exact source and matching cover.')

