"""A pair of suspended bearing carriages and a reflector for morning light."""
from math import sin,cos,tau,pi,atan2
from craft import Mesh
from devices import (turn,hoop,cut,finish,bead,oval,crown,relief_leaf,frame,
    patina,oxide,sea,ink,copper,umber,gold,honey,blue,shell)


def yoke(radius):
    m=Mesh()
    # Bridge the rim to a porcelain block set into a ceiling coffer. The two
    # shoes ride outside the light cone, leaving clearance directly below.
    for sign in (-1,1):
        a=pi*.5+sign*.39
        x,y=radius*cos(a),radius*sin(a)
        turn(m,[(radius*.972,-.084,oxide),(radius*1.093,-.085,gold),
                (radius*1.13,.066,patina),(radius*1.091,.09,sea),
                (radius*.973,.09,gold)],11,start=a-.18,sweep=.36)
        for offset in (-.089,.089):
            bead(m,radius*1.058*cos(a+offset),radius*1.058*sin(a+offset),.023,.097,honey,8)
        top=2.084
        X=sign*-.391
        m.cyl((x,y+.045,0),(X,top-.142,0),.043,copper,12,.062)
        m.cyl((X,top-.195,0),(X,top-.083,0),.091,sea,16)
        m.box((X,top-.049,0),(.31,.098,.344),oxide)
        m.box((X,top-.105,0),(.21,.032,.24),gold)
        m.cyl((X,top-.274,0),(X,top-.26,0),.084,honey,12)
        u=(1.079*radius*cos(a),1.079*radius*sin(a))
        v=(sign*-.042,1.91)
        relief_leaf(m,u,v,.078,0,.104,patina,bend=-.025*sign,segments=8)
    m.box((0,2.13,0),(1.38,.132,.49),umber)
    m.box((0,2.052,0),(1.43,.044,.526),gold)
    return finish(m)


def bronze():
    # Ring surrounding a circular inset of gold leaf. Local positive Z
    # faces the ceramic shelf. The aperture casts no staff-shaped bars.
    m=Mesh()
    turn(m,[(0,-.162,oxide),(.249,-.138,sea),(.279,-.077,copper),(.383,-.038,patina),(.387,.048,oxide),
            (.343,.103,gold),(.319,.103,copper),(.30,.073,ink),(.26,.013,umber),(0,.007,oxide)],64)
    hoop(m,.377,.013,.069,gold)
    hoop(m,.319,.009,.107,honey)
    hoop(m,.262,.007,.018,copper)
    for i in range(24):
        t=tau*i/24
        tr=frame(t)
        d=.478 if i%3==0 else .419
        cut(m,[tr(a)for a in ((.384,-.035),(d,0),(.384,.035),(.356,0))],.031,copper,.038,oxide)
        bead(m,.35*cos(t),.35*sin(t),.014,.108,honey,7)
        tr=frame(t+pi/24)
        cut(m,[tr(a) for a in ((.344,-.019),(.366,0),(.344,.019),(.323,0))],.106,blue)
    return finish(m)


def focus():
    m=Mesh()
    turn(m,[(0,.071,'#fff6d8'),(.113,.059,'#ffe3a6'),(.178,.036,'#ffcd71'),
            (.22,.023,'#faaf52'),(.263,.024,'#e78931'),(.268,.013,'#e88923')],64)
    return m


def standard():
    m=Mesh()
    for y,r,h,c,top in [
        (.004,.43,.086,oxide,.43),(.09,.45,.025,gold,.448),
        (.115,.408,.14,sea,.28),(.255,.301,.049,umber,.295),
        (.306,.28,.09,patina,.195),(.398,.17,.116,copper,.125),
        (.514,.122,1.14,sea,.082),(1.65,.15,.045,oxide,.172),
        (1.698,.15,.044,copper,.115),(1.742,.089,.64,patina,.056)]:
        m.cyl((0,y,0),(0,y+h,0),r,c,32,top)
    for i in range(16):
        a=tau*i/16
        m.cyl((.11*cos(a),.45,.11*sin(a)),(.073*cos(a),1.681,.073*sin(a)),.014,oxide if i%2 else copper,6,.011)
    for j in range(5):
        y=.55+.26*j
        m.cyl((0,y,0),(0,y+.018,0),.133-.009*j,gold,16)
    for s in (-1,1):
        m.cyl((0,1.68,0),(0,2.34,s*.41),.039,gold,9)
        m.cyl((0,2.338,.427*s),(0,2.338,s*.279),.059,oxide,14)
        m.ball((0,2.338,.441*s),(.053,.053,.061),gold,10)
    return finish(m)


def build():
    return dict(eyelid=yoke(.72),hangerbeam=yoke(1.08),heliostat=bronze(),sunmirror=focus(),gnomon=standard())


def plant(add,group):
    group('Light   /   Suspended balances')
    for i,key in enumerate(['eyelid','hangerbeam']):
        add(key,'Bearing and crown',(10,3.18,-32-i),m='metal')
    group('Light   /   The heliostat')
    p=(-28.51,0,-4.73)
    add('gnomon','Sun stand',p,m='metal',co={'byw.path':dict(Width=.91,Depth=.94,Barrier=True)})
    pivot=(p[0],2.338,p[2])
    add('heliostat','Reflector bezel',pivot,(0,-96,-13),m='metal')
    add('sunmirror','Burnished reflector',pivot,(0,-96,-13),m='glow')

