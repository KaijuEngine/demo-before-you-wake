"""Theatre and marine works for Before You Wake. The pivot conventions matter.

All keys use stone. Units are metres, +Y up. The small terraces run along X.

    tread      3 x .18 x .36. Top at y=0, worn nosing points along +Z.
    rill       5 x .30 x .40. Top at y=0, grate to the right (+X).
    parapet    1 x .86 x .44. Foot at y=0. Repeat at one metre centres.
    seat       15 degrees of tier facing inward, centred at +Z. Radius 8,
               .88 radial depth, .52 high. Spin about Y in steps of 15.
    pier       10 high from sea bed to spring line. Feet 1.6 square.
    outcrop    Root socket at the origin. Projects down into the broken pier.
    rupture    Spring line at y=0, pier axis x=-2.5, fractured aqueduct
               carries its channel to x=+2.5, y=+3 at the lip.
"""
from math import sin, cos, pi, tau
from random import Random
from craft import Mesh
from stone import T, M, B, R, D, V, C, Y, value, mix, join, cornice, square, smooth_carving, arch, vein, MOSS, LIME, PUTTY, ragged_edge, inset


def tread():
    m = Mesh()
    rng = Random(545)
    m.box((0,-.117,-.02),(3,.126,.32),B)
    # Three stones, a well worn low point along the walking line.
    for l,r in [(-1.5,-.49),(-.49,.52),(.52,1.5)]:
        x = (l+r)/2
        w = (r-l)/2-.002
        c = value(T,rng.uniform(.94,1.02))
        cornice(m,x,-.018,[
            (-.18,w,.162,c),(-.107,w,.162,c),(-.098,w,.148,B),
            (-.076,w,.148,c)])
        for j in range(10):
            u = x + w*(2*j/9-1)
            wear = .011*cos(pi*u/3)**4 + rng.uniform(0,.002)
            chip = .021 if j==6 and l<0 else rng.uniform(.001,.005)
            pts = [(u,-.086,.125), (u,-.063,.174), (u,-.03,.180-chip),
                   (u,-.008-wear,.165-chip), (u,-wear,.121-chip),
                   (u,-wear,-.165), (u,-.081,-.179)]
            if j>0:
                for k,col in enumerate([B,c,T,M,c,T]):
                    # Moss is most pronounced where the red nosing meets the body.
                    amount=max(0,abs(u)-.97)
                    tint=mix(col,MOSS,amount*rng.uniform(.34,1.1))
                    m.quad(last[k],pts[k],pts[k+1],last[k+1],value(tint,rng.uniform(.95,1.04)))
                if abs(x)>.6:
                    def edge(q,offset):
                        return (q[0],q[1]+.0035,q[2]-offset)
                    a=last[4]
                    b=pts[4]
                    m.quad(edge(a,0),edge(b,0),edge(b,.028),edge(a,.028),
                           value(R if j%4 else Y,rng.uniform(.85,1.09)))
            if j in (0,9):
                cap = pts if j else pts[::-1]
                for k in range(1,len(pts)-1):
                    m.tri(cap[0],cap[k],cap[k+1],T)
            last=pts
    return m


def rill():
    m = Mesh()
    rng = Random(25)
    # A dark glazed channel with a semicircular section and occasional
    # raised terracotta bands where the gutter was originally cast.
    m.box((0,-.23,0),(5,.14,.40),'#807d6d')
    for side in [-1,1]:
        for i in range(10):
            x = (i-4.5)*.5
            col = value(T,rng.uniform(.78,.96))
            cornice(m,x,.151*side,[
                (-.18,.25,.049,col), (-.025,.25,.049,col),
                (0,.24,.04,value(col,1.09))])
    for k in range(8):
        def point(x,a):
            return (x,-.028-.143*sin(a*pi/8),-.111*cos(a*pi/8))
        m.quad(point(-2.5,k),point(-2.5,k+1),point(2.5,k+1),point(2.5,k),
               mix(D,V,.34+.15*cos(k*2)))
    for i in range(13):
        x = 1.55+i*.07
        m.box((x,-.02,0),(.035,.025,.254),value('#577169',rng.uniform(.7,1.1)))
    for side in [-1,1]:
        m.box((1.97,-.015,side*.118),(.92,.019,.024),'#b38953')
    return m


def parapet():
    m = Mesh()
    # Continuous foot and ogee coping. Short turned colonnettes leave sight
    # lines down to the wakes below. Segment joints always fall in the foot.
    cornice(m,0,0,[
        (0,.5,.22,B),(.054,.5,.22,T),(.127,.499,.2,T),(.155,.486,.179,M)])
    cornice(m,0,0,[
        (.66,.496,.147,B),(.69,.5,.171,T),(.728,.5,.172,B),
        (.743,.5,.157,M),(.778,.5,.215,T),(.826,.5,.219,M),
        (.855,.49,.204,M),(.86,.48,.179,M)])
    for x in [-.25,.25]:
        cornice(m,x,0,[(.15,.132,.135,B),(.179,.132,.135,M),(.194,.12,.126,T)])
        cornice(m,x,0,[(.637,.105,.104,B),(.656,.123,.127,T),(.673,.123,.127,M)])
        last=None
        for h,r,col in [(.19,.107,T),(.209,.118,T),(.238,.11,M),
                        (.257,.095,T),(.3,.121,M),(.345,.116,T),
                        (.41,.08,T),(.486,.052,'#c7b696'),(.536,.055,T),
                        (.585,.093,M),(.596,.089,B),(.618,.082,T),(.65,.108,M)]:
            pts=[(x+r*cos(tau*i/16),h,r*sin(tau*i/16)) for i in range(16)]
            if last:
                join(m,last,pts,col)
            last=pts
    for side in [-1,1]:
        for x in [-.25,.25]:
            def p(u,v):
                return (x+side*u,.095+v,side*(.209-.27*v))
            m.quad(p(-.142,0),p(0,-.029),p(.142,0),p(0,.029),V)
    # Copper stains left by the old handrail pins, and its exposed drillings.
    rng=Random(77)
    for x,z in [(-.331,-.097),(.331,.097)]:
        m.cyl((x,.856,z),(x,.862,z),.027,PUTTY,10,.022)
        m.cyl((x,.862,z),(x,.864,z),.014,V,10,.012)
    vein(m,lambda x,z,q:(x,.86+q,-z),(-.33,.11),(.064,-.173),.031,.006,rng,B,7)
    smooth_carving(m)
    return m


def seat():
    m = Mesh()
    # The rear stone is the footrest for the next row. Concave faces look
    # towards the centre of the orchestra. A full tier takes 24 segments.
    rng = Random(603)
    for i in range(3):
        angle = (i-1)*pi/36
        col=value(M,rng.uniform(.87,1.03))
        profile = [(7.61,0,B),(7.61,.076,T),(7.65,.121,T),
                   (7.66,.306,T),(7.61,.353,D),(7.61,.373,Y),
                   (7.572,.404,T),(7.56,.48,M),(7.583,.52,col),
                   (8.418,.52,col),(8.44,.493,T),(8.44,0,B)]
        for j in range(4):
            t = angle+(j/3-.5)*(pi/36-.001)
            def point(rad,h):
                wear = .009*sin(j*pi/3) if h==.52 else 0
                return (rad*sin(t),h-wear,rad*cos(t))
            pts=[point(rad,h) for rad,h,_ in profile]
            # The central steps are worn down, the outer corners are chipped.
            if j==1 and i==0 or j==3 and i==2:
                pts[8]=point(7.649,.492)
                pts[7]=point(7.602,.466)
            if j:
                for k in range(len(pts)):
                    n = (k+1)%len(pts)
                    tint=profile[k][2]
                    if k==0:tint=mix(tint,MOSS,rng.uniform(.08,.39))
                    if k==2:tint=value(tint,rng.uniform(.74,.96))
                    m.quad(last[k],last[n],pts[n],pts[k],tint)
                # A sweep of inset copper laurel leaves remains beneath the coping.
                def inset_leaf(a,b):
                    t2=t+(a-1)*pi/108
                    return (7.657*sin(t2),.211+b,7.657*cos(t2))
                m.quad(inset_leaf(.08,-.064),inset_leaf(.22,.021),
                       inset_leaf(.92,.064),inset_leaf(.70,-.019),V if j==2 else Y)
            if j==0 or j==3:
                centre=point(8.30,.24)
                for k in range(len(pts)):
                    n=(k+1)%len(pts)
                    a,b = pts[k],pts[n]
                    m.tri(centre,a,b,T) if j==3 else m.tri(centre,b,a,T)
            last=pts
    return m


def pier():
    m = Mesh()
    rng = Random(236)
    cornice(m,0,0,[
        (0,.8,.8,'#6b7368'),(.47,.8,.8,'#8c8e79'),(.53,.74,.74,T),
        (.8,.74,.74,'#ae9b7d'),(.86,.68,.68,T)])
    # The brick courses are laid over a dark mortar core. Each header or
    # stretcher is indexed to its neighbours to preserve return corners.
    for i in range(14):
        y=.86+i*.6
        w=.677-i*.014
        c = rng.choice([T,'#c8b69e','#dabf9f',M])
        if i==0: c='#93977d'
        if i in [3,11]:
            m.quad(*square(0,y,0,w-.005,w-.005),PUTTY)
            m.quad(*reversed(square(0,y+.6,0,w-.005,w-.005)),B)
            for j in range(5):
                h=y+j*.12
                col=mix(R,'#b17a62',rng.random())
                def brickring(z,radius):
                    pts=[]
                    for side in range(4):
                        for u in ([-1,-.442,.32] if j%2 else [-1,-.14,.61]):
                            x,t=u*radius,-radius
                            for _ in range(side):
                                x,t=-t,x
                            pts.append((x,z,t))
                    return pts
                a=brickring(h,w-.005)
                b=brickring(h+.016,w+.009)
                d=brickring(h+.103,w+.008)
                f=brickring(h+.12,w-.005)
                join(m,a,b,PUTTY)
                join(m,b,d,lambda e:value(col,rng.uniform(.75,1.156)))
                join(m,d,f,'#c79970')
            continue
        # A fractured edge running over the full stone. Tiny dark seams
        # interrupt the horizontal rhythm where the coping mortar split.
        shell,_=ragged_edge(w,w,rng,.031,rng.sample(range(4),rng.choice([1,2,2])))
        belly=inset(shell,.011)
        top=inset(shell,.037)
        def level(points,h):
            return [(x,y+h,z) for x,z in points]
        low=level(top,0)
        foot=level(shell,.026)
        high=level(belly,.57)
        cap=level(top,.6)
        join(m,low,foot,PUTTY)
        for j in range(len(shell)):
            tints=[value(c,rng.uniform(.82,1.05)) for _ in range(4)]
            if i in (0,1): tints[0]=mix(tints[0],MOSS,.44)
            m.triv(foot[j-1],high[j-1],high[j],*tints[:3])
            m.triv(foot[j-1],high[j],foot[j],tints[0],tints[2],tints[3])
            # Seal the rebated joints. The next stone may be four-sided even
            # when its neighbour has a chipped corner.
            m.tri((0,y+.60,0),cap[j],cap[j-1],B)
            m.tri((0,y,0),low[j-1],low[j],PUTTY)
        join(m,high,cap,lambda j:value(c,rng.uniform(.88,1.09)))
        if i in (2,9,10,13):
            def surface(u,v,q):
                return (u,y+v,w-.011*(v-.026)/.544+q)
            vein(m,surface,(-.283,.56),(.09,.082),.055,.009,rng,B,8,branch=True)

    cornice(m,0,0,[
        (9.26,.466,.466,T),(9.45,.47,.47,B),(9.48,.522,.522,T),
        (9.53,.529,.529,B),(9.56,.492,.492,M),(9.73,.58,.58,T),
        (9.78,.58,.58,B),(9.8,.6,.6,M),(9.963,.6,.6,T),(10,.55,.55,M)])
    for side in [-1,1]:
        for i in range(7):
            x=(i-3)*.149
            m.box((x,9.677,side*.546),(.104,.136,.08),value(M,rng.uniform(.85,1)))
    return m



def outcrop():
    m=Mesh()
    rng = Random(433)
    # White limestone beds split to ochre on the exposed side. The fine
    # downward veins carry the tree's weight into the damaged masonry.
    def stone(x,y,z,w,h,d,a,col):
        n = 11
        path=[tau*(i+rng.uniform(-.195,.195))/n for i in range(n)]
        contour=[rng.uniform(.87,1.08) for _ in path]
        last=None
        for j,(v,rad,k) in enumerate([(-1,.63,.60),(-.57,.92,.68),
                                      (.18,1,.84),(.55,.95,.98),(.87,.78,1.02)]):
            ring=[]
            for t,s in zip(path,contour):
                q = s*rad*rng.uniform(.91,1.05)
                u,b = w*(cos(t)*q-v*.135),d*sin(t)*q
                ring.append((x+u*cos(a)+b*sin(a),
                             y+h*(v+rng.uniform(-.06,.06))+.09*u-.055*b,
                             z+b*cos(a)-u*sin(a)))
            if last:
                join(m,last,ring,lambda _:value(col,k*rng.uniform(.94,1.08)))
            else:
                for i in range(n):
                    m.tri((x,y-h,z),ring[i-1],ring[i],value(col,.53))
            last=ring
        for i in range(n):
            m.tri((x,y+h,z),ring[i],ring[i-1],value(col,rng.uniform(.96,1.04)))
    stone(.20,-1.44,.0,1.08,1.41,.89,.22,'#9f8e78')
    stone(-.66,-1.25,.12,.62,.94,.89,.62,'#a4927e')
    stone(-.37,-.62,-.08,1.37,.61,1.04,-.03,'#887760')
    stone(-.34,-.765,.74,.86,.38,.32,-.28,'#8c8571')
    stone(.65,-.46,.63,.53,.47,.46,-.35,'#aa936f')
    stone(-1.11,-.47,.11,.67,.4,.49,-.12,'#938065')
    stone(-.1,-.19,.0,1.03,.22,.82,.13,'#686146')
    for i in range(13):
        t=i*tau/13
        x,z=cos(t)*1.13-.21,sin(t)*.66
        r=rng.uniform(.13,.39)
        stone(x,-.29+rng.uniform(-.19,.14),z,r,r*.77,r*.68,t,rng.choice([B,T,'#77754c']))
    # Exposed roots hanging over the fracture, thickest where they push
    # through the keystone. Smaller forks end inside the eroded rock.
    for side in [1,-1]:
        for i in range(4):
            x = -.96+i*.59
            pts = [(0,.04,0),(x*.52,.01,.51*side),(x,-.1,.81*side),
                   (x-.21,-.4,.98*side),(x-.19,-.76,1.01*side),(x,-1.36,.65*side)]
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                m.cyl(a,b,.089-j*.015,'#5d412e',7,.074-j*.015)
    smooth_carving(m)
    return m


def rupture():
    m=Mesh()
    rng=Random(614)
    # Reuse cut voussoirs from the companion spans. Do not close the wound
    # with a vertical saw cut. Each voussoir is capped separately.
    complete=arch()
    cutoff=2*cos(pi*12/21)+.013
    for i in range(0,len(complete.p),3):
        tri=complete.p[i:i+3]
        if max(pt[0] for pt in tri) < cutoff:
            m.tri(*tri,complete.c[i])
    # One side fractured at the original spring. Remaining riveted strap
    # and fragment of the pressure arch support an overhanging trough.
    for sign in [-1,1]:
        pts = [(-1.92,2.31,.35*sign),(-.51,2.07,.35*sign),
               (1.21,2.45,.35*sign),(1.26,2.55,.35*sign)]
        m.quad(*(pts if sign==1 else pts[::-1]),'#b09e83')
        m.cyl((-2.41,1.04,.426*sign),(-.46,2.49,.426*sign),.048,D,8)
        m.cyl((-1.87,1.61,.426*sign),(.55,2.49,.426*sign),.034,V,8)
        for i in range(10):
            m.box((-2.31+i*.375,2.73,sign*.484),(.23,.088,.068),
                  value(M,rng.uniform(.86,1.02)))
    # Bolted reinforcement at the two anchorage points.
    for sign in (-1,1):
        for x,y in [(-2.41,1.04),(-1.87,1.61),(-.46,2.49),(.55,2.49)]:
            m.cyl((x,y,.305*sign),(x,y,.491*sign),.071,'#527064',10)
            m.cyl((x,y,.49*sign),(x,y,.52*sign),.052,Y,6,.049)
    # The channel mouth breaks away in several layers. The flow starts
    # between shoulders y=3.0 centred on z=0.
    for j,(h,w,depth,x,c) in enumerate([
        (2.5,.145,.44,1.98,'#bea789'),(2.645,.153,.488,2.12,T),
        (2.798,.142,.534,2.29,T),(2.94,.06,.561,2.5,M)]):
        shape=[(-2.5,h,-depth),(-2.5,h,depth)]
        end=[]
        for i in range(8):
            z=(i/7*2-1)*depth
            end.append((x+rng.uniform(-.135,.04),h,z))
        ring=[shape[0]]+end+[shape[1]]
        cap=[(a+rng.uniform(-.046,.087) if a>0 else a,h+w,b) for a,_,b in ring]
        join(m,ring,cap,lambda i:value(c,rng.uniform(.76,1.01)) if 1<=i<=7 else c)
        for i in range(1,len(ring)-1):
            m.tri(ring[0],ring[i],ring[i+1],B)
            m.tri(cap[0],cap[i+1],cap[i],c)
    for side in [-1,1]:
        for i in range(5):
            m.box((i-2.04,3.078,side*.478),(.987,.157,.141),value(T,rng.uniform(.92,1.07)))
    return m


def build():
    return {f.__name__:f() for f in
            [tread, rill, parapet, seat, pier, outcrop, rupture]}


