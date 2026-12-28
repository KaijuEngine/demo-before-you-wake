"""Reimport matching GLBs with Studio defaults and existing Stage overrides intact."""
import argparse, hashlib, json, subprocess
from pathlib import Path

def call(k,root,args,save=False):
    op='reimport' if save else 'plan_reimport'
    cmd=[k,'eval',f'return kaiju.assets.{op}(kaiju.params())','--project',root,'--params',json.dumps(args)]
    if save:
        cmd.append('--allow-save')
    r=subprocess.run(cmd,cwd=k.parent,capture_output=True,encoding='utf-8',errors='replace')
    if r.returncode:
        raise RuntimeError(r.stdout+r.stderr)
    return json.loads(r.stdout.strip().splitlines()[-1])['value']

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def refresh(editor,root,groups,review=False):
    k,root=Path(editor).resolve(),Path(root).resolve()
    content=root/'Content'
    def manifest():
        return json.loads((content/'.kaiju.json').read_text())['files']
    files=manifest()
    if not groups:
        groups=[name for name in files if name.endswith('.glb') and (root/'Imports'/name).is_file()]
    out=root/'Evidence'/'reimports'
    out.mkdir(parents=True,exist_ok=True)
    for group in groups:
        name=group if group.endswith('.glb') else group+'.glb'
        asset=files[name]
        old={p['Key']:p['Material'] for p in asset['mesh']['Submeshes']}
        args=dict(id=asset['id'],source='Imports/'+name)
        if len(set(old.values()))==1:
            args['material']=next(iter(old.values()))
        plan=call(k,root,args)
        report=out/(name+'.json')
        print(name,'changed:',plan['sourceChanged'],'instances:',len(plan.get('instances',[])),
              'added:',plan.get('added',[]),'removed:',plan.get('removed',[]),flush=True)
        if not plan['sourceChanged']:
            continue
        report.write_text(json.dumps(plan,indent=2)+'\n')
        parts={p['Key']:p.get('Material') for p in plan['parts']}
        if (not plan['canApply'] or plan.get('renamed') or plan.get('removed') or
            plan.get('moved') or not old.items()<=parts.items() or not all(parts.values())):
            raise ValueError(f'Check changed keys or material defaults in {report}')
        def shaders():
            return {v['id']:digest(content/f) for f,v in manifest().items()
                    if f.endswith('.material') and v['id'] in parts.values()}
        hashes=shaders()
        if set(hashes)!=set(parts.values()):
            raise ValueError('Unrecognised material IDs')
        if review:
            continue
        call(k,root,dict(args,revision=plan['revision']),True)
        after=call(k,root,args)
        if (after['sourceChanged'] or after.get('instances')!=plan.get('instances') or
            after['parts']!=plan['parts'] or hashes!=shaders() or
            digest(content/name)!=digest(root/'Imports'/name)):
            raise RuntimeError(f'Unexpected reimport result for {name}')
        print('Verified GLB bytes, material IDs, Studio files and placed entities.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    p.add_argument('groups',nargs='*')
    p.add_argument('--review',action='store_true')
    refresh(**vars(p.parse_args()))

