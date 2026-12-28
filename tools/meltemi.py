"""A small two-axis relative curve for seed heads, planted on Stage.
Normal runs preserve existing clips. Verify only in a disposable copy.
"""
from pathlib import Path
import argparse,json,math
from minerals import run

path='Content/Particles/Meltemi.kanim'
create="""
local p,a=kaiju.params(),kaiju.animation
local d=a.new{name='Meltemi',duration=12,fps=30}
local edits={}
for i=1,#p.curves do
 local k=p.curves[i]
 local channel={property='rotation',axis=k.axis,mode='relative'}
 for _,key in ipairs(k.values) do
  edits[#edits+1]={op='key',channel=channel,key={time=key[1],value=key[2],interpolation='auto'}}
 end
end
edits[#edits+1]={op='marker',marker={time=3.5,name='Sea breeze'}}
edits[#edits+1]={op='marker',marker={time=9.1,name='Lee of the column'}}
local v=a.patch{revision=d.revision,operations=edits}
return a.save{path=p.path}
"""
pose="""
local a=kaiju.animation
local d=a.open{path=kaiju.params().path}
assert(#d.clip.tracks==2)
for _,t in ipairs(d.clip.tracks) do assert(t.mode=='relative') end
local pose=a.evaluate{time=3.5}
return {sample=pose.values[1].value,id=d.id,revision=d.revision}
"""
edit="""
local p,a=kaiju.params(),kaiju.animation
local d=a.open{path=p.path}
a.patch{revision=d.revision,operations={{op='key',track=0,key={time=3.5,value=p.peak,interpolation='auto'}}}}
return a.save{}
"""
def install(editor,root,verify=False):
    editor,root=editor.resolve(),root.resolve()
    def call(code,save=False,**fields):
        return run(editor,root,code,dict(path=path,**fields),save)
    if not (root/path).exists():
        gust=[[0,0],[.63,-.42],[1.2,.88],[1.66,.38],[2.1,1.2],[2.42,1.4],[2.85,1.14],[3.5,3.3],
              [3.95,2.72],[4.3,2.86],[4.99,.53],[5.28,.24],[5.84,.71],[6.37,-.04],[6.98,-.63],
              [7.95,.31],[8.6,1.27],[9.1,.24],[9.57,.71],[10.28,-1.05],[10.97,-.94],[11.58,.42],[12,0]]
        answer=[[0,0],[1.4,.57],[2.29,-.48],[2.94,-.12],[3.56,-1.17],[3.95,-.39],[5.65,.61],
                [6.35,.32],[7.8,-.59],[8.49,.45],[9.28,-.77],[9.71,-.36],[10.06,.1],[10.41,.58],[11.8,.09],[12,0]]
        call(create,True,curves=[dict(axis='z',values=gust),dict(axis='x',values=answer)])
    report={'initial':call(pose)['value']}
    if verify:
        try:
            call(edit,True,peak=5.25)
            report['edited']=call(pose)['value']
            assert abs(report['edited']['sample']-5.25)<.0001
        finally:
            call(edit,True,peak=report['initial']['sample'])
        report['restored']=call(pose)['value']
        assert abs(report['restored']['sample']-report['initial']['sample'])<.0001
    print(report)
    (root/'Evidence'/'Meltemi.json').write_text(json.dumps(report,indent=2))
    (root/'tools'/'bent.json').write_text(json.dumps({'clip':report['initial']['id']})+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor',type=Path)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--verify',action='store_true')
    install(**vars(p.parse_args()))

