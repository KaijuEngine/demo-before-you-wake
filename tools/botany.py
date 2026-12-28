"""The breach, the sea stacks and Nikos' flower.

Coordinates in metres, +Y up, +Z towards the viewer. Every function makes one
independent, rooted Stage asset. No billboard or alpha cutout. Hex palette is
sRGB. Set the seed per plant for a reproducible new silhouette.
"""
from math import cos, sin, tau, sqrt, pi
from random import Random
from craft import Mesh
import numpy as np


class V(tuple):
    def __new__(cls, x, y, z):
        return tuple.__new__(cls, (x, y, z))

    def __add__(s, w):
        return V(s[0]+w[0], s[1]+w[1], s[2]+w[2])

    def __sub__(s, w):
        return V(s[0]-w[0], s[1]-w[1], s[2]-w[2])

    def __mul__(s, k):
        return V(s[0]*k, s[1]*k, s[2]*k)

    def cross(s, w):
        return V(s[1]*w[2]-s[2]*w[1], s[2]*w[0]-s[0]*w[2], s[0]*w[1]-s[1]*w[0])

    def unit(s):
        return s*(1/sqrt(sum(x*x for x in s)))


X, Y, Z = V(1,0,0), V(0,1,0), V(0,0,1)


def spoke(t):
    return V(cos(t),0,-sin(t))


def rgb(h):
    return V(*(b/255 for b in bytes.fromhex(h)))


def tint(c, k):
    return V(*(min(max(x*k,0.),1.) for x in c))


def mix(a,b,k):
    return a+(b-a)*k


def panel(m, a,b,c,d, two=False):
    """Quad corners consist of (vector, colour) pairs."""
    m.triv(a[0],b[0],c[0],a[1],b[1],c[1])
    m.triv(a[0],c[0],d[0],a[1],c[1],d[1])
    if two:
        m.triv(c[0],b[0],a[0],c[1],b[1],a[1])
        m.triv(d[0],c[0],a[0],d[1],c[1],a[1])


def feather(m,amount=.72,crease=.37):
    """Blend facet normals at shared positions, keeping silhouette ridges.

    Use the flat normal across explicit splits and sufficiently hard edges.
    Sorting by position rather than topology keeps this exporter-independent.
    """
    points=np.asarray(m.p,dtype=np.float32)
    a,b,c=points.reshape(-1,3,3).transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    normals/=np.maximum(1e-12,np.linalg.norm(normals,axis=-1,keepdims=True))
    order=np.lexsort(points.T)
    positions=points[order]
    faces=normals[order//3]
    filtered=faces.copy()
    for offset in range(1,len(faces)):
        tied=np.flatnonzero((positions[offset:]==positions[:-offset]).all(axis=1))
        if not tied.size:
            break
        across=tied+offset
        weight=(faces[tied]*faces[across]).sum(axis=1,keepdims=True)
        weight=np.clip((weight-crease)*4.,0.,1.)
        filtered[tied]+=weight*faces[across]
        filtered[across]+=weight*faces[tied]
    def normalize(rows):
        return rows/np.maximum(1e-12,np.linalg.norm(rows,axis=-1,keepdims=True))
    m.normals=np.empty_like(filtered)
    m.normals[order]=normalize(faces*(1-amount)+normalize(filtered)*amount)
    return m


def bough(m,rng,p,radii,col,n=7,ridge=.15,cap=True):
    """Parallel transport of the fluted cambium around each bend."""
    U=rng.uniform
    axis=(p[1]-p[0]).unit()
    u=axis.cross(X if abs(axis[0])<.85 else Z).unit()
    bark=[(U(-1,1), U(-.35,.35)) for i in range(n)]
    for j,(pt,radius) in enumerate(zip(p,radii,strict=True)):
        tangent=(p[min(j+1,len(p)-1)]-p[max(j-1,0)]).unit()
        v=tangent.cross(u).unit()
        u=v.cross(tangent)
        ring=[]
        for i,(k,twist) in enumerate(bark):
            t=tau*(i+twist+j*ridge*.72)/n
            d=cos(t)*(1+ridge*(k+U(-.35,.35)))
            h=sin(t)*(1+ridge*(k+U(-.35,.35)))
            color=tint(col,U(.88,1.12)*(1+ridge*k*1.75))
            ring.append((pt+(u*d+v*h)*radius,color))
        if j>0:
            for i in range(n):
                panel(m,prev[i-1],prev[i],ring[i],ring[i-1])
        prev=ring
    if cap:
        for i in range(n):
            m.triv(pt,ring[i-1][0],ring[i][0],col,ring[i-1][1],ring[i][1])


def needles(m,rng,origin,r,angle,shade):
    """A flattened twig crown with offset tufts and projecting sprays."""
    U=rng.uniform
    u=spoke(angle)
    v=Y.cross(u)
    foot=rgb('234236')*shade
    mid=rgb('43663c')*shade
    tip=rgb('90a050')*shade
    n=9
    prev=[]
    for j,(reach,rise) in enumerate(((.63,-.26),(1.,-.03),(.76,.26),(.32,.44))):
        ring=[]
        for i in range(n):
            a=tau*(i+.34*j+U(-.24,.24))/n
            h=rise+U(-.098,.098)
            along=u*(1.08*cos(a)) + v*(.91*sin(a))
            p=origin+(along*(reach*U(.77,1.20))+Y*h)*r
            c=mix(foot,mid,(h+.36)*2.75) if h<0 else mix(mid,tip,h*1.85)
            c=tint(c,U(.74,1.12))
            ring.append((p,c))
            if j in (1,2,3):
                length=U(.13,.31)
                aim=(along*(1.35-.29*j)+Y*U(.2,.64))*r*length
                blade=Y.cross(along)*(r*U(.067,.14))
                t=p+aim
                low=p-aim*.44
                bright=tint(c,U(1.15,1.46))
                # Razor edges against the sky and a deep keel under each spray.
                a1,a2=low+blade,low-blade
                keel=p-Y*r*.09-along*r*.06
                m.triv(a1,a2,t,c,c,bright)
                m.triv(a2,keel,t,c,foot,bright)
                m.triv(keel,a1,t,foot,c,bright)
            if j in (0,1,2):
                # Paired, folded needles brighten the lower shadow line.
                lean=along+Y*(.83*j-.72)
                width=Y.cross(along)*(.064*r)
                anchor=p-lean*(.036*r)
                outer=p+lean*(r*(.16+.06*sin(6*a)))+width
                pale=tint(c,1.24)
                saddle=mix(anchor,outer,.58)+Y*(.035*r)
                m.triv(anchor-width,anchor+width,saddle,c,c,pale)
                m.triv(anchor-width,saddle,outer,c,pale,pale)
                m.triv(anchor+width,outer,saddle,c,pale,c)
                # A sun-bronzed thread on exposed growth. The interior stays
                # darker so the grove reads as layered sprays at a distance.
                if (i+j)%2:
                    rim=mix(c,rgb('cead61'),.27)
                    m.triv(anchor-width*.4,anchor-width*.67,mix(outer,p,.07),c,c,rim)
        for i in range(n):
            if not j:
                m.triv(origin-Y*r*.38,ring[i][0],ring[i-1][0],foot,ring[i][1],ring[i-1][1])
            else:
                panel(m,prev[i-1],prev[i],ring[i],ring[i-1])
            if j==3:
                m.triv(origin+Y*r*.51,ring[i-1][0],ring[i][0],tip,ring[i-1][1],ring[i][1])
        prev=ring


def pine(seed=1703):
    # Pinus pinea. West wind, broken leader, three surviving scaffolds.
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    bark=rgb('705144')
    basal=[V(.04,-.38,0), V(.02,.08,0), V(-.05,.63,.03), V(.15,1.67,-.1),
           V(.25,2.4,-.16), V(.12,3.22,.07), V(.24,3.85,.05), V(.49,4.38,-.16)]
    bough(m,rng,basal,[.82,.69,.5,.44,.41,.38,.35,.31],bark,31,.19)
    for i in range(9):
        d=spoke(tau*i/9)
        bough(m,rng,[basal[2]+d*.14, d*.55+Y*.11, d*.89+Y*.025,
                     d*U(1.15,1.89)-Y*.22],[.18,.25,.14,.045],bark,8,.28)
    # The trunk has scales of jasper and dark fissures.
    for j in range(1,7):
        for i in range(21):
            t=tau*(i+.2*j)/21
            d=spoke(t)
            u=Y.cross(d)
            r0,r1=[.69,.5,.44,.41,.38,.35,.31][j-1:j+1]
            p=mix(basal[j],basal[j+1],.36)+d*(r0*.64+r1*.36)*U(.94,1.10)
            cut=(basal[j+1]-basal[j])*.33 + u*.04
            w=.19*r0
            c=tint(rgb('915844'),U(.76,1.23))
            m.triv(p-cut,p+u*w,p+cut,bark,c,c)
            m.triv(p-cut,p+cut,p-u*w,bark,c,bark)
    forks=[([basal[5],V(-.48,4.1,.44),V(-1.2,4.65,.43),V(-1.52,5.3,.49),
             V(-1.6,6.43,.74)], [.29,.26,.22,.185,.139]),
           ([basal[6],basal[7],V(1.29,4.87,-.37),V(2.18,5.21,-.3),
             V(2.89,6.26,-.3)], [.32,.31,.25,.20,.148]),
           ([basal[7],V(.51,5.43,-.47),V(.57,6.19,-.22),V(.29,6.84,-.48),
             V(.45,7.67,-.54)], [.265,.25,.205,.17,.12])]
    # Dead pin branches below the green line.
    for i in range(9):
        d=spoke(i*2.4)
        p=basal[rng.randrange(3,7)]
        v=p+d*U(.45,.84)+Y*.24
        end=v+d*U(.09,.72)+Y*U(-.1,.65)
        bough(m,rng,[p,v,end],[.129,.073,.025],bark,7,.18)
        if i%2==0:
            bough(m,rng,[v,v+(d+Y.cross(d))*.36+Y*.25],[.052,.018],bark,5)
    for f,(path,radii) in enumerate(forks):
        bough(m,rng,path,radii,bark,15,.23)
        for i in range(6):
            angle=(pi if f==0 else 0) + ((i-2.5)*.62 if f!=2 else i*tau/6)
            d=spoke(angle+U(-.15,.15))
            side=Y.cross(d)
            start=path[2+i%3]
            h=U(7.48,8.31) if f!=2 else U(8.83,9.32)
            reach=U(2.43,3.75) if f!=2 else U(1.15,2.10)
            end=path[-1]+d*reach+Y*(h-path[-1][1])
            bend=mix(start,end,.32)+side*U(-.54,.54)-Y*.19
            pivot=mix(start,end,.69)+side*U(-.31,.31)+Y*U(-.25,.28)
            bough(m,rng,[start,bend,pivot,end],[.131,.106,.066,.021],bark,7)
            for sign in (-1,1):
                tip=pivot+side*(sign*U(.72,1.43))+Y*U(.35,.95)
                elbow=mix(bend,tip,.53)+d*.29
                bough(m,rng,[bend,elbow,tip],[.078,.055,.016],bark,5)
                for k in range(2):
                    pt=tip+side*(k-.5)*.58+d*U(-.28,.29)+Y*k*.24
                    needles(m,rng,pt,U(.65,1.14),angle,U(.64,1.03))
            for k in range(3):
                pt=end+side*(k-1)*.69+d*U(-.13,.71)+Y*U(-.23,.34)
                needles(m,rng,pt,U(.77,1.22),angle,U(.77,1.14))
    return feather(m,.87,.16)


def poppy(seed=42):
    """Four crimped petals on an arched stem, black basal macules, pollen ring."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    green=rgb('78803c')
    heart=V(.019,.253,.034)
    stem=[V(0,-.003,0), V(.007,.051,-.007), V(.016,.081,-.005), V(.026,.129,-.003),
          V(.02,.17,.002), V(.014,.211,.01), V(.014,.233,.019), heart]
    bough(m,rng,stem,[.0037,.0035,.0032,.003,.0028,.0026,.00245,.0026],green,8,.09)
    # Pinnately lobed bracts.
    for i,p in enumerate(stem[1:4]):
        d=spoke(2.47*i)
        side=Y.cross(d)
        for j in range(8):
            f=j/8
            a=p+(Y*(.06-.02*f)+d*.048)*f
            b=p+(Y*(.06-.02*(f+.125))+d*.048)*(f+.125)
            for sign in (-1,1):
                w=.011*sin(pi*(f+.08))*(1.35 if j%2==0 else .72)
                tip=b+side*(w*sign)+Y*.004+d*.009
                m.triv(a,b,tip,green,rgb('3d632f'),rgb('9b993d'))
    axis=V(.12,.73,.67).unit()
    u=axis.cross(Z).unit()
    v=axis.cross(u)
    def radial(t):
        return u*cos(t)+v*sin(t)
    for i in range(4):
        offset=i*pi/2+.23
        height=.05 if i%2 else .037
        hot=rgb('ff2416') if i%2 else rgb('e5150a')
        for j in range(11):
            f=j/10
            row=[]
            for k in range(28):
                w=k/13.5-1
                t=offset+w*(1.03+.11*sin(f*pi))
                fold=.0027*sin(t*15+f)+.0016*cos(t*27+f*4)
                rim=f*(1-.18*w*w+.047*sin(t*6)+U(-.026,.026)*f*f)
                rad=.002+(.060+.005*(i%2))*rim**.75
                z=.003+height*rim**1.6+fold*f+.011*f*w*w
                a=heart+radial(t)*(rad+fold*f)+axis*z
                if j==0 or (j==1 and abs(w)<.52):
                    c=rgb('290e21')
                elif j<4:
                    c=rgb('aa0513')
                elif j==10:
                    c=rgb('ff4826')
                else:
                    c=hot
                row.append((a,tint(c,U(.89,1.14))))
            if j:
                for k in range(1,len(row)):
                    panel(m,last[k-1],row[k-1],row[k],last[k])
            last=row
    # Star of the stigma and the anthers. A dark centre reads against white stone.
    ink=rgb('240f21')
    bough(m,rng,[heart,heart+axis*.014,heart+axis*.019],[.003,.006,.005],rgb('918e34'),10,.12)
    for i in range(10):
        t=i*tau/10
        tip=heart+axis*.0191
        m.tri(tip,tip+radial(t)*.005,tip+radial(t+.28)*.005,ink)
    for i in range(25):
        t=i*tau/25
        a=heart+axis*.004+radial(t)*.005
        b=heart+axis*U(.012,.018)+radial(t)*U(.0096,.014)
        w=radial(t+pi*.5)*.0013
        panel(m,(a-w*.34,ink),(a+w*.34,ink),(b+w,ink),(b-w,ink))
        panel(m,(b-w,ink),(b+w,ink),(b+w+axis*.002,rgb('f4a338')),(b-w+axis*.002,rgb('f4a338')))
    return feather(m,.88,.63)


def limestone(m,rng,origin,span,depth,height,lean,n,phase):
    """Tilted limestone beds, discontinuous stylolites, undercut water line."""
    U=rng.uniform
    dip=U(-.19,.15)
    face=[U(.76,1.11) for _ in range(n)]
    kinks=[U(-.28,.28) for _ in range(n)]
    cap=[U(.88,1.03) for _ in range(n)]
    wet=rgb('4f635c')
    sequence=[(0,1.,wet),(.13,1.04,rgb('7b8b80')),(.18,.92,rgb('93a399')),
              (.23,1.04,rgb('c0bfa6')),(.29,1.02,rgb('b3957b')),
              (.32,.96,rgb('998270')),(.345,1.02,rgb('c1b399')),
              (.49,.94,rgb('d1c4ac')),(.505,.92,rgb('887361')),
              (.52,.96,rgb('dcc6ad')),(.66,.91,rgb('e2d2b6')),(.71,.86,rgb('967761')),
              (.73,.91,rgb('d3b48b')),(.83,.88,rgb('c4af92')),(.84,.84,rgb('998974')),
              (.85,.86,rgb('ae9f83')),(.91,.82,rgb('cab89e')),
              (.99,.65,rgb('dfd8ba')),(1.,.37,rgb('898055'))]
    for j,(h,s,c) in enumerate(sequence):
        ring=[]
        for i in range(n):
            theta=(tau/n)*(i+kinks[i]) + phase + U(-.034,.034)
            r=s*face[i]*U(.96,1.05)
            x=span*r*cos(theta)*.5
            z=-depth*r*sin(theta)*.5
            y=height*h*(1+(cap[i]-1)*h)+x*dip+height*U(-.015,.015)
            p=origin+V(x+h*lean,y,z)
            ring.append((p,tint(c,U(.92,1.08)*face[i])))
        for i in range(n):
            if j:
                panel(m,last[i-1],last[i],ring[i],ring[i-1])
            if j==len(sequence)-1:
                m.triv(origin+V(lean,height,0),ring[i-1][0],ring[i][0],rgb('818449'),ring[i-1][1],ring[i][1])
        last=ring


def cliff(seed=103):
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    limestone(m,rng,V(-2,-.6,-1),25,18,20,-3.2,29,.2)
    limestone(m,rng,V(7,-1,-1),16,15,14,.85,21,0)
    for i in range(12):
        t=(i+.25)*tau/12
        p=V(11.2*cos(t),-1.3,-6*sin(t))
        h=U(7,18.8)*(1-.39*max(cos(t),0))
        limestone(m,rng,p,U(5.2,7.4),U(4.1,6.8),h,U(-2.2,.6),10,t)
    return feather(m,.87,.54)


def build():
    return {'pine':pine(), 'poppy':poppy(), 'cliff':cliff()}
