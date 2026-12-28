"""Build the two periodic hydraulic fields and edit the four Studio graphs.
From a closed copy, run python tools/tide_studio.py EDITOR PROJECT --proof.
Use --update to replace the previous iteration after author review.
"""
from pathlib import Path
import argparse, json, math, subprocess
import numpy as np
from PIL import Image
from minerals import run


def fields():
    # All fields are strictly periodic. The water surface combines counter-
    # propagating wind lobes with short capillary ripples. RG are signed slopes.
    rng=np.random.default_rng(20261227)
    n=512
    y,x=np.mgrid[:n,:n]/n
    k=np.fft.fftfreq(n,d=1/n)
    ky,kx=np.meshgrid(k,k,indexing='ij')
    def spectrum(a,b,angle=0):
        u=(kx*math.cos(angle)-ky*math.sin(angle))/a
        v=(kx*math.sin(angle)+ky*math.cos(angle))/b
        noise=rng.standard_normal((n,n))
        power=(u*u+v*v)
        value=np.fft.ifft2(np.fft.fft2(noise)*power*np.exp(-power)).real
        return value/value.std()
    def gradient(h):
        dd=lambda a:(np.roll(h,-1,a)-np.roll(h,1,a))*.5
        return dd(1),dd(0)
    long=spectrum(4,11,.43)*.6 + spectrum(9,13,-.13)*.23
    base=long + spectrum(12,27,.07)*.12 + spectrum(26,34,-.52)*.072
    chop=base + spectrum(34,62,.33)*.026 + spectrum(68,97,-.23)*.009
    dx,dy=gradient(chop)
    # Refraction under an incident parallel beam. Splat four samples per texel
    # through a sinusoidal interface, with periodic boundaries and no seams.
    sx,sy=gradient(base)
    gain=np.zeros_like(base)
    for factor in (105,118,134,146):
        u=x*n-factor*sx
        v=y*n-factor*sy
        i,j=np.floor(u).astype(int),np.floor(v).astype(int)
        fu,fv=u-i,v-j
        for a,b,w in ((0,0,(1-fu)*(1-fv)),(0,1,(1-fu)*fv),(1,0,fu*(1-fv)),(1,1,fu*fv)):
            np.add.at(gain,((j+b)%n,(i+a)%n),.25*w)
    for ax in (0,1,1,0):
        gain=.5*gain+.25*(np.roll(gain,-1,ax)+np.roll(gain,1,ax))
    yield 'Brine',np.stack([.5+dx*3.4,.5+dy*2.9,.5+chop*.24,np.sqrt(np.clip(gain-.72,0,4)*.25)],2)

    # Stretch coarse turbulence longitudinally. Curl fine filaments through it.
    def advect(image,wx,wy):
        u,v=n*(x+wx),n*(y+wy)
        i,j=np.floor(u).astype(int),np.floor(v).astype(int)
        fu,fv=u-i,v-j
        return ((image[j%n,i%n]*(1-fu)+image[j%n,(i+1)%n]*fu)*(1-fv)+
                (image[(j+1)%n,i%n]*(1-fu)+image[(j+1)%n,(i+1)%n]*fu)*fv)
    warp=spectrum(4,5)*.019+spectrum(15,16)*.0035
    bend=spectrum(6,7)*.028
    plait=advect(spectrum(17,4)+spectrum(37,7)*.35,warp,bend)
    lace=advect(spectrum(53,10)*.38+spectrum(74,28)*.1,warp,bend)
    fizz=advect(spectrum(23,22)*.64+spectrum(60,53)*.36+spectrum(105,74)*.17,warp,bend*.35)
    white=(np.clip(.25+plait*.25+lace*.22+fizz*.27,0,1)**1.7)
    dx,dy=gradient(plait+lace+fizz*.46)
    yield 'Runlets',np.stack([.5+dx*.64,.5+dy*.94,.48+plait*.19+lace*.175,white],2)


def shower(k,root,proof):
    report={}
    for name in ('SilverFall','SwallowJet','CisternSpray'):
        path='Content/Particles/'+name+'.vfx'
        p=dict(name=name,path=path)
        script=Path(__file__).with_name('tide_spray.lua')
        action=run(k,root,script,p,True)['action']
        start='local f=kaiju.vfx;local d=f.open{path=kaiju.params().path};assert(f.validate().valid);'
        profile=run(k,root,start+'return f.profile{time=1.6}',p)['value']
        report[name]=dict(id=action['id'],profile=profile)
        print(name,'reopened',action['id'],flush=True)
        if name=='CisternSpray' and proof:
            def read():
                return run(k,root,start+"return f.inspect{layer='Splash'}.layer.rate",p)['value']
            def set_rate(n):
                run(k,root,start+"f.patch{layer='Splash',set={rate=%d}};return f.save{}" % n,p,True)
            v=read()
            try:
                set_rate(92)
                changed=read()
                assert changed==92
            finally:
                set_rate(v)
            restored=read()
            assert restored==v
            report[name]['roundtrip']={'Splash.rate':[v,changed,restored]}
    (root/'Evidence'/'TideSpray.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


def publish(editor,project,proof=False,update=False,spray=False):
    root=Path(project).resolve()
    k=Path(editor).resolve()
    out=root/'Evidence'
    out.mkdir(exist_ok=True)
    if spray: shower(k,root,proof)
    images={}
    manifest=root/'Content'/'.kaiju.json'
    for name,pixels in fields():
        src='Imports/'+name+'.png'
        dest='Content/'+name+'.png'
        file=root/src
        if not (root/dest).is_file():
            Image.fromarray(np.rint(np.clip(pixels,0,1)*255).astype('uint8')).save(file)
            args={'source':src}
            plan=run(k,root,'return kaiju.assets.plan_import(kaiju.params())',args)['value']
            print(plan,flush=True)
            assert plan['kind']=='Texture' and plan['path']==dest and not plan['dependencies']
            key=run(k,root,'return kaiju.assets.import(kaiju.params())',dict(args,revision=plan['revision']),True)['action']['id']
        else:
            key=json.loads(manifest.read_bytes())['files'][name+'.png']['id']
        images[name]=key
    ids=root/'tools/materials.json'
    materials=json.loads(ids.read_bytes())
    src=Path(__file__).with_suffix('.lua')
    report={'textures':images}
    for name in ['Windward','Spring','Flecks','Salt']:
        path='Content/'+name+'.material'
        params=dict(name=name,images=images,path=path,exists=(root/path).is_file(),replace=update)
        change=run(k,root,src,params,True)
        if 'diagnostics' in change['value']:
            raise RuntimeError(change['value']['diagnostics'])
        info=run(k,root,src,dict(params,inspect=True,exists=True))['value']
        print(name,info['id'],info['cost']['instructions'],'ops',info['cost']['textureSamples'],'samples',flush=True)
        assert info['cost']['textureSamples']>0 and info['states'][0]['parameters']!=info['states'][2]['parameters']
        if name=='Flecks': materials['caustic']=info['id']
        elif name=='Salt': materials['pelagic']=info['id']
        else: assert info['id']==materials['water' if name=='Windward' else 'stream']
        report[name]=info
        if proof:
            param={'Flecks':'exposure','Salt':'sun'}.get(name,'opacity')
            def get():
                return run(k,root,"local m=kaiju.material;local p=kaiju.params();local d=m.open{path=p.path}; for _,a in ipairs(d.source.document.parameters) do if a.id==p.key then return a.default[1] end end",dict(path=path,key=param))['value']
            def put(v):
                return run(k,root,"local m=kaiju.material;local p=kaiju.params();local d=m.open{path=p.path}; local q=m.patch{revision=d.revision,edits={{op='set',id=p.key,value=p.value}}};assert(m.validate{}.valid);return m.save{revision=q.revision}",dict(path=path,key=param,value=v),True)['action']
            v=get()
            try:
                put(.47)
                trial=get()
                assert abs(trial-.47)<.001
            finally:
                put(v)
            restored=get()
            assert restored==v
            report[name]['roundtrip']={param:[v,trial,restored]}
    ids.write_text(json.dumps(materials,indent=2)+'\n',encoding='utf8')
    (out/'Tides.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('editor')
    ap.add_argument('project')
    ap.add_argument('--spray',action='store_true',help='Apply the three edited VFX drafts shipped in tide_spray.lua')
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--update',action='store_true')
    publish(**vars(ap.parse_args()))

