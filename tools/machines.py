"""Inspection fittings, musical instruments and personal effects.

Use metal on the hydraulic parts. Use the stone graph on the slipware,
glass, and bone dominoes to preserve the hand-painted vertex colours.
Shutter pivots are on the light axis. Both zero angles make the swallow.
For a point source scale both circular masks in direct proportion to
their distance from the filament. At 0.36 m per metre the clear cone
diverges by 17 degrees each side. Centre the handle on this same axis.
"""
from math import sin, cos, tau, pi, sqrt
from craft import Mesh
from devices import (finish,graver,relief_leaf,crown,turn, rxy, tone, cut, mark, bead, hoop, frame, oval,
                     pit, oxide, sea, patina, umber, copper, gold, honey, ink,
                     blue, red, shell, lime, tuff, ochre, shale, wood, heart, wet)

def rotate_up(m):
    m.p=[(x,z,-y) for x,y,z in m.p]
    return m

def revolve(m,p,n=36):
    """Vertical lathe. Keep the previous relief in world coordinates."""
    i=len(m.p)
    turn(m,p,n,wear=.07)
    m.p[i:]=[(x,z,-y) for x,y,z in m.p[i:]]

def _weight():
    # Ballast with brass gauge bands and a pair of stamped inspection seals.
    m=Mesh()
    rings=[]
    for i in range(-12,13):
        t=pi*i/36
        r=.259
        c=sea if i%5 else oxide
        if abs(i)<=1 or abs(i)==8: c=gold
        if abs(i) in (2,9): r=.251; c=umber
        if abs(i) in (3,7): c=copper
        if abs(i) in (4,6): c=patina
        rings.append((r*cos(t),r*sin(t),c))
    turn(m,[(0,-.224,pit)]+rings+[(0,.224,oxide)],36,wear=.14)
    for d in (-1,1):
        start=len(m.p)
        turn(m,[(0,.21,pit),(.131,.219,oxide),(.111,.238,copper),
                (.094,.249,honey),(.087,.25,gold),(.08,.249,blue),(0,.249,pit)],24)
        mark(m,1,(0,0),.252,.077)
        if d<0:
            m.p[start:]=[(-x,y,-z) for x,y,z in m.p[start:]]
    for j in range(24):
        # Barley-corn knurl on the broadest part of the sphere. These
        # inlays are flush and leave the 26 cm collision envelope intact.
        a=j*tau/24
        def pt(t,h):
            return (*rxy(a+t,sqrt(.26**2-h*h)),h)
        m.quad(pt(-.063,0),pt(0,-.017),pt(.063,0),pt(0,.017),oxide)
        if j%3==0:
            m.tri(pt(-.018,0),pt(.018,0),pt(0,.011),honey)
    return m

def _cradle():
    m=Mesh()
    revolve(m,[(0,0,pit),(.428,0,oxide),(.472,.033,sea),(.472,.069,gold),
               (.444,.084,patina),(.394,.093,oxide),(.394,.13,sea),(.434,.146,gold),
               (.443,.173,patina),(.43,.189,pit),(.324,.189,copper),(.317,.218,oxide),
               (.325,.232,sea),(.34,.328,patina),(.355,.364,gold),(.355,.391,gold),
               (.339,.403,sea),(.274,.402,copper),(.242,.359,umber),(.184,.279,pit),
               (.102,.226,pit),(0,.226,oxide)],40)
    for j in range(12):
        a=tau*j/12
        x,z=rxy(a,.377)
        m.cyl((x,.189,z),(x,.22,z),.028,copper,6,.023)
        x,z=rxy(a,.309)
        m.cyl((x,.402,z),(x,.437,z),.032,gold,8,.018)
        if j%3==0:
            x,z=rxy(a,.41)
            u,v=rxy(a,.336)
            m.cyl((x,.16,z),(u,.365,v),.04,sea,8,.063)
    return m

def _bell():
    # Broad open mouth, an actual interior, yoke ring and turned clapper.
    m=Mesh()
    revolve(m,[(.622,-.526,umber),(.693,-.526,gold),(.702,-.479,copper),
               (.648,-.452,sea),(.575,-.378,sea),(.559,-.337,gold),(.545,-.315,patina),
               (.531,-.283,oxide),(.471,-.127,sea),(.435,.034,patina),(.401,.257,sea),
               (.415,.273,gold),(.415,.289,oxide),(.402,.305,sea),(.385,.359,patina),
               (.311,.419,copper),(.16,.467,sea),(.141,.50,gold),(.132,.54,sea),
               (0,.54,pit),(0,.379,pit),(.29,.341,oxide),(.336,.259,oxide),(.354,.031,oxide),
               (.414,-.199,sea),(.495,-.373,oxide),(.566,-.477,copper)],48)
    revolve(m,[(0,-.775,umber),(.047,-.767,copper),(.067,-.741,patina),(.059,-.63,oxide),
               (.162,-.586,copper),(.194,-.502,gold),(.186,-.45,copper),(.111,-.384,oxide),
               (.045,-.35,pit),(.045,.393,oxide),(0,.393,pit)],24)
    hoop(m,.126,.029,0,gold,24,0,.621)
    # The trunnion follows the arcuate slot in the fixed yoke.
    m.cyl((0,.621,-.221),(0,.621,.061),.056,oxide,16)
    bead(m,0,.621,.084,.064,gold,8)
    # Lost-wax olive reliefs between the cast ribs. The slender crown
    # carries the matching maker's mark on each side of the bell.
    for j in range(12):
        i=len(m.p)
        pts=[(0,-.265),(.095,-.081),(.055,.006),(.071,.097),(0,.234),(-.071,.097),(-.055,.006),(-.095,-.081)]
        cut(m,pts,0,oxide,.016)
        cut(m,[(0,-.208),(.067,-.082),(0,.186),(-.067,-.082)],.002,sea)
        if j in (0,3,6,9):
            cut(m,oval(0,-.032,.114,.145,20),.013,gold,.019,umber)
            cut(m,oval(0,-.032,.104,.13,20),.015,blue)
            mark(m,0,(0,-.032),.021,.101)
        else:
            relief_leaf(m,(0,-.182),(.012,.141),.038,.003,.014,gold,.08,7)
        relief_leaf(m,(.082,-.213),(.127,.153),.038,.007,.024,sea,-.047,7)
        a=tau*j/12
        def bend(x,y,z):
            r=.451-.185*y+.52*y*y+z
            return r*sin(a+x/r),y,r*cos(a+x/r)
        m.p[i:]=[bend(*p) for p in m.p[i:]]
    # Fine score lines below the bell shoulder.
    revolve(m,[(.397,.243,oxide),(.412,.244,copper),(.415,.251,gold),(.4,.258,oxide)],40)
    revolve(m,[(.583,-.405,oxide),(.612,-.405,copper),(.607,-.393,gold),(.585,-.39,oxide)],40)
    return m

def _handle():
    m=Mesh()
    turn(m,[(.24,-.032,umber),(.305,-.033,copper),(.322,-.014,gold),(.32,.014,honey),
            (.305,.036,gold),(.27,.038,copper),(.245,.025,umber)],40)
    turn(m,[(0,-.241,pit),(.068,-.241,sea),(.076,-.034,oxide),(.106,-.01,patina),
            (.108,.041,gold),(.077,.074,blue),(0,.074,pit)],24)
    for j in range(5):
        f=frame(pi/2+j*tau/5)
        cut(m,[f(p) for p in [(.059,-.042),(.143,-.013),(.186,-.011),(.212,-.023),
                               (.253,-.056),(.271,.031),(.175,.045),(.128,.04),(.063,.043)]],
            .024,patina,.055,oxide)
        relief_leaf(m,f((.084,.003)),f((.246,.012)),.017,.025,.012,sea,.078,5)
        x,y=f((.279,0))
        bead(m,x,y,.024,.041,copper,8)
        # Worn recesses in the brass indicate the direction of rotation.
        for step in (-.18,.18):
            g=frame(pi/2+j*tau/5+step)
            cut(m,[g(p) for p in [(.268,.032),(.289,-.033),(.303,.034),(.287,.003)]],.039,umber)
    bead(m,0,0,.049,.079,gold,6)
    turn(m,[(0,.026,umber),(.028,.026,sea),(.032,.069,copper),(.043,.093,gold),
            (.044,.105,umber),(.039,.109,copper),(.034,.125,gold),(.035,.167,honey),
            (.043,.201,gold),(.05,.211,umber),(.051,.221,honey),(.042,.241,gold),
            (.032,.247,patina),(0,.247,oxide)],20,0,.277)
    bead(m,0,.277,.018,.25,gold,6)
    return m

def shutter(side):
    """Two non-overlapping pierced masks. Solid profiles do the casting.
    A tapered support joins each wing tip to the bezel. The cutout
    centred at (0,0) is wide enough to illuminate the entire remote valve.
    """
    m=Mesh()
    turn(m,[(.834,-.054,sea),(.973,-.054,gold),(.998,-.035,patina),
            (.998,.035,gold),(.973,.054,sea),(.854,.054,copper),(.834,.036,oxide)],48)
    for i in range(24):
        a=i*tau/24
        x,y=rxy(a,.914)
        if i%3==0: bead(m,x,y,.033,.056,gold,7)
        else:
            f=frame(a)
            cut(m,[f(p) for p in [(.858,0),(.915,-.043),(.964,0),(.915,.043)]],.057,ink)
    for i in (0,1,2):
        a=i*tau/3
        f=frame(a)
        path=[(*f((.913,v)),z) for v,z in [(-.157,.054),(-.157,.121),(-.113,.153),(.113,.153),(.157,.121),(.157,.054)]]
        crown(m,path,[.043,.028,.035,.035,.028,.043],
              [sea,copper,gold,honey,gold,copper],10)
        for v in (-.154,.154):
            x,y=f((.913,v))
            turn(m,[(.029,.054,oxide),(.054,.054,sea),(.041,.086,gold),
                    (.029,.087,oxide)],12,x,y)
    # Asymmetric dark silhouettes are readable in silhouette alone.
    edge=[(-.013,.256),(.075,.238)]
    if side>0: edge.extend([(.181,.177),(.115,.171)])
    edge.extend([(.136,.135),(.296,.261),(.493,.344),(.751,.42),(.716,.37),(.534,.237),
                 (.399,.077),(.243,-.076),(.137,-.135),(.116,-.216),(.286,-.543),(.167,-.451),
                 (-.013,-.327),(-.013,-.206),(.088,-.102),(.126,0),(.082,.098),(-.013,.184)])
    def deco(ps,z,col,depth=0):
        cut(m,[(x*side,y) for x,y in ps],z,col,depth,umber)
    deco(edge,.017,patina,.034)
    deco([(.184,.098),(.375,.246),(.604,.34),(.414,.199),(.329,.096),(.206,-.008)],.019,oxide)
    deco([(.179,.03),(.302,.097),(.221,.026),(.167,-.03)],.021,gold)
    deco([(.136,-.292),(.166,-.37),(.226,-.46)],.022,honey)
    x,y=.055*side,.209
    if side>0: bead(m,x,y,.015,.021,gold)
    return m

def _catch():
    m=Mesh()
    turn(m,[(0,-.204,oxide),(.368,-.204,sea),(.469,-.154,patina),(.49,-.105,sea),
            (.476,-.04,oxide),(.511,-.008,gold),(.51,.06,honey),(.464,.102,copper),
            (.427,.088,sea),(.371,.067,oxide),(.346,.073,red),(.283,.072,shell),
            (.243,.06,blue),(.207,.047,red),(.151,.026,umber),(.109,.012,pit),(0,.012,oxide)],40)
    for j in range(12):
        a=j*tau/12
        bead(m,*rxy(a,.397),.022,.088,gold)
        f=frame(a)
        cut(m,[f(p) for p in [(.246,0),(.278,-.026),(.278,.026)]],.076,red)
    mark(m,1,(0,0),.021,.115)
    return m


def _pipe():
    m=Mesh()
    # Drawn copper core. Interrupted brass gives the elbows a pair of
    # broad, bright striking faces. Fine scratches record off-centre taps.
    m.cyl((-.596,0,0),(.596,0,0),.078,'#844429',28)
    for side in (-1,1):
        section=[(.143,.08,umber),(.172,.08,copper),(.183,.085,sea),(.19,.085,copper),
                 (.197,.082,gold),(.222,.084,honey),(.24,.082,gold),(.248,.084,copper),
                 (.259,.082,honey),(.285,.083,gold),(.313,.082,copper),(.339,.082,oxide),
                 (.352,.086,sea),(.367,.086,gold),(.374,.086,sea),(.398,.089,oxide),
                 (.416,.098,patina),(.439,.112,sea),(.478,.119,copper),(.489,.129,oxide),
                 (.498,.143,sea),(.549,.144,patina),(.56,.14,copper),(.567,.155,gold),
                 (.579,.155,copper),(.584,.126,oxide),(.589,.096,sea),(.591,.08,copper),
                 (.597,.064,oxide)]
        crown(m,[(x*side,0,0) for x,r,c in section],[r for x,r,c in section],
              [c for x,r,c in section],22)
        for j in range(3):
            x=side*(.209+j*.033)
            graver(m,[(x-a*side,b) for a,b in [(.005,.013),(.001,.006),(.003,.001),
                   (.014,-.004)]],[.0003,.001,.002,.0002],.084,'#a46f38')
        # A two-beat rhythm cast into the end cheeks.
        for k in range(12):
            a=k*tau/12
            y,z=rxy(a,.126)
            m.cyl((.584*side,y,z),(.599*side,y,z),.011,gold if k%3 else oxide,7,.008)
        x=.482*side
        m.box((x,0,-.151),(.196,.472,.057),oxide)
        m.box((x,0,-.092),(.146,.449,.065),patina)
        for y in (-.181,.181):
            bead(m,x,y,.031,-.055,copper)
            bead(m,x,y,.016,-.044,gold,6)
        for y in (-.23,.23):
            m.box((x,y,-.119),(.222,.03,.119),sea)
    turn(m,[(0,.05,pit),(.141,.05,sea),(.138,.079,patina),(.126,.094,oxide),
            (.12,.107,gold),(.104,.119,blue),(0,.119,pit)],32)
    mark(m,0,(0,0),.124,.098)
    return m

def _manifold():
    m=Mesh()
    # A divided penstock. Four bronze take-offs and operating indicators.
    for side in (-1,1):
        m.cyl((0,0,0),(side*.8,0,0),.112,sea,18)
        m.cyl((0,0,0),(0,side*.8,0),.143,oxide,20)
        for x in (0,1):
            def p(t):
                return x*side*t,(1-x)*side*t,0
            r=.143 if x else .168
            for t in (.46,.713):
                m.cyl(p(t),p(t+.061),r,patina,18,r+.018)
                m.cyl(p(t+.060),p(t+.072),r+.024,gold,18)
    turn(m,[(0,-.204,oxide),(.29,-.204,sea),(.324,-.17,patina),(.324,.128,copper),
            (.287,.206,sea),(.245,.238,gold),(.227,.247,pit),(.211,.223,shell),(0,.223,pit)],32)
    for j in range(17):
        a=-pi/6+j*pi/12
        f=frame(a)
        cut(m,[f(p) for p in [(.14 if j%4==0 else .166,-.006),(.197,-.011),(.197,.011),(.17,.006)]],.225,red if j<4 else ink)
    cut(m,[(-.141,.082),(.007,.013),(.056,-.038),(-.012,-.017)],.229,red)
    bead(m,0,0,.026,.232,copper)
    for j in range(8): bead(m,*rxy(j*tau/8,.295),.022,.192,gold,6)
    return m

def wrap(m,i,surface):
    """Subdivide slip transfers before wrapping onto thrown clay."""
    points=m.p[i:]
    colors=m.c[i:]
    del m.p[i:],m.c[i:],m.uv[i:]
    def paint(a,b,c,color):
        if abs(a[0]-b[0])>.011:
            p=tuple((x+y)*.5 for x,y in zip(a,b))
            paint(a,p,c,color)
            paint(p,b,c,color)
        elif abs(b[0]-c[0])>.011 or abs(a[0]-c[0])>.011:
            paint(b,c,a,color) if abs(b[0]-c[0])>.011 else paint(c,a,b,color)
        else: m.tri(surface(*a),surface(*b),surface(*c),color)
    for j in range(0,len(points),3): paint(*points[j:j+3],colors[j])

def _cup():
    m=Mesh()
    # The rim is pinched and chipped right through to the earthenware body.
    revolve(m,[(0,.002,shale),(.063,.002,ochre),(.065,.011,blue),
               (.062,.018,shell),(.067,.029,blue),(.071,.035,shell),
               (.085,.092,shell),(.09,.131,blue),(.091,.14,red),(.092,.144,shell),
               (.094,.162,blue),(.095,.173,blue),(.093,.179,blue),
               (.086,.179,shell),(.084,.172,lime),(.082,.127,lime),(.076,.076,tuff),
               (.058,.032,ochre),(.044,.021,tuff),(0,.021,pit)],64)
    for i,(x,y,z) in enumerate(m.p):
        if y>.142 and z>.03:
            chip=max(0,1-abs(x+.028)/.03)
            x+=.0015*chip
            y-=.024*chip*(y-.142)/.037
            if chip>.075 and y>.15: m.c[i]=(0.84,.53,.29)
        m.p[i]=(x*(1+.008*sin(y*183)),y+.0015*sin(x*71)*(y/.18),z+.0011*sin(y*149))
    # Two-finger loop, flared where the potter pressed it into the clay.
    grip=[(.081,.128,.002),(.098,.142,.003),(.115,.145,.004),
          (.132,.14,.005),(.143,.131,.005),(.151,.117,.006),
          (.152,.101,.006),(.149,.084,.005),(.14,.069,.004),
          (.124,.057,.003),(.109,.049,.002),(.091,.043,.002),(.069,.047,0)]
    crown(m,grip,[.019,.015,.013,.012,.011,.010,.010,.01,.01,.011,.013,.015,.017],
          [shell,blue,blue,blue,blue,blue,blue,blue,blue,blue,blue,blue,shell],16)
    i=len(m.p)
    mark(m,0,(0,.087),0,.06,color=blue,ground=red)
    for d in (-1,1):
        # Painted olive branches in two different slip colours.
        graver(m,[(d*x,y) for x,y in [(.034,.055),(.056,.071),(.067,.083),
                                      (.081,.105),(.083,.116)]],
               [.0008,.0014,.0016,.0011,.0001],0,blue)
        for j in range(4):
            x=d*(.046+.009*j)
            y=.062+.01*j
            cut(m,oval(x+d*.008,y-.004,.0032,.0095,9,-d*.91),0,red)
            cut(m,oval(x-d*.009,y+.011,.003,.009,9,d*.04),0,blue)
        cut(m,oval(d*.082,.116,.004,.006,10,d*.05),0,red)
    # The visible hairline runs out of the notched lip, across the
    # stripe, and stops just short of the bird's right wing.
    graver(m,[(-.029,.153),(-.025,.138),(-.029,.129),(-.023,.12),(-.026,.113)],
           [.0014,.001,.0008,.0006,.0001],.0003,shale)
    def glaze(x,y,z):
        if y<=.092:r=.085+.245*(y-.092)
        else:r=.085+.13*(y-.092)
        a=x/r
        r+=.0018+z
        return (r*sin(a)*(1+.008*sin(y*183)),y+.0015*sin(x*71)*(y/.18),
                r*cos(a)+.0011*sin(y*149))
    wrap(m,i,glaze)
    return m

def _glass():
    m=Mesh()
    # Blown dark aquamarine with a silvered chasing lip. Interior fill
    # surface at y=.143 and the ripple pivot immediately above.
    aqua='#479a9b'
    revolve(m,[(0,0,oxide),(.068,0,sea),(.071,.012,patina),(.068,.022,aqua),
               (.072,.143,oxide),(.074,.17,patina),(.074,.176,lime),(.068,.176,sea),
               (.067,.143,blue),(0,.143,pit)],32)
    for j in range(16):
        x,z=rxy(j*tau/16,.069)
        m.cyl((x,.028,z),(x,.138,z),.003,patina,6,.004)
    return m

def _ripple():
    m=Mesh()
    hoop(m,.056,.0021,0,shell,24)
    hoop(m,.033,.0014,0,shell,24)
    return rotate_up(m)

def _yeast():
    m=Mesh()
    # Slipware with a cloth cap, tie-string and a hand-painted ear of barley.
    revolve(m,[(0,.001,ochre),(.075,.001,shale),(.08,.014,red),(.077,.026,tuff),
               (.098,.06,honey),(.105,.071,blue),(.118,.147,blue),(.112,.193,copper),
               (.11,.199,blue),(.1,.216,shell),(.074,.244,tuff),(.076,.274,wood),
               (.084,.293,lime),(.081,.319,shell),(0,.324,shale)],28)
    # The crock was protected by a folded square of linen and tied up
    # in a hurry, with one loop of the binding still hanging free.
    for j in range(36):
        def p(i,row):
            a=i*tau/36
            pleat=sin(8*a+.33)+.27*sin(15*a)
            brim=.218+.023*cos(a*4)+.009*sin(a*7)
            r,y=[(.094+.012*pleat,brim),(.09+.006*pleat,.252),
                 (.081+.002*pleat,.277),(.092+.003*pleat,.302),
                 (.087+.002*pleat,.321),(.065,.327)][row]
            x,z=rxy(a,r)
            return x,y,z
        c=tone(lime,.91+.065*sin(j*1.7))
        for k in range(5):
            m.quad(p(j,k),p(j,k+1),p(j+1,k+1),p(j+1,k),c)
        m.tri(p(j,5),(0,.334,0),p(j+1,5),shell)
    revolve(m,[(.076,.263,pit),(.091,.265,copper),(.091,.273,wood),(.074,.274,pit)],30)
    crown(m,[(-.001,.269,.087),(.017,.286,.094),(.042,.276,.091),
             (.033,.262,.094),(.011,.265,.099),(.022,.223,.111),(.008,.207,.116)],.0038,wood)
    for side in (0,pi):
        i=len(m.p)
        cut(m,[(-.002,.078),(-.002,.188),(.002,.188),(.002,.078)],0,honey)
        for j in range(4):
            for d in (-1,1):
                cut(m,oval(d*.014,.106+j*.021,.007,.019,9,-d*.72),0,shell if j<3 else honey)
        def glaze(x,y,z):
            r=.12-.15*abs(y-.147)+z
            return x*cos(side),y,sqrt(r*r-x*x)*cos(side)
        wrap(m,i,glaze)
    return m

def domino(a,b):
    # Individual floor pivot. Authored arrangement and score are preserved
    # as independent Stage poses so the game can be laid out by hand.
    m=Mesh()
    poly=[(-.091,.049),(-.098,.042),(-.098,-.042),(-.091,-.049),(.091,-.049),(.098,-.042),(.098,.042),(.091,.049)]
    cut(m,poly,.024,shale,.024,wet)
    cut(m,[(x*.977,y*.964) for x,y in poly],.032,shell,.01,tuff)
    for y in (-.043,.043):
        graver(m,[(-.087,y),(-.065,y),(.08,y),(.089,y)],[.0001,.0009,.0009,.0001],.0325,tuff)
    m.box((0,0,.031),(.002,.091,.004),wood)
    bead(m,0,0,.006,.033,copper)
    def marks(count,x):
        dots=[(0,0)] if count%2 else []
        if count>=2: dots.extend([(-1,1),(1,-1)])
        if count>=4: dots.extend([(-1,-1),(1,1)])
        if count>=6: dots.extend([(1,0),(-1,0)])
        for s,t in dots:
            cut(m,oval(x+s*.024,t*.024,.007,.007,10),.033,ink)
    marks(a,-.048)
    marks(b,.048)
    return rotate_up(m)

def build():
    parts={name:globals()['_'+name]() for name in
           'bell weight cradle handle catch pipe manifold glass ripple cup yeast'.split()}
    parts.update(shutterL=shutter(-1),shutterR=shutter(1),
                 domino=domino(6,2),domino25=domino(2,5),domino55=domino(5,5))
    return {key:finish(m,key not in ("cup","yeast","glass","ripple","domino","domino25","domino55"),2.1) for key,m in parts.items()}

