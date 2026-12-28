"""Masonry atelier for Before You Wake. Units are metres, +Y is up.

Edit the profile dimensions and colour swatches here, then rebuild via the
project mesh exporter. Local RNGs keep one asset's wear independent of others.
"""
from math import cos, sin, pi, tau
from random import Random
import numpy as np
from craft import Mesh


def mix(a, b, t):
    def rgb(c):
        return tuple(x / 255 for x in bytes.fromhex(c.lstrip('#'))) if isinstance(c, str) else c
    return tuple(x + (y - x)*t for x, y in zip(rgb(a), rgb(b)))


def value(c, s):
    return tuple(min(1., max(0.,v)) for v in mix('#000000', c, s))


# Travertine, veined Hymettian marble, calcite, basalt, copper oxide, ochre and tile.
T = '#d9c4a5'
M = '#e6d8be'
B = '#807565'
C = '#eedbb7'
D = '#294149'
V = '#358481'
Y = '#d69f57'
R = '#b45939'


def join(m, a, b, col):
    """Join two matching edge loops, changing colour per facet if requested."""
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.quad(a[i], b[i], b[j], a[j], col(i) if callable(col) else col)


def square(x, y, z, w, d):
    return [(x-w,y,z-d), (x+w,y,z-d), (x+w,y,z+d), (x-w,y,z+d)]


def cornice(m, x, z, profile):
    # Each line gives height, half width and half depth, then colour up to next line.
    last = None
    for y, w, d, col in profile:
        pts = square(x, y, z, w, d)
        if last is None:
            m.quad(*pts, col)
        else:
            join(m, last, pts, colour)
        last, colour = pts, col
    m.quad(*reversed(last), colour)


def lathe(m, n, profile, rng):
    last = None
    for y, r, col in profile:
        pts = [(r*cos(tau*i/n), y, r*sin(tau*i/n)) for i in range(n)]
        if last:
            join(m, last, pts, lambda _: value(colour, rng.uniform(.95, 1.04)))
        last, colour = pts, col


def smooth_carving(m):
    """Blend rounded work with a crease limit, leaving the fillet arrises sharp."""
    points=np.asarray(m.p).reshape(-1,3,3)
    N=np.cross(points[:,1]-points[:,0], points[:,2]-points[:,0])
    N/=np.linalg.norm(N,axis=1,keepdims=True)
    # Group exact shared vertices. Material breaks and UV seams can have the
    # same normal without welding the vertices in the exported triangles.
    incident={}
    for i,p in enumerate(m.p):
        incident.setdefault(tuple(p),[]).append(i)
    m.normals=np.repeat(N,3,axis=0)
    for ids in incident.values():
        if len(ids)<2:
            continue
        block=m.normals[ids]
        blend=(block@block.T > cos(39*pi/180)) @ block
        m.normals[ids] = blend / np.linalg.norm(blend,axis=1,keepdims=True)


# Thera pumice, the damp seams beneath the spring, and exposed bedrock.
PUTTY = '#6e6053'
LIME = '#dcd0aa'
SALT = '#e2dfbe'
MOSS = '#617255'
RUSK = '#af7954'


def ragged_edge(a, b, rng, wear, clipped):
    """Walk clockwise around a block as seen from below, bevel at selected corners.

    Return two corresponding edge loops. Variations are generated in world units,
    so increasing the stone length does not proportionally enlarge chip widths.
    """
    outer, lip = [], []
    for i,(dx,dy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        u=a*dx
        v=b*dy
        k=rng.uniform(.5,1.42)*wear
        if i in clipped:
            # One edge is sheared away to reveal a warm, freshly broken face.
            h=min(.30*a,k*rng.uniform(1.6,10.8))
            l=min(.34*b,k*rng.uniform(1.6,8.1))
            pts=[(u-dx*h,v),(u,v-dy*l)]
            if i%2==0:pts.reverse()
        else:
            pts=[(u,v)]
        for x,y in pts:
            outer.append((x,y))
            lip.append((x-dx*k,y-dy*k*rng.uniform(.83,1.14)))
    return outer,lip


def triangle_fan(m,pts,colours,centre,shade):
    for i in range(len(pts)):
        m.triv(pts[i-1],pts[i],centre,colours[i-1],colours[i],shade)


def course(m,outer,lip,project,col,rng,bevel=.025,base=.06,water=0):
    """Broken arrises, warm reveals and a darker mortar chase."""
    face,shades=[],[]
    moss=rng.randrange(len(outer))
    for i,(u,v) in enumerate(outer):
        j=(i+1)%len(outer)
        x,y=lip[i]
        a=project(x,y,0)
        b=project(*lip[j],0)
        p=project(u,v,-bevel)
        q=project(*outer[j],-bevel)
        tint=(water if i in (moss,(moss+1)%len(outer)) else 0)
        c=mix(col,MOSS,tint)
        m.triv(a,q,b,value(c,.97),value(c,.64),value(c,1.02))
        m.triv(a,p,q,value(c,1.03),value(c,.74),value(c,.66))
        if base>bevel:
            m.quad(p,project(u,v,-base),project(*outer[j],-base),q,value(c,.586))
        face.append(a)
        shades.append(value(c,rng.uniform(.80,1.045)))
    return face,shades


def vein(m,project,start,end,offset,width,rng,ink=PUTTY,steps=7,depth=.0018,branch=False):
    """Taper a limestone fault from its mouth to a hairline. XY face, +Z relief."""
    delta=np.subtract(end,start)
    normal=np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
    prev=None
    for i in range(steps+1):
        t=i/steps
        p=np.array(start)+t*delta+normal*offset*rng.uniform(-1,1)*sin(pi*t)**.56
        w=width*(1.11-t)*rng.uniform(.68,1.41)
        row=[project(*(p+normal*u),depth) for u in (-w,w)]
        if prev:
            m.quad(prev[0],row[0],row[1],prev[1],value(ink,rng.uniform(.79,1.10)))
        prev=row
        if branch and i==steps//2:
            vein(m,project,p,p+delta*.29+normal*.108,offset*.48,width*.57,rng,ink,4,depth+.00043)


def scallop(m,origin,u,v,scale,petals=9):
    """Sunken shell motif. u and v are tangent to its stone, u cross v faces out."""
    o=np.asarray(origin)
    x,y=np.asarray(u)*scale,np.asarray(v)*scale
    n=np.cross(u,v)*scale
    def p(a,r,z):
        return tuple(o+x*(cos(a)*r)+y*(sin(a)*r)+n*z)
    for i in range(petals):
        a,b,c=[tau*(i+j)/petals for j in (0,.5,1)]
        m.tri(p(a,.19,.12),p(a,.91,.058),p(b,1,.149),T)
        m.tri(p(a,.19,.12),p(b,1,.149),p(c,.19,.12),M)
        m.tri(p(c,.19,.12),p(b,1,.149),p(c,.91,.058),B)
        m.tri(p(0,0,.24),p(a,.19,.12),p(c,.19,.12),Y)
        m.quad(p(a,.91,.058),p(a,.91,-.01),p(b,1,-.01),p(b,1,.149),B)
        m.quad(p(b,1,.149),p(b,1,-.01),p(c,.91,-.01),p(c,.91,.058),T)


def column():
    m = Mesh()
    rng = Random(588)
    wet = '#748076'
    # Stack of mortared poros stone, water-worn square, torus and steep scotia.
    cornice(m, 0, 0, [
        (0,.507,.507,'#706d5b'), (.126,.507,.507,wet), (.157,.482,.482,T),
        (.187,.476,.476,M)])
    lathe(m, 36, [
        (.18,.436,wet), (.205,.458,'#8a8b75'), (.24,.464,'#c2bba2'),
        (.266,.451,C), (.279,.414,'#b79e82'), (.294,.40,B),
        (.324,.36,T), (.363,.376,M), (.388,.398,T), (.414,.395,M),
        (.443,.357,B), (.456,.348,'#b6a086')],rng)
    # Flutes fold into the shaft at either end. A pair of broken fillets
    # near hand height reveal fresh calcite. Wear is strongest along one side.
    n = 18 * 5
    grooves = (0,0,.024,.033,.024)
    breaks = {13: .027, 14:.019, 15:.045, 16:.053, 17:.016,
              76:.044, 77:.028, 78:.015, 64:.021, 65:.029}
    last = None
    drift = [rng.uniform(-1,1) for _ in range(n)]
    for y, r, flute, wear, rock in [
        (.435,.356,0,0,'#bbae91'), (.53,.359,.4,0,'#c2b89d'),
        (.62,.356,1,0,'#c4b395'), (.864,.355,1,.32,T), (1.14,.354,1,.1,T), (1.28,.354,1,1,M),
        (1.40,.353,1,.6,T), (1.58,.352,1,.04,M),
        (2.038,.351,1,.08,T), (2.059,.342,1,0,'#90785e'),
        (2.081,.35,1,.0,T), (3.79,.322,1,0,'#d5c4a6'), (4.31,.308,1,0,M),
        (4.43,.309,.53,0,T), (4.46,.31,0,0,T)
    ]:
        pts = []
        for i in range(n):
            theta = tau*(i//5 + (0,.14,.33,.57,.81)[i%5])/18
            radius = r - grooves[i%5]*flute - breaks.get(i,0)*wear
            radius += .0022*drift[i]
            pts.append((radius*cos(theta), y + drift[i]*.063*wear, radius*sin(theta)))
        tones = []
        for i in range(n):
            tone = 1 - (.0,.0,.09,.155,.09)[i%5]*flute
            tone += .07*drift[i] + .044*sin(y*9+i*1.3)
            tone *= .99-.072*max(0,sin(i*.65+y*.5))
            if y<1.2:
                tone *= .94+.046*sin(i*.65+y*2.56)
            col = value(rock,tone)
            if wear > .1 and breaks.get(i,0):
                col = value(C if wear < 1 else B,rng.uniform(.96,1.05))
            tones.append(col)
        if last:
            for i in range(n):
                j = (i+1)%n
                m.triv(last[i],pts[i],pts[j],shade[i],tones[i],tones[j])
                m.triv(last[i],pts[j],last[j],shade[i],tones[j],shade[j])
        last,shade = pts,tones
    # Three incised annulets and an echinus under the reused square cap.
    lathe(m, 36, [
        (4.44,.309,B), (4.46,.345,T), (4.493,.345,M), (4.51,.322,T),
        (4.602,.322,B), (4.615,.35,T), (4.641,.35,B), (4.65,.36,M),
        (4.679,.36,B), (4.69,.373,T), (4.714,.373,M), (4.75,.433,T),
        (4.8,.469,M), (4.848,.475,T)],rng)
    cornice(m, 0, 0, [
        (4.839,.475,.475,T), (4.867,.51,.51,M), (4.97,.51,.51,T), (5,.49,.49,M)])
    # Ovolo collar recessed beneath the abacus. The alternating lobes are
    # cut into an original shaft, with missing insets around impact sites.
    for i in range(32):
        if i in (3,4,9,23,27):
            continue
        a=tau*(i+.5)/32
        def bead(t,y,r):
            return (r*cos(a+t),y,r*sin(a+t))
        crown=bead(0,4.584,.357)
        foot=bead(0,4.519,.352)
        for side in (-1,1):
            left=bead(.075*side,4.565,.327)
            lower=bead(.055*side,4.536,.328)
            path=[bead(0,4.608,.323),left,lower,bead(0,4.508,.318)]
            pts=[crown,left,lower,foot]
            m.quad(*(pts[::-1] if side<0 else pts),value(M if side<0 else T,rng.uniform(.86,1.06)))
            for tip,u,v in [(crown,path[0],left),(foot,lower,path[-1])]:
                tri=[tip,u,v]
                m.tri(*(tri[::-1] if side<0 else tri),T)
        if i%5:
            m.tri(bead(.078,4.608,.329),bead(.114,4.608,.329),bead(.099,4.533,.334),D)
    # Fine horizontal carving on the square weathering course.
    for face in range(4):
        def pt(x,y,d):
            z=.5105+d
            for _ in range(face):
                x,z=-z,x
            return (x,y,z)
        for i in range(13):
            x=(i-6)*.076
            c=V if i%4 else Y
            if (i+face)%9:
                m.quad(pt(x-.031,4.918,0),pt(x,4.89,0),pt(x+.031,4.918,0),pt(x,4.945,0),
                       mix(c,T,rng.uniform(.15,.58)))
        vein(m,pt,(-.48,4.948),(-.21,4.894),.011,.004,rng,depth=.0009)
    smooth_carving(m)
    return m


def arch():
    """Voussoirs spring from the two capital axes, viewed along Z."""
    m = Mesh()
    rng = Random(170)
    # An odd number of stones places a keystone exactly at twelve.
    # Spandrels are backed on both sides and reach the square corners.
    cuts = [i*pi/21 for i in range(22)]
    cuts[5], cuts[16] = pi*.25, pi*.75
    for k, (low, high) in enumerate(zip(cuts,cuts[1:])):
        stone = value(rng.choice((T,T,M,'#c7b591','#c4ab8c')),rng.uniform(.895,1.038))
        key = (k==10)
        r0 = 1.965 if key else 2.0 + rng.uniform(-.005,.012)
        r1 = 2.43
        front = .42 if key else .387 + rng.uniform(-.009,.013)
        def wedge(z, bevel, lo=r0, hi=r1):
            a,b = low+bevel*.46, high-bevel*.46
            def pt(r,t):
                return (r*cos(t), r*sin(t), z)
            return [pt(lo+bevel,a), pt(hi-bevel,a), pt(hi-bevel,b), pt(lo+bevel,b)]
        # CCW on XY. Z is longitudinal so join rings from +Z towards -Z.
        base = wedge(front-.039,0)
        back = wedge(-front+.039,0)
        join(m,base,back,lambda j:[B,'#bea47c',B,value(stone,.9)][j])
        # Thin blue and red brick bands are easier to follow in perspective
        # when seen from directly below the arch opening.
        for edge in (-1,1):
            def reveal(t,z):
                return ((r0-.006)*cos(t),(r0-.006)*sin(t),z)
            u,v=edge*.271,edge*.32
            pts=[reveal(low+.002,u),reveal(low+.002,v),reveal(high-.002,v),reveal(high-.002,u)]
            m.quad(*(pts if edge>0 else pts[::-1]),mix(V if k%5 else R,T,.22))
        for sign in [-1,1]:
            def ring(z,bevel):
                q = wedge(sign*z,bevel)
                return q if sign==1 else q[::-1]
            face = ring(front,.023)
            # Recess the two washed-out joints at the springing line.
            tints=[value(stone,rng.uniform(.77,1.05)) for _ in face]
            m.triv(face[0],face[1],face[2],*tints[:3])
            m.triv(face[0],face[2],face[3],tints[0],tints[2],tints[3])
            if k in (2,7,12,18):
                angle=(low+high)/2
                def project(u,v,q):
                    r=2.18+v
                    return (r*cos(angle)-sign*u*sin(angle),r*sin(angle)+sign*u*cos(angle),sign*(front+q))
                vein(m,project,(-.059,.129),(.088,-.122),.026,.007,rng,PUTTY,7,.002)
            join(m,face,ring(front-.022,.008),value(stone,.91))
            join(m,ring(front-.022,.008),ring(front-.039,0),B)
            if key:
                # Slip-painted forked tail on the repaired keystone.
                def stamp(a,b,c,shade):
                    pts = [(sign*x,2.13+y,(front+.003)*sign) for x,y in [a,b,c]]
                    m.tri(*pts,shade)
                stamp((0,.077),(-.034,-.069),(.034,-.069),D)
                stamp((-.034,-.069),(-.062,-.121),(0,-.05),D)
                stamp((.034,-.069),(0,-.05),(.062,-.121),D)
                stamp((-.025,-.028),(0,.035),(-.119,.096),V)
                stamp((.025,-.028),(.119,.096),(0,.035),V)
            # Carved raised hood moulding along the outer archivolt.
            def mould(t,r,z):
                return (cos(t)*r,sin(t)*r,sign*z)
            last = None
            for r,z,col in [
                (2.315,front-.005,B), (2.335,front+.012,T),
                (2.378,front+.012,M), (2.4,front-.006,T)]:
                pair = [mould(low+.01,r,z),mould(high-.01,r,z)]
                if last:
                    pts = [last[0], pair[0], pair[1], last[1]]
                    m.quad(*(pts if sign==1 else pts[::-1]),col)
                last = pair
            # Limestone spandrels carry the load over the outer arch.
            def side(t):
                return 2.5/max(abs(cos(t)),sin(t))
            quad = [mould(low,r1,.349),mould(low,side(low),.349),
                    mould(high,side(high),.349),mould(high,r1,.349)]
            m.quad(*(quad if sign==1 else quad[::-1]),value(T,rng.uniform(.81,.93)))
            if sign==1:
                a,b=quad[1:3]
                m.quad(a,(a[0],a[1],-a[2]),(b[0],b[1],-b[2]),b,T)
    for x in [-2.035,2.035]:
        for side in (-1,1):
            o=(x,2.022,.349*side)
            u=(side,0,0)
            v=(0,1,0)
            # Concentric band sunk into the spandrel and a shell carved at its heart.
            for j in range(20):
                def p(a,r,h):
                    t=tau*a/20
                    return (x+side*r*cos(t),2.022+r*sin(t),side*(.349+h))
                m.quad(p(j,.293,.001),p(j,.374,.001),p(j+1,.374,.001),p(j+1,.293,.001),
                       value(D if j%5 else Y,rng.uniform(.9,1.18)))
                m.tri(p(j,.298,.004),p(j+.5,.362,.004),p(j+1,.298,.004),value(C,rng.uniform(.86,1.02)))
            scallop(m,o,u,v,.277,10)
    return m



def beamstone():
    m = Mesh()
    rng = Random(27)
    cornice(m, 0, 0, [
        (-.325,2.50,.425,M), (-.292,2.50,.451,T),
        (-.252,2.50,.451,B), (-.239,2.50,.434,'#cdc1aa'),
        (.017,2.50,.434,B), (.033,2.50,.462,T),
        (.068,2.50,.462,'#9e8b73'), (.175,2.50,.462,T),
        (.19,2.50,.519,B), (.213,2.50,.519,M),
        (.235,2.50,.562,T), (.29,2.50,.562,M), (.325,2.50,.57,M)])
    for sign in [-1,1]:
        for i in range(32):
            if i in (7,8,21):
                continue
            dep = rng.uniform(.081,.105)
            m.box(((i-15.5)*5/32,.133,sign*.479),(.091,.097,dep),value(M,rng.uniform(.92,1.02)))
        for i in (2,5,9,19,26):
            x=(i-15.5)*5/32
            def face(u,v,q):
                return (sign*(x+u),v,(.556+q)*sign)
            vein(m,face,(-.048,.276),(.052,.241),.009,.005,rng,PUTTY,6,.008)
        # Incised olive wreath flowing through a line of diamond metopes.
        def pt(x,y,depth=.438):
            return (x*sign,-.109+y,depth*sign)
        for i in range(10):
            x = i*.5-2.25
            edge=[pt(x-.122,0),pt(x,-.099),pt(x+.122,0),pt(x,.099)]
            inset=[pt(x-.076,0,.456),pt(x,-.066,.456),pt(x+.076,0,.456),pt(x,.066,.456)]
            m.quad(*inset,D)
            join(m,inset,edge,lambda i: value(V if i<2 else D,rng.uniform(.78,1.06)))
            # Two oblique leaves either side of the lozenge.
            for side in [-1,1]:
                for rise in [-1,1]:
                    a = x + side*.086
                    b = x + side*.238
                    leaf = [pt(a,0,.455),pt(a+.07*side,rise*.013),
                            pt(b,rise*.084),pt(a+.056*side,rise*.055)]
                    m.quad(*(leaf if side*rise==1 else leaf[::-1]),
                           value(V if rise==1 else R,rng.uniform(.77,1.02)))
            def gem(dx,dy):
                return ((x+dx)*sign,-.109+dy,.459*sign)
            m.quad(gem(-.032,0),gem(0,-.032),gem(.032,0),gem(0,.032),Y)
    return m


def triangulate(m,polygon,pts,colours):
    """Fan triangulation can invert an ear on a chipped inside corner."""
    ids=list(range(len(polygon)))
    def area(a,b,c):
        u,v,w=(polygon[z] for z in (a,b,c))
        return (v[0]-u[0])*(w[1]-u[1])-(w[0]-u[0])*(v[1]-u[1])
    while len(ids)>2:
        for i in range(len(ids)):
            a,b,c=ids[i-2],ids[i-1],ids[i]
            if area(a,b,c)<=0:continue
            if any(min(area(a,b,d),area(b,c,d),area(c,a,d))>=0 for d in ids if d not in (a,b,c)):
                continue
            m.triv(pts[a],pts[b],pts[c],colours[a],colours[b],colours[c])
            ids.remove(b)
            break
        else:
            raise ValueError('Overlapping fracture in paving')


def inset(outer,amount):
    """Move each arris along the angle bisector."""
    lip=[]
    for i,p in enumerate(outer):
        a=np.subtract(p,outer[i-1])
        b=np.subtract(outer[(i+1)%len(outer)],p)
        a=a/np.linalg.norm(a)
        b=b/np.linalg.norm(b)
        n=a+b
        factor=amount/(1+np.dot(a,b))
        lip.append((p[0]-n[1]*factor,p[1]+n[0]*factor))
    return lip


def slab(m,x,z,w,d,stone,rng,height=0,broken=False):
    """Chisel actual gaps between the halves of damaged slabs."""
    a,b=w/2-.004,d/2-.004
    turn=rng.randrange(4)
    def project(u,v,q):
        for _ in range(turn):
            u,v=-v,u
        return (x+u,height+q,z-v)
    if broken:
        # Cut at two neighbouring sides. A stone chip can settle lower than
        # its neighbour while the diagonal remains legible at walking height.
        p=(-a,b*rng.uniform(-.2,.47))
        q=(a*rng.uniform(-.36,.49),b)
        line=[p]
        for j in range(1,6):
            r=np.array(p)+(np.subtract(q,p)*(j/6))
            r+=rng.uniform(-.043,.043)*np.array([1.,-1.])
            line.append(tuple(r))
        line.append(q)
        for index,outer in enumerate([line+[(-a,b)], line[::-1]+[(-a,-b),(a,-b),(a,b)]]):
            lip=inset(outer,.008)

            step=-.012 if not index else 0
            def local(u,v,q):
                return project(u,v,q+step)
            c=value(stone,.88 if not index else 1.)
            face,shades=course(m,outer,lip,local,c,rng,.015,.081,.43)
            triangulate(m,lip,face,shades)
        vein(m,project,line[3],(.179,-.22),.038,.006,rng,branch=True)
        return
    outer,lip=ragged_edge(a,b,rng,.014,rng.sample(range(4),rng.choice([1,2,2,3])))
    face,shades=course(m,outer,lip,project,stone,rng,.023,.08,rng.uniform(.03,.32))
    triangle_fan(m,face,shades,project(a*.12,b*.15,0),value(stone,1.023))
    if rng.random()<.45:
        xx=rng.uniform(-.75,.65)*a
        vein(m,project,(xx,-b+.045),(.23*a,.34*b),.05,.0053,rng,branch=True)


def paving():
    m=Mesh()
    rng=Random(42)
    m.box((0,-.186,0),(5,.228,5),PUTTY)
    for i in range(-2,3):
        for j in range(-2,3):
            split=(i,j) in [(-2,-2),(-1,1),(2,-1)]
            col=rng.choice([T,M,T,'#cbb79a','#c2b9a3','#d5c9ad'])
            slab(m,i,j,1,1,value(col,rng.uniform(.92,1.04)),rng,rng.uniform(-.005,0),split)
    return m


def mosaic():
    """Copper and hematite fret fired into a four-part central paving surround."""
    m=Mesh()
    rng=Random(911)
    m.box((0,-.187,0),(5,.226,5),PUTTY)
    for i in range(-1,2):
        for j in range(-1,2):
            slab(m,i*1.35,j*1.35,1.35,1.35,value(M,rng.uniform(.88,1.01)),rng,-.005,
                 (i,j) in [(-1,0),(1,-1)])
    def quarter(x,z,r):
        for _ in range(r):
            x,z=-z,x
        return (x,z)
    for r in range(4):
        def pt(x,z,y):
            u,v=quarter(x,z,r)
            return (u,y,v)
        def panel(x,z,X,Z,y,c):
            m.quad(pt(x,z,y),pt(x,Z,y),pt(X,Z,y),pt(X,z,y),c)
        panel(-2.5,2.025,2.025,2.5,-.015,D)
        for j in range(10):
            l=-2.025+.405*j
            # A few tiles have shed their pale engobe.
            panel(l+.002,2.071,l+.403,2.454,-.008,
                  value('#e4cfaa',rng.uniform(.835,1.09)))
        panel(-2.451,2.071,-2.028,2.454,-.008,'#d1b08a')
        panel(-2.5,2.039,2.025,2.052,-.01,Y)
        panel(-2.5,2.472,2.025,2.485,-.01,Y)
        for radius,y,c in [(.19,-.006,R),(.13,-.004,D),(.072,-.001,Y)]:
            x,z=-2.2625,2.2625
            m.quad(pt(x-radius,z,y),pt(x,z+radius,y),pt(x+radius,z,y),pt(x,z-radius,y),c)
        for j in range(5):
            left=-2.025+.81*j
            def line(a,b,c,d):
                if (r,j)==(2,3): tone=R
                else: tone=mix(D,V,rng.uniform(0,.46))
                count=2 if c-a>6 or d-b>6 else 1
                for i in range(count):
                    lo,hi=(i/count,(i+1)/count) if c-a>d-b else (0,1)
                    u,v=(i/count,(i+1)/count) if c-a<=d-b else (0,1)
                    panel(left+(a+lo*(c-a))*.045+.001,2.081+(b+u*(d-b))*.045+.001,
                          left+(a+hi*(c-a))*.045-.001,2.081+(b+v*(d-b))*.045-.001,
                          -.003,value(tone,rng.uniform(.87,1.22)))
            for segment in [(0,0,11,1),(10,1,11,6),(5,5,10,6),(5,3,8,5),
                            (2,2,3,8),(3,7,14,8),(13,0,14,7),(14,0,18,1)]:
                line(*segment)
            if (r+j)%3==0:
                def project(u,v,h):
                    return pt(left+u,2.25-v,h-.003)
                vein(m,project,(.17,.179),(.382,-.174),.035,.009,rng,PUTTY,6,.0035)
        m.quad(pt(-2.50,2.50,-.085),pt(2.50,2.50,-.085),
               pt(2.50,2.50,-.015),pt(-2.50,2.50,-.015),T)
    return m


def coffer():
    m = Mesh()
    rng = Random(81)
    m.box((0,-.069,0),(5,.138,5),T)
    for i in range(4):
        for j in range(4):
            x,z=(i-1.5)*1.25,(j-1.5)*1.25
            last = None
            for h,a,col in [
                (-.42,.625,M), (-.42,.508,M), (-.402,.488,T), (-.32,.488,'#9e8b6d'),
                (-.307,.455,Y), (-.29,.455,M), (-.268,.41,'#aa996e'),
                (-.154,.399,'#6b7566')]:
                pts=square(x,h,z,a,a)
                if last:
                    join(m,pts,last,col)
                last=pts
            m.quad(*last,value(D,rng.uniform(.86,1.13)))
            # A recessed eight-pointed morning star on an azurite ground.
            def polar(a,r,y):
                return (x+cos(a)*r,y,z+sin(a)*r)
            for k in range(8):
                a=tau*k/8
                p=polar(a,.348,-.17)
                l=polar(a-pi/8,.095,-.184)
                u=polar(a+pi/8,.095,-.184)
                m.tri((x,-.225,z),l,p,C if k%2 else V)
                m.tri((x,-.225,z),p,u,Y if k%2 else '#295659')
                t=a+pi/8
                m.tri(polar(t-.091,.333,-.177),polar(t+.091,.333,-.177),
                      polar(t,.227,-.177),value(V if k%2 else Y,rng.uniform(.81,1.03)))
            for k in range(8):
                m.tri((x,-.265,z),polar(k*tau/8,.058,-.23),polar((k+1)*tau/8,.058,-.23),Y)
    return m



def wall(patched):
    m=Mesh()
    rng=Random(128 if patched else 57)
    m.box((0,0,0),(5,5,.715),PUTTY)
    def ashlar(x,y,w,h,col,sign,brick):
        z=rng.uniform(.383,.398) if not brick else rng.uniform(.378,.392)
        a=w/2-.006
        b=h/2-.005
        def project(u,v,q):
            return (sign*(x+u),y+v,(z+q)*sign)
        if brick:
            outer,lip=ragged_edge(a,b,rng,.0075,[])
            pts,tints=course(m,outer,lip,project,col,rng,.036,0)
            m.triv(pts[0],pts[1],pts[2],*tints[:3])
            m.triv(pts[0],pts[2],pts[3],tints[0],tints[2],tints[3])
            return
        cuts=rng.sample(range(4),rng.choice([0,1,1,2]))
        if rng.random()<.22:
            cuts=[0,1,2]
        outer,lip=ragged_edge(a,b,rng,.020,cuts)
        moisture=.61 if y<-.95 else rng.uniform(0,.31)
        pts,tints=course(m,outer,lip,project,col,rng,.044,0,moisture)
        centre=project(a*rng.uniform(-.41,.41),b*rng.uniform(-.47,.47),0)
        triangle_fan(m,pts,tints,centre,value(col,rng.uniform(.94,1.04)))
        if y>-2 and rng.random()<.27:
            # Small veins and deep diagonal stress fractures in exposed faces.
            xx=rng.uniform(-.54,.54)*a
            vein(m,project,(xx,b-.052),(-xx,-.143),.039,rng.uniform(.003,.009),rng,
                 PUTTY if rng.random()<.7 else LIME,steps=8,branch=True)
        if y<-2:
            # Calcium buildup crusts over moss along the high water mark.
            ts=[-.12+.048*cos(i*2.56+x)+rng.uniform(-.04,.04) for i in range(7)]
            for j,(u,v) in enumerate(zip(ts,ts[1:])):
                left=(a-.076)*(j/3-1)
                right=(a-.076)*((j+1)/3-1)
                colour=mix(col,MOSS,rng.uniform(.27,.78))
                m.triv(project(left,-.218,.002),project(right,-.218,.002),project(right,v,.002),
                       col,col,colour)
                m.triv(project(left,-.218,.002),project(right,v,.002),project(left,u,.002),
                       col,colour,colour)
                h=rng.uniform(.005,.021)
                m.quad(project(left,u,.003),project(right,v,.003),
                       project(right,v+h,.003),project(left,u+h*.7,.003),value(SALT,rng.uniform(.72,.99)))
    for i in range(8):
        y=-2.5+.625*i
        widths=([1.16,1.32,1.04,1.48] if i%2==0 else [.54,1.21,1.42,1.12,.71])
        x=-2.5
        for j,width in enumerate(widths):
            repaired=patched and (i,j) in {(2,2),(3,2),(3,3),(4,2),(4,3),(5,3)}
            if repaired:
                for row in range(5):
                    w=width/3
                    starts=([0,w,2*w,width] if row%2 else [0,w*.5,w*1.5,w*2.5,width])
                    for l,r in zip(starts,starts[1:]):
                        # A mixed salvage batch from the old municipal kiln.
                        swatch=rng.choice(['#973f30','#bc6c4f','#b47f5b','#c18c6b','#a55946'])
                        col=mix(swatch,LIME,.15 if rng.random()>.40 else .24)
                        for sign in [-1,1]:
                            ashlar(x+(l+r)/2,y+(row+.5)*.125,r-l,.125,col,sign,True)
            else:
                swatch=rng.choice([T,M,T,'#c2b299','#caba9c','#b6aa93'])
                if i==0: swatch='#84907e'
                if i==1: swatch='#a89b7c'
                for sign in [-1,1]:
                    ashlar(x+width/2,y+.3125,width,.625,value(swatch,rng.uniform(.91,1.035)),sign,False)
            x+=width
        # Course returns wrap exposed ends of walls, benches and seats.
        # Keep a continuous core to avoid light leaks at butt joints.
        for sign in [-1,1]:
            def reveal(w,h,r):
                return [(sign*(2.5+r),y+.3125+v,-sign*u)
                        for u,v in [(-w,-h),(w,-h),(w,h),(-w,h)]]
            a=reveal(.353,.307,-.001)
            b=reveal(.339,.298,.017)
            col=('#83917d','#aea488',M,T,'#c2b299',T,M,T)[i]
            join(m,b,a,lambda j:B if j==0 else col)
            m.quad(*b,col)
    return m


def basin():
    """Spring basin carved from twenty local blocks with a cobalt rope inlay.

    The separate water surface meets the inner wall at 36 cm. The bowl's floor
    below is intentionally opaque so the spring has depth when seen obliquely.
    """
    m=Mesh()
    rng=Random(837)
    count=100
    tones=[rng.uniform(.815,1.04) for _ in range(20)]
    chips={2:.038,3:.009,46:.017,49:.024,51:.016,78:.014,82:.035,83:.011,
           101:.025,105:.031,116:.026}
    def pos(a,r,y):
        return (r*cos(a),y,r*sin(a))
    last=None
    for r,h,k,col in [
        (1.595,0,0,B),(1.654,.027,0,MOSS),(1.672,.083,0,'#7f8468'),
        (1.655,.114,0,'#9f9e80'),(1.622,.143,0,PUTTY),(1.631,.166,0,T),
        (1.639,.314,0,'#c9b598'),(1.676,.33,0,M),(1.685,.359,.1,T),
        (1.663,.371,.1,B),(1.686,.393,.6,T),(1.70,.431,.82,M),
        (1.685,.466,1,T),(1.648,.5,.1,C),(1.611,.5,0,Y),
        (1.597,.498,0,D),(1.494,.498,0,D),(1.481,.5,0,Y),
        (1.44,.5,.05,M),(1.404,.473,.24,C),(1.40,.424,0,'#b9bd9a'),
        (1.40,.351,0,'#77a597'),(1.40,.194,0,V),(1.363,.113,0,'#467e70'),
        (1.175,.066,0,D),(.31,.066,0,'#305f5a'),(.27,.051,0,PUTTY)]:
        pts=[]
        for i in range(count):
            salt=chips.get(i,0)*k
            edge=.007 if i%5==0 else 0
            a=tau*i/count
            rad=r-salt*.67-(edge if r>=1.625 else 0)
            pts.append(pos(a,rad,h-salt*.4-(edge if h>.47 else 0)))
        if last:
            def tile(i):
                section=tones[i//5] if h<.49 and r>1.4 else 1
                return value(col,section*rng.uniform(.949,1.042))
            join(m,last,pts,tile)
        last=pts
    # Carved scallops on the apron. A fragment of the original two-colour
    # running braid has been patched with red ceramic near the inspection side.
    for i in range(20):
        a=tau*(i+.5)/20
        p=pos(a,1.633,.237)
        u=(sin(a),0,-cos(a))
        scallop(m,p,u,(0,1,0),.084,8)
    for strand in (0,pi):
        for i in range(280):
            if i in (105,106,118,243,269):continue
            def knot(j,d):
                t=tau*j/280
                r=1.544+.032*cos(t*20+strand)
                y=.503+.0025*sin(t*20+strand)
                return pos(t,r+d,y)
            c=V if strand==0 else LIME
            if 185<=i<=193 or 16<i<22:c=R
            m.quad(knot(i+.035,-.012),knot(i+.965,-.012),
                   knot(i+.965,.012),knot(i+.035,.012),value(c,rng.uniform(.86,1.11)))
    m.cyl((0,.024,0),(0,.053,0),.29,D,36)
    for k in range(-3,4):
        z=.061*k
        m.box((0,.057,z),(.46*(1-abs(k)*.11),.012,.021),'#a5976d')
    smooth_carving(m)
    return m


def build():
    return {
        'column': column(), 'arch': arch(), 'beamstone': beamstone(),
        'paving': paving(), 'mosaic': mosaic(), 'coffer': coffer(),
        'wall': wall(False), 'repair': wall(True)
    }


