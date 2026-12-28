"""Author the Before You Wake palette via Kaiju Material Studio."""
import argparse
import json
from pathlib import Path
import subprocess

FILES = dict(stone='Travertine', metal='Bronze', foliage='Myrtle', tile='Glaze', portal='Beyond',
             sky='Aegean', water='Windward', stream='Spring', glow='Windows', beam='Inspection')

def invoke(editor,root,key,mode,**args):
    params = dict(key=key,file=FILES[key],mode=mode,**args)
    cmd = [editor,'run',Path(__file__).with_suffix('.lua'),'--project',root,'--params',json.dumps(params)]
    if mode in ('save','tune'):
        cmd.append('--allow-save')
    if mode=='preview':
        cmd.extend(['--target','studio','--out',root/'Evidence'/f'{key}-studio.png'])
    proc = subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',cwd=editor.parent)
    if proc.returncode:
        raise RuntimeError(f'{key} {mode} failed\n{proc.stderr}\n{proc.stdout}')
    data=json.loads(proc.stdout.strip().splitlines()[-1])
    if data['value'].get('diagnostics'):
        raise ValueError(data['value']['diagnostics'])
    return data

def main(editor,root,keys,preview):
    editor=Path(editor).resolve()
    root=Path(root).resolve()
    (root/'Evidence').mkdir(exist_ok=True)
    report=root/'Evidence'/'materials-profile.json'
    ids=root/'tools'/'materials.json'
    summary,assets=(json.loads(f.read_text()) if f.exists() else {} for f in (report,ids))
    for key in keys:
        created=None
        if not (root/'Content'/f'{FILES[key]}.material').is_file():
            created=invoke(editor,root,key,'save')['action']
        check=invoke(editor,root,key,'inspect')['value']
        if created and (created['id']!=check['id'] or created['revision']!=check['revision']):
            raise RuntimeError(f'{key}: material changed after reopening')
        if check['states'][0]['parameters']==check['states'][2]['parameters']:
            raise ValueError(f'{key}: instance control failed')
        assets[key]=check['id']
        summary[key]=check
        print(f"{key:10} {assets[key]}   {check['instructions']:3} ops   {check['samples']} samples",flush=True)
        for f,doc in ((report,summary),(ids,assets)):
            f.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
        if preview:
            invoke(editor,root,key,'preview',mesh=preview)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('editor')
    parser.add_argument('root')
    parser.add_argument('--keys',nargs='+',default=list(FILES),choices=list(FILES))
    parser.add_argument('--preview',metavar='MESH')
    main(**vars(parser.parse_args()))

