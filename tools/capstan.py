"""Rack guides and bronze sheaves for the rising grille in the first court."""
from math import pi,tau,sin,cos
from devices import Mesh,turn,hoop,bead,cut,finish,frame,relief_leaf,sea,patina,copper,gold,oxide,umber,blue,honey

def rail(sign):
    m=Mesh()
    # Two lips let the ends of each horizontal strap slide between them.
    # The lifted grille stays captive even at the top of travel.
    x=1.355
    m.box((x+.089,1.674,0),(.051,3.306,.318),oxide)
    for z in (-.155,.155):
        m.box((x-.039,1.675,z),(.226,3.35,.07),sea)
        m.box((x-.105,1.675,z*1.26),(.027,3.35,.021),gold)
        m.box((x+.063,1.675,z*1.254),(.026,3.35,.032),copper)
    for i in range(19):
        y=i*.16+.326
        m.box((x-.012,y,.199),(.062,.103,.018),patina if i%4 else gold)
    for y in (.35,1.58,2.825,3.345):
        m.box((x+.025,y,0),(.282,.15,.44),oxide)
        for s in (-1,1):m.box((x+.022,y+s*.067,0),(.286,.022,.456),gold)
        bead(m,x+.012,y,.059,.23,copper)
        m.box((x+.106,y,-.306),(.147,.129,.266),patina)
    for i in (-1,1):
        m.cyl((x+.096,.042,i*.177),(x+.096,3.32,i*.177),.049,sea,9)
    for y,w,h,c in [(.058,.452,.105,oxide),(.133,.419,.043,gold),(.198,.39,.089,patina),(.261,.324,.036,copper)]:
        m.box((x+.072,y,0),(w,h,w*1.23),c)
    # Knee braces against the stone joint casing, entirely outside the aperture.
    m.cyl((x+.07,2.061,-.402),(x+.07,3.377,-.006),.071,copper,10)
    m.cyl((x+.07,3.054,-.447),(x+.07,3.037,-.007),.094,oxide,10)
    m.p=[(sign*(a-x),b,c) for a,b,c in m.p]
    if sign<0:
        for u in [m.p,m.c,m.uv]:
            for j in range(0,len(u),3):
                u[j],u[j+1]=u[j+1],u[j]
    return finish(m)

def telescope():
    """Square bronze plungers ride the deep channels cut inside the runners."""
    m=Mesh()
    m.box((0,1.59,0),(.161,3.13,.209),oxide)
    m.box((0,1.59,.103),(.142,3.13,.016),patina)
    for x in (-.063,.063):
        m.box((x,1.59,.114),(.016,3.13,.011),gold)
    for i in range(20):
        y=.17+i*.145
        m.box((0,y,.119),(.076,.027,.014),copper)
    for y in (.072,1.54,2.734,3.077):
        m.box((0,y,0),(.171,.106,.226),sea)
        for s in (-1,1):
            m.box((0,y+.049*s,0),(.179,.013,.237),gold)
    return finish(m)

def head():
    m=Mesh()
    turn(m,[(0,-.24,oxide),(.206,-.23,sea),(.238,-.199,gold),(.204,-.179,umber),
            (.199,.184,copper),(.251,.219,sea),(.247,.27,patina),(.212,.291,gold),
            (.194,.254,umber),(.177,.26,blue),(.129,.267,blue),(.098,.286,gold),
            (.082,.345,sea),(.061,.354,copper),(0,.354,umber)],32)
    hoop(m,.229,.009,.285)
    for i in range(12):
        a=tau*i/12
        tr=frame(a)
        cut(m,[tr(p) for p in ((.104,0),(.14,-.033),(.182,0),(.14,.033))],.278,honey,.013,oxide)
        bead(m,.214*cos(a),.214*sin(a),.009,.293,gold,6)
    bead(m,0,0,.038,.359,gold)
    for s in (-1,1):
        relief_leaf(m,(.21*s,-.049),(.015*s,.307),.052,.075,.08,patina,-s*.13,8)
    return finish(m)

def build():
    return dict(carillon=carillon(),riser=telescope(),rackslide=rail(1),rackport=rail(-1),windlass=head(),coupling=coupling(),flutedshade=pendant(),pearl=wick())

def plant(add,group):
    group('Theatre   /   Bell maker')
    add('carillon','Double chime',(12.5,.546,-15.41),180,m='metal')
    group('Light   /   At the bench')
    add('flutedshade','Hammered bell',(13.82,2.47,-27.17),m='metal')
    add('pearl','Porcelain bulb',(13.82,2.491,-27.17),m='glow')
    group('Sluice   /   Bronze rails')
    add('coupling','Fresh water return',(2.7,.59,2.46),180,m='metal')
    for s in (-1,1):
        add('rackslide' if s>0 else 'rackport','Grille runner',(1.355*s,0,-5.45),m='metal',co={'byw.path':dict(Width=.28,Depth=.53,Barrier=True)})
        # Both sections follow the Stage grille and its inspector speed.
        add('riser','Plunger',(1.322*s,-1.49,0),parent='Sluice grille',m='metal')
        add('windlass','Verdigris clutch',(1.322*s,1.596,0),parent='Sluice grille',m='metal')



def coupling():
    """Concentric enamel badge carried against a small water manifold."""
    from devices import mark,crown
    m=Mesh()
    turn(m,[(0,-.025,umber),(.251,-.027,oxide),(.264,.018,copper),
            (.239,.043,patina),(.227,.046,gold),(.207,.042,sea),(.182,.056,copper),
            (.169,.042,blue),(0,.044,blue)],40)
    hoop(m,.202,.006,.048)
    mark(m,0,(0,0),.059,.142,0,honey)
    for j in range(20):
        a=j*tau/20
        bead(m,.222*cos(a),.222*sin(a),.011,.049,gold,6)
    for sign in (-1,1):
        # Soldered copper returns turn into the foundation. Keep the workbench
        # clear to both sides and leave a small shadow gap at the back.
        pts=[(.239*sign,-.031,.116),(.652*sign,-.031,.116)]
        pts+=[(sign*(.652+.226*sin(i*pi/18)),-.257+.226*cos(i*pi/18),.116) for i in range(1,10)]
        pts+=[(.878*sign,-.618,.116)]
        crown(m,pts,.056,sea,16)
        m.cyl((sign*.204,-.031,.02),(sign*.277,-.031,.116),.081,oxide,16)
        for x in (.32,.597):
            m.cyl((x*sign,-.031,.116),((x+.054)*sign,-.031,.116),.075,copper,16)
            m.cyl((x*sign,-.031,.116),((x+.011)*sign,-.031,.116),.082,gold,16)
        for y in (-.555,-.321):
            m.cyl((.878*sign,y,.116),(.878*sign,y+.049,.116),.075,copper,16)
            m.cyl((.878*sign,y,.116),(.878*sign,y+.011,.116),.083,gold,16)
        turn(m,[(.042,0,oxide),(.164,0,sea),(.168,.047,copper),(.151,.063,oxide),
                (.129,.066,sea),(.113,.059,patina),(0,.029,oxide)],24,1.265*sign,.01)
        for j in range(6):
            a=j*tau/6
            bead(m,1.265*sign+.138*cos(a),.01+.138*sin(a),.018,.069,honey,7)
        for i in range(3):
            x=.34+.32*i
            relief_leaf(m,(x*sign,.102),((x+.263)*sign,.164),.039,.011,.028,patina,.028*sign,7)
    return finish(m)

def pendant():
    # Spun metal with a milky enamel underside and a scalloped edge.
    from devices import shell
    m=Mesh()
    turn(m,[(0,.246,blue),(.093,.244,copper),(.107,.195,oxide),(.172,.135,sea),
            (.258,.072,patina),(.286,.034,gold),(.28,.015,copper),(.271,.019,shell),
            (.239,.035,shell),(.121,.11,honey),(.061,.124,oxide),(0,.123,oxide)],56)
    hoop(m,.262,.008,.069,copper)
    hoop(m,.135,.009,.169,gold)
    turn(m,[(0,.383,copper),(.054,.35,sea),(.069,.315,oxide),(.07,.273,copper),
            (.093,.247,gold),(.086,.23,copper),(0,.231,oxide)],24)
    for j in range(28):
        a=j*tau/28
        tr=frame(a)
        cut(m,[tr(p) for p in ((.265,-.028),(.312,0),(.265,.028),(.25,0))],.037,gold,.04,copper)
        x,y=cos(a),sin(a)
        bead(m,x*.281,y*.281,.009,.044,blue,7)
        m.cyl((x*.108,y*.108,.194),(x*.255,y*.255,.074),.0048,copper,6,.006)
    m.cyl((0,0,.311),(0,0,2.871),.019,oxide,10)
    for j in range(4):
        z=.46+j*.599
        m.cyl((0,0,z),(0,0,z+.046),.033,gold,10)
    turn(m,[(0,2.93,oxide),(.205,2.93,copper),(.183,2.858,sea),(.142,2.833,gold),
            (.064,2.768,oxide),(0,2.768,oxide)],24)
    m.p=[(x,z,-y) for x,y,z in m.p]
    return finish(m)

def wick():
    m=Mesh()
    m.ball((0,0,0),(.082,.106,.082),'#ffedb2',20)
    return m




def carillon():
    """Two gilded bells and a common ripple, stamped in a dark-blue ground."""
    from devices import shell
    m=Mesh()
    m.box((0,0,0),(.724,.187,.024),sea)
    m.box((0,0,.014),(.707,.171,.013),gold)
    m.box((0,0,.021),(.699,.16,.008),blue)
    for s in (-1,1):
        x=.184*s
        bead(m,x,.052,.011,.032,honey)
        bead(m,x,-.044,.012,.033,gold)
        cut(m,[(x+a,b)for a,b in ((-.061,-.042),(-.045,-.022),(-.036,.029),(-.017,.045),(0,.049),(.017,.045),(.036,.029),(.045,-.022),(.061,-.042))],.037,honey,.011,copper)
        cut(m,[(x+a,b)for a,b in ((-.039,-.021),(-.032,.019),(-.018,.036),(-.015,-.021))],.038,shell)
        m.box((x,-.028,.039),(.092,.006,.003),copper)
        for j in range(3):
            for k in (-1,1):
                turn(m,[(.03+j*.023,.026,copper),(.036+j*.023,.026,patina),
                        (.036+j*.023,.031,gold),(.03+j*.023,.031,sea)],8,x+k*.044,0,start=(pi if k<0 else 0)-.722,sweep=1.444)
        for k in (-1,1):bead(m,.326*s,.057*k,.008,.031,gold,6)
    cut(m,[(-.022,0),(0,.053),(.022,0),(0,-.053)],.036,shell,.009,patina)
    return finish(m)


