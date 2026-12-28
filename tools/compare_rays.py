"""Run desktop profile captures in a fresh instrumented game. Use a new output folder."""
import argparse, datetime, json, subprocess
from pathlib import Path

def compare(editor,root,out):
    root,editor=Path(root).resolve(),Path(editor).resolve()
    runs=root/'Evidence'/'Native'
    trial=out or datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    run_dir=runs/trial
    run_dir.mkdir(parents=True,exist_ok=False)
    target=run_dir/'frames'
    command=[editor,'test',Path(__file__).with_suffix('.lua'),'--project',root,'--launch',
             '--checkpoints',target,'--update-checkpoints']
    p=subprocess.run(command,cwd=editor.parent,capture_output=True,encoding='utf-8',errors='replace')
    (run_dir/'game.log').write_text(p.stderr+'\n'+p.stdout,encoding='utf-8')
    if p.returncode:
        raise RuntimeError('Check '+str(run_dir/'game.log')+'\n'+p.stderr[-1200:]+'\n'+p.stdout[-500:])
    result=json.loads(p.stdout.strip().splitlines()[-1])
    report=result['value']
    print(report['capabilities'])
    (run_dir/'diagnostics.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    for key,row in report['views'].items():
        m=row['metrics']
        ray=row['rays']
        print(key,row['framebuffer'],ray['activeBackend'],ray['instances'],
              'GPU p95',m['gpuP95MS'],'wall p95',m['wallP95MS'],'misses',m['missedDispatches'])
        if key.endswith('-rays'):
            ref=report['views'][key.replace('-rays','-raster')]
            assert ref['eye']==row['eye'] and ref['target']==row['target']
            assert (ray['dispatched'] and ray['globalIllumination'] and ray['reflections'] and
                    ray['ambientOcclusion'] and ray['contactShadows'] and ray['instances']>10)
            assert m['missedDispatches']==0
        else:
            assert not ray['dispatched']
    assert report['views']['bath-rays']['eye']!=report['views']['cascade-rays']['eye']
    print(run_dir)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor')
    p.add_argument('root')
    p.add_argument('--out')
    compare(**vars(p.parse_args()))

