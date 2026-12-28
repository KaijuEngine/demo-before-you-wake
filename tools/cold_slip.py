"""Publish a dry preview of Ione's Motion drawing for non-simulating Stage views."""
from pathlib import Path
import json
import subprocess
import sys


def install(exe, project):
    root = Path(project).resolve()
    editor = Path(exe).resolve()
    evidence = root/'Evidence'
    evidence.mkdir(exist_ok=True)
    def run(src, *args):
        proc = subprocess.run([editor,'eval',src,'--project',root,*args],cwd=editor.parent,
                              capture_output=True,encoding='utf-8',errors='replace')
        if proc.returncode:
            raise RuntimeError(proc.stderr + proc.stdout)
        return json.loads(proc.stdout.strip().splitlines()[-1])

    # Do not change the source composition's parameters or timeline.
    image = root/'Imports/ColdSlip.png'
    if not (root/'Content/ColdSlip.png').exists():
        image.parent.mkdir(exist_ok=True)
        run("""local m=kaiju.motion
        m.open{path='Content/Maps/CommonMain.kmotion'}
        m.set{parameters={Near=0,Far=0,East=0,West=0,Joint=0,Shortcut=0,Latch=0}}
        return true""",'--target','motion','--width','512','--height','256','--time','1','--out',image)
        query="local a={source='Imports/ColdSlip.png'};"
        plan=run(query+"return kaiju.assets.plan_import(a)")['value']
        print(plan,flush=True)
        assert plan['path']=='Content/ColdSlip.png' and plan['kind']=='Texture'
        assert not plan['dependencies'] and 0<plan['size']<1024*1024
        key=run(query+"a.revision='"+plan['revision']+"'; return kaiju.assets.import(a)",'--allow-save')['action']['id']
    else:
        key=json.loads((root/'Content/.kaiju.json').read_bytes())['files']['ColdSlip.png']['id']
    source = """local m=kaiju.material
    local d=m.open{path='Content/Glaze.material'}
    local live
    for _,p in ipairs(d.source.document.parameters) do
     if p.type=='texture2d' then assert(not live and p.id=='baseMap') live=p.asset end
    end
    assert(live)
    """
    before = run(source+"return live")['value']
    if before!='square.png' and before!=key:
        raise RuntimeError("Preserving designer's texture override "+before)
    if before!=key:
        run(source+"""
        local changed=m.patch{revision=d.revision,edits={{op='set',id='baseMap',asset='"""+key+"""'}}}
        assert(m.validate{}.valid)
        return m.save{revision=changed.revision}""",'--allow-save')
    reopened=run(source+"""
    assert(m.validate{}.valid)
    local profile=m.profile{}
    return {texture=live,revision=d.revision,samples=profile.textureSamples,id=d.id}""")['value']
    assert reopened['texture']==key and reopened['samples']==1
    cooked=json.loads((root/'Content/Glaze.material').read_bytes())
    slots = cooked['Textures']
    assert len(slots)==1 and slots[0]['Label']=='baseMap' and slots[0]['Texture']==key
    verified=dict(source='Imports/ColdSlip.png',material=reopened,slots=slots)
    (evidence/'ColdSlip.json').write_text(json.dumps(verified,indent=2)+'\n')
    print(verified)


if __name__=='__main__':
    install(*sys.argv[1:3])
