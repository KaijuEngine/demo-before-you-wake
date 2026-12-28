"""Ione's kiln glass and the pairs of swallows.
All pivots for glass and brasswork share the same spring line and datum.
"""
import math, random
from math import pi,cos,sin,sqrt,tau
from craft import Mesh,rgb
from stone import mix,value
import numpy as np

patina='#215152'
rose='#d19855'
copper='#98704e'
dark='#172f36'
gold='#d8b379'
sky='#9acccc'
chalk='#e5d8bb'
def disk():
    # Each dimension is two metres. Place on the local floor, +Z toward the viewer.
    m=Mesh();m.preserve_uv=True
    for j in range(128):
        a,b=tau*j/128,tau*(j+1)/128
        def p(t):return (cos(t),.009,sin(t))
        def uv(t):return (.5+.498*cos(t),.5+.498*sin(t))
        m.tri((0,.009,0),p(b),p(a),'#ffffff')
        m.uv[-3:]=[(.5,.5),uv(b),uv(a)]
    return m

def annulus(m,r,w,y,c,n=144):
    for j in range(n):
        a,b=tau*j/n,tau*(j+1)/n
        def p(rad,t):return (rad*cos(t),y,rad*sin(t))
        m.quad(p(r,b),p(r,a),p(r-w,a),p(r-w,b),c)

def braid():
    # Travertine saddle clips into the cast orb. Chip the second band at a few
    # points but leave the fine brass line all around the outer ring.
    m=Mesh()
    annulus(m,1.043,.053,.006,'#523f30')
    annulus(m,1.049,.008,.012,'#c09860')
    annulus(m,1.008,.009,.011,'#d5ae74')
    rng=random.Random(71191)
    for j in range(168):
        if rng.random()<.063:continue
        a,b=tau*(j+.05)/168,tau*(j+.95)/168
        y=rng.uniform(.0073,.011)
        def p(rad,t):return (rad*cos(t),y,rad*sin(t))
        color=rng.choice(['#654432','#996948','#997552','#c7965f']) if j%3 else '#244647'
        m.quad(p(1.039,b),p(1.039,a),p(1.01,a),p(1.01,b),color)
    return m

# The arched opening in the reused lintel has an elliptical intrados.
line=3.32
radius=1.94
rise=1.575
def glass():
    m=Mesh();m.preserve_uv=True
    n=88
    def tex(q):
        x,y,z=q
        return (.5+x*.232,.997-y/(line+rise+.03))
    def panel(a,b,c,d,ca,cb):
        m.triv(a,b,c,ca,cb,cb);m.triv(a,c,d,ca,cb,ca)
        m.uv[-6:]=list(map(tex,(a,b,c,a,c,d)))
    def p(j,top):
        x=radius*(2*j/n-1)
        y=line+rise*sqrt(max(0,1-x*x/radius**2)) if top else .03
        z=.015-.008*cos(j*pi/2)
        return (x,y,z)
    for j in range(n):
        key=lambda k: mix('#ffffff','#a5c6b7',.14*(1+sin(k*pi/2))+.036*sin(.7*k))
        panel(p(j,False),p(j+1,False),p(j+1,True),p(j,True),key(j),key(j+1))
    return m

def band(m,profile,n=84,cy=line,scale=1,angle=pi):
    for j in range(n):
        a,b=angle*j/n,angle*(j+1)/n
        def p(t,r,z):return (r*cos(t),cy+scale*r*sin(t),z)
        for left,right in zip(profile,profile[1:]):
            r,z,col=left;R,Z,_=right
            m.quad(p(a,r,z),p(a,R,Z),p(b,R,Z),p(b,r,z),col)
def arch(m):
    band(m,[
        (1.81,-.06,dark),(1.81,.091,copper),(1.819,.112,rose),(1.831,.117,gold),
        (1.836,.101,patina),(1.863,.092,copper),(1.875,.103,gold),(1.88,.127,gold),
        (1.916,.128,dark),(1.932,.101,patina),(1.963,.088,patina),(1.98,.06,dark),
        (1.99,-.14,patina)],scale=.81)
    for i in range(1,24):
        t=pi*i/24
        x=1.898*cos(t);y=line+1.898*.81*sin(t)
        m.ball((x,y,.126),(.015,.015,.009),rose,8)
    # Three spokes form a sunrise behind the leaves. Deliberately leave
    # an unbroken expanse of pale glass above the level of the shelf.
    for i in range(1,12):
        t=pi*i/12
        def point(r):return (r*cos(t),line+r*.81*sin(t),.067)
        m.cyl(point(.532),point(1.813),.013,dark,8,.019)
        m.ball(point(1.46),(.027,.024,.025),rose,8)
        m.cyl(point(1.08),point(1.335),.027,copper,10,.012)
    for r in (.49,.61,1.476):
        band(m,[(r-.02,.04,dark),(r-.02,.087,gold),(r-.015,.091,copper),(r+.016,.091,rose),(r+.02,.079,dark),(r+.02,.03,dark)],scale=.81)
    for j in range(24):
        a,b=pi*j/24,pi*(j+1)/24
        def p(t,r):return (r*cos(t),line+.81*r*sin(t),.062)
        m.tri(p(a,.49),p(b,.49),(0,line,.062),rose if j%2 else '#cd9147')
    for right in (-1,1):
        for x,d,w,c in [(1.897,.012,.18,patina),(1.86,.108,.031,rose),(1.808,.093,.024,copper),(1.957,.091,.012,gold)]:
            m.box((x*right,line/2,d),(w,line,.09),c)
        for y in (.31,1.62,2.97):
            m.box((right*1.826,y,.137),(.166,.094,.033),dark)
            m.cyl((right*1.784,y-.116,.161),(right*1.784,y+.116,.161),.044,copper,14)
            m.cyl((right*1.784,y-.033,.161),(right*1.784,y+.033,.161),.047,rose,14)
        m.box((right*1.743,line/2,.072),(.015,line,.016),rose)
    for y,h,d,c in [(.156,.307,.04,dark),(.307,.067,.096,copper),(.34,.012,.146,gold),
                     (3.283,.033,.115,rose),(line,.064,.114,patina),(3.362,.016,.096,gold)]:
        m.box((0,y,d),(3.734,h,.077),c)
    m.box((0,1.65,.069),(.049,3.32,.047),patina)
    m.box((0,1.65,.092),(.009,3.32,.01),gold)
    for r in (.19,.234):
        band(m,[(r-.014,.087,copper),(r-.009,.104,rose),(r+.011,.104,dark),(r+.014,.074,dark)],
             n=48,cy=2.437,angle=tau)
    return m

def cartouche():
    m=Mesh()
    y=2.437
    m.cyl((0,y,.064),(0,y,.117),.173,dark,64)
    # A lifted swallow, traced into the same clay as the map seals.
    def triangle(a,b,c,col):
        p=lambda v:(v[0],v[1]+y,.119)
        if (b[0]-a[0])*(c[1]-a[1])<(c[0]-a[0])*(b[1]-a[1]):b,c=c,b
        m.tri(p(a),p(b),p(c),col)
    for s in (-1,1):
        triangle((-.008*s,-.045),(.132*s,.081),(.038*s,.047),chalk)
        triangle((-.008*s,-.045),(.038*s,.047),(0,.012),sky)
        triangle((-.011*s,-.013),(.046*s,-.096),(.012*s,-.023),gold)
    m.ball((0,y+.01,.12),(.025,.038,.006),chalk,10)
    return m

def terrace():
    # Green serpentine work surface. Narrow bronze edge on the visitor side.
    m=Mesh()
    m.box((0,-.012,0),(2.167,.024,.887),'#305350')
    m.box((0,-.043,0),(2.141,.038,.886),'#28423c')
    m.box((0,-.063,0),(2.172,.014,.895),'#425544')
    m.box((0,-.023,.443), (2.157,.005,.009),'#d5a568')
    m.box((0,-.054,.443), (2.157,.004,.008),'#a18050')
    for j in range(37):
        x=(j-18)*.057
        m.quad((x-.014,-.039,.445),(x,-.047,.445),(x+.014,-.039,.445),(x,-.031,.445),gold if j%3 else '#996b39')
    return m

def jamb():
    m=Mesh()
    m.box((0,1.659,-.065),(.235,3.32,.25),patina)
    for dx in (-.075,.075):
        m.box((dx,1.66,.066),(.014,3.319,.012),rose)
    return m

def build():
    return dict(sidelight=jamb(),atriumdisk=disk(),atriumborder=braid(),milkglass=glass(),transom=arch(Mesh()),
        cartouche=cartouche(),serpentine=terrace())

def plant(add,group):
    group("Kiln   /   Morning")
    add('milkglass','Drawn milk glass',(-32,0,-7.063),m='hyalos',co={'byw.transom':dict(Watch='@Nikos',Illumination=.08,RiseTime=3.6)})
    for side in [-1,1]:
        add('sidelight','Bronze meeting rail',(-32+1.985*side,0,-7.135),m='metal')
    add('transom','Crown of the morning',(-32,0,-7.063),m='metal')
    add('cartouche','Room stamp',(-32,0,-7.063),m='metal')
    add('serpentine','Kiln ledge',(-32,.952,-5.3))
    group("Pavements   /   The two birds")
    for x,y,z,r,yaw,name in [
        (0,0,11.97,1.447,0,'Before'),
        (-10,5,-3.68,1.356,1.4,'Balances'),
        (12.5,0,-19.61,1.704,180,'Echoes'),
        (-32,0,-2.63,1.16,0,'After')]:
        add('atriumdisk',name+' tesserae',(x,y,z),yaw,(r,1,r),'opus')
        add('atriumborder',name+' brass bed',(x,y,z),yaw,(r,1,r),'metal')



