"""The lost north stoa, wall paintings and tide marks for Before You Wake.

Every key is one masonry fixture, worn independently before placement. Geometry
uses the Stone material. All surface colours are sRGB. Functions use metres and
+Y up. The painted faces look toward +Z. No run-time geometry or collisions.
"""
from math import cos, sin, pi, tau, sqrt
from random import Random
import numpy as np
from craft import Mesh
from stone import (B,C,D,M,R,T,V,Y,SALT,LIME,MOSS,PUTTY,RUSK,join,mix,value,
                   cornice,inset,triangulate,scallop,vein,ragged_edge,smooth_carving)

EMBER='#99402e'
OXIDE='#45756d'
WINE='#73392d'
COBALT='#284f61'
UMBER='#735846'
POZZOLANA='#968470'


def cuboid(m,rng,x,y,z,w,h,d,col,loss=.026,sag=0):
    """A single block with a chipped top and mortar-dark heel."""
    outer,lip=ragged_edge(w/2,d/2,rng,loss,rng.sample(range(4),rng.choice([1,2,2,3])))
    upper=[(x+u,y+h+sag*u,z+v) for u,v in lip]
    side=[(x+u,y+h+sag*u-loss*1.36,z+v) for u,v in outer]
    lower=[(x+u,y,z+v) for u,v in outer]
    join(m,lower,side,lambda i:value(col,rng.uniform(.77,1.05)))
    join(m,side,upper,lambda i:value(col,rng.uniform(.88,1.14)))
    for i in range(len(upper)):
        m.triv(upper[i],upper[i-1],(x,y+h,z),value(col,.93),col,value(col,1.04))
        m.tri(lower[i-1],lower[i],(x,y,z),value(col,.68))


def escarpment(m,rng,x,y,z,w,h,tilt=0):
    """Two or three steps left in a windward gable. Positive Z views the stone."""
    heights=[.42,.52,.37,.59]
    base=y
    for j,f in enumerate(heights):
        upper=base+h*f/sum(heights)
        count=[3,4,3,4][j]
        left=x-w/2
        for i in range(count):
            right=x-w/2+(i+1)*w/count
            if i!=count-1:
                right+=rng.uniform(-.089,.089)
            width=right-left
            cx=(right+left)/2
            if (i,j) not in [(3,3),(2,3),(0,3),(2,2)]:
                cuboid(m,rng,cx,base,z,width-.011,upper-base-.006,
                        .56+rng.uniform(-.025,.019),
                        rng.choice([T,'#b9a98d','#cab694',M]),.025,tilt)
            left=right
        base=upper


def remnant():
    m=Mesh()
    rng=Random(201)
    escarpment(m,rng,0,0,0,4.98,1.24,.01)
    for i in range(6):
        level=0 if i in (0,5) else 1
        x=-1.08+.35*i
        for j in range(level+1):
            cuboid(m,rng,x,.338+.116*j,.281,.336,.106,.121,
                    value(R,rng.uniform(.80,1.21)),.009)
    return m


def roof():
    """A rain screen of loose tegulae and ridge caps mortared to the eave."""
    m=Mesh()
    rng=Random(207)
    cornice(m,0,0,[
        (-.073,2.50,.43,B),(.036,2.5,.448,T),(.081,2.50,.556,T),
        (.152,2.5,.584,M),(.21,2.50,.624,T)])
    for side in [-1,1]:
        for i in range(14):
            x=5*((i+.5)/14-.5)
            z=rng.uniform(.645,.835)
            if (i+side*3)%10==0: z=.51
            c=rng.choice([R,R,'#b97154','#b75e4b','#b65e39','#a75537'])
            def p(u,t,r=0):
                return (x+u*side,.207+.244*(1-t)+r,z*t*side)
            for a,b,q,col in [(0,.36,.042,c),(.336,.686,.019,c),(.672,1,.003,c)]:
                top=[p(-.181,a,q),p(-.181,b,q),p(.18,b,q),p(.18,a,q)]
                lower=[(u,v-.042,w) for u,v,w in top]
                m.quad(*top,value(col,rng.uniform(.75,1.07)))
                m.quad(*lower[::-1],WINE)
                join(m,lower[::-1],top[::-1],value(col,.83))
            if (i+side)%11!=0:
                # Barrel tiles cover the raised seams and cast a scalloped shadow.
                for k in range(7):
                    def cap(j,t):
                        a=j*pi/7
                        return p(-.173+.047*cos(a),t,.061*sin(a)+.057-.058*t)
                    m.quad(cap(k,.013),cap(k+1,.013),cap(k+1,1.011),cap(k,1.011),
                           value(c,rng.uniform(.83,1.14)))
                    m.tri(p(-.173,1.011,-.007),cap(k,1.011),cap(k+1,1.011),value(c,.69))
                if i%3==0:
                    scallop(m,p(0,1,.026),(side,0,0),(0,1,0),.111,6)
    for i in range(14):
        a=-2.5+5*i/14
        m.cyl((a,.504,0),(a+.36,.504,0),.075,value(R,rng.uniform(.87,1.06)),9,.071)
    return m


def marineband():
    """The frieze survives as one long piece of inset lead and lime relief.

    Two lengths of running wave cross each other every 25 cm. Seen from a
    distance, they echo the braided course around the spring.
    """
    m=Mesh()
    rng=Random(51)
    cornice(m,0,-.063,[
        (0,2.5,.127,T),(.075,2.5,.13,M),(.112,2.5,.064,B),(.163,2.5,.062,T),
        (.181,2.5,.084,Y),(.516,2.5,.084,D),(.543,2.5,.062,Y),(.591,2.5,.071,M),
        (.628,2.5,.134,T),(.683,2.5,.132,M),(.69,2.5,.108,T)])
    for i in range(10):
        x=(i-4.5)*.5
        c=Y if i==3 else LIME
        # Incised backing plate and a slow marine meander.
        m.box((x,.344,.022),(.495,.314,.009),value(COBALT,rng.uniform(.72,1.13)))
        for k in range(16):
            def pt(t,u):
                return (x-.25+.5*t,.328-.117*sin(t*tau)+u,.031)
            a=k/16
            b=(k+.969)/16
            if i==8 and k in (8,9):continue
            m.quad(pt(a,-.011),pt(b,-.011),pt(b,.011),pt(a,.011),value(c,rng.uniform(.88,1.02)))
        for side in [-1,1]:
            def leaf(a,b,h=.031):
                return (x+side*a,.334+side*b,h)
            pts=[leaf(.026,.139),leaf(.102,.024),leaf(.174,-.033),leaf(.143,.086)]
            m.tri(pts[0],pts[1],leaf(.124,.051,.057),V)
            m.tri(pts[1],pts[2],leaf(.124,.051,.057),'#418178')
            m.tri(pts[2],pts[3],leaf(.124,.051,.057),M)
            m.tri(pts[3],pts[0],leaf(.124,.051,.057),'#9aa56a')
            m.tri(leaf(.021,.127),leaf(.054,.021),leaf(.081,.04),value(R,.95))
        if i in (2,4,9):
            vein(m,lambda u,v,q:(x+u,v,.035+q),(-.14,.5),(.035,.23),.048,.006,rng,PUTTY,6)
    return m


def stucco():
    """Lime plaster survives under the wall head, with missing pieces below."""
    m=Mesh()
    rng=Random(2068)
    # Broken edge follows several joints. Small cuts come from slipping blocks.
    keys=[(-2.4,.75),(-2.11,-.12),(-1.94,-.15),(-1.91,-.43),(-1.6,-.51),
          (-1.54,-.94),(-1.17,-1.18),(-.76,-1),(-.56,-.34),(-.46,-.32),
          (-.334,.19),(-.10,.27),(-.052,.45),(.25,.67),(.42,.80),
          (.73,.81),(.83,1.11),(1.09,1.14),(1.28,.97),(1.44,.63),
          (1.81,.49),(1.822,.85),(2.22,.89),(2.42,1.36)]
    def drip(x):
        return np.interp(x,*zip(*keys))
    prev=None
    for j in range(132):
        x=-2.38+j*4.76/131
        erosion=.057*sin(11*x)+.037*cos(15*x)+rng.uniform(-.044,.044)
        y=drip(x)+erosion
        umber=mix('#997153','#c3996c',rng.random())
        cream=mix('#dfcfb4','#cbb795',.38+.16*cos(9*x)+.15*sin(6*x))
        paint=mix(cream,'#847b5e',rng.uniform(.07,.24))
        row=[((x,y,-.031),PUTTY),
             ((x,y,.001),umber),
             ((x,y+rng.uniform(.013,.031),.007),paint),
             ((x,y+rng.uniform(.036,.098),.01),paint),
             ((x,y+(2.24-y)*.27,.01),cream),
             ((x,y+(2.24-y)*.72,.01),value(cream,.97)),
             ((x,2.24,.01),value(cream,.872)),
             ((x,2.24,-.031),B)]
        if prev:
            for k in range(1,len(row)):
                a,A=prev[k-1]
                b,E=row[k-1]
                c,G=row[k]
                d,F=prev[k]
                m.triv(a,b,c,A,E,G)
                m.triv(a,c,d,A,G,F)
        if j in [0,131]:
            m.quad(row[0][0],row[2][0],row[-2][0],row[-1][0],RUSK)
        prev=row
    # Red lines and wave scrolls protect the original wall head. Allow the
    # painted band to disappear into the darker, absorbent patches.
    def panel(i,j,h,f):
        x=-2.3625+i*4.725/90
        a=.0525
        m.quad((x,j,.012),(x+a,j,.012),(x+a,j+h,.012),(x,j+h,.012),f)
    for i in range(90):
        t=i/90
        fade=.11+.84*abs(sin(13.25*t+.2)**6)
        c=mix('#8f4c3c','#d0b69b',fade*.9+rng.random()*.12)
        panel(i,1.765,.097,c)
        if i not in (0,8,9,33,73):
            panel(i,1.666,.023,mix(c,UMBER,.12))
        if 21<i<54 and i%3:
            panel(i,1.873,.019,mix(RUSK,LIME,rng.random()))
        if not 16<=i<=20:
            def wave(j,q):
                return (-2.3625+.0525*j,1.984+.072*sin(j*pi/6)+q,.012)
            m.quad(wave(i,0),wave(i+1,0),wave(i+1,.023),wave(i,.023),
                   mix(OXIDE,LIME,fade))
    # Long stress fissures, with small pale salt flecks at the bottom.
    for x,y in [(-1.73,.68),(-.8,.81),(1.48,1.88),(-1.33,-.28)]:
        vein(m,lambda u,v,q:(x+u,y+v,.012+q),(-.154,.212),(.09,-.37),.059,.006,
             rng,'#8d7b62',branch=True)
    for j in range(55):
        x=rng.uniform(-2.25,2.25)
        y=drip(x)+rng.uniform(.132,.322)
        a=rng.uniform(.003,.035)
        m.tri((x-a,y,.012),(x+a,y-.009,.012),(x+.007,y+.009,.012),
              mix(PUTTY,LIME,rng.uniform(.28,.92)))
    return m


def vertebra():
    """End of a fallen Doric drum with dowel socket and surviving flutes."""
    m=Mesh()
    rng=Random(57)
    n=64
    last=None
    for y,r,flute,edge,col in [(0,.41,0,0,B),(.032,.435,0,0,T),(.075,.431,0,0,M),
                                (.116,.389,0,0,T),(.13,.395,.011,0,T),
                                (.20,.394,.033,0,'#beaa87'),(.46,.389,.033,.37,T),
                                (.83,.384,.032,.96,'#ceba99'),(.88,.354,.015,1,T),
                                (.9,.229,.0,.68,M),(.88,.106,0,.43,T),
                                (.832,.08,0,.23,B),(.74,.08,0,0,PUTTY)]:
        pts=[]
        for i in range(n):
            theta=tau*i/n
            scar = .082*sin(theta*5+.7)+.097*cos(theta*7)+.127*cos(theta+.8)
            # Offsets are coherent from ring to ring through the break.
            broken=y+edge*scar+rng.uniform(-.01,.012)*edge
            rad=r-(1 if i%4==2 else .4 if i%4 in (1,3) else 0)*flute
            pts.append((cos(theta)*rad,broken,sin(theta)*rad))
        if last:
            join(m,last,pts,lambda i:value(col,rng.uniform(.82,1.08)))
        else:
            for i in range(n):
                m.tri((0,0,0),pts[i-1],pts[i],B)
        last=pts
    for i in range(n):
        m.tri((0,.66,0),last[i],last[i-1],PUTTY)
    smooth_carving(m)
    return m


def fallen():
    m=Mesh()
    rng=Random(29)
    cuboid(m,rng,0,-.041,0,1.14,.41,.69,'#b9a585',.061,-.038)
    for z in [-.26,.26]:
        cuboid(m,rng,-.025,.31,z,1.158,.106,.152,T,.015,-.041)
    for i in range(4):
        x=(i-1.5)*.254
        if i==2:continue
        scallop(m,(x,.369-.038*x,0),(1,-.038,0),(0,0,-1),.118,7)
    vein(m,lambda u,v,q:(u,v,.346+q),(.155,.245),(-.19,.009),.038,.009,rng,PUTTY,8,branch=True)
    return m


def debris():
    """One small fan of weathered limestone and tesserae below a spalled corner."""
    m=Mesh()
    rng=Random(915)
    for i in range(20):
        t=tau*rng.random()
        a=rng.random()
        x=.99*a*cos(t)
        z=.48*a*sin(t)
        col=rng.choice([T,T,M,R,PUTTY,'#aaa07c'])
        w=rng.uniform(.05,.155)*(1.12-.54*a)
        if i<5:
            # Larger pieces have recognizable courses of broken tile.
            cuboid(m,rng,x,-.017,z,w*1.77,.095,w,col,w*.14,rng.uniform(-.11,.11))
            continue
        edge=[]
        for k in range(5):
            u=t+tau*k/5
            r=rng.uniform(.7,1.17)*w
            edge.append((x+r*cos(u),-.012,z+.68*r*sin(u)))
        for k in range(5):
            m.tri(edge[k],edge[k-1],(x+w*.26,.047+a*.006,z),value(col,rng.uniform(.82,1.05)))
    return m


def sprung():
    """A terracotta field pried up where a tree has taken hold in the grout."""
    m=Mesh()
    rng=Random(7757)
    for row in range(3):
        last=.14-row*.08
        for j in range([4,6,5][row]):
            if row==2 and j==1:continue
            rise=.036+rng.uniform(.01,.037)
            x=(j-2.5)*.142+last
            z=(row-1)*.142
            c=rng.choice([M,T,'#a89060',R,'#aa5740'])
            cuboid(m,rng,x,-.031,z,.138,rise,.138,c,.015,rng.uniform(-.10,.10))
    return m


def acroterion():
    """Split abacus and short corbels above the existing pier of the survivor."""
    m=Mesh()
    rng=Random(127)
    cornice(m,-.08,0,[
        (-.235,.55,.578,PUTTY),(-.081,.708,.664,T),
        (.025,.73,.686,M),(.162,.662,.585,T),(.282,.75,.68,M)])
    cuboid(m,rng,-.26,.264,.014,1.78,.263,1.397,'#caba98',.052,-.016)
    cuboid(m,rng,-.33,.466,.03,1.56,.47,1.288,'#938368',.046,.027)
    cuboid(m,rng,-.5,.903,.03,1.37,.56,1.208,'#b6ad9a',.038,.027)
    cuboid(m,rng,-.64,1.45,.04,1.23,.48,1.24,'#aaa48a',.037,-.018)
    for side in [-1,1]:
        for i in range(4):
            x=-.42+i*.28
            m.box((x,-.104,.62*side),(.19,.218,.124),value(T,rng.uniform(.87,1.1)))
    return m


def capping():
    m=Mesh()
    rng=Random(881)
    cornice(m,0,0,[
        (-.088,2.495,.407,B),(-.019,2.495,.445,T),(.042,2.488,.47,M),(.112,2.48,.47,T)])
    for i in range(6):
        x=(i-2.5)*5/6
        h=rng.uniform(.203,.268)
        cuboid(m,rng,x,.105,0,.825,h,.871,rng.choice([T,M,T,LIME]),.033,.019)
        for j in range(3):
            if rng.random()<.18: continue
            u=x+.262*(j-1)
            cuboid(m,rng,u,h+.095,.178,.254,.078,.425,
                    value(rng.choice([R,RUSK,T]),rng.uniform(.8,1.08)),.011,rng.uniform(-.026,.035))
    return m


def corniche():
    """Short gallery of seats, each exposed end finished with a rusticated back."""
    m=Mesh()
    rng=Random(13)
    # This abuts the third level, whose radius is 8.44*1.22 = 10.297 m.
    profile=[(9.78,-.154,PUTTY),(9.78,.366,T),(10.24,.603,T),(10.24,1.293,'#c2b496'),(10.16,1.34,T),
             (10.16,1.55,M),(10.23,1.594,T),(10.655,1.594,T),
             (10.7,1.535,T),(10.7,1.465,B),(10.652,1.412,T),(10.652,1.229,B),
             (10.63,1.196,T),(10.59,.4,MOSS),(10.59,.011,PUTTY)]
    for i in range(3):
        angle=(i-1)*pi/36
        for j in range(3):
            t=angle+(j*.5-.5)*(pi/36-.0006)
            def p(r,h):
                return (r*sin(t),h,r*cos(t))
            pts=[p(r,h) for r,h,c in profile]
            if j:
                for k in range(len(pts)):
                    u=(k+1)%len(pts)
                    m.quad(last[k],last[u],pts[u],pts[k],value(profile[k][2],rng.uniform(.89,1.04)))
            if j in (0,2):
                centre=p(10.431,.49)
                for k in range(len(pts)):
                    a,b=pts[k-1],pts[k]
                    if j==2:m.tri(centre,a,b,T)
                    else:m.tri(centre,b,a,T)
            last=pts
    return m


def mensa():
    """A pair of inlaid pilasters and scalloped apron. Leaves the worktop free."""
    m=Mesh()
    # The original stone has width 2.15, depth .91. A fine overlapping joint
    # seats the cornice, leaving the original upper surface at y=.945.
    cornice(m,0,0,[
        (0,1.162,.517,PUTTY),(.074,1.16,.514,T),(.11,1.113,.484,M),(.141,1.098,.47,T)])
    cornice(m,0,0,[
        (.685,1.089,.466,PUTTY),(.714,1.112,.487,T),(.782,1.105,.483,D),
        (.797,1.089,.46,Y),(.822,1.149,.526,T),(.896,1.151,.526,M),
        (.92,1.132,.51,T),(.938,1.098,.471,M)])
    for sign in [-1,1]:
        for x in (-.885,.885):
            cornice(m,x,.442*sign,[
                (.119,.116,.072,T),(.19,.119,.078,M),(.228,.087,.059,T),
                (.6,.087,.059,T),(.633,.104,.073,B),(.69,.107,.074,M)])
            scallop(m,(x,.416,sign*.5),(sign,0,0),(0,1,0),.072,8)
        # Two slipping bands on an inset band of antique blue.
        for i in range(12):
            x=(i-5.5)*.176
            def xy(u,v):
                return (x+u*sign,v,.489*sign)
            m.quad(xy(-.07,.748),xy(0,.723),xy(.07,.748),xy(0,.773),V if i%3 else Y)
    return m


def springedge():
    """Shallow stone paving strip with an antique wave incised in a dark band."""
    m=Mesh()
    rng=Random(405)
    cornice(m,0,-.06,[
        (-.052,2.49,.268,B),(.132,2.49,.258,MOSS),(.207,2.49,.234,'#9eaa82'),
        (.255,2.49,.196,V),(.39,2.49,.196,D),(.413,2.49,.224,Y),
        (.466,2.49,.229,T),(.52,2.49,.197,M)])
    for k in range(80):
        def p(i,h):
            return (i/16-2.5,.323+h+.038*sin(tau*i/8),.139)
        m.quad(p(k,-.012),p(k+.995,-.012),p(k+.995,.012),p(k,.012),
               value(Y if 38<k<48 else C,rng.uniform(.8,1.02)))
    for i in range(5):
        cuboid(m,rng,i-2,.497,-.079,.99,.065,.461,
                value(M,rng.uniform(.82,1.02)),.012,rng.uniform(-.01,.01))
    return m



def colonnette():
    """A markedly slender rain support with a square footing and a wall bracket."""
    m=Mesh()
    rng=Random(523)
    cornice(m,0,0,[
        (0,.27,.27,B),(.17,.27,.27,T),(.2,.255,.255,T),
        (.21,.225,.225,D),(.249,.23,.23,T),(.276,.194,.194,M)])
    last=None
    for h,r,c in [(.254,.178,T),(.311,.201,T),(.339,.184,M),
                  (.41,.176,T),(.43,.165,B),(2.176,.157,T),
                  (2.19,.151,B),(2.205,.154,T),(4.37,.143,M),
                  (4.42,.164,M),(4.431,.161,V),
                  (4.459,.167,T),(4.514,.203,M),(4.552,.231,T)]:
        ring=[(cos(tau*i/22)*r,h,sin(tau*i/22)*r) for i in range(22)]
        if last:
            join(m,last,ring,lambda _:value(c,rng.uniform(.90,1.025)))
        last=ring
    cornice(m,0,0,[
        (4.547,.235,.235,B),(4.58,.259,.259,M),(4.66,.259,.259,T),
        (4.67,.251,.251,B),(4.716,.29,.29,M),(4.896,.334,.346,T)])
    smooth_carving(m)
    return m


def lunette():
    """Broken limestone pediment over the kiln glass. Rest the central cap
    on the existing 5.345 m arch. The facing contains a carved scallop
    rising from the water line, an architectural echo of the glass sunrise.
    """
    m=Mesh()
    rng=Random(719)
    cornice(m,0,0,[
        (-.082,2.55,.398,B),(-.022,2.62,.423,T),(.038,2.654,.463,M),
        (.056,2.686,.456,B),(.082,2.705,.523,T),(.123,2.694,.543,M),
        (.14,2.678,.494,Y),(.19,2.53,.409,T)])
    # Restained tympanum extends from the pilaster heads to the ridge.
    def back(z):
        return [(-2.47,.15,z),(2.47,.15,z),(0,1.078,z)]
    front,rear=back(.264),back(-.362)
    m.tri(*front,'#35615e')
    m.tri(*rear[::-1],T)
    join(m,front,rear,T)
    for i in range(12):
        x=-2.4+i*.4
        def gable(u,h):
            return (u,.152+(1.071-.152-.373*abs(u))*h,.271)
        q=[gable(x,0),gable(x+.393,0),gable(x+.393,1),gable(x,1)]
        m.quad(*q,value(COBALT if i%4 else '#26495a',rng.uniform(.87,1.14)))
    for side in (-1,1):
        # Secondary calcite relief on either side of the conch.
        for i in range(4):
            x=.777+i*.334
            def q(u,v,h):
                return ((x+u)*side,.254+v,.275+h)
            height=.492-.111*i
            pts=[q(.092,.012,0),q(-.212,height,0),
                 q(-.131,.009,0),q(-.041,.106,.066)]
            for j in range(3):
                tri=[pts[j],pts[(j+1)%3],pts[-1]]
                m.tri(*(tri if side>0 else tri[::-1]),(M,LIME,RUSK)[j])
        # One half of the raking cornice. Each voussoir has its own colour,
        # staggered joints and bevel. A short run has lost its terracotta.
        for k in range(8):
            a=k/8
            b=(k+.99)/8
            def line(t,h,z):
                return (2.682*t*side,1.042-1.012*t+h,z)
            prev=None
            for h,z,c in [(0,-.428,B),(0,.373,M),(.058,.406,T),
                          (.071,.491,B),(.118,.537,M),
                          (.162,.524,T),(.182,.445,M),(.182,-.416,T),(0,-.428,B)]:
                pair=[line(a,h,z),line(b,h,z)]
                if prev:
                    quad=[prev[0],prev[1],pair[1],pair[0]]
                    m.quad(*(quad if side>0 else quad[::-1]),value(c,rng.uniform(.87,1.07)))
                prev=pair
            for t in [a,b]:
                pts=[line(t,0,-.428),line(t,0,.373),line(t,.182,.445),line(t,.182,-.416)]
                m.quad(*(pts if (t==a)==(side>0) else pts[::-1]),B)
            if side<0 and k in (3,4,5):continue
            # Clay apron, with a projecting antefix at each seam.
            a0,b0=line(a,.19,-.411),line(a,.19,.468)
            m.cyl(a0,b0,.058,value(R,rng.uniform(.8,1.16)),9,.061)
            pts=[a0,b0,line(b,.19,.468),line(b,.19,-.411)]
            m.quad(*(pts if side>0 else pts[::-1]),value(R,rng.uniform(.79,1.1)))
            scallop(m,line(a,.186,.469),(1,0,0),(0,1,0),.081,5)
        m.cyl((side*.74,.225,.278),(side*1.955,.225,.278),.014,Y,8)
        m.cyl((side*.725,.209,.275),(side*.725,.209,.407),.048,M,8)
    # Scalloped fan shell. Each rib lies proud of the membrane, fading to
    # dark umber at the base where it was hand cut into porous limestone.
    def shell(a,r,q=0):
        return (cos(a)*r*.91,.181+sin(a)*r,.296+.225*r+q)
    for i in range(11):
        a=pi*i/11
        b=pi*(i+1)/11
        last=None
        for j in range(5):
            t=a+(b-a)*j/4
            fold=sin(pi*j/4)
            row=[shell(t,.05,.027),shell(t,.22,.029*fold),
                 shell(t,.553+.058*fold,.059*fold),shell(t,.58+.063*fold,.01),
                 shell(t,.575+.059*fold,-.163)]
            if last:
                for k,c in enumerate([Y,T if j>2 else LIME,M,RUSK]):
                    m.quad(last[k],last[k+1],row[k+1],row[k],value(c,rng.uniform(.89,1.07)))
            last=row
    m.cyl((0,.224,.269),(0,.224,.424),.093,D,24)
    m.cyl((0,.224,.421),(0,.224,.447),.058,Y,24)
    for i in range(20):
        t=pi*(i+.5)/20
        m.cyl(shell(t,.712,-.199),shell(t,.712,-.164),.017,Y,6)
    return m


def verge():
    """Quoined wall coping. Keep a clear planting strip at z=-.16..+.49."""
    m=Mesh()
    rng=Random(23)
    cornice(m,0,0,[
        (-.025,2.501,.412,PUTTY),(.01,2.496,.471,T),(.043,2.491,.479,LIME),
        (.064,2.496,.418,B),(.235,2.494,.418,COBALT),(.27,2.499,.461,T),
        (.281,2.5,.534,M),(.348,2.5,.579,T),(.366,2.5,.596,M)])
    for i in range(5):
        cuboid(m,rng,i-2,.315,0,.997,.12,1.185,value(T,rng.uniform(.91,1.05)),.019)
    for i in range(22):
        x=(i-10.5)*.225
        if i in (1,4,5,11,16,17):continue
        # Palmettes lie on the weathered architrave.
        def p(u,v,z):
            return (x+u,.146+v,z)
        m.tri(p(-.064,.064,.423),p(0,-.062,.456),p(0,.054,.424),LIME)
        m.tri(p(0,.054,.424),p(0,-.062,.456),p(.064,.064,.423),Y)
        m.quad(p(-.112,-.065,.423),p(-.023,-.061,.423),
               p(-.041,.021,.427),p(-.092,.002,.438),V)
    # The missing front ridge lets moss reach the bedding soil.
    for i in range(16):
        x=(i-7.5)*.306
        if i not in (4,5,7,11,12):
            cuboid(m,rng,x,.421,-.375,.293,.097,.338,
                   value(RUSK,rng.uniform(.84,1.09)),.014,rng.uniform(-.047,.024))
    return m


def build():
    return {f.__name__:f() for f in (remnant,roof,marineband,stucco,vertebra,
            fallen,debris,sprung,acroterion,capping,corniche,mensa,springedge,colonnette,lunette,verge)}


def plant(add,group):
    """Place independent pieces around authored architecture and existing paths."""
    group('01   /   Calcite line')
    for x in (-5,0,5):
        add('springedge','Spring kerb',(x,0,17.107),180)
        add('marineband','Marine band',(x,3.854,17.107),180)
        add('roof','Bath drip tiles',(x,5.329,7.696))
    for side in (-1,1):
        for z in (10,15):
            add('springedge','Return kerb',(side*7.111,0,z),-90*side)
            add('marineband','Glazed register',(side*7.113,3.846,z),-90*side)
        add('stucco','Shell plaster',(side*7.1,2.42,14.66),-90*side,(.91,.77,1))
        add('debris','Poros fragment',(side*5.79,.038,16.31),-39*side,(.97,1.55,1))
    group('02   /   The north stoa')
    # Cap the pump house. Its panel remains visible below the lowest course.
    add('capping','Pump house coping',(5.6,4.92,-2.42))
    add('remnant','Spalled attic',(5.54,5.246,-2.42),180,(.98,.83,1))
    add('stucco','Whitewash behind the wheel',(4.824,2.35,-2.02),0,(.702,.89,1))
    for x in (7.5,-7.5):
        for z in (5,0,-5):
            # The upper gallery crosses the west cornice at floor level.
            if x>0:
                add('roof','Veranda / ridge tiles',(x,5.526,z),90)
    for x,z,yaw,scale in [
        (-6.63,-6.64,87,.89),(6.72,-5.51,0,.77),
        (4.72,-1.86,18,.57),(-5.48,3.12,-17,.94),(-7.14,.71,96,.89),
    ]:
        add('debris','Spalled arrises',(x,.002,z),yaw,scale)
    add('vertebra','Lower drum',(-6.775,0,-6.69),146,(1.29,1.5,1.29))
    add('fallen','Wrecked metope',(6.08,.016,-6.734),-8)
    add('fallen','Cistern spall',(-6.872,.022,4.166),-99,.83)
    for x,z in [(-5.236,3.153),(-4.834,-5.57)]:
        add('sprung','Displaced tesserae',(x,0,z),17*x)
    group('03   /   Weigh House coping')
    for z in (0,-5,-10):
        add('roof','Stoa rain screen',(-17.45,10.48,z),90)
    for x in (-15,-10):
        add('capping','Sounding house parapet',(x,9.932,2.75))
        add('marineband','Restored stoa',(x,8.987,2.354),180)
    add('stucco','Fired brick and lime',(-14.94,7.2,2.349),180,(.971,.751,1))
    add('vertebra','Disused support',(-17.06,5,-5.93),114,(.7,1.71,.7))
    add('fallen','Ashlar offcut',(-16.88,5,-9.667),91,(.76,.88,.71))
    add('debris','Pile of offcuts',(-16.86,5,-6.71),67,.74)
    add('sprung','Reeds in the meander',(-8.659,5,-12.15),-23,.8)
    add('sprung','Dropped tokens',(-15.4,5,-3.42),-40,.72)
    group('04   /   North stair')
    for x,y in [(-6,8.5),(-2.46,6.77),(1.08,5.04)]:
        add('capping','Northern stair gutter',(x,y,-30),90,(.92,.91,1))
    add('fallen','A lintel slips',(-11.838,5,-27.371),-67,.88)
    add('vertebra','Foothold of the cypress',(-12.038,5,-31.182),46,.71)
    # Add a saddle where the pine broke through the original pier. Keep
    # the eastern edge of the carved fall clear along the entire path.
    add('acroterion','Root buttress',(5,6.7,-25))
    group('04   /   Pump hall repairs')
    for x in (5,10,15):
        add('roof','Fig gutter',(x,5.391,-22.778))
        add('capping','Roof behind the swallows',(x,5.387,-36.845))
    for x in (5,15):
        add('marineband','Ceramic toothing',(x,4.155,-36.546))
        add('stucco','Painted wall fragment',(x,2.231,-36.539),0,(.916,.89,1))
        add('stucco','Broken plaster return',(x,2.421,-22.172),0,(.929,.91,1))
    add('stucco','Vine scar',(17.077,2.296,-25.269),-90,(.82,.915,1))
    for x,z,r in [(16.61,-29.17,43),(3.31,-24.01,73),(3.74,-34.91,-33),(15.03,-36.13,22)]:
        add('debris','Roots lift stone',(x,0,z),r,.88)
    add('sprung','Tesserae in the vent',(4.29,.003,-35.139),17,1.25)
    group('05   /   Edge of the orchestra')
    for j in (-5,-4,-3,-2,2,3,4,5,6,7,8,9):
        add('corniche','Backrest / tribune',(12.5,0,-12.5),15*j)
    for x,z,r in [(21.188,-9.342,72),(20.225,-17.9,88),(7.152,-5.882,-9)]:
        add('debris','Vent debris',(x,0,z),r,.8)
    group('Office   /   Work surfaces')
    for x,y,z in [(-14.5,5,-2.5),(-16,5,.4),(14.9,0,-33),
                  (14,0,-26.54),(11,0,-6.6),(-32,0,-5.3)]:
        add('mensa','Marble facing',(x,y,z),0,(1,.93 if x==-32 else 1,1))

    group('06   /   Portico supports')
    for x in (-39.45,-24.55):
        for z in (-2.45,2.45):
            add('colonnette','Corner shaft',(x,0,z))
    for x in (-34.5,-29.5):
        add('colonnette','Rain post',(x,0,2.45))

    for side in (-1,1):
        add('wall','Kiln reveal',(-32+side*2.222,1.671,-7.383),0,(.142,.669,.736))
    add('lunette','Ceramic dawn',(-32,5.345,-7.25))
    for x in (-37,-27):
        add('verge','Stillwater cornice',(x,5,-7.5))
    add('stucco','Olive shadow',(-37.01,2.626,-7.10),0,(.981,1.08,1))
    add('stucco','Eroded edge',(-26.37,2.936,-7.10),0,(.747,.94,1))
