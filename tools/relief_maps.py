"""Create Ione's four editable pressure drawings with Motion FX.

Closed project, after Maps.glb import and Studio conversion.
    python tools/relief_maps.py KAIJU PROJECT --rebuild
    python tools/relief_maps.py KAIJU PROJECT --bind
    python tools/relief_maps.py KAIJU ISOLATED_PROJECT --verify

Without --rebuild, existing Motion drawings are preserved. --bind is useful
on an existing Stage. For a fresh layout the compiler reads relief_maps.json.
Use --verify only on a test copy. It edits, reopens and restores every map.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import maps


names = ('FirstSpring','Downstroke','Penumbra','CommonMain')
displays = ('Pipe rubbing','Two cisterns','Wing map','Circulation')
ready = [
    dict(Near=1,Far=0,Joint=0,East=1,West=0,Shortcut=0,Latch=0,Busy=0,Turn=0,
         SourceSwallow=1,SourceRam=0,SourceBee=0,OutletSwallow=0,OutletRam=0,OutletBee=1),
    dict(Near=0,Far=0,Joint=0,East=0,West=0,Shortcut=0,Latch=0,Shallow=1,Busy=0,Drop=0,Lower=0),
    dict(Near=0,Far=0,Joint=0,East=0,West=0,Shortcut=0,Latch=0,LeftRotation=-90,RightRotation=135,Aligned=0),
    dict(Near=0,Far=0,Joint=0,East=0,West=0,Shortcut=0,Latch=0)
]
trying = [
    dict(Near=0,Joint=.28,East=0,Shortcut=1,Busy=1,SourceSwallow=0,SourceRam=1),
    dict(Near=1,Far=.98,Lower=1,East=1),
    dict(Near=1,Joint=.48,East=1,Shortcut=1,LeftRotation=0),
    dict(Near=1,Far=.56,East=1)
]
solved = [
    dict(Near=0,East=0,SourceSwallow=0,SourceRam=1,OutletBee=0,OutletRam=1,Turn=135),
    dict(Shallow=0,Drop=1),
    dict(Aligned=1,LeftRotation=0,RightRotation=0),
    {}
]
for i in range(4):
    trying[i]=dict(ready[i],**trying[i])
    solved[i]=dict(dict(ready[i],Near=1,Joint=1,Shortcut=1,East=1,West=1,Latch=1),**solved[i])


class Workshop:
    def __init__(self,editor,project):
        self.editor=Path(editor).resolve()
        self.root=Path(project).resolve()
        self.log=self.root/'Evidence'/'Maps'
        self.log.mkdir(exist_ok=True,parents=True)

    def call(self,source=None,save=False,params=None,image=None,t=1):
        k=self.editor
        command=['run',Path(__file__).with_suffix('.lua')] if source is None else ['eval',source]
        cmd=[k,*command,'--project',self.root]
        if params is not None:
            cmd+=['--params',json.dumps(params,separators=(',',':'))]
        if save:
            cmd.append('--allow-save')
        if image is not None:
            cmd+=['--target','motion','--width','512','--height','256','--time',str(t),'--out',image]
        job=subprocess.run(cmd,cwd=k.parent,capture_output=True,encoding='utf8',errors='replace')
        if job.returncode:
            raise RuntimeError(job.stdout+job.stderr)
        return json.loads(job.stdout.strip().splitlines()[-1])

    def preview(self,ch,key,image):
        # Refresh the edit-mode swatch from the same authored parameters.
        # Texture reimport is model-only. Keep a content-addressed source so
        # an artist's saved swatch is never silently replaced by another image.
        data=image.read_bytes()
        stem='Slip'+key+'_'+hashlib.sha256(data).hexdigest()[:8]+'.png'
        source='Imports/'+stem
        dest='Content/'+stem
        if not (self.root/dest).exists():
            (self.root/source).write_bytes(data)
            options=dict(source=source)
            plan=self.call('return kaiju.assets.plan_import(kaiju.params())',params=options)['value']
            if plan['path']!=dest or plan['kind']!='Texture' or plan['dependencies'] or not 0<plan['size']<1048576:
                raise RuntimeError(plan)
            result=self.call('return kaiju.assets.import(kaiju.params())',True,dict(options,revision=plan['revision']))
            return result['action']['id']
        if (self.root/dest).read_bytes()!=data:
            raise RuntimeError('Changed preview '+stem)
        return json.loads((self.root/'Content/.kaiju.json').read_bytes())['files'][stem]['id']

    def publish(self,rebuild=False,verify=False,bind=False):
        ids=[]
        proof={}
        for ch,key in enumerate(names):
            path='Content/Maps/'+key+'.kmotion'
            exists=(self.root/path).is_file()
            opening='local p,m=kaiju.params(),kaiju.motion; local d=m.open{path="'+path+'"}; '
            if not exists or rebuild:
                options=dict(path=path,paths=maps.paths[ch],channel=ch,exists=exists,publish=True)
                result=self.call(save=True,params=options)
                if 'action' not in result:
                    raise RuntimeError(result)
                asset=result['action']['id']
            else:
                asset=self.call(opening+'return d.id')['value']
            read=opening+"""m.set{parameters=p}
            local v=m.validate{times={0,.2,.52,.88,1}}
            assert(v.valid)
            return {id=d.id,revision=d.revision,validation=v}"""
            image=self.log/(key+'-ready.png')
            sample=self.call(read,params=ready[ch],image=image)['value']
            assert sample['id']==asset
            proof[key]=dict(ready=sample)
            preview=self.preview(ch,key,image)
            part='tileface'+(str(ch) if ch!=3 else '')
            ids.append(dict(name=displays[ch],key=part,id=asset,preview=preview))
            print('Motion',key,asset,'Stage preview',preview,flush=True)
            if verify:
                for suffix,t,params in [('start',0,trying[ch]),('trace',.41,trying[ch]),
                                        ('attempt',1,trying[ch]),('held',1,solved[ch])]:
                    proof[key][suffix]=self.call(read,params=params,
                        image=self.log/(key+'-'+suffix+'.png'),t=t)['value']
                proof[key]['profile']=self.call(opening+'return m.profile{times={0,.5,1}}')['value']
                proof[key]['edited']=self.roundtrip(opening)
        (self.root/'tools'/'relief_maps.json').write_text(json.dumps(ids,indent=2)+'\n')
        if bind:
            proof['stage']=self.bind(ids)
        (self.log/'verify.json').write_text(json.dumps(proof,indent=2)+'\n')

    def roundtrip(self,opening):
        read=opening+"""for _,s in ipairs(m.inspect().drawing.shapes) do
          if s.id=='Glaze' then return {x=s.x,id=d.id,revision=d.revision} end
        end error('missing glaze')"""
        edit=opening+"""m.patch{revision=d.draftRevision,edits={
          {op='shape.update',id='Glaze',values={x=p.x}}}}
        assert(m.validate{times={0,.3,1}}.valid)
        return m.save{path=d.path,revision=d.revision}"""
        base=self.call(read)['value']
        x=base['x']
        try:
            self.call(edit,True,dict(x=x+6))
            changed=self.call(read)['value']
            assert changed['x']==x+6 and changed['id']==base['id']
        finally:
            self.call(edit,True,dict(x=x))
            restored=self.call(read)['value']
            assert restored['x']==x and restored['id']==base['id']
        return [base,changed,restored]

    def bind(self,ids):
        meshes=json.loads((self.root/'tools/meshes.json').read_bytes())
        params=[dict(row,mesh=meshes[row['key']]) for row in ids]
        src="""local s,p=kaiju.stage.current(),kaiju.params()
        local facts={}
        for i,v in ipairs(p.maps) do
          local e=s:get(v.name)
          local q=e:describe()
          local c=q.components.motion
          assert(q.components['byw.tile'].Channel==i-1)
          if p.save then
            e:set{mesh=v.mesh,textures={v.preview}}
            e.components={motion={Id=v.id,Output='texture',Slot=0,Width=512,Height=256,Autoplay=false}}
          else
            assert(q.mesh==v.mesh and q.textures[1]==v.preview)
            assert(c.Id==v.id and c.Output=='texture' and c.Slot==0 and c.Width==512 and c.Height==256)
            facts[i]={id=q.id,name=v.name,textures=q.textures,material=q.material,mesh=q.mesh,components=q.components}
          end
        end
        if p.save then s:save() end
        return facts"""
        self.call(src,True,dict(maps=params,save=True))
        return self.call(src,params=dict(maps=params,save=False))['value']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('editor')
    parser.add_argument('project')
    for name in ('rebuild','verify','bind'):
        parser.add_argument('--'+name,action='store_true')
    args=parser.parse_args()
    Workshop(args.editor,args.project).publish(args.rebuild,args.verify,args.bind)

