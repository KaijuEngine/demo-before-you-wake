"""Opus and Hyalos tile workshops. Generates original surface maps.
All scalar fields are reconstructed from distances to inlay and relief.
"""
import argparse, json, math, random
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image
from minerals import run
from audit_palette import CHECK

def noise(n,k,seed):
    r=np.random.default_rng(seed).standard_normal((k,k)).astype(np.float32)
    return cv.resize(r,(n,n),interpolation=cv.INTER_CUBIC)

def sculpt(H,amp):
    # Geometry of the bedding joint. The raised lip takes the light along
    # the side of each tessera. Kaiju reads the RGB normal directly.
    dy,dx=np.gradient(H)
    raw=np.stack((-amp*dx,-amp*dy,np.ones_like(dx)),axis=2)
    return .5+.5*raw/np.linalg.norm(raw,axis=2,keepdims=True)

def colour(c):
    return np.asarray(tuple(bytes.fromhex(c)),np.float32)/255.

def opus(n):
    # Two swallows meet over a line of surf. Tesserae are cut on circular
    # courses. Their pitch is based on arc length, not projection angle.
    y,x=np.indices((n,n),dtype=np.float32)/(n-1)*2-1
    x+=noise(n,29,83)*.0019+noise(n,87,72)*.0007
    y+=noise(n,29,84)*.0019+noise(n,87,71)*.0007
    r=np.hypot(x,y);th=np.arctan2(y,x)
    rows=70
    rng=np.random.default_rng(25271)
    row=np.floor(r*rows).astype(int)
    divisions=np.maximum(1,np.rint((row+.5)*2*np.pi*.918)).astype(int)
    offset=rng.uniform(-1,1,2*rows)[row]
    phi=th*divisions/(2*np.pi)+offset
    k=np.floor(phi).astype(int)
    # Per-cell coordinates are deliberate. Damage must not change the mosaic's drawing.
    index=row*1024+k+512
    ran=lambda: rng.standard_normal(2*rows*1024).astype(np.float32)[index]
    u=(k+.5-offset)/divisions*(2*np.pi)+.00032*ran()
    rr=(row+.5)/rows
    X,Y=rr*np.cos(u),rr*np.sin(u)
    pigment=np.zeros((n,n,3),'f')
    def dye(mask,c):pigment[mask]=colour(c)
    cream='ebd8ac'; clay='be5833'; sand='d7a359'; ash='67675a'
    sea='237883'; wave='67afa3'; deep='144157'; ink='182e3b'; white='f4e9cc'
    dye(rr>=0,cream)
    dye(rr<.655,deep)
    # Tessellated waves on the central field, broken at two spray crests.
    for rip in range(6):
        threshold=.115+rip*.085+.033*np.cos(18*X+1.55*rip)
        dye(Y>threshold,(sea,wave,cream,sea,deep,sea)[rip])
        dye((Y>threshold)&(Y<threshold+.017),ink)
    sun=np.hypot(X,Y+.076)
    t=np.arctan2(Y+.076,X)
    dye(sun<.215+.065*np.cos(16*t)**6,sand)
    dye(sun<.19,clay)
    dye(sun<.154,'e39745')
    dye(sun<.13,'efb65b')
    # Mirrored forked tails and a long scimitar wing.
    def swallow(s,ax,ay,alpha,scale):
        ux,uy=(X-ax)/scale,(Y-ay)/scale
        a=s*(ux*math.cos(alpha)+uy*math.sin(alpha))
        b=-ux*math.sin(alpha)+uy*math.cos(alpha)
        def shape(vertices,c):
            # Even-odd polygon rule at the centre of each individual stone.
            hit=np.zeros_like(X,dtype=bool)
            p=vertices[-1]
            for q in vertices:
                if q[1]!=p[1]:
                    hit^=((p[1]>b)!=(q[1]>b))&(a<(q[0]-p[0])*(b-p[1])/(q[1]-p[1])+p[0])
                p=q
            dye(hit,c)
        shape([(-.18,-.10),(-.31,-.19),(-.23,-.045),(-.20,.029),(-.31,.13),(-.15,.078),(-.03,.08),(-.19,.186),(-.22,.274),(-.103,.208),(.078,.094),(.161,.054),(.205,.005),(.28,-.023),(.175,-.047),(.127,-.088),(.025,-.075),(-.118,-.305),(-.227,-.347),(-.13,-.202),(-.055,-.087)],ink)
        shape([(-.17,-.072),(-.24,-.125),(-.184,-.033),(-.153,.041),(-.218,.081),(-.102,.041),(.022,.041),(-.132,.158),(-.175,.209),(.117,.041),(.181,-.018),(.094,-.055),(-.024,-.046),(-.151,-.26),(-.098,-.134),(-.035,-.043)],cream)
        shape([(-.145,-.04),(-.031,.01),(.118,-.012),(.054,.033),(-.06,.036)],'86b9af')
        dye((a-.13)**2+(b+.024)**2<.00048,ink)
        shape([(.2,-.032),(.27,-.021),(.185,0)],sand)
    swallow(1,-.329,-.047,-.57,.82)
    swallow(-1,.339,-.047,.57,.82)
    # Ring of droplets, then the repeating wave and braided border.
    dye((row==43)|(row==45),sand)
    dye(row==44,clay)
    dye((row>=46)&(row<=47),ink)
    pick=(row>=48)&(row<=56)
    dye(pick,cream)
    a=u*20
    shape=(rr-.743)*16
    tide=np.sin(a+shape*1.5)
    dye(pick&(shape<tide*.55),sea)
    dye(pick&(np.abs(shape-tide*.55)<.205),ink)
    dye(pick&(np.cos(a)<-.82)&(shape>.06),clay)
    dye((row==57)|(row==59),ink)
    dye(row==58,sand)
    pick=(row>=60)&(row<=65)
    dye(pick,deep)
    lozenge=np.abs(rr-.9)*19+np.abs(np.sin(u*32))
    dye(pick&(lozenge<.805),cream)
    dye(pick&(lozenge<.47),clay)
    dye(row==66,sand);dye(row==67,ink);dye(row==68,cream);dye(row>=69,ash)
    # Damp lime, a diagonal abrasion, and missing cells near the edge.
    stain=noise(n,8,40)
    crack=np.abs(x-.28*y+.66+noise(n,12,51)*.022+noise(n,45,21)*.003)
    wear=np.clip((stain-1.1)*.42+ran()*.047+(rr>.79)*.065,0,1)
    missing=(ran()>3.19-wear*2.7)|((crack<.0047)&(stain>.12))
    dx=np.abs(phi%1-.5);dy=np.abs(r*rows%1-.5)
    chamfer=np.maximum(np.maximum(dx,dy),.72*(dx+dy)-.132)
    joint=np.clip((.472-chamfer-.014*ran())*10,0,1)
    glaze=np.where(missing,.0,joint)
    stone=pigment*(1+.071*ran()-.107*wear)[:,:,None]+wear[:,:,None]*.065
    grout=colour('716757')+np.clip(stain,-2,2)[:,:,None]*.036
    mix=glaze[:,:,None]*stone+(1-glaze[:,:,None])*grout
    tone=mix+noise(n,n//3,38)[:,:,None]*.023
    height=(.7+ran()*.098)*glaze+noise(n,n//3,821)*.04
    return tone,sculpt(cv.GaussianBlur(height.astype('f'),(5,5),.74),1.23)

def hyalos(n):
    # Frost gathers along the drawn edges of a kiln-formed pane. The room
    # behind it contributes a soft celadon-green light without discernible figures.
    v,u=np.indices((n,n),dtype=np.float32)/(n-1)
    big=noise(n,8,993)
    sweat=noise(n,34,231)
    warp=u+noise(n,5,582)*.005+noise(n,27,834)*.0011
    mist=noise(n,85,987)
    base=np.clip(.82-.55*v+.092*big+.035*sweat,0,1)
    a=colour('3f7982');b=colour('d5e6d9')
    green=a+(b-a)*base[:,:,None]
    warm=np.exp(-(((u-.73)*2.4)**2+((v-.28)*3.6)**2))
    green=green*(1-.69*warm[:,:,None])+colour('ffedc5')*(warm*.69)[:,:,None]
    wrinkle=np.cos(warp*np.pi*2*47)
    bloom=np.exp(-np.abs(warp-.497)*64)
    edge=np.clip(.8-4*np.minimum(1-u,u),0,1)
    seam=.032*wrinkle+.023*mist+.034*bloom-.114*edge
    tone=green+seam[:,:,None]
    h=wrinkle*1.09+.16*mist+.14*sweat+.061*noise(n,n//2,33)
    return tone,sculpt(h,.38)

def make(root):
    for label,fn,n in [('Opus',opus,1280),('Hyalos',hyalos,512)]:
        maps=fn(n)
        for suffix,f in zip(['Inlay','Cut'],maps):
            path=root/'Imports'/(label+suffix+'.png')
            px=np.clip(f*255+.5,0,255).astype('uint8')
            im=Image.fromarray(px)
            im.save(path)
            if suffix=='Inlay':
                im.save(root/'Evidence'/(label+'.png'))

def install(k,root,labels=('Opus','Hyalos'),log='Smalt'):
    m=root/'tools/materials.json'
    materials=json.loads(m.read_bytes())
    checks={}
    for label in labels:
        maps={}
        for suffix in ['Inlay','Cut']:
            name=label+suffix+'.png'
            source=root/'Imports'/name
            target=root/'Content'/name
            if not target.exists() or target.read_bytes()!=source.read_bytes():
                args={'source':'Imports/'+name}
                if target.exists():
                    target.write_bytes(source.read_bytes())
                    args['source']='Content/'+name
                plan=run(k,root,'return kaiju.assets.plan_import(kaiju.params())',args)['value']
                assert plan['kind']=='Texture' and plan['path']=='Content/'+name and not plan.get('dependencies'),plan
                run(k,root,'return kaiju.assets.import(kaiju.params())',dict(args,revision=plan['revision']),True)
            maps[suffix]=json.loads((root/'Content/.kaiju.json').read_bytes())['files'][name]['id']
        path='Content/'+label+'.material'
        if not (root/path).exists():
            run(k,root,Path(__file__).with_suffix('.lua'),dict(maps=maps,path=path,label=label),True)
        saved=run(k,root,CHECK,dict(path=path))['value']
        assert saved['states'][0]['parameters']!=saved['states'][2]['parameters']
        assert json.loads((root/path).read_bytes())['Program']['RaySurface']
        checks[label]=saved
        materials[label.lower()]=saved['id']
    m.write_text(json.dumps(materials,indent=2)+'\n',encoding='utf8')
    (root/f'Evidence/{log}.json').write_text(json.dumps(checks,indent=1),encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('editor',nargs='?')
    p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--install-only',action='store_true')
    q=p.parse_args()
    if not q.install_only:make(q.project)
    if q.editor:install(Path(q.editor).resolve(),q.project)


