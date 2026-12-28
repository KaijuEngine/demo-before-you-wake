"""Headlands of Krene, in metres. The exposed coast faces +Z on each model.

The calcarenite is built in gently dipping beds with a coherent vertical
fracture field, undercut at the waterline. All tides reference Y = -3.
Change seeds at the bottom for a new coastline. For hand placement put the
pivot of a stack, rock, arch or skerry on the water plane. The brows sit on
the roofs of the galleries, with their origin on the front edge.
"""
from math import sin, cos, tau, pi, sqrt
from random import Random
from functools import lru_cache
import numpy as np
from botany import V,X,Y,Z,panel,rgb,mix,tint,feather
from craft import Mesh


def sat(x): return min(1.,max(0.,x))
def cut(x,k=.62): return (1. if x>0 else -1.)*abs(x)**k


# Silt and thin iron seams between warmer beds. Seam depth and dip are
# continuous around a piece. Cracks can die out halfway along the outcrop.
BEDS=(
    (0.,1.07,'46575a'),(.113,1.03,'97896e'),
    (.125,1.04,'ccab7a'),(.203,1.025,'ab8f68'),
    (.224,.98,'836551'),(.252,.94,'6d5145'),
    (.259,.967,'cdad86'),(.306,1.016,'d4bb99'),
    (.413,.977,'c7b087'),(.432,.976,'948264'),
    (.44,.948,'8b7260'),(.453,.978,'cdad7b'),
    (.509,.97,'c6a37c'),(.535,.91,'8f7058'),
    (.555,.917,'bc946f'),(.622,.947,'e6d5b8'),
    (.755,.931,'d8c8ae'),(.778,.921,'c9bd9e'),
    (.785,.864,'7e6d59'),(.808,.894,'bfaa89'),
    (.841,.877,'d9c1a2'),(.918,.855,'e1d5b7'),
    (.983,.794,'ccb187'),(1.,.64,'928762'))
CUTS=(0,1,3,5,6,8,10,11,13,15,17,18,20,22,23)
LAYERS=tuple((h,r,rgb(c)) for h,r,c in BEDS)
SEA, SALT, KELP, IRON = map(rgb,('224949','929c80','515b32','a35c32'))
ROOT, THYME, GRASS = map(rgb,('414735','707341','a49b5d'))


def shore(c,elev,face):
    """Dark tidal stain and a thin pale salt fringe above the spray."""
    if elev>=1.9:return c
    ripple=.33+.21*sin(face*8.)+.16*sin(face*3.)
    h=elev-ripple
    patina=mix(SEA,KELP,sat(.36+.49*sin(8.1*face)))
    wet=mix(patina,SALT,sat(h*2.9))
    return mix(wet,c,sat((h-.25)*1.45))


def limestone(m,rng,foot,rx,rz,height,n=18,dip=-.08,tilt=.17,
              phase=0.,top=.12,sea=0.,lush=.6,detail=False,rock=.9):
    """Loft one torsionally split spur. rx and rz are horizontal radii."""
    U=rng.uniform
    x,y,z=foot
    slope=U(-.075,.075)
    seed=U(-4.,4.)
    striation=U(.6,1.9)
    phi=U(-.48,.48)
    # Two long fractures and several secondary joints, constant across beds.
    outline=[]
    # Wedge-shaped rock joints narrow on the exposed faces, then widen
    # where a softer layer has been washed away beneath an overhang.
    narrow=n>9 and (sea!=6 or n>20)
    for i in range(n):
        q0=tau*(i+U(-.19,.19))/n
        mass=.985+.077*cos(3*q0+seed)+.046*sin(6*q0+2*seed)+U(-.041,.052)
        f=U(.72,1.12)
        parts=[(0.,U(.01,.11),f)]
        if narrow and i%5==2:
            gap=U(.075,.23)
            parts=[(-gap,.008,1.05*f),(-gap*.17,U(.137,.314),.61*f),
                   (gap,U(.018,.095),.91*f)]
        for scatter,fracture,rowgrain in parts:
            theta=q0+scatter*tau/n
            q=theta+phase
            face=mass+.045*sin(12*theta+seed)
            bend=.34*sin(2*q+seed)+.38*cos(5*q-seed)+.16*cos(8*q+phi)
            bend+=.066*sin(16*q+phi)+.085*cos(11*q)
            a,b=cut(cos(theta),.82)*rx,-cut(sin(theta),.82)*rz
            outline.append((a*cos(phase)+b*sin(phase),b*cos(phase)-a*sin(phase),
                            face,q,fracture,bend,rowgrain))
    n=len(outline)
    rows=LAYERS if detail else tuple(LAYERS[j] for j in CUTS)
    for j,(u,r,col) in enumerate(rows):
        row=[]
        uplift=height*u
        for i,(a,b,face,q,gash,hue,grain) in enumerate(outline):
            split=gash*(.69+.31*sin(u*8.+q-seed))
            # Weathering follows the rake of the beds. Some joints die out
            # at an iron-rich seam, others continue to the wet base.
            throw=.18*sin(1.37*q+seed+u*4.5)+.082*cos(4.11*q+u*8.)
            band=sat(.71+.34*sin(4*q+seed+u*1.6)+.21*sin(q*11+1.04*u))
            organic=(.987-.142*u*u)
            radius=organic+(r-organic)*band
            erosion=.021*sin(striation*q*2+17*u)+.034*sin(q+seed+u*5)
            erosion+=.022*sin(q*12+seed+u*13)+U(-.014,.014)
            rad=radius*(face-split+erosion)
            if j==len(rows)-1:rad*=1.-abs(hue)*.131
            dx=a*rad+tilt*uplift+throw*rx*.109
            dz=b*rad+phi*uplift*.23+.055*rz*sin(5*u+seed)
            elevation=y+uplift+dip*dx+slope*dz+height*(.011*sin(2*q+9*u)
                        +.009*cos(3*q+seed)+.008*sin(6*q-u)+top*hue*.83*u**4)
            elevation+=U(-.0021,.0021)*height
            water=elevation-sea
            notch=sat(1.-abs(water-.31)*.79)
            pos=V(x+dx-.098*notch*a,elevation,z+dz-.083*notch*b)
            patina=sat(.43*sin(5.*q+seed+.57*u)+.51*sin(7*q-seed)-.24)
            # Ochre, manganese veining and salt bleach follow different
            # fractures. The strata continue past each weathered pocket.
            vein=sat(.79*sin(dx*.55+seed+dz*.8)+.39*cos(8*q+u*3.06)+.14)
            c=mix(col,IRON,(.23+.45*band)*patina)
            c=mix(c,rgb('605548'),vein*.34*sat(1.10-.48*u))
            c=mix(c,rgb('a6ad94'),sat(-sin(5*q+seed)+.12)*.17*sat(1.46-1.61*u))
            if .13<u<.84:
                c=mix(c,rgb('d9c4a1'),(1.-band)*.43)
            wetshade=sat(.46*sin(q*2.4+seed)+.40*cos(8*q+.21*u)+.19)
            c=mix(c,rgb('6b6a61'),wetshade*.19*sat(2.6-2.*u))
            if j>=len(rows)-3:
                k=sat((1.1-hue)*lush*U(.24,1.11))
                turf=mix(ROOT,GRASS,sat(.53+.47*cos(5*q+seed)))
                c=mix(c,turf,k*(1.,.62,.28)[len(rows)-1-j])
            fade=.974+.143*sin(q*3+seed)*sin(q*2-seed+u*1.8)
            fade*=.99+.042*sin(12.4*q+u*21+seed)+.056*sin(7.19*q-27.*u)
            salt=U(.918,1.089)
            c=tint(shore(c,water,q),rock*grain*fade*(1.-split*1.26)*salt)
            row.append((pos,c))
        if j:
            for i in range(n):
                panel(m,prev[i-1],prev[i],row[i],row[i-1])
        prev=row
    # Angled talus and patchy thyme on the exposed summit.
    center=V(x+tilt*height+.15*rx*sin(seed*3),y+height*(.987+.025*sin(seed)),
             z+phi*height*.23-.098*rz*cos(seed))
    if n>12 and sea!=6:
        # Cap the crest with a second smaller ledge to retain the windward
        # edge while softening sharp fan-shaped tips against the sky.
        sill=[]
        for j,(pt,c) in enumerate(row):
            q=(tau*j/n)+seed
            inner=mix(center,pt,.43+.09*sin(q*4.))
            inset=inner+Y*(.016*height*sin(q*3.23)+.054*cos(q*5.67))
            tone=mix(c,tint(THYME,.93+.39*cos(q*5.43)),.28*lush)
            sill.append((inset,tone))
        for j in range(n):
            panel(m,row[j-1],row[j],sill[j],sill[j-1])
        row=sill
    for i,(pt,c) in enumerate(row):
        head=tint(mix(rgb('bcaa86'),THYME,lush),.91+.06*sin(seed))
        m.triv(center,row[i-1][0],pt,tint(head,rock),row[i-1][1],c)


def relief(m,budget,seed,cutoff=-10.):
    """Subdivide the longest exposed rock edges with shared split positions.

    Weight the edge by the width of its smaller neighbour to keep bevels
    intact. Split a single edge per face per pass to avoid tiny triangles.
    Shared edges use identical new vertices on both sides. Mineral staining
    changes on a finer scale than the original geological bedding.
    """
    rng=Random(seed)
    U=rng.uniform
    if cutoff>-10.:
        # Drop only faces wholly beneath the usable water depth. The lowest
        # authored tide is Y=-3.13 and no walkable surface is below Y=0.
        dry=Mesh()
        for i in range(0,len(m.p),3):
            if max(p[1] for p in m.p[i:i+3])<cutoff:continue
            dry.triv(*m.p[i:i+3],*m.c[i:i+3])
        m=dry
    for iteration in range(2):
        if not budget:break
        edges={}
        for i in range(0,len(m.p),3):
            a,b,c=m.p[i:i+3]
            normal=(b-a).cross(c-a)
            area=sqrt(sum(x*x for x in normal))
            for j,(a,b) in enumerate(((a,b),(b,c),(c,a))):
                key=(a,b) if a<b else (b,a)
                edges.setdefault(key,[]).append((i,j,area))
        scores=[]
        for key,faces in edges.items():
            a,b=key
            length=sqrt(sum(x*x for x in a-b))
            if length<.48 or len(faces)!=2:continue
            height=min(w for i,j,w in faces)/length
            if height<.06:continue
            scores.append((length*(.65+min(.68,height))*(.84+U(0,.35)),height,key))
        splits={}
        target=budget if iteration else int(budget*.72)
        for score,height,key in sorted(scores,reverse=True):
            if len(splits)>=target:break
            faces=edges[key]
            if any(i in splits for i,j,w in faces):continue
            a,b=key
            length=sqrt(sum(x*x for x in a-b))
            d=min(.31,height*.39,length*.18)
            f=U(.286,.711)
            v=mix(a,b,f)
            x,y,z=v
            crack=.66*sin(6.1*x-1.4*z+seed)+.37*cos(4.14*z-1.79*x+.21*y)
            offset=V(.64*sin(3.4*z+y)+U(-.42,.38),U(-.44,.43),
                     .75*cos(x*6.32-y*.78)+U(-.34,.31))
            v=v+offset*d
            stain=(.964+.135*crack)*U(.88,1.15)
            for i,j,w in faces:
                ca=m.c[i+j]
                cb=m.c[i+(j+1)%3]
                c=mix(V(*ca),V(*cb),f if m.p[i+j]==a else 1.-f)
                splits[i]=(j,v,tint(c,stain))
        budget-=len(splits)
        out=Mesh()
        for i in range(0,len(m.p),3):
            if i not in splits:
                out.triv(*m.p[i:i+3],*m.c[i:i+3])
                continue
            j,v,c=splits[i]
            a,b,r=[i+(j+q)%3 for q in range(3)]
            out.triv(m.p[a],v,m.p[r],m.c[a],c,m.c[r])
            out.triv(v,m.p[b],m.p[r],c,m.c[b],m.c[r])
        m=out
    return m


def finish(m,budget=0,seed=411,cutoff=-10.):
    return feather(relief(m,budget,seed,cutoff),.67,.58)


def juniper():
    """Salt-bent silhouette. A single root grips the windward ledge."""
    from botany import bough, needles
    rng=Random(81)
    m=Mesh()
    bark=rgb('60513f')
    stem=(V(-.17,-.41,0),V(-.09,.47,0),V(.31,.86,.12),V(.12,1.42,.03),
          V(.32,1.95,.23),V(1.14,2.34,.16))
    bough(m,rng,stem,(.23,.164,.127,.106,.093,.053),bark,7,.34)
    for i,(x,y,z,r) in enumerate(((-.81,1.48,.19,.62),(.46,1.69,-.46,.67),
                                   (1.51,2.47,.05,.99),(.31,2.36,.44,.91),
                                   (-.74,2.05,-.02,.69),(1.19,1.91,.64,.51))):
        base=stem[1+i%3]
        tip=V(x,y,z)
        bend=mix(base,tip,.66)-Y*.23-X*.07
        bough(m,rng,[base,bend,tip],[.076,.046,.026],bark,4,.19,False)
        needles(m,rng,tip,r,rng.uniform(-.49,.47),rng.uniform(.86,1.12))
    return feather(m,.59,.22)



@lru_cache(maxsize=6)
def terrace(seed):
    """Emergent fault blocks cut through upright slabs, two old scarps behind."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    d=U(-.11,.08)
    # Same dimensions as the old hill so the hamlet and lantern can move
    # independently above the highest solid triangle of the new bedrock.
    limestone(m,rng,V(-2.5,-.5,-.9),11.9,7.96,19.65,28,d,-.037,
              U(-.13,.13),.063,6,.94,True,1.08)
    limestone(m,rng,V(6.32,-.5,1),7.89,6.76,16.6,19,d,.081,
              U(-.18,.18),.057,6,.81,True,1.12)
    for i in range(11):
        q=(i+.22)*tau/11
        p=V(11.55*cos(q),-.26,-6.24*sin(q))
        h=U(8.7,18.4)-2.15*cos(q)
        limestone(m,rng,p,U(2.83,4.61),U(2.47,3.78),h,11,d,
                  -.057,phase=q*.11,sea=6,lush=U(.22,.85),rock=U(.84,1.05))
    return finish(m,412,seed,3.75)


def weather(m,budget,seed,cutoff=-10.,amount=1.,rim=1.,tide=0.):
    """Wind channels and a darker wave-cut toe on contiguous rock faces.

    Displace shared positions once, even where normals split. The local
    edge length limits displacement around the fine bedding. Neighbouring
    faces estimate sheltered hollows where manganese and salt accumulate.
    """
    m=relief(m,budget,seed,cutoff)
    points,ix=np.unique(np.asarray(m.p),axis=0,return_inverse=True)
    triangles=ix.reshape(-1,3)
    ix=ix.reshape(-1)
    a,b,c=points[triangles].transpose(1,0,2)
    va,vb=b-a,c-a
    def norm(v):return np.linalg.norm(v,axis=1)
    def unit(v):return v/np.maximum(1.e-12,norm(v))[:,None]
    avg=np.zeros_like(points)
    counts=np.bincount(ix,minlength=len(points))
    incident=points[triangles[:,[1,2,0]].ravel()]-points[ix]
    np.add.at(avg,ix,incident)
    avg/=counts[:,None]
    edge=np.bincount(ix,weights=norm(incident))/counts
    normal=np.zeros_like(points)
    np.add.at(normal,ix,unit(np.cross(va,vb)).repeat(3,axis=0))
    normal=unit(normal)
    def clamp(x):return np.clip(x,0.,1.)
    hollow=clamp(np.einsum('ij,ij->i',normal,avg)/np.maximum(edge,.001)*2.26)
    x,y,z=points.T
    p=seed*.079
    f=x*.69-z*.72+.22*y
    g=x*.68+z*.86-.133*y
    h=y+.12*x-.26*z+.16*np.sin(.88*f+g*.29)+.06*np.cos(2.41*f)
    # Soft ash breaks away in slanting gullies. Wind chisels the more
    # resistant faces into sharp ribs, frequently cut by thin calcite sills.
    shear=np.sin(2.18*f+.32*np.sin(g*2.04)+p)
    grain=np.cos(f*6.57+.98*h-p)+.7*np.sin(g*7.18+h*.76)
    stream=clamp(.82*shear+.35*grain+.24*np.sin(5.6*f+g*1.87)-.16)
    vein=np.sin(h*4.22+.38*np.cos(g*1.56))+.38*np.sin(h*14.37+f*.46)
    grit=np.cos(16.88*x+18.19*z+2.81*y)*np.sin(13.07*z+8.54*x-7.5*y)
    foot=y-tide+.057*grain
    wet=clamp(1.21-foot*1.72)
    foam=clamp(1.-np.abs(foot-.62)*4.67)*.73
    notch=clamp(.94-np.abs(foot-.21)*1.82)
    summit=clamp((y-6.)*.13)
    angle=(np.abs(shear)**.43-.72)*.64
    rise=1.+summit*(rim-1.)
    size=np.minimum(.32,.375*edge)*amount*rise
    erosion=.22*grain+.19*vein+.145*grit+angle-.83*stream-.36*notch
    move=normal*(size*erosion)[:,None]
    move[:,1]+=size*(.41*grain+.23*shear)*(.45+summit)
    # A warm sunlit crest, cooler lee and mineral-rich crevices. The
    # irregular pale line follows the local water height between rocks.
    bright=clamp((vein-.55)*1.57)
    lime=np.array(rgb('edd6ae'))
    manganese=np.array(rgb('465255'))
    ochre=np.array(rgb('b77347'))
    moss=np.array(rgb('4d5532'))
    lichen=clamp(.44+.64*np.cos(g*1.28+f*.61)+.28*grain-.11*hollow)
    near=clamp(.2+(normal[:,1]*.62)+hollow*.4-.07*shear)
    tone=np.asarray(m.c)
    def paint(tone,pigment,weight):
        return tone+(pigment-tone)*clamp(weight)[ix,None]
    tone=paint(tone,ochre,.28*clamp(.61*np.sin(f*2.58+g*.57)+.27+grain*.27))
    tone=paint(tone,lime,bright*.34+.12)
    tone=paint(tone,moss,lichen*near*(.25+.41*summit))
    tone=paint(tone,manganese,.51*stream+.32*hollow)
    tone=paint(tone,np.array(rgb('254145')),wet*.72)
    tone=paint(tone,np.array(rgb('ada688')),foam)
    shade=1.019+.073*grit+.060*grain+.052*vein-.25*hollow-.15*stream
    m.c=np.clip(tone*shade[ix,None],0.,1.)
    m.p=(points+move)[ix]
    return feather(m,.82,.49)


def flake(m,rng,base,width,length,rise,angle):
    """A chipped tongue at the foot of the exposed bed, with green kelp."""
    U=rng.uniform
    u=V(cos(angle),0,-sin(angle))
    v=V(sin(angle),0,cos(angle))
    n=6
    for j in range(2):
        row=[]
        for i in range(n):
            q=(i+U(-.12,.19))*tau/n
            x,z=cos(q)*width,sin(q)*length
            y=rise*(.68+.28*sin(q)+U(-.12,.22)) if j else -.46
            pt=base+(u*x-v*z)*U(.57 if j else .9,1.04)+(u*(.51*width) if j else V(0,0,0))+Y*y
            c=tint(mix(rgb('465447'),rgb('bda17b'),sat((y+.14)*1.51)),U(.76,1.16))
            row.append((pt,c))
        if j:
            for i in range(n):panel(m,prev[i-1],prev[i],row[i],row[i-1])
        prev=row
    for i in range(n):
        m.triv(base+Y*rise,row[i-1][0],row[i][0],rgb('c3aa85'),row[i-1][1],row[i][1])




@lru_cache(maxsize=2)
def buttress(seed,spike=False):
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    scale=.69 if spike else 1.
    rake=-.163 if spike else .043
    dip=.245 if spike else -.185
    limestone(m,rng,V(.10,-2,-.28),5.1*scale,4.11*scale,16.,29,dip,
              rake,.14,.167,0,.83,True,1.14)
    for x,z,w,h in ((-3.36,1.31,2.22,10.6),(2.66,2.32,1.86,8.7),
                    (-.98,3.42,1.62,4.85),(3.91,-.73,2.22,12.8)):
        h=U(.56,.82)*h if spike else h
        limestone(m,rng,V(x*scale,-1.51,z*scale),w*scale,1.96*scale,h,13,
                  dip,rake,phase=U(-.54,.47),sea=0,rock=U(.88,1.17))
    # Dark knife edges on the wet side, beyond the strain line of the stack.
    for i in range(5):
        a=(i+U(-.31,.26))*tau/5
        base=V(4.12*cos(a)*scale,-.19,3.64*sin(a)*scale)
        flake(m,rng,base,U(.61,1.29),U(.55,1.18),U(.68,1.78),a+.52)
    m=weather(m,518,seed,-.45,.98,1.04)
    # A diagonal ravine cuts through the top and resolves into a forked
    # skyline. The two sides fail at different heights along the fault.
    x,y,z=m.p.T
    u=np.clip((y-5.8)*.112,0,1)**1.45
    cleft=x+.53*z+.17*y-1.48
    erosion=np.exp(-1.48*cleft**2)
    ridge=np.sin(2.24*x+z*1.4)+.32*np.sin(5.48*z-.8*x)
    lean=-1.21 if spike else .42
    xx=x+u*(lean-x)*(.36+.27*erosion)
    yy=y+u*(.74*ridge-1.92*erosion-.23*z)
    zz=z-u*(z+.45)*.31
    m.p=np.stack((xx,yy,zz),axis=1)
    m.c=m.c*(1.-u*erosion*.24)[:,None]
    return feather(m,.81,.54)


# Uplift recorded across the western and eastern halves of the fault.
# Front lip and watershed are independent. A gully in the lip can expose
# a high spur behind it, rather than cutting a groove through the island.
_RIMS=(
    ((3.12,3.71,5.95,6.61,5.84,3.24,2.86,3.91,4.13,5.42,3.94,3.60,2.48,1.18),
     (3.82,4.18,6.69,7.92,7.58,7.83,8.65,7.86,6.42,6.95,6.18,4.64,3.81,2.38)),
    ((1.87,2.15,2.62,2.95,2.69,4.15,5.15,5.52,4.22,7.46,6.43,5.53,5.62,4.29),
     (3.86,3.72,3.44,4.38,4.18,5.38,8.92,8.24,7.68,8.93,7.65,6.23,6.41,6.02)))

# Recesses, projecting brows and hatching are separate, with the strongest
# erosion just beneath the harder beds. Heights follow the local dip.
_SHELF=((0,.26),(.067,.13),(.129,.1),(.195,.06),(.236,.02),
        (.254,-.19),(.274,.16),(.308,.23),(.348,.17),(.399,.1),
        (.432,.05),(.474,.11),(.503,.04),(.523,-.18),(.544,-.063),
        (.565,.19),(.62,.12),(.651,.04),(.713,-.09),(.743,.01),
        (.761,.12),(.837,.09),(.866,.02),(.894,-.08),(.942,.04),
        (.973,.02),(1.,-.094))


def _curve(values,t):
    p=sat(t)*(len(values)-1)
    j=min(len(values)-2,int(p))
    return values[j]+(values[j+1]-values[j])*(p-j)


def mineral(point,rift,stone,channel,shade):
    """Laminar calcite bands, iron streaks and grey green moss in fissures."""
    x,y,z=point
    moisture=sat(.22+.39*sin(x*2.7+z*.24)+.29*cos(x*5.74+y*.27)+rift*.5)
    rust=sat(.23+.43*cos(1.9*x-.71*z+.19*y)+.42*sin(2.7*x+y*.21))
    slope=.12*x-.17*z+.22*sin(y*2.+x*.59)
    a=y+slope+.13*sin(1.73*x+z*.69)+.03*sin(9*x+5*z)
    vein=sin(a*6.65)*.079+sin(a*22.1)*.058+cos(a*14.7)*.045
    quartz=sat((sin(a*8.56)-.81)*5.4)
    c=mix(rgb('d8c3a4'),rgb('937b63'),sat(.3+.23*sin(2.17*a)+.19*cos(x*3.56+z)+.5*channel))
    c=mix(c,rgb('bd733e'),rust*sat(.28+.24*cos(a*2.76)+.12*sin(x*8)))
    c=mix(c,rgb('55585a'),sat(.53*moisture+.34*rift+.23*channel))
    c=mix(c,rgb('f4e9c9'),quartz*sat(.42+.27*sin(1.84*x)))
    c=mix(c,mix(ROOT,THYME,sat(.22+.52*cos(2.3*z+4.8*x))),stone)
    weather=1.+vein+.035*cos(19*x+7.5*z)+.057*sin(y*2.31-2.2*x+z)
    return tint(c,shade*weather*(1.-.25*rift-.19*channel))


def _face(m,left,right):
    # Alternate diagonals to follow the local strike. This keeps a long
    # triangular sawtooth from repeating at equal elevations.
    for i in range(1,len(left)):
        a,b,c,d=left[i-1],right[i-1],right[i],left[i]
        if sum(v*v for v in a[0]-c[0])>sum(v*v for v in b[0]-d[0]):
            panel(m,b,c,d,a)
        else:panel(m,a,b,c,d)


def cornice(seed):
    """An oblique fault with a lower seaward lip and a broken inland spine."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    phase=U(-2.61,2.18)
    hand=1 if seed==618 else -1
    lower,crest=_RIMS[hand<0]
    # Close-set vertices mark the lips of an undercut notch. Erosion
    # follows the same joint over the summit, then dies out in the scree.
    columns=[]
    n=56
    for i in range(n+1):
        t=(i+(U(-.28,.28) if i and i<n else 0))/n
        if 1<i<n-1 and i%6==3:
            columns.extend(((t-.0054,.0),(t-.0005,U(.58,1.24)),(t+.0066,.0)))
        else:columns.append((t,.0))
    for i,(t,crack) in enumerate(columns):
        x=(t-.5)*13.72
        facet=.54*sin(2.95*x+phase)+.17*cos(4.61*x+phase)+.079*cos(8.24*x)
        channel=sat(.31+.3*sin(.95*x-.46)+.22*cos(x*2.73)+.26*sin(x*4.41))
        rift=sat(crack+.12*sin(x*6.8+phase)+.13*cos(x*11.26)+.12*channel)
        ridge=.51*sin(x*1.26+phase)+.17*cos(3.17*x+phase)+.135*sin(7.13*x)
        front=.64+.82*_curve(lower,t)+.53*ridge+U(-.087,.087)-rift*.33
        crown=max(front+.47,.64+.86*_curve(crest,t)+.45*facet+.51*ridge+.115*cos(8.78*x))
        end=sat((6.87-abs(x))*.78)
        end=.82+.18*end
        front=max(.61,front*end)
        crown*=end
        peak=-4.64+.87*sin(x*.88+phase)+.41*cos(x*3.83)-.7*channel
        toe=-.31+.25*cos(.89*x+phase)+.47*facet-.61*channel-.63*rift
        stone=.975+U(-.077,.105)
        dip=.31*sin(1.16*x+phase)+.11*cos(2.4*x+phase)
        base=min(front*1.25,3.41+.22*dip+.28*sin(phase*.48+x*.65))
        row=[]
        for j,(u,cutback) in enumerate(_SHELF):
            # Shift the upper surface along the fracture. The lower quarter
            # has a talus toe which eases against the rear of the roof walk.
            a=sin(pi*u)
            wind=sin(2.32*x+3.5*u+phase)*.134+sin(14.36*x+u*2.6)*.038
            weight=sat(.74+.27*sin(2.16*x+3.*u)+.22*cos(3.56*x-5.6*u))
            y=.006+(base-.006)*u+(front-base)*u**3+dip*a*.52+.043*sin(2*pi*u)*cos(1.44*x)
            dx=hand*(.56*u-.22*a)+.22*u*sin(2.18*x+phase)+.054*cos(18*u+x)
            dz=-.48*u-.69*u**6+.17*sin(x*2.1+u*6)+.053*sin(x*8.17+u*15)
            dz+=weight*cutback*.87+U(-.029,.033)+.66*wind
            if j==0:dz-=.41
            p=V(x+dx+U(-.021,.021),max(.008,y+U(-.014,.014)),toe+dz)
            stain=sat(.13+.21*cos(x*4.2+phase)+.86*channel-.46*u)*sat(.34-2.16*cutback+.27*a)
            shade=stone*U(.87,1.18)*(.94+.13*u)*(1.+.31*cutback*weight)
            row.append((p,mineral(p,rift,stain,channel,shade)))
        edge=row[-1][0]
        for j,(u,rise) in enumerate(((.094,.057),(.233,.18),(.352,.29),(.543,.47),
                                     (.673,.83),(.78,.92),(.882,1.),(.965,.97),(1.,.92))):
            z=edge[2]+(min(edge[2]-.52,peak)-edge[2])*u
            y=edge[1]+(crown-edge[1])*rise
            y+=.17*sin(2.86*x+phase+2.98*u)+U(-.145,.165)-rift*.32
            dx=x+.57*hand+u*(.25*cos(2*x+phase)-.34*hand)
            p=V(dx+U(-.065,.065),y,z+U(-.084,.084))
            thyme=sat(.62*channel+.62*rift+.41*cos(u*4.22+x*2.05)+.22*sin(x*6.04+phase))
            row.append((p,mineral(p,rift,thyme,.71*channel,U(.92,1.19))))
        for j,u in enumerate((.31,.69,1.)):
            z=row[-1][0][2]-(1.37+.55*cos(x*1.26))
            p=V(x+.09*cos(1.2*x),crown*(1-u)+.17*U(-1,1),z)
            row.append((p,mineral(p,.26,.72,.38,U(.76,.99))))
        if i:_face(m,prev,row)
        else:first=row
        prev=row
    for sign,row in ((-1,first),(1,row)):
        mid=V(*(sum(pos[j] for pos,col in row)/len(row) for j in range(3)))
        for i in range(len(row)):
            a,b=row[i-1],row[i]
            if sign>0:a,b=b,a
            m.triv(mid,a[0],b[0],rgb('736855'),a[1],b[1])
    return feather(m,.74,.55)



def skerry(seed,tidal=True):
    """Wave-washed outcrop. Keep flat enough that swimmers see the horizon."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    for i,(x,z,w,h) in enumerate(((.14,.19,2.74,3.05),(-2.3,-.27,1.39,2.28),
                                  (1.91,.56,1.17,2.52),(.64,1.71,.83,1.87),
                                  (-1.68,1.53,.62,1.94))):
        depth=w*U(.52,.93)
        limestone(m,rng,V(x,-1.07,z),w,depth,h if tidal else h*1.52,16 if i==0 else 8,
                  -.27,-.08,phase=.21*i,top=.24,lush=.97,rock=U(.86,1.09))
    # Freshly sheared, imbricated slabs at the waterline.
    for j in range(8):
        a=(j+U(-.24,.31))*tau/8
        x=2.86*cos(a)+.24
        z=1.89*sin(a)+.18
        flake(m,rng,V(x,-.18,z),U(.45,.98),U(.31,.92),U(.39,.93),a-.43)
    return weather(m,211,seed,-.44,.88,.47)


def foam(seed,rx,rz):
    """Frayed foam at the tide line. Tiny separated wedges let water show."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    cream=rgb('e5f4e9')
    green=rgb('63bfb5')
    for layer in range(3):
        count=56 if layer!=2 else 42
        for i in range(count):
            if rng.random()<.30+layer*.15:continue
            a=tau*(i+U(0.,.51))/count
            b=a+U(.092,.311)
            d=U(.951,1.1)+.143*layer
            w=U(.021,.121)*(1.05-.33*layer)
            def curl(q,r):
                return V(rx*r*cut(cos(q),.81),.042+.018*sin(q*17+seed),-rz*r*cut(sin(q),.91))
            c=mix(cream,green,U(.16,.63)+layer*.13)
            center=a+(b-a)*.51
            panel(m,(curl(a,d),c),(curl(center,d-w),c),(curl(b,d+.022),c),
                  (curl(center,d+w),mix(c,cream,.68)))
    return m


def bank():
    """Tide-worn platform below the recovery room. The top stays below Y=0."""
    rng=Random(192)
    U=rng.uniform
    m=Mesh()
    loop=[]
    n=19
    for j,(x,z) in enumerate(((8.21,5.51),(8.21,-5.51),(-8.21,-5.51),(-8.21,5.51))):
        for i in range(n):
            u=(i+U(.22,.63))/n if i else 0.
            a=x*(1.-2*u) if j%2 else x
            b=z if j%2 else z*(1.-2*u)
            drift=U(-.043,.117)
            grain=U(.79,1.14)
            if i%6==4:drift-=.079
            loop.append((a,b,drift,grain))
    for j in CUTS:
        t,d,c=LAYERS[j]
        row=[]
        for i,(a,b,drift,stain) in enumerate(loop):
            # The uppermost surface abuts the underside of the masonry.
            # Larger fractures open as they descend toward the tide.
            catch=sat((1.-t)*2.1)
            h=-1.35+4.14*t+catch*(.28*sin(i*.56+1.2*t)+.154*cos(i*.9-4*t)+.074*sin(4.17*i-2*t))
            y=min(2.81,h)
            depth=1.+catch*(.43*(d-.83)+drift+.046*sin(i*.71+3*t)+U(-.027,.036))
            point=V(a*depth+catch*.22*sin(i*2.51+t),y,b*depth+catch*.19*cos(i*3.84-2.18*t))
            col=tint(shore(c,y,i*.21),stain*U(.76,.93))
            row.append((point,col))
        if j:
            for i in range(len(loop)):
                panel(m,prev[i-1],prev[i],row[i],row[i-1])
        prev=row
    for i,(point,col) in enumerate(row):
        m.triv(Y*2.79,row[i-1][0],point,rgb('9d9371'),row[i-1][1],col)
    # Do not subdivide the flat cap above the plinth. The vertical walls
    # already contain a high-density strip around the splash line.
    result=weather(m,0,192,-.4,.83)
    result.p[:,1]=np.minimum(result.p[:,1],2.81)
    return result


def curtain(rear):
    """The straight edge sits against a wall. +Z always looks into the room."""
    rng=Random(411 if rear else 873)
    U=rng.uniform
    m=Mesh()
    spur=((-8.8,4.36,8.92),(-5.2,3.77,7.43),(-1.5,2.59,5.70),
          (1.46,2.53,5.41),(5.48,3.23,7.52),(8.64,2.79,9.29)) if rear else (
          (-5.15,2.95,8.22),(-2.19,2.12,7.52),(.12,2.31,4.03),
          (2.93,2.59,8.31),(5.31,2.44,9.21))
    for i,(x,w,h) in enumerate(spur):
        limestone(m,rng,V(x,-.69,-2.31),w,U(1.74,2.15),h,
                  12 if i%2 else 14,.05,-.066,U(-.09,.12),.058,0,.81,rock=1.07)
    # The inside of the rock is trimmed at the gallery footprint. Keep the
    # play surface and the west light well completely clear.
    m.p=[V(x,y,min(-.037,z)) for x,y,z in m.p]
    result=weather(m,442,862,amount=.93)
    result.p=[V(x,y,min(-.03,z)) for x,y,z in result.p]
    return result



@lru_cache(maxsize=2)
def sea_arch(seed,west=False):
    """One sill cut through by waves. The soffit joins both fully lofted faces."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    # Thick beds at top, thin bands where the arch has exposed soft marl.
    cols=[-10.6,-10.1,-9.51,-9.14,-8.68,-8.36,-7.94,-7.52,-7.07,-6.74,-6.26,-5.69,-5.14,-4.73,-4.46,-4.13,
          -4.02,-3.74,-3.26,-2.41,-1.88,-1.26,-.61,-.11,.34,1.07,1.96,2.38,
          2.87,3.16,3.3,3.42,3.73,4.08,4.65,5.01,5.94,6.32,6.71,7.23,7.71,8.06,8.45,9.01,9.22,9.67,10.09]
    for i,x in enumerate(cols):
        u=(x+.71)/(3.58 if west else 4.18)
        crack=max(0.,sin(x*3.8+seed))**7
        shape=sat(min((x+10.64)/3,(10.36-x)/4))**.42
        hi=(10.66-.093*x+.42*sin(x*.84)+.23*cos(x*1.37)+.18*cos(x*4.41)
            +.14*sin(x*2.86)-crack*.45+U(-.29,.29))*shape-.82
        if west:hi+=1.42*sin((x+3.1)*.41)
        if abs(u)<1.:
            lo=(5.66 if west else 6.21)*sat(1.-u*u)**.49+.34*x
            lo+=.26*sin(1.36*x)+U(-.39,.23)
        else:
            lo=-1.15-U(.1,.39)
        shift=.32*sin(x*.59)+.23*cos(x*.79+1.)
        rib=1.+.132*cos(x*2.28)+.036*cos(x*5.64)-.206*crack
        thickness=(2.48+.35*(abs(x)-2.56)*.54)*rib*max(.32,shape)
        row=[]
        def side(j,sign):
            f,r,c=LAYERS[j]
            # The wave-cut underbelly eats through the strata. The upper
            # layers remain gently tilted across the opening.
            a=sat((hi-lo)/6.)
            h=max(hi-lo,.05)
            bed=sat((f*11.4-1.06-.083*x-lo)/h)
            lens=sin(f*pi)**.68
            y=lo+h*(f+.74*(bed-f)*lens+U(-.004,.004)*a)
            z=sign*thickness*r*(1+.033*cos(7*f+seed+x*1.7)+U(-.012,.012))
            if j==0:z*=.81
            if j==len(LAYERS)-1:z*=.57
            sx=x-.059*y*a+.084*sin(y*.87+seed)+U(-.018,.018)
            c=mix(c,rgb('66574b'),min(1.,(1.-f)**7+.05*crack))
            c=tint(shore(c,y,x),U(.83,.99)*rib)
            if j==len(LAYERS)-1:c=mix(c,THYME,.22+crack*.27)
            return V(sx,y,z+shift),c
        row=[side(j,1) for j in range(len(LAYERS))]
        row.append((V(x-.048*hi,hi+.11,shift),tint(THYME,U(.73,1.18))))
        row.extend(side(j,-1) for j in reversed(range(len(LAYERS))))
        row.append((V(x-.048*lo,lo+U(-.27,-.11),shift),rgb('5d5948')))
        if i:
            for j in range(len(row)):
                panel(m,last[j-1],row[j-1],row[j],last[j])
        else:first=row
        last=row
    for sign,edge in ((-1,first),(1,last)):
        center=V(*(sum(pt[dim] for pt,_ in edge)/len(edge) for dim in range(3)))
        for j in range(len(edge)):
            a,b=edge[j],edge[j+sign if j+sign<len(edge) else 0]
            m.triv(center,b[0],a[0],rgb('8e795c'),b[1],a[1])
    # Free-standing battered faces leave a clear tunnel. Scale the whole
    # arch rather than adjusting the tunnel aperture in world space.
    for x,z,w,h in ((-7.54,1.57,2.51,11.24),(5.78,1.89,2.26,8.36),
                    (8.19,-.87,2.62,6.13)):
        limestone(m,rng,V(x,-2,z),w,2.35,h,12,dip=-.11,tilt=-.063,lush=.72,rock=1.01)
    return weather(m,1990,seed,-.43,.92,.96)


def highpoint(mesh,x,z):
    """World-free barycentric hit on the upper surface for rooftop planting."""
    p=np.asarray(mesh.p).reshape(-1,3,3)
    a,b,c=p.transpose(1,0,2)
    dx,dz=(b-a)[:,[0,2]].T
    ux,uz=(c-a)[:,[0,2]].T
    det=dx*uz-dz*ux
    det[abs(det)<1e-9]=np.nan
    u=((x-a[:,0])*uz-(z-a[:,2])*ux)/det
    v=((z-a[:,2])*dx-(x-a[:,0])*dz)/det
    take=(u>=0)&(v>=0)&(u+v<=1)
    if not take.any():return -200.
    h=a[:,1]+u*(b[:,1]-a[:,1])+v*(c[:,1]-a[:,1])
    return float(h[take].max())


HILLS={'thymeHill':111,'lanternHill':90,'quarryHill':7}


@lru_cache(maxsize=2)
def lip(i):return cornice((618,681)[i])


def build():
    parts={key:terrace(seed) for key,seed in HILLS.items()}
    parts.update(juniper=juniper(),brow=lip(0),scarp=lip(1),needle=buttress(433,True),
                 fang=buttress(116),breach=sea_arch(313),hollow=sea_arch(144,True),
                 oysterBank=bank(),wardShield=curtain(False),wardShelter=curtain(True),
                 washrock=skerry(18),reef=skerry(413,False),
                 wrack=foam(888,3.22,2.24),surge=foam(510,5.77,4.98))
    return parts


def plant(add,group):
    """Hand-seat the marine geology around the two sets of vault windows."""
    rng=Random(543)
    U=rng.uniform
    number={}
    ledges={
        ('Ward abutment',0):((.56,.94,.74),(-.31,.95,.41)),
        ('Ward abutment',1):((-1.32,-.45,.7),(-1.89,.19,.46),(.26,.74,.35)),
        ('Pillars of the sound',0):((-2.32,-.67,.47),(-2.19,.61,.27)),
        ('South arch',0):((3.26,1.07,.47),(4.09,.92,.39)),
        ('The old salt road',0):((.71,.58,.51),)
    }

    def outcrop(key,title,x,z,yaw,s,water=True):
        add(key,title,(x,-3,z),yaw,s)
        dx,dy,dz=s
        if water:
            if key=='needle':dx*=.79;dz*=.81
            add('wrack' if key in ('washrock','reef') else 'surge',
                title+' · tide',(x,-3,z),yaw,(dx,1,dz),'sky')
        # A little lentisk where rain catches in the fracture. Root the
        # sprays on actual exposed triangles, including the sheared crown.
        ordinal=number.get(title,0)
        number[title]=ordinal+1
        sprouts=ledges.get((title,ordinal))
        if sprouts:
            if key=='needle':rock=buttress(433,True)
            elif key=='fang':rock=buttress(116)
            elif key=='breach':rock=sea_arch(313)
            else:rock=sea_arch(144,True)
            theta=yaw*pi/180.
            for u,v,k in sprouts:
                h=highpoint(rock,u,v)
                if h<.8:raise ValueError(('Drowned root',key,u,v))
                a,b=u*s[0],v*s[2]
                seat=(x+a*cos(theta)+b*sin(theta),h*s[1]-3.12,z+b*cos(theta)-a*sin(theta))
                add('myrtle','Lentisk above the tidemark',seat,yaw+74*u,(k*1.12,k*.43,k*.85),'foliage')

    group('Coast   /   The fault')
    # Face inward. Pivots sit on the seaward parapets. Rise is irregular
    # across the ridge, while window centres remain clear in both directions.
    shelves=(
        (-1,  2.03,32.12,7.43, .83,1.19,1.13),
        (-1, 11.66,32.09,7.43, .91,.59,1.05),
        (-1, 20.87,32.44,7.43, .85,1.04,1.08),
        (-1, 29.40,32.04,7.43, .82,1.16,1.07),
        (1,-14.65,-50.82,7.32, .94,.77,1.21),
        (1, -5.18,-51.38,7.32, .88,.92,1.23),
        (1,  4.66,-51.02,7.32, .91,.45,1.46),
        (1, 14.19,-51.26,7.32, .94,.77,1.10),
        (1, 23.67,-50.75,7.32, .95,.54,1.13),
        (1, 33.18,-50.78,7.32, .92,1.22,1.17))
    for i,(side,x,z,y,sx,sy,sz) in enumerate(shelves):
        yaw=180 if side<0 else 0
        key=('brow','scarp')[i%2]
        add(key,'Crown of the south ward' if side<0 else 'Above the long ward',
            (x,y,z),yaw,(sx,sy,sz))

    # In the lee of the rim, trees send their roots through two adjacent
    # blocks. Intersect every overlapping block before seating a plant.
    def seat(x,z,south=True):
        above=[]
        for i,(side,px,pz,py,sx,sy,sz) in enumerate(shelves):
            u=(x-px)*side/sx
            if (south and side>0) or abs(u)>8.:continue
            h=highpoint(lip(i%2),u,(z-pz)*side/sz)
            if h>0:above.append(py+h*sy)
        if not above:raise ValueError(('Tree misses its rock',x,z))
        return max(above)

    def ledge(x,y):
        # Frontmost surface hit from the court, normal to the ward. The
        # stems extend slightly into the rock to keep the contact point.
        z=100.
        for i,(_,px,pz,py,sx,sy,sz) in enumerate(shelves[:4]):
            u=(px-x)/sx
            if abs(u)>8.:continue
            v=(y-py)/sy
            p=np.asarray(lip(i%2).p).reshape(-1,3,3)
            a,b,c=p.transpose(1,0,2)
            dx,dy=(b-a)[:,[0,1]].T
            wx,wy=(c-a)[:,[0,1]].T
            det=dx*wy-dy*wx
            det[abs(det)<1.e-9]=np.nan
            r=((u-a[:,0])*wy-(v-a[:,1])*wx)/det
            t=((v-a[:,1])*dx-(u-a[:,0])*dy)/det
            take=(r>=0)&(t>=0)&(r+t<=1)
            if take.any():
                h=a[:,2]+r*(b[:,2]-a[:,2])+t*(c[:,2]-a[:,2])
                z=min(z,pz-sz*float(h[take].max()))
        if z==100.:raise ValueError(('Ledge misses rock',x,y))
        return z

    for key,x,z,size in (
        ('pinet',.41,36.14,.73), ('pinet',1.54,36.26,.43),
        ('juniper',5.24,35.26,1.14), ('myrtle',6.98,35.47,.71),
        ('myrtle',9.26,33.84,.51), ('juniper',15.36,34.32,1.09),
        ('myrtle',17.52,35.22,.55), ('pinet',23.46,35.42,.62),
        ('myrtle',26.83,35.72,.51), ('pinet',31.13,34.04,.61),
        ('pinet',32.11,34.56,.92), ('pinet',-2.88,-53.26,.69),
        ('myrtle',29.46,-54.08,1.12)):
        y=seat(x,z,z>0)
        add(key,'The headland wind',(x,y-.14,z),
            U(92,141) if key=='juniper' else U(-80,60),size,'foliage')

    # Small shrubs on damp shelves, clustered beneath the more exposed
    # trees. The canopy follows the ledge and appears sparse at its edges.
    for x,y,k in ((2.63,9.17,.43),(3.31,9.38,.29),(5.02,11.22,.38),
                  (5.69,11.28,.35),(9.35,8.69,.29),(10.12,8.61,.47),
                  (13.77,9.03,.62),(14.59,9.11,.33),(17.16,8.81,.37),
                  (18.04,8.93,.33),(20.87,9.46,.63),(21.44,9.57,.46),
                  (23.52,11.31,.41),(25.27,9.18,.37),(26.99,9.38,.21),
                  (27.67,9.43,.31),(28.51,11.06,.39),(29.12,11.14,.25)):
        add('myrtle','Mastic in the cleft',(x,y,ledge(x,y)+.07),
            U(-35,51),(k*1.14,k*U(.49,.73),k),'foliage')

    # Near the end walls rock masks only the final service pier. Central
    # galleries stay in a sheltered cove between the larger shoulders.
    for key,x,z,yaw,s in (
        ('fang',36.34,31.94,161,(1.02,1.07,1.24)),
        ('needle',33.03,27.72,171,(.94,.84,1.09)),
        ('fang',-5.58,32.14,182,(1.05,1.1,1.22)),
        ('needle',-3.90,28.23,140,(.93,.62,1.17)),
        ('fang',-20.72,-49.42,14,(.99,1.26,.91)),
        ('needle',-18.20,-44.9,-9,(.89,.61,1.01)),
        ('fang',41.24,-49.72,-15,(1.04,.95,1.16)),
        ('needle',37.87,-46.44,-3,(.83,.70,1.10))):
        outcrop(key,'Ward abutment',x,z,yaw,s)
    for x,y,w,h in ((4.29,10.84,1.66,1.64),(11.19,9.52,1.37,1.01),
                    (21.26,9.81,1.79,1.48),(27.84,10.74,1.82,1.82)):
        add('caper','Caper on the parapet',(x,y,ledge(x,y)+.04),180,(w,h,1.38),'foliage')

    group('Coast   /   Stacks and sea arches')
    for i,(x,z,r,s) in enumerate(((42.13,18.62,211,(1.01,1.06,.91)),
                                 (-35.81,-23.6,61,(.89,1.09,.86)))):
        outcrop('breach' if not i else 'hollow','South arch' if not i else 'The old salt road',x,z,r,s,False)
        rock=sea_arch(144,True) if i else sea_arch(313)
        theta=r*pi/180.
        for u,v,scale,wind in ([(2.4,.15,1.16,56),(-4.2,.31,.66,48)] if i else
                               [(-4.41,.1,1.39,28),(-2.91,.38,.72,12)]):
            h=highpoint(rock,u,v)
            assert h>4
            dx,dy,dz=u*s[0],h*s[1],v*s[2]
            tree=(x+dx*cos(theta)+dz*sin(theta),dy-3.09,z+dz*cos(theta)-dx*sin(theta))
            add('juniper','Leeward juniper',tree,r+wind,scale,'foliage')
    for key,x,z,yaw,s in (
        ('needle',36.81,1.93,156,(.73,.47,.74)),
        ('needle',50.30,7.34,194,(.93,.96,1.09)),
        ('fang',-26.41,23.8,118,(.95,.85,.76)),
        ('needle',-33.06,25.18,163,(.79,1.19,1.14)),
        ('needle',-42.39,-31.46,76,(.91,1.03,1.11)),
        ('fang',41.87,-36.92,27,(1.38,1.13,1.16)),
        ('needle',34.39,-32.52,22,(.99,.91,.92))):
        outcrop(key,'Pillars of the sound',x,z,yaw,s,water=abs(x)<40)
    group('Coast   /   Intertidal')
    for i,(x,z,yaw,s) in enumerate((
        (27.63,11.56,213,(.94,.73,.83)),
        (28.83,6.97,144,(.63,.53,.79)),
        (35.93,19.82,91,(1.16,.89,1.24)),
        (24.56,25.75,22,(1.04,.49,1.08)),
        (-1.41,23.86,94,(1.53,.71,1.09)),
        (11.81,14.26,-12,(.71,.51,.69)),
        (9.9,16.03,7,(.63,.35,.53)),
        (27.35,-3.49,195,(.59,.52,.64)),
        (-15.82,10.55,45,(1.04,.73,.79)),
        (-19.86,12.71,37,(1.38,.97,1.26)),
        (-19.72,-29.73,63,(1.01,1.14,.87)),
        (-23.83,-22.91,-9,(.89,.55,.76)),
        (-18.57,-18.78,35,(.66,.48,.63)),
        (-25.16,-13.67,64,(.77,.53,.64)),
        (22.68,-30.97,-18,(1.11,.91,.82)),
        (30.44,-27.66,13,(.85,.75,1.18)))):
        outcrop('reef' if i in (2,8,9,10,14) else 'washrock',
                'Limpet rock' if i%2 else 'Foam at the foot',x,z,yaw,s)


    group('Coast   /   The light well')
    add('oysterBank','The sea terrace',(-32,-3,-2.5),0,(.94,1.,.97))
    add('wardShield','Shoulder facing the baths',(-24.45,-3,-2.5),-90)
    add('wardShield','The low western spur',(-39.55,-3,-2.5),90,(1.04,.75,.83))
    add('wardShelter','Stone behind the glass',(-32,-3,-7.67))

    # The Roman extensions are built on a plinth of the same porous limestone.
    # Keep the strata below the walking surface and the aqueduct voids open.
    for title,x,z,angle,s in (
        ('Cistern sill',0,12.47,0,(.934,1.,.951)),
        ('Court sill',0,.06,0,(.77,1.,1.38)),
        ('Theatre footing',14.15,-12.53,0,(1.011,1.,1.81)),
        ('Night footing',10,-30,0,(.918,1.,1.374)),
        ('Channel floor',-2.53,-30,0,(.626,.97,.32))):
        add('oysterBank',title,(x,-3,z),angle,s)
