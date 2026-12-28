"""Round-trip the active Windows Stage exposure using Kaiju Lighting on an isolated project."""
from pathlib import Path
import json, subprocess, sys

def verify(editor, project):
    root=Path(project).resolve()
    target=root/'Evidence/Lighting'
    target.mkdir(parents=True,exist_ok=True)
    def call(script,*args):
        result=subprocess.run([editor,'eval',script,'--project',root,*args],
            capture_output=True,text=True,encoding='utf-8',errors='replace')
        if result.returncode:
            raise RuntimeError(result.stderr+result.stdout)
        return json.loads(result.stdout.strip().splitlines()[-1])
    def read(name):
        return call('local r=kaiju.render; return r.settings().effective.post',
                    '--camera','Nikos','--target','production','--width','800','--height','450',
                    '--out',target/(name+'.png'))
    def set_exposure(value):
        return call('kaiju.render.configure{stage=true,platform="windows",post={exposure='+str(value)+'}}; return kaiju.render.save{}','--allow-save')
    original=read('Original')
    old=original['value']['exposure']
    new=.625 if old!=.625 else 1.125
    proof={'scope':'Isolated Motion and lighting proof project','start':original}
    try:
        proof['change']=set_exposure(new)
        proof['changed']=read('Changed')
        assert proof['changed']['value']['exposure']==new
    finally:
        proof['restore']=set_exposure(old)
    proof['restored']=read('Restored')
    assert proof['restored']['value']==original['value']
    (target/'roundtrip.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('Reopened exposure',old,new,old)

if __name__=='__main__':
    verify(*sys.argv[1:3])


