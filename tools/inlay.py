"""Pierced shaft paving, aqueduct bridge fret and original support fittings."""
from math import pi, tau, sin, cos, hypot
from random import Random
from craft import Mesh
from devices import (finish,graver,cut,tone,gold,sea,patina,oxide,ink,copper,honey,
                     bead,crown,turn,relief_leaf,calcify,blue,shale,umber)


def shaftbed(x):
    m=Mesh()
    rng=Random(31 if x==0 else 208)
    # Project rays from the curb to each edge of the rectangular module.
    pts=[]
    border=[(-2.5,-2.5),(-2.5,2.5),(2.5,2.5),(2.5,-2.5),(-2.5,-2.5)]
    for a,b in zip(border,border[1:]):
        for i in range(24):
            dx=a[0]+(b[0]-a[0])*i/24-x
            dz=a[1]+(b[1]-a[1])*i/24-1.55
            l=hypot(dx,dz)
            pts.append([(x+r*dx/l,0,1.55+r*dz/l) for r in (.828,.892,.944,l)])
    for i,p in enumerate(pts):
        q=pts[i-1]
        for j,c in enumerate(('#6f7058','#497771',['#c9b799','#dac6a4','#e4d0ae'][i//6%3])):
            m.quad(q[j],q[j+1],p[j+1],p[j],c)
    for d in (-2,2):m.box((d,-.155,-.55),(.65,.295,3.88),'#a49781')
    # Split fan pavement. The exterior row stops where the neighbouring
    # paving flags meet the curb so only one surface occupies every seam.
    start=len(m.p)
    for i in range(36):
        if i in (25,26,27,28):continue # leave the enamel socket label unobstructed
        a=tau*i/36
        p=lambda r,t:(r*cos(t),r*sin(t))
        surface=.062 if x else .049
        col=tone('#b5a07f',rng.uniform(.86,1.08))
        turn(m,[(.836,surface-.012,shale),(.996,surface-.012,oxide),
                (1.004,surface+.022,col),(.99,surface+.044,col),
                (.865,surface+.047,gold),(.854,surface+.04,sea),(.836,surface+.022,ink)],
             2,start=a+.006,sweep=tau/36-.012)
        # The repeated register reads as scale divisions at walking distance.
        cut(m,[p(.897,a+.083),p(.941,a+.045),p(.969,a+.083),
               p(.944,a+.113)],surface+.05,sea if i%3 else copper)
        if i%3==0:
            bead(m,*p(.936,a+.083),.015,surface+.051,gold,7)
        if 6<=i<=11:continue
        col=tone('#d0c3a3',rng.uniform(.77,1.12))
        def tile(r1,r2,width,c,z):
            cut(m,[p(r1,a+.004),p(r2,a+.006),p(r2,a+width),p(r1,a+width)],z,c,.013)
        tile(1.025,1.26,.167,col,.012)
        tile(1.07,1.153,.164,tone(oxide,.94+rng.random()*.2),.015)
        cut(m,[p(1.079,a+.018),p(1.136,a+.043),p(1.127,a+.152),
               p(1.109,a+.124)],.017,gold)
    # Radial cement repairs and block seams on the broad lower apron.
    for t in (3.22,3.56,3.88,4.03,4.45,4.78,5.22,5.49,5.91,6.12):
        points=[p(r,t+rng.uniform(-.008,.008)) for r in (1.26,1.37,1.59,1.71,1.8)]
        graver(m,points,[.009,.006,.003,.005,0],.002,shale)
    m.p[start:]=[(u+x,h,1.55-v) for u,v,h in m.p[start:]]
    return finish(m,False,.85)


def fret():
    m=Mesh()
    # Exposed ductwork below the rill. Two stern guardrails, brass
    # splice plates and a short shallow waved line on the inner margin.
    for s in [-1,1]:
        x=s*1.4
        m.box((x,.002,-5),(.32,.005,10),'#e3c179')
        for i in range(50):
            z=-i*.2-.10
            m.box((x,.006,z),(.254,.004,.19),'#825f46' if i%5==0 else '#215561')
            if i%5==0:
                m.cyl((x,.007,z),(x,.013,z),.064,honey,8)
            else:
                points=[(x-.097,.009,z),(x,.009,z+.084),(x+.097,.009,z),(x,.009,z-.084)]
                m.quad(*points,'#e7cf99')
                m.box((x,.011,z),(.048,.003,.044),oxide)
        for i in range(10):
            z=-i-.25
            m.cyl((1.68*s,.33,z),(1.68*s,.33,z-.99),.025,'#9c804d',8)
            m.ball((1.68*s,.58,z),(.085,.085,.085),gold if i%4 else sea,8)
            for y,h,r,c in ((.07,.092,.091,oxide),(.144,.046,.07,gold),(.31,.048,.066,sea)):
                m.cyl((1.68*s,y,z),(1.68*s,y+h,z),r,c,8,r*.85)
            # Broad structural bosses at the outer edge of the bridge.
            m.box((1.762*s,-.257,z),(.055,.449,.135),sea)
            m.cyl((1.78*s,-.326,z),(1.825*s,-.326,z),.047,copper,7)
            m.box((1.44*s,-.397,z),(.106,.064,.082),gold)
    return finish(m)


def rest():
    m=Mesh()
    for s in (-1,1):
        x=.17*s
        m.box((x,.11,0),(.025,.24,.048),copper)
        m.box((x,.01,0),(.086,.025,.18),sea)
        m.box((x,.031,0),(.073,.015,.118),gold)
        m.box((x,.037,.078),(.079,.027,.027),oxide)
        m.cyl((x,.048,0),(x,.084,0),.031,gold,8,.018)
        bead(m,x,.038,.016,.096,gold)
        m.cyl((x,.205,.002),(x,.206,.062),.022,copper,8,.017)
    m.box((0,.024,-.052),(.38,.022,.027),oxide)
    return finish(m,grain=2)


def bracket():
    m=Mesh()
    for s in (-1,1):
        x=s*.52
        # The old copper boiler return is anchored with moulded ferrules.
        crown(m,[(x,y,0) for y in (-.54,-.492,-.478,-.466,-.443,-.414,-.391,-.24,-.189,-.147,-.08,0)],
              [.105,.105,.09,.065,.067,.057,.046,.041,.052,.062,.063,.055],
              [sea,sea,gold,oxide,copper,honey,patina,sea,oxide,copper,sea,oxide],16)
        crown(m,[(x,-.448,0),(x+s*.036,-.324,0),(x+s*.096,-.258,0),(x+s*.048,-.056,0)],
              [.021,.016,.015,.023],copper,8)
    return finish(m)


def sill():
    m=Mesh()
    for a in (-1,1):
        x=a*.81
        m.cyl((x,.02,0),(x,2.86,0),.048,oxide,16)
        m.cyl((x,2.86,0),(x,2.86,-.56),.048,gold,12)
        for y,h,r,c in ((0,.075,.146,sea),(.084,.086,.103,copper),(.19,.14,.077,patina),
                        (.306,.04,.082,gold),(1.11,.074,.061,copper),(1.9,.074,.061,copper),
                        (2.64,.153,.087,patina),(2.79,.125,.093,copper)):
            m.cyl((x,y,0),(x,y+h,0),r,c,14,r*.862)
        crown(m,[(x,2.47,0),(x,2.63,-.07),(x,2.76,-.17),(x,2.86,-.426)],.029,sea)
        bead(m,x,2.846,.058,.077,gold)
    return finish(m)


def build():
    return dict(bore=shaftbed(0),well=shaftbed(.6),fret=fret(),rest=rest(),bracket=bracket(),sill=sill())

