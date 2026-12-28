"""Civic fixtures, all stone. Floor origins use y=0, front faces +Z.

pedestal    3.8 x 1.2 x .8 with inclined lectern at (0,1.43,.01), X -25°.
shelter     Match the swallow yaw. Its opening is at y=2.10, z=0.
threshold   Match the walkable joint yaw, opening centre y=1.50, z=0.
trough      1 m from z=0 to z=1. Rim .25, interior bottom .08, width .38.
bellbath    Radius 1.06. Interior bottom y=.27 and rim y=.64.
"""
from random import Random
from math import cos, sin, pi, tau
from craft import Mesh
from stone import T, M, B, R, D, V, C, Y, value, mix, join, cornice, smooth_carving


def inlay(m, x, y, z, length, h, n, seed=42):
    """An enamel lozenge chain on a forward-facing incision."""
    rng=Random(seed)
    m.box((x,y,z),(length,h+.021,.014),D)
    for i in range(n):
        u=x+length*((i+.5)/n-.5)
        a=length*.458/n
        b=h/2
        def pt(du,dv):
            return (u+du,y+dv,z+.009)
        tile = rng.choice([V,V,V,Y])
        m.tri(pt(-a,0),pt(0,-b),pt(a,0),value(tile,rng.uniform(.78,1.1)))
        m.tri(pt(-a,0),pt(a,0),pt(0,b),value(tile,rng.uniform(1.1,1.32)))


from devices import (graver,relief_leaf,finish,calcify,turn,hoop,bead,
                     cut,frame,blue,sea,gold,honey,copper,patina,oxide,ink)


def scar(m,x,y,z,s,seed):
    """Small dovetailed repair with two chipped seams under the bronze."""
    rng=Random(seed)
    knots=[(x+rng.uniform(-.08,.08)*s,y+t*s) for t in (-.5,-.37,-.22,-.13,-.04,.08,.22,.35,.5)]
    graver(m,knots,[0,.004,.009,.012,.007,.01,.018,.007,0],z,B)
    p=knots[4]
    cut(m,[(p[0]+u*s,p[1]+v*s) for u,v in
           [(-.181,-.062),(-.02,-.034),(.159,-.069),(.159,.068),(-.018,.034),(-.181,.069)]],
        z+.003,oxide,.007)
    for t in [-.124,.116]:
        bead(m,p[0]+s*t,p[1],min(.013,.025*s),z+.006,copper,6)


def medallion(m,x,y):
    """Compass rose backing. Visible on the one-collar Weigh House desk."""
    turn(m,[(0,.395,B),(.405,.395,V),(.386,.412,Y),(.367,.416,D),
            (.346,.417,M),(.3,.416,T),(.112,.415,B),(0,.415,D)],36,x,y)
    for j in range(12):
        t=tau*j/12
        f=frame(t,1,x,y)
        relief_leaf(m,f((.067,0)),f((.321,0)),.045,.417,.013,
                    C if j%2==0 else '#967e5b',.023,5)
        cut(m,[f(a) for a in [(.323,0),(.339,-.023),(.35,0),(.339,.023)]],
            .418,V if j%2 else Y)
    bead(m,x,y,.085,.417,patina,10)


def palmette(m,x,y,z,h,s):
    """Two carved fronds on a narrow pilaster, reversed at the lintel."""
    for d in (-1,1):
        for j in range(3):
            relief_leaf(m,(x,y+s*h*(.09+j*.212)),(x+d*.068,y+s*h*(.304+j*.226)),
                        .023,z,.027,C if j%2 else T,d*s*.09,6)
    relief_leaf(m,(x,y+s*h*.35),(x,y+s*h*.89),.031,z+.005,.024,C,0,6)


def pedestal():

    m = Mesh()
    rng = Random(341)
    # A rebated limestone foot, three leaf-veined slabs and a lintel. The
    # shelf stops short of the lectern so the animated tile remains clear.
    cornice(m,0,0,[
        (0,1.895,.398,'#837868'),(.116,1.895,.398,T),(.151,1.87,.358,M),
        (.18,1.87,.358,V),(.196,1.844,.335,T),(.24,1.84,.335,T)])
    for k,(left,right) in enumerate([(-1.85,-.645),(-.645,.645),(.645,1.85)]):
        x=(left+right)/2
        w=(right-left)/2
        c=[T,M,T][k]
        cornice(m,x,0,[
            (.24,w-.01,.302,B),(.265,w-.002,.334,c),(.932,w-.002,.334,c),
            (.946,w-.019,.313,M),(.968,w-.019,.313,M)])
        if k==1:
            # Polished backing for the address tile.
            m.box((x,.794,.363),(.91,.473,.071),D)
            m.box((x,.794,.398),(.84,.406,.017),'#ddceab')
            for i in [-1,1]:
                m.box((x+i*.402,.774,.409),(.02,.36,.008),Y)
        else:
            for i in range(7):
                u=x-.48+i*.16
                m.box((u,.509,.34),(.082,.32,.047),value(M,rng.uniform(.87,1.05)))
    inlay(m,0,.310,.341,3.55,.047,28)
    cornice(m,0,0,[
        (.961,1.85,.34,B),(.983,1.89,.398,M),(1.034,1.89,.398,T),
        (1.053,1.888,.373,M)])
    cornice(m,0,-.17,[
        (1.05,1.848,.18,T),(1.14,1.848,.18,T),(1.17,1.88,.209,M),
        (1.2,1.875,.203,M)])
    for sign in [-1,1]:
        x=sign*.942
        # A porcelain collar in relief under the separate bronze dial.
        m.cyl((x,1,.25),(x,1,.383),.467,D,40,.458)
        m.cyl((x,1,.378),(x,1,.409),.444,M,40,.42)
        for j in range(17):
            t=j*tau/17
            m.cyl((x+.437*cos(t),1+.437*sin(t),.383),
                  (x+.437*cos(t),1+.437*sin(t),.398),.011,Y,6)
        medallion(m,x,1.)
        x=1.698*sign
        cornice(m,x,0,[
            (.233,.139,.364,B),(.291,.166,.386,M),(.343,.123,.371,T),
            (.903,.123,.371,B),(.938,.151,.392,M),(.961,.145,.373,M)])
        m.box((x,.617,.373),(.135,.514,.01),'#b8a78d')
        inlay(m,x,1.085,.013,.29,.058,3)
        scar(m,x,.632,.386,.31,sign+327)
        palmette(m,x,.515,.39,.276,1)
    calcify(m,(-1.787,.132),(1.803,.132),.373,.029,627,'#9c947c')
    # Tile bedding and protective band. Local Z here is the front normal
    # (0, sin(25°), cos(25°)). Keep this face clear for the textured mesh.
    a=25*pi/180
    def pt(x,y,z):
        return (x,1.43+y*cos(a)+z*sin(a),.01-y*sin(a)+z*cos(a))
    def plaque(w,h,z0,z1,c):
        def edge(z):
            return [pt(-w,-h,z),pt(w,-h,z),pt(w,h,z),pt(-w,h,z)]
        m.quad(*edge(z1),c)
        m.quad(*edge(z0)[::-1],c)
        join(m,edge(z1),edge(z0),c)
    plaque(.855,.453,-.128,-.058,B)
    plaque(.844,.44,-.059,-.029,Y)
    plaque(.825,.421,-.03,-.011,D)
    for side in [-1,1]:
        m.cyl((side*.66,1,-.276),pt(side*.66,.255,-.082),.049,D,10)
        m.cyl((side*.57,1,-.27),pt(side*.57,-.11,-.071),.035,V,8)
    return m


def shelter():
    m=Mesh()
    # A freestanding spring head. Keep the bore open through the back, and
    # the sightline through the wing tips open towards the upper aqueduct.
    cornice(m,0,-.466,[
        (0,1.604,.59,'#797868'),(.093,1.604,.59,T),(.128,1.566,.543,M),
        (.211,1.54,.531,T),(.273,1.483,.461,'#aaa087'),
        (.536,1.483,.461,T),(.59,1.536,.503,T),(.636,1.536,.503,M),
        (.682,1.471,.465,T),(.866,1.397,.383,M)])
    inlay(m,0,.406,.001,2.87,.122,17)
    for side in [-1,1]:
        x=side*1.12
        cornice(m,x,-.732,[
            (.65,.324,.314,T),(.917,.314,.31,M),(.99,.247,.27,T),
            (2.18,.227,.256,T),(2.211,.239,.274,B),
            (2.36,.318,.328,M)])
        m.cyl((side*1.231,.691,-.661),(side*2.584,2.87,-.708),.103,B,12)
        m.cyl((side*1.291,.79,-.82),(side*1.897,2.067,-.652),.086,V,12)
    # Hydraulic service ring, behind the actuated throat.
    n=36
    last=None
    for z,r,col in [(-.536,.851,V),(-1.193,.851,D),(-1.193,1.207,B),
                    (-1.094,1.266,T),(-.791,1.266,M),(-.718,1.317,T),
                    (-.619,1.317,M),(-.53,1.178,T),(-.536,.851,V)]:
        pts=[(r*cos(tau*i/n),2.10+r*sin(tau*i/n),z) for i in range(n)]
        if last:
            join(m,pts,last,col)
        last=pts
    # Cast holdfasts and a stopped service collar on the rear side.
    i=len(m.p)
    turn(m,[(.851,1.18,D),(1.174,1.18,B),(1.154,1.206,oxide),
            (1.107,1.225,sea),(.921,1.233,gold),(.883,1.261,copper),(.851,1.255,oxide)],
            48,0,2.10)
    for j in range(12):
        a=j*tau/12
        x,y=1.016*cos(a),2.1+1.016*sin(a)
        bead(m,x,y,.048,1.239,gold,6)
        f=frame(a,1,0,2.1)
        cut(m,[f(p) for p in [(.951,.179),(1.015,.121),(1.05,.164),
                                (1.011,.256)]],1.242,patina)
    m.p[i:]=[(-x,y,-z) for x,y,z in m.p[i:]]
    # Interrupted courses, old water line, salt drips and a copper patch.
    for x in (-.627,.067,.483,1.277):
        m.box((x,.417,-.004),(.009,.25,.014),B)
    scar(m,-1.117,.436,.006,.192,268)
    calcify(m,(-1.54,.122),(1.52,.122),.073,.077,8,'#797f6d')
    calcify(m,(-1.386,.226),(1.412,.226),.016,.039,7,'#8ba086')
    for d in (-1,1):
        m.box((1.443*d,.762,-.336),(.058,.102,.49),B)
    return m


def threshold():
    m=Mesh()
    # Keep the sill flush. Only the two buttresses rise out of walking height.
    cornice(m,0,0,[
        (-.12,2.053,.697,B),(.006,2.053,.697,T),
        (.019,2.024,.662,M)])
    for z in [-.513,.513]:
        m.box((0,.022,z),(2.608,.007,.102),D)
        for k in range(22):
            m.box(((k-10.5)*.118,.027,z),(.094,.006,.047),V if k%3 else Y)
    for sign in [-1,1]:
        x=sign*1.66
        cornice(m,x,0,[
            (.009,.401,.675,B),(.128,.398,.675,T),
            (.212,.379,.602,T),(.256,.369,.584,M),(.312,.288,.472,T)])
        x=sign*1.747
        cornice(m,x,0,[
            (.295,.237,.438,T),(.397,.258,.486,M),
            (.48,.191,.401,T),(1.36,.191,.401,T),
            (1.405,.203,.417,M),(1.467,.203,.417,B),
            (1.51,.179,.387,T),(2.63,.171,.383,T),
            (2.678,.22,.44,M),(2.771,.22,.44,T),
            (2.842,.161,.36,T),(3.02,.161,.36,T),
            (3.06,.205,.407,T),(3.12,.183,.38,M)])
        for y in [.57,1.262,2.55]:
            inlay(m,x,y,.405 if y<2 else .387,.325,.075,3)
        for j,y in enumerate([.874,2.04]):
            z=.413 if j==0 else .393
            cut(m,[(x-.149,y-.252),(x,y-.284),(x+.149,y-.252),
                   (x+.149,y+.251),(x,y+.292),(x-.149,y+.251)],z,T,.038,B)
            cut(m,[(x-.127,y-.238),(x,y-.262),(x+.127,y-.238),
                   (x+.127,y+.236),(x,y+.264),(x-.127,y+.236)],
                z+.004,'#958269')
            palmette(m,x,y-.247 if j==0 else y+.247,z+.005,.514,1 if j==0 else -1)
            # The rear carving is less polished. The portal is also
            # approached from its service side on the way back.
            i=len(m.p)
            palmette(m,-x,y-.246 if j==0 else y+.246,z,.494,1 if j==0 else -1)
            m.p[i:]=[(-u,v,-w) for u,v,w in m.p[i:]]
        scar(m,x+.049*sign,1.663,.389,.293,33+sign)
        calcify(m,(x-.39,.046),(x+.263,.046),.678,.035,36+sign,'#949681')
        for h in (1.44,2.731):
            for k in (-1,0,1):
                a=x+.126*k
                cut(m,[(a-.052,h),(a,h-.036),(a+.052,h),(a,h+.036)],
                    .422 if h<2 else .449,Y if k==0 else D)
    return m


def trough():
    m = Mesh()
    rng = Random(57)
    # Straight, sweepable section. Its open ends line up without an extra
    # raised coping. Fairly broad mosaic stays visible at glancing angles.
    m.box((0,.038,.5),(.38,.076,1),B)
    for s in [-1,1]:
        edge=[(.19,.076,T),(.19,.225,M),(.181,.25,M),
              (.123,.25,M),(.114,.232,T),(.114,.106,V),
              (.082,.078,D),(.082,.076,D)]
        for i in range(2):
            def point(p,z):
                return (s*p[0],p[1],z)
            for k,pt in enumerate(edge):
                if k==0:continue
                u=edge[k-1]
                a,b=i*.5,(i+1)*.5
                face=[point(u,a),point(pt,a),point(pt,b),point(u,b)]
                m.quad(*(face if s==1 else face[::-1]),value(u[2],rng.uniform(.88,1.03)))
        for z in (0,1):
            centre=(.157*s,.15,z)
            for k,pt in enumerate(edge):
                a,b=point(edge[k-1],z),point(pt,z)
                if s*(z-.5)>0:
                    m.tri(centre,a,b,T)
                else:
                    m.tri(centre,b,a,T)
        m.box((.076*s,.077,.5),(.022,.004,1),Y)
    for i in range(12):
        m.box((0,.078,(i+.5)/12),(.124,.004,.08),
              value('#ee5928',rng.uniform(.86,1.08)))
    for s in (-1,1):
        for t in (.026,.964):
            m.box((s*.151,.251,t),(.074,.009,.043),V)
            m.box((s*.19,.154,t),(.009,.194,.043),B)
            m.cyl((s*.189,.17,t),(s*.201,.17,t),.014,Y,6)
    return m


def bellbath():
    m=Mesh()
    rng=Random(399)
    # A turned limestone bowl. The glossy ceramic liner carries 24 scallops
    # in radial relief. Centre remains clear for the Stage bell and its float.
    n=72
    last=None
    for y,r,col,fluting in [
        (0,.667,B,0),(.044,.692,T,0),(.099,.686,M,0),
        (.132,.561,T,0),(.165,.543,B,0),(.177,.582,M,0),
        (.256,.804,T,.016),(.291,.863,M,.036),(.423,.983,M,.052),
        (.505,1,T,.008),(.518,1,D,0),(.558,1,V,0),
        (.559,1.033,M,0),(.607,1.06,T,0),(.636,1.046,M,0),
        (.64,.917,M,0),(.611,.9,Y,0),(.581,.9,V,0),
        (.433,.86,'#69afa1',0),(.297,.684,'#347475',0),
        (.27,.558,D,0)]:
        def pos(i):
            t=tau*i/n
            rad=r-(i%3==0)*fluting
            return (rad*cos(t),y,rad*sin(t))
        pts=[pos(i) for i in range(n)]
        if last:
            join(m,last,pts,lambda i:value(col,rng.uniform(.95,1.03)))
        else:
            for i in range(n):
                m.tri((0,0,0),pts[i-1],pts[i],B)
        last=pts
    for i in range(n):
        m.tri((0,.27,0),last[i],last[i-1],D)
    for i in range(24):
        a=(i+.5)*tau/24
        def facet(angle,y):
            return (1.006*cos(angle),y,1.006*sin(angle))
        m.quad(facet(a,.519),facet(a-.092,.537),facet(a,.557),
               facet(a+.092,.537),Y if i%3 else C)
    # Interrupted blue tesserae at the waterline, brass overflow and
    # drain grate. Keep the bowl narrow where it meets the stile.
    for j in range(32):
        a=tau*j/32
        def corner(t,r):
            return r*cos(t),.642,r*sin(t)
        # The lip has a very slight inward pitch.
        m.quad(corner(a,.972),corner(a+.179,.972),corner(a+.179,1.009),
               corner(a,1.009),value(V if j%8 else Y,rng.uniform(.79,1.08)))
    for j in range(12):
        a=tau*j/12
        x,z=.394*cos(a),.394*sin(a)
        m.cyl((x,.264,z),(x,.279,z),.042,D,10)
    m.cyl((0,.264,0),(0,.283,0),.302,oxide,32)
    m.cyl((0,.282,0),(0,.294,0),.277,Y,32)
    for j in range(9):
        x=.051*(j-4)
        m.box((x,.295,0),(.024,.005,2*(.256**2-x*x)**.5),D)
    return m



def build():
    return {f.__name__:finish(f(),False,.78) for f in
            [pedestal,shelter,threshold,trough,bellbath]}


