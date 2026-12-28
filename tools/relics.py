"""Civic supports and personal belongings. All positions are metres.

Existing mechanisms keep their own authored pivots. The two bell axles
move inside the arcuate slots with the valve travel, while the supports
stay on their piers. One Stage node per object lets artists dress each
of the desks independently. Keys here match Imports/Relics.glb.
"""
from math import cos, sin, tau, pi
from random import Random
from craft import Mesh
from devices import (turn, frame, cut, mark, hoop, bead, rxy, oval, graver, crown,
                     finish, relief_leaf, tone, calcify, oxide, sea, patina, umber,
                     copper, gold, honey, blue, ink, red, shell, tuff, lime, wood,
                     shale, ochre, wet, heart)
from machines import rotate_up, revolve


def hanger():
    m=Mesh()
    # Cast-back carrier, open in front. The bell spindle sweeps 18 degrees
    # around the origin, at radius .621. This slot allows 25 on either side.
    for s in (-1,1):
        x=.334*s
        m.box((x,.911,-.052),(.193,.126,.51),oxide)
        m.box((x,.941,-.055),(.236,.047,.56),copper)
        m.box((x,.965,-.057),(.362,.031,.606),sea)
        bead(m,x,.887,.033,.203,gold,6)
        crown(m,[(x,.889,.073),(x,.815,.043),(.283*s,.685,-.036),(.227*s,.638,-.106)],
              [.055,.053,.037,.046],gold,10)
    m.box((0,.907,-.138),(.878,.107,.323),oxide)
    cut(m,[(-.344,.872),(-.344,.619),(-.281,.512),(0,.554),(.281,.512),
           (.344,.619),(.344,.872)],-.127,oxide,.096)
    turn(m,[(.478,-.151,ink),(.802,-.151,sea),(.802,-.072,copper),
            (.699,-.062,ink),(.552,-.066,patina),(.488,-.081,oxide)],
         24,start=pi*.336,sweep=pi*.328)
    for j in range(13):
        f=frame(pi/2+(j-6)*.071)
        cut(m,[f(q) for q in [(.704,-.009),(.775 if j%3==0 else .749,0),
             (.704,.011)]],-.058,honey)
    for d in (-1,1):
        bead(m,.268*d,.617,.044,-.042,gold)
    back=len(m.p)
    turn(m,[(0,.218,sea),(.139,.218,copper),(.116,.239,gold),(.096,.241,oxide),(0,.241,ink)],
         20,0,.708)
    bead(m,0,.708,.062,.249,copper,6)
    for side in (-1,1):
        bead(m,.292*side,.64,.039,.229,copper,6)
        relief_leaf(m,(.116*side,.712),(.319*side,.767),
                    .046,.228,.036,patina,side*.13,5)
        m.box((.225*side,.831,.232),(.211,.033,.034),copper)
    m.p[back:]=[(-x,y,-z) for x,y,z in m.p[back:]]
    return finish(m)


def plinth():
    m=Mesh()
    # The sight glass turns on the centre axle. Two smaller take-offs
    # carry the ends of the trace table clear of the musician's approach.
    revolve(m,[(0,0,oxide),(.547,0,sea),(.557,.073,gold),(.536,.104,patina),
               (.482,.118,ink),(.476,.169,oxide),(.433,.202,gold),(.268,.207,sea),
               (.219,.228,copper),(.19,.288,patina),(.201,.366,oxide),(.239,.398,gold),
               (.235,.428,oxide),(0,.43,ink)],36)
    for j in range(8):
        x,z=rxy(j*tau/8,.357)
        m.cyl((x,.212,z),(x,.237,z),.031,copper,6,.024)
    for d in (-1,1):
        x=.813*d
        path=[(.28*d,.118,.012),(.478*d,.21,.016),(.725*d,.351,.021),
              (.849*d,.604,.014),(.863*d,1.027,.016),(x,1.23,.013),(x,1.31,0)]
        crown(m,path,[.138,.116,.089,.083,.084,.113,.12],sea,14)
        for y in (.623,.954):
            m.cyl((.86*d,y,0),(.86*d,y+.039,0),.102,copper,14,.098)
        # External brackets to hold the map and thumbwheel.
        crown(m,[(x,1.33,.017),(x,1.474,.21),(.706*d,1.862,.435),
                 (.583*d,2.109,.604)], [.054,.046,.039,.053],oxide,10)
    m.cyl((0,1.416,.176),(0,1.431,.546),.124,oxide,16,.098)
    return finish(m)


def fulcrum():
    m=Mesh()
    # A cantilever anchored to the rear of the splitter. The coloured
    # segment marks horizontal, while the crossbar rocks around its axle.
    m.box((0,.081,-.582),(1.364,.145,.336),oxide)
    m.box((0,.232,-.546),(.815,.259,.217),sea)
    for s in (-1,1):
        crown(m,[(s*.53,.092,-.512),(s*.426,.473,-.4),(s*.31,.724,-.357),(0,1,-.338)],
              [.124,.091,.082,.137],sea,12)
        m.cyl((s*.53,.09,-.483),(s*.53,.194,-.46),.135,copper,12,.128)
    m.cyl((0,1.03,-.73),(0,1.03,-.146),.198,copper,24)
    turn(m,[(.28,-.403,ink),(.456,-.403,sea),(.455,-.305,gold),(.398,-.28,oxide),
            (.282,-.291,ink)],32,0,1.03)
    return finish(m)


def racebed():
    m=Mesh()
    # The mill race ends in an iron-lined gutter. The travel of a
    # paddle shoe comes to .354 m above the floor, clear by .14 m.
    m.box((0,.051,0),(2.894,.105,1.08),shale)
    m.box((0,.107,0),(2.771,.015,.957),ink)
    for s in (-1,1):
        m.box((0,.132,s*.504),(2.899,.155,.128),tuff)
        m.box((0,.202,s*.504),(2.875,.052,.137),lime)
        m.box((0,.148,s*.573),(2.882,.037,.013),oxide)
        m.box((1.387*s,.136,0),(.126,.156,.961),tuff)
        m.box((1.387*s,.205,0),(.127,.047,.901),lime)
        for j in range(18):
            x=(j-8.5)*.155
            m.box((x,.231,s*.5),(.139,.006,.091),sea if j%6 else copper)
            if s==1:m.box((x,.132,0),(.051,.037,.94),oxide)
    calcify(m,(-1.359,.186),(1.358,.186),.573,.028,37,'#858f78')
    return finish(m,False)


def pitcher():
    m=Mesh()
    # Bearing for the inclined delivery spout. Its brass toe grips the
    # entrance from below, leaving the ball's swept trajectory clear.
    for s in (-1,1):
        m.box((0,.053,s*.532),(1.124,.107,.274),oxide)
        m.box((0,.112,s*.532),(1.009,.042,.242),gold)
        cut(m,[(-.467,.133),(.475,.133),(.28,.263),(-.271,.61),(-.401,.51)],
            s*.532+.077,sea,.15,oxide)
        bead(m,-.294,.462,.068,s*.532+.086,gold)
    m.box((0,.102,0),(.43,.124,1.137),patina)
    return finish(m)


def teaclay():
    m=Mesh()
    # A saucer made on the same wheel as the chipped cup. Glaze is worn
    # from the centre and interrupted by an old wax-resist sprig.
    revolve(m,[(0,0,ochre),(.139,0,tuff),(.186,.012,lime),(.205,.026,blue),
               (.202,.033,blue),(.193,.032,shell),(.173,.019,red),
               (.169,.016,shell),(.141,.01,shell),(.107,.004,ochre),(0,.004,shale)],
            44)
    for i in range(17):
        a=i*tau/17
        x,z=rxy(a,.15)
        m.cyl((x,.008,z),(x,.014,z),.007,blue,8,.006)
    return finish(m,False,3)


def sliptest():
    m=Mesh()
    # A practice shard cut from an unfired batch. Twin pin holes are
    # left at one end for hanging the tests in the kiln.
    poly=[(-.148,-.058),(-.136,-.102),(.11,-.091),(.137,-.049),(.126,.097),
          (.033,.103),(-.046,.072),(-.056,.091),(-.145,.071)]
    cut(m,poly,.023,ochre,.022,heart)
    cut(m,[(u*.96,v*.94) for u,v in poly],.026,shell,.004,tuff)
    for j in range(3):
        hue=(red,blue,ink)[j]
        x=-.088+.085*j
        cut(m,oval(x,-.047,.028,.018,12),.027,hue)
    mark(m,0,(0,.018),.028,.078,color=blue,ground=shell)
    for x in (-.114,.095):
        cut(m,oval(x,.046,.009,.009,10),.027,wet)
    return finish(rotate_up(m),False,2.1)


def press():
    m=Mesh()
    # Olivewood handle. The exposed upper face carries the same engraved
    # seal as the working underside, aligned with the grain.
    revolve(m,[(0,0,wet),(.078,0,copper),(.079,.024,gold),(.073,.027,wood),
               (.066,.046,heart),(.048,.056,wood),(.034,.091,wet),(.042,.127,heart),
               (.058,.148,wood),(.059,.163,heart),(.05,.173,copper),(.041,.172,ink),(0,.172,wet)],
            28)
    j=len(m.p)
    mark(m,0,(0,0),.174,.038,color=honey)
    m.p[j:]=[(x,z,-y) for x,y,z in m.p[j:]]
    return finish(m,False,2.6)


def looptool():
    m=Mesh()
    crown(m,[(-.177,.016,0),(-.168,.016,0),(-.144,.016,0),(-.099,.016,0),
             (.017,.016,0),(.039,.016,0),(.054,.016,0),(.06,.016,0)],
          [.009,.014,.015,.017,.012,.015,.016,.014],
          [wood,heart,wood,wood,heart,copper,gold,copper],14)
    crown(m,[(.059,.016,-.006),(.124,.012,-.033),(.145,.01,-.034),
             (.17,.008,-.012),(.17,.008,.016),(.148,.01,.037),
             (.128,.012,.036),(.059,.016,.006)],.0038,honey,8)
    return finish(m,grain=3)


def dish():
    m=Mesh()
    revolve(m,[(0,0,tuff),(.081,.002,tuff),(.122,.036,shell),(.14,.081,blue),
               (.133,.088,blue),(.097,.052,lime),(.058,.026,red),(0,.026,shale)],28)
    return finish(m,False,2)


def spoon():
    m=Mesh()
    # Single hollowed piece of boxwood with a hole for hanging.
    crown(m,[(-.202,.03,0),(-.178,.031,0),(-.141,.031,0),(-.056,.037,0),(.063,.04,0),(.089,.04,0)],
          [.009,.024,.02,.013,.016,.014],[heart,wood,ochre,wood,heart,wood],10)
    i=len(m.p)
    revolve(m,[(0,0,heart),(.041,.004,wood),(.069,.026,ochre),(.074,.048,wood),(.071,.054,wood),
               (.063,.049,heart),(.05,.028,wood),(.036,.017,heart),(0,.016,wood)],22)
    m.p[i:]=[(x*1.24+.142,y,z) for x,y,z in m.p[i:]]
    m.cyl((-.174,.035,0),(-.174,.056,0),.007,wet,9)
    return finish(m,False,2.4)


def countboard():
    m=Mesh()
    # The split score, 26 to 24. Full groups have four vertical strokes
    # crossed by a fifth. Chalk drags slightly at the heads of the strokes.
    rng=Random(909)
    cut(m,[(-.377,-.113),(-.37,-.138),(.366,-.138),(.38,-.125),(.38,.124),
           (.348,.136),(-.372,.135)],.019,heart,.018,wet)
    m.box((0,0,.019),(.716,.233,.01),ink)
    m.box((0,.001,.025),(.666,.004,.002),shale)
    for row,n in enumerate((26,24)):
        y=.056 if row==0 else -.052
        for i in range(n):
            group,k=divmod(i,5)
            x=-.308+.116*group+.021*k
            c=shell if row==0 else '#e79769'
            if k==4:
                graver(m,[(x-.092,y-.023),(x-.036,y+.005),(x-.012,y+.019)],
                       [.0022,.0038,.0019],.028,c)
            else:
                graver(m,[(x-.004,y-.033),(x,y+.009),(x+rng.uniform(-.004,.006),y+.031)],
                       [.0016,.0037,.0028],.027,c)
    return finish(rotate_up(m),False,2.6)


def chalk():
    m=Mesh()
    crown(m,[(-.066,.011,0),(-.051,.011,0),(.047,.011,0),(.062,.011,0)],
          [.005,.012,.012,.011],shell,9)
    return finish(m,False)


def build():
    return {f.__name__:f() for f in (hanger,plinth,fulcrum,racebed,pitcher,teaclay,
            sliptest,press,looptool,dish,spoon,countboard,chalk)}


def plant(add,group):
    group('Fittings  /  Bearings')
    add('racebed','Mill drain',(6,.004,1))
    add('pitcher','Spout toe',(-16,5,-10.88),m='metal')
    add('plinth','Manifold foot',(5.28,.002,-32.79),m='metal')
    add('fulcrum','Pendulum anchor',(12.5,.003,-14.28),m='metal')
    for x,side in [(8,'West'),(17,'East')]:
        add('hanger',side+' bell bearing',(x,1.7,-8.5),m='metal')
    group('Small things  /  First morning')
    add('dish','Starter bowl',(-16.774,5.948,.139),0,.91)
    add('spoon','Eleni’s measure',(-16.04,5.948,.11),-21)
    add('countboard','One more turn',(10.63,.948,-6.87),180)
    add('chalk','Chalk stub',(11.14,.948,-6.842),12)
    group('Small things  /  Ione')
    add('press','Swallow die',(14.606,.948,-26.56),163,1.3)
    add('sliptest','Firing test',(14.41,.948,-26.78),-16,1.15)
    add('looptool','Trimming wire',(13.58,.948,-26.67),26,1.28,'metal')
    add('teaclay','Worn saucer',(-32.45,.949,-5.2))

