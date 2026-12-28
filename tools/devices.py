"""Bronzeworks of the bath. Metric, front +Z. All pivots are local.
Each independently actuated piece has a separate Stage mesh. Palette is
sRGB. The exporter handles linearisation when writing glTF.

Use paired pivots for dial+collar, spout+swallow. Index the collar by
positive 120° Z turns to select swallow, ram and bee respectively.
Aperture extents are 2.4 by 3 for joint and Ø1.4 for spout. Use the
metal graph for the reliefs and the stone graph for swallow. The SWIFT
outline below is shared by artist stamps, the gate, collar and joint.
Keep glTF mesh keys stable for reimport. No thumbnails or generated
textures are needed.
"""
from math import cos, sin, pi, tau, hypot
from functools import cache
from craft import Mesh

# Tarnished low relief, fresh brass edges, bone and three fired enamels.
pit,oxide,sea,patina='#282e2a','#284f49','#417569','#659382'
umber,copper,gold,honey='#5e3a24','#9c5d32','#d79d51','#ffd581'
ink,blue,red,shell='#102731','#135674','#a73c2b','#fff1c4'
lime,tuff,ochre,shale='#efdaa9','#d4b382','#a97a50','#6a5743'
wood,heart,wet='#955332','#73391f','#402918'

@cache
def _color(c):
    return tuple(int(c[i:i+2],16)/255 for i in (1,3,5))

def tone(c,f):
    return tuple(min(1,max(0,x*f)) for x in (_color(c) if isinstance(c,str) else c))

def rxy(a,r,center=(0,0)):
    return center[0]+cos(a)*r,center[1]+sin(a)*r

def frame(a=0,s=1,x=0,y=0):
    u,v=s*cos(a),s*sin(a)
    return lambda xy:(x+u*xy[0]-v*xy[1],y+v*xy[0]+u*xy[1])

def wedge(p,q,r):
    return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])

def cut(m,points,z,c,d=0,wall=None):
    """Ear-clip a relief, preserving the flat negative space."""
    area=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(points,points[1:]+points[:1]))
    ps=list(points if area>0 else reversed(points))
    if d:
        for a,b in zip(ps,ps[1:]+ps[:1]):
            m.quad((*a,z-d),(*b,z-d),(*b,z),(*a,z),wall or tone(c,.68))
    while len(ps)>=3:
        for i,b in enumerate(ps):
            a,k=ps[i-1],ps[(i+1)%len(ps)]
            if wedge(a,b,k)<1e-12: continue
            if any(min(wedge(a,b,p),wedge(b,k,p),wedge(k,a,p))>=-1e-12
                   for p in ps if p not in (a,b,k)):
                continue
            m.tri((*a,z),(*b,z),(*k,z),c)
            if d: m.tri((*a,z-d),(*k,z-d),(*b,z-d),wall or tone(c,.68))
            ps.pop(i)
            break
        else:
            raise ValueError(('self-intersecting relief',ps))

def turn(m,profile,n=40,x=0,y=0,start=0,sweep=tau,wear=.045):
    """Lathe a closed axial section, CCW in (radius,Z).
    A point's colour applies to the face leading to the following point."""
    full=abs(sweep-tau)<1e-5
    for j in range(n):
        a=start+sweep*j/n
        b=start+sweep*(j+1)/n
        light=1+wear*(sin(a*8+sin(a*15))+.6*cos(a*3))
        for (r,z,c),(t,w,_) in zip(profile,profile[1:]+profile[:1]):
            if r==0 and t==0: continue
            p,q,u,v=(*rxy(a,r,(x,y)),z),(*rxy(b,r,(x,y)),z),(*rxy(b,t,(x,y)),w),(*rxy(a,t,(x,y)),w)
            col=tone(c,light)
            if not r: m.tri(p,u,v,col)
            elif not t: m.tri(p,q,u,col)
            else: m.quad(p,q,u,v,col)
    if not full:
        for a,sgn in [(start,1),(start+sweep,-1)]:
            pts=[(*rxy(a,r,(x,y)),z) for r,z,_ in profile]
            for j in range(2,len(pts)):
                m.tri(pts[0],pts[j-1],pts[j],profile[0][2]) if sgn==1 else m.tri(pts[0],pts[j],pts[j-1],profile[0][2])

def bead(m,x,y,r,z,c,n=8):
    turn(m,[(0,z-.008,umber),(r,z-.008,c),(.76*r,z+.45*r,gold),(0,z+.45*r,umber)],n,x,y)

def hoop(m,r,t,z,c=gold,n=48,x=0,y=0):
    turn(m,[(r-t,z-t,umber),(r+t,z-t,c),(r+t,z,c),(r,z+t,honey),(r-t,z,umber)],n,x,y)

def oval(x,y,rx,ry,n=14,a=0):
    f=frame(a,1,x,y)
    return [f((rx*cos(i*tau/n),ry*sin(i*tau/n))) for i in range(n)]

# Silhouette drawn to remain legible as a stamp or as a pieced shutter.
SWIFT=[(-1,.6),(-.63,.50),(-.32,.35),(-.10,.08),(-.08,.18),(-.02,.23),
       (.07,.21),(.18,.145),(.085,.145),(.10,.075),(.32,.35),(.63,.50),(1,.60),
       (.65,.30),(.48,.055),(.19,-.10),(.09,-.095),(.07,-.22),(.345,-.67),
       (0,-.40),(-.345,-.67),(-.07,-.22),(-.09,-.095),(-.19,-.10),(-.48,.055),(-.65,.30)]

def mark(m,index,pos,z,scale,angle=0,color=shell,ground=blue):
    f=frame(angle,scale,*pos)
    def relief(points,t=0,c=color):
        cut(m,[f(p) for p in points],z+t*scale,c)
    if index==0:
        relief(SWIFT)
        relief([(0,.04),(-.065,-.08),(0,-.29),(.065,-.08)],.009,ground)
    elif index==1:
        for d in [-1,1]:
            horn=[(.15,.35),(.34,.62),(.64,.65),(.87,.49),(.95,.16),(.86,-.13),
                  (.66,-.29),(.45,-.21),(.42,.03),(.58,.17),(.69,.07),(.57,.04),
                  (.56,-.09),(.70,-.11),(.77,.08),(.69,.29),(.51,.36),(.29,.19)]
            relief([(d*x,y) for x,y in horn])
        relief([(-.36,.4),(0,.48),(.36,.4),(.28,-.16),(.17,-.64),(0,-.73),(-.17,-.64),(-.28,-.16)])
        for d in [-1,1]:
            relief(oval(.19*d,-.08,.049,.065,7),.012,ground)
        relief([(-.1,-.48),(.1,-.48),(0,-.56)],.012,ground)
    else:
        for d in [-1,1]:
            relief(oval(.54*d,.20,.43,.20,10,.6*d))
            relief(oval(.48*d,-.22,.30,.14,9,-.35*d))
        relief(oval(0,.36,.205,.19,10))
        relief([(-.25,.12),(.25,.12),(.23,-.31),(0,-.72),(-.23,-.31)])
        for t in [-.08,-.32]:
            relief([(-.25,t),(.25,t),(.24,t-.09),(-.24,t-.09)],.012,ground)

from random import Random
import numpy as np


def finish(m,metal=True,grain=1,angle=45):
    """Leave cut corners crisp and roll the light over turned shoulders.

    Corrosion is painted into the vertices in object space. Darker oxide
    collects in seams, with lighter copper salts in thin, almost vertical
    washes. The surface graph still supplies fine pores and direct shading.
    """
    p=np.asarray(m.p,dtype=float)
    tris=p.reshape(-1,3,3)
    w=tris[:,1]-tris[:,0]
    q=tris[:,2]-tris[:,0]
    n=np.cross(w,q)
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-15)
    normal=n.repeat(3,0)
    _,idx,count=np.unique(np.round(p,6),axis=0,return_inverse=True,return_counts=True)
    idx=idx.reshape(-1)
    order=np.argsort(idx,kind="stable")
    start=np.cumsum(count)-count
    # Batch all junctions with the same valence. Leave pole fans flat.
    for k in np.unique(count):
        if k<2 or k>30:continue
        groups=order[start[count==k,None]+np.arange(k)]
        incident=normal[groups]
        blended=(incident@incident.swapaxes(1,2)>cos(angle*pi/180))@incident
        norm=np.linalg.norm(blended,axis=2,keepdims=True)
        normal[groups]=np.where(norm>1e-9,blended/np.maximum(norm,1e-9),incident)
    m.normals=normal
    x,y,z=p.T*grain
    vein=np.sin(35*x+2*y+14*z+1.6*np.cos(9.5*y+6*z))
    salt=np.clip(.19+.31*vein+.28*np.sin(7*x-5*y-11*z)+.15*np.cos(137*x+49*z+4*y),0,1)
    rinse=np.sin(22*x+18*y+19*z+.6*vein)
    c=np.asarray(m.c,dtype=float)
    if metal:
        bronze=np.clip((c[:,0]-c[:,2])/.32,0,1)
        fresh=np.maximum(0,c[:,0]-.80)*4.7
        dark=np.clip((.59-c[:,0])*2.9,0,1)
        # Face contours are intentionally quiet on high touch areas.
        patina=(salt**1.7)*(.14+.23*bronze+.24*dark)*(1-fresh*.78)
        grained=c*(.90+.067*vein+.076*rinse)[:,None]
        c=grained+(np.array([.235,.483,.417])-grained)*patina[:,None]
        c+=fresh[:,None]*np.array([.075,.059,.038])
    else:
        c=c*(.96+.044*rinse+.031*vein)[:,None]
        c-=salt[:,None]**2*np.array([.092,.051,.025])
    m.c=np.clip(c,0,1)
    return m


def crown(m,path,radius,colors,n=10,cap=True):
    """Parallel-transport sweep for handles and cast bead or dart borders."""
    points=np.asarray(path)
    widths=np.broadcast_to(radius,(len(path),))
    tangent=np.gradient(points,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    axis=np.eye(3)[np.argmin(np.abs(tangent[0]))]
    a=np.arange(n)*tau/n
    for i,(v,pt,r) in enumerate(zip(tangent,points,widths)):
        axis-=v*np.dot(v,axis)
        axis/=np.linalg.norm(axis)
        b=np.cross(v,axis)
        ring=pt+r*(np.cos(a[:,None])*axis+np.sin(a[:,None])*b)
        c=colors[i] if isinstance(colors,list) else colors
        if i>0:
            for j in range(n):m.quad(last[j-1],last[j],ring[j],ring[j-1],c)
        if cap and i in (0,len(path)-1):
            for j in range(n):
                if i==0:m.tri(pt,ring[j],ring[j-1],c)
                else:m.tri(pt,ring[j-1],ring[j],c)
        last=ring


def relief_leaf(m,a,b,w,z,h,c,bend=.15,segments=7):
    """Reed or acanthus lobe with a deep vein, curved spine and bevelled margin."""
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    nx,ny=-dy/length,dx/length
    shades=[tone(c,k) for k in (.69,.94,.62,1.08,.89,.56)]
    for i in range(segments+1):
        t=i/segments
        arc=sin(pi*t)
        width=w*(.048+.952*arc**.76)
        def pt(offset,d):
            t1=arc*bend*length+width*offset
            return (a[0]+dx*t+t1*nx,a[1]+dy*t+t1*ny,z+h*d*(.09+.91*arc))
        row=[pt(-1,0),pt(-.87,.64),pt(-.23,1),pt(-.05,.38),pt(.11,.98),pt(.83,.58),pt(1,0)]
        if i:
            for j,shade in enumerate(shades):
                m.quad(last[j],row[j],row[j+1],last[j+1],shade)
        last=row


def graver(m,path,w,z,c):
    """Tapered inlaid copper wire with no overlapping joins."""
    ps=np.asarray(path,float)
    unit=np.gradient(ps,axis=0)
    unit/=np.linalg.norm(unit,axis=1,keepdims=True)
    for i,((x,y),(u,v),width) in enumerate(zip(ps,unit,np.broadcast_to(w,len(ps)))):
        row=((x-v*width,y+u*width,z),(x+v*width,y-u*width,z))
        if i:m.quad(last[1],row[1],row[0],last[0],c)
        last=row


def fan(m,x,y,a,r,z,count=7):
    """Shell terminals cast in shallow repoussé."""
    f=frame(a,r,x,y)
    for j in range(count):
        d=j/(count-1)*2-1
        t=pi/2-.98*d
        relief_leaf(m,(x,y),f(rxy(t,1-.35*d*d)),.121*r,z,.125*r,gold if j%2==0 else copper,-.024*d,4)

def _dial():
    m=Mesh()
    turn(m,[(0,-.15,oxide),(.345,-.15,sea),(.389,-.115,patina),(.396,-.077,gold),
            (.397,-.064,umber),(.367,-.047,oxide),(.357,-.01,sea),(.361,.037,gold),
            (.355,.047,umber),(.33,.047,ink),(.33,.012,pit),(0,.012,oxide)],48)
    for j in range(24):
        a=tau*j/24
        x,y=rxy(a,.374)
        if j%3==0: bead(m,x,y,.018,-.034,copper,6)
    # Stationary red index in a Mercury-winged escutcheon. The hard stop
    # points at twelve o'clock independent of all three moving finger bails.
    cut(m,[(-.078,.372),(-.082,.432),(0,.487),(.082,.432),(.078,.372),(0,.312)],.108,umber,.24,oxide)
    cut(m,[(-.068,.408),(.068,.408),(0,.319)],.115,honey,.009,copper)
    cut(m,[(-.044,.403),(.044,.403),(0,.348)],.119,red)
    bead(m,0,.441,.016,.112,gold)
    for s in (-1,1):
        for j in range(3):
            x=.189-.018*j
            relief_leaf(m,(.06*s,.396-.013*j),(x*s,.425-.039*j),
                        .014,.101,.009,gold if j==0 else copper,-.127*s,5)
        for j in range(17):
            f=frame(pi/2+s*(j+1)*pi/18)
            cut(m,[f(p) for p in [(.332,-.004),(.351,-.007),(.351,.007),(.332,.004)]],
                .049,honey if j%3==2 else copper)
    return m


def _collar():
    m=Mesh()
    turn(m,[(0,.016,pit),(.30,.016,sea),(.323,.032,patina),(.323,.067,gold),
            (.313,.081,umber),(.297,.081,pit),(.288,.070,oxide),(.128,.070,patina),
            (.102,.084,copper),(.088,.103,gold),(.084,.115,sea),(0,.115,pit)],48)
    hoop(m,.303,.004,.083,honey,44)
    # Reeded spindle cap and captive bronze keyway. Its ellipse rotates
    # with the collar and keeps motion legible at a grazing angle.
    turn(m,[(0,.113,ink),(.079,.113,copper),(.074,.122,gold),(.066,.128,oxide),
            (.051,.123,pit),(.042,.119,sea),(.034,.139,gold),(.03,.144,copper),(0,.144,pit)],24)
    cut(m,oval(0,0,.006,.025,10),.145,ink)
    for j in range(9):
        f=frame(j*tau/9)
        cut(m,[f(p) for p in [(.037,0),(.054,-.011),(.064,0),(.054,.011)]],.128,patina)
    for d,bg in enumerate(('#10455c','#923e2e','#162f33')):
        a=-tau*d/3
        x,y=rxy(a+pi/2,.192)
        turn(m,[(0,.067,pit),(.113,.067,umber),(.108,.085,gold),(.103,.092,honey),
                (.098,.093,copper),(.094,.085,bg),(0,.085,oxide)],32,x,y)
        mark(m,d,(x,y),.088,.094,a,shell,bg)
        # Engraved edge around each fired disk with subtle raised bosses.
        for i in range(16):
            f=frame(a+i*tau/16,1,x,y)
            cut(m,[f(p) for p in [(.093,0),(.10,-.003),(.104,0),(.10,.003)]],.094,umber)
        # Slotted finger bails with stepped bronze bosses and a polished
        # central length. Keep the long axis clear of each little animal.
        cr=a+pi/6
        x,y=rxy(cr,.199)
        cut(m,oval(x,y,.080,.117,18,cr),.072,pit)
        f=frame(cr,1,x,y)
        path=[(-.099,.07,.021,oxide),(-.099,.119,.021,copper),(-.095,.143,.023,copper),
              (-.086,.156,.023,gold),(-.076,.164,.024,gold),
              (-.066,.166,.027,copper),(-.059,.167,.025,umber),(-.055,.168,.022,gold),
              (-.048,.169,.021,honey),(-.045,.17,.019,copper),(-.04,.17,.02,honey),
              (0,.173,.024,gold)]
        path+=[(-u,v,r,c) for u,v,r,c in path[-2::-1]]
        crown(m,[(*f((0,v)),z) for v,z,r,c in path],[r for v,z,r,c in path],
              [c for v,z,r,c in path],10)
        for s in (-.099,.099):
            t,u=f((0,s))
            turn(m,[(0,.07,umber),(.038,.07,copper),(.032,.103,honey),(.022,.106,pit)],10,t,u)
        for i in (-2,-1,0,1,2):
            g=frame(cr+i*pi/34)
            cut(m,[g(p) for p in [(.264 if i==0 else .272,-.004),(.289,-.007),(.289,.007)]],.074,gold)
    return m


def _stamp():
    m=Mesh()
    cut(m,oval(0,0,.125,.095,26),.006,blue,.013,gold)
    mark(m,0,(0,0),.009,.11)
    return m



def _spout():
    m=Mesh()
    turn(m,[(.71,-.32,sea),(.935,-.32,oxide),(1,-.233,patina),(.99,-.19,sea),(.977,-.14,patina),
            (.96,-.1,oxide),(.96,.012,sea),(.982,.04,patina),(.982,.10,gold),(.956,.132,copper),
            (.92,.132,pit),(.907,.112,sea),(.815,.112,pit),(.81,.128,gold),(.8,.15,patina),
            (.773,.154,oxide),(.759,.21,gold),(.744,.226,honey),(.713,.226,copper),
            (.70,.212,umber),(.70,.18,oxide),(.726,.162,pit),(.727,-.21,sea),(.71,-.24,oxide)],56,wear=.13)
    for j in range(12):
        a=tau*j/12
        # Twelve numbered segments separated by the metal expansion gaps.
        turn(m,[(.819,.114,oxide),(.905,.114,sea),(.896,.137,patina),(.832,.137,oxide)],
             5,start=a+.012,sweep=tau/12-.024,wear=.15)
        x,y=rxy(a+tau/24,.868)
        bead(m,x,y,.029,.14,copper,6)
        for k in (1,2,4,5):
            f=frame(a+k*tau/72)
            cut(m,[f(p) for p in [(.838,0),(.877,-.015),(.877,.015)]],.14,ink)
        f=frame(a)
        cut(m,[f(p) for p in [(.924,-.074),(.999,-.062),(1.04,0),(.999,.062),(.924,.074)]],.155,oxide,.29)
        x,y=rxy(a,.965)
        bead(m,x,y,.027,.159,gold,8)
    return m

def _swallow():
    m=Mesh()
    # A marble tympanum built up on separate dovetailed voussoirs. The
    # undercut below the lip leaves the full hydraulic bore accessible.
    old='#997657'
    milk='#ecd9b6'
    dark='#77634f'
    grey='#a5967c'
    alabaster='#cfba99'
    turn(m,[(.924,-.61,dark),(1.235,-.61,old),(1.28,-.27,grey),(1.195,-.155,tuff),
            (1.03,.035,alabaster),(.936,.042,dark)],48,wear=.09)
    for i in range(19):
        turn(m,[(.957,-.123,old),(1.285,-.22,tuff),(1.2,-.103,milk),
                (1.044,.056,alabaster),(.97,.061,dark)],3,start=i*tau/19,sweep=tau/19-.023,wear=.064)

    def remex(d,root,tip,width,z,depth,arc,tone_base,N=9,chip=0):
        # Three overlapping ranks of flight feathers, carved like antique
        # palmettes. The rachis is a raised ridge set in a dark narrow groove.
        x,y=root
        dx,dy=tip[0]-x,tip[1]-y
        length=hypot(dx,dy)
        shades=[.60,.77,.92,1,.71,1.12,.87,.66,.96,1.05,.77,.62,.57,.63]
        section=[(-.99,-1),(-1,-.25),(-.9,.21),(-.62,.48),(-.18,.58),
                 (-.082,.48),(-.036,.77),(.047,.84),(.093,.54),(.39,.68),
                 (.79,.43),(.958,.07),(.97,-.62),(.75,-1.12)]
        def coord(t,k,h):
            curve=sin(pi*t)
            w=width*(.062+.94*sin(.029+pi*t*.988)**.76)*(1+.23*(.5-t))
            yprime=dy+pi*arc*cos(pi*t)
            L=hypot(dx,yprime)
            px=x+dx*t-w*k*yprime/L
            py=y+dy*t+w*k*dx/L+arc*curve
            pz=z-.07*t-.24*t*t+depth*h*(.48+.52*curve)
            return (d*px,py,pz)
        for i in range(N+1):
            row=[coord(i/N*(1-chip*(1-.36*k)),k,h) for k,h in section]
            if i:
                for j,shade in enumerate(shades):
                    k=(j+1)%len(row)
                    face=[last[j],row[j],row[k],last[k]]
                    m.quad(*(face if d==1 else face[::-1]),tone(tone_base,shade))
            if i in (0,N):
                middle=coord(i/N*(1-chip),0,-.28)
                for j in range(len(row)):
                    tri=[middle,row[j-1],row[j]]
                    m.tri(*(tri if (i==0)==(d==1) else tri[::-1]),milk if i==N and chip else old)
            last=row
        if N>=9:
            # Parallel chisel strokes along the vane. Leave interrupted rows
            # where the corner of one of the blocks has sheared away.
            for j in range(5):
                t=.21+.098*j
                for s in (-1,1):
                    a=coord(t,.14*s,.71)
                    b=coord(t+.065,.6*s,.54)
                    c=coord(t+.088,.74*s,.50)
                    crease=[a,b,c]
                    for u,v in zip(crease,crease[1:]):
                        ps=[u,v,(v[0],v[1]+.014,v[2]),(u[0],u[1]+.009,u[2])]
                        m.quad(*(ps if d==1 else ps[::-1]),tone(tone_base,.75))
    for d in (-1,1):
        def mirrored(ps):
            return [(x*d,y) for x,y in ps]
        outline=[(.82,.58),(1.17,1.06),(1.6,1.22),(2.57,1.31),(3.14,1.46),
                 (2.25,.385),(1.45,-.522),(.9,-.4)]
        cut(m,mirrored(outline),-.275,old,.41,dark)
        # Matching chases on the service side disguise the structural spine.
        start=len(m.p)
        for j in range(5):
            relief_leaf(m,(1.01*d,.14),((2.86-.286*j)*d,1.39-.365*j),.124,.684,
                        .066,alabaster,-.061*d,7)
        m.p[start:]=[(-x,y,-z) for x,y,z in m.p[start:]]
        for j in range(8):
            tip=(3.82-.233*j-.007*j*j,1.77-.229*j-.016*j*j)
            root=(.92,.676-.132*j)
            broken=.133 if d<0 and j==4 else .076 if d>0 and j==6 else 0
            remex(d,root,tip,.233,-.042+.011*j,.196,-.176+.009*j,
                  (milk,alabaster,milk,milk)[j%4],11,broken)
        for j in range(7):
            remex(d,(.904,.676-.138*j),(2.515-.159*j,1.278-.215*j-.013*j*j),
                  .211,.16+.006*j,.173,-.012+j*.016,(alabaster,milk)[j%2],8)
        for j in range(5):
            remex(d,(.906,.634-.184*j),(1.991-.113*j,1.155-.305*j-.014*j*j),
                  .179,.327,.139,.097,(milk,alabaster)[j%2],7)
        for j in range(4):
            remex(d,(1.037,.52-.245*j),(1.551-.071*j,.796-.38*j),
                  .146,.4,.113,.058,milk,6)
        # The eye is a narrow almond in a recessed lapis surround. A low
        # eyelid and the long swept cheek establish a closed, resting brow.
        eye_start=len(m.p)
        m.ball((d*.687,.875,-.095),(.558,.443,.442),alabaster,24)
        cut(m,mirrored([(.35,.898),(.56,1.071),(.803,1.106),(1.289,1.246),(.997,.906),
                         (.778,.792),(.588,.786)]),.344,dark,.245,old)
        cut(m,mirrored([(.405,.898),(.62,1.029),(.86,1.057),(1.178,1.175),
                         (.955,.951),(.721,.841),(.577,.835)]),.356,ink,.019,dark)
        cut(m,mirrored([(.52,.907),(.64,.987),(.814,1.014),(.967,1.047),(.796,.924),
                         (.691,.897),(.619,.891)]),.363,gold)
        cut(m,mirrored([(.584,.917),(.679,.966),(.88,1.007),(.798,.953),
                         (.689,.921)]),.369,ink)
        for ch,(a,b,w) in enumerate([((.36,.932),(1.231,1.196),.086),
                                    ((.463,1.041),(1.057,1.309),.071),
                                    ((.48,.841),(1.138,.966),.078),
                                    ((.723,.736),(1.242,.862),.067)]):
            relief_leaf(m,(a[0]*d,a[1]),(b[0]*d,b[1]),w,.35,.086,
                        milk if ch!=2 else alabaster,d*(.099 if ch<2 else -.169),9)
        # A polychrome streak sweeps out from each eye, as on the painted
        # pottery on which the locksmith based the recovered stone head.
        graver(m,mirrored([(.745,.905),(.856,.944),(.963,1.026),(1.136,1.155)]),
               [.003,.011,.018,0],.372,'#295564')
        # Droop the outer corner of each eye, keeping the bird at rest.
        m.p[eye_start:]=[(x,y-.221*(abs(x)-.67),z) for x,y,z in m.p[eye_start:]]
        phase=(pi if d<0 else 0)-.638
        turn(m,[(.975,.10,old),(1.228,.102,tuff),(1.236,.319,alabaster),
                (1.171,.419,alabaster),(1.01,.423,milk),(.963,.404,tuff),
                (.948,.221,dark)],22,start=phase,sweep=1.276)
        # Scalloped inner line of coverts covering the limestone tenons.
        for j in range(8):
            v=(j-3.5)*.148
            relief_leaf(m,(d*.976*cos(v),.976*sin(v)),
                         (d*1.275*cos(v),1.23*sin(v)),.111,.415,.074,
                         milk if j%3 else alabaster,d*.071,6)
    m.ball((0,1.141,-.106),(.846,.421,.487),alabaster,28)
    cut(m,[(-.744,.963),(-.64,1.24),(-.42,1.357),(0,1.468),
           (.42,1.357),(.64,1.24),(.744,.963),(0,1.075)],
        .341,alabaster,.33,old)
    # Delicate curling centre feathers and the plumage behind the beak.
    for d in (-1,1):
        for j in range(5):
            a=(d*(.05+.082*j),1.117-.02*j)
            b=((.171+j*.134)*d,1.477-.019*j-.012*j*j)
            relief_leaf(m,a,b,.087,.343,.094,milk if j%2==0 else alabaster,.074*d,6)
    # Long, soft limestone keel. The two arc sweeps along the inside edge
    # keep the beak above the flow and clear of the iris when opened.
    for s in (1,-1):
        for ring in range(12):
            t=ring/11
            row=[]
            for i in range(19):
                u=(i-9)/9
                edge=(1-u*u)**.57
                width=.64*(1-.91*t**1.27)
                x=u*width
                y=s*(.833+.041*edge+.002*t+.371*(1-t)**1.46*edge**1.24)
                z=.178+.067*edge+(.54 if s==1 else .321)*t*edge+.131*edge*(1-t)
                if s<0:y-=.112*(1-t)*edge
                row.append((x,y,z))
            if ring:
                for j in range(1,len(row)):
                    shade=.83+.15*abs(j-9.5)/9+.08*sin(j*1.09)
                    ps=[last[j-1],last[j],row[j],row[j-1]]
                    m.quad(*(ps[::-1] if s==1 else ps),tone(milk,shade))
            last=row
        # Lower return of the keel.
        for j in range(1,len(last)):
            ps=[last[j-1],last[j],(.638*(j-9)/9,.792*s,.135),
                (.638*(j-10)/9,.792*s,.135)]
            m.quad(*(ps[::-1] if s==1 else ps),dark)
    return m

def calcify(m,a,b,z,width,seed,scale='#9fbaa3'):
    """Interrupted skin of green crust and pale water-scale along a seam."""
    rng=Random(seed)
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    nx,ny=-dy/hypot(dx,dy),dx/hypot(dx,dy)
    n=min(54,max(8,int(hypot(dx,dy)*31)))
    for i in range(n+1):
        t=i/n
        w=width*max(.03,.49+.25*sin(31*t)+.32*rng.uniform(-1,1))
        point=(x+dx*t,y+dy*t,z)
        row=[(point[0]+nx*w*k,point[1]+ny*w*k,z+width*h) for k,h in
             [(-.41,0),(.09,.12),(.61,.072),(1,0)]]
        if i and rng.random()<.9:
            for j,c in enumerate([patina,scale,'#d9cead']):
                m.quad(last[j],row[j],row[j+1],last[j+1],tone(c,rng.uniform(.66,1)))
        last=row


def spindle(m,x,y0,y1,z,radius=.033):
    # End collars, diagonal knurling and rounded finger wear on a handrail.
    lengths=[(0,1.53,sea),(.03,1.9,copper),(.061,1.76,gold),(.085,1.45,umber),
             (.104,1.39,copper),(.136,1.51,honey),(.17,1.41,gold),(.19,1.17,copper),
             (.22,1.11,gold),(.37,.96,honey),(.5,1.02,gold),(.63,.96,honey),
             (.78,1.11,gold),(.81,1.17,copper),(.83,1.41,gold),(.864,1.51,honey),
             (.896,1.39,copper),(.915,1.45,umber),(.939,1.76,gold),(.97,1.9,copper),(1,1.53,sea)]
    crown(m,[(x,y0+t*(y1-y0),z) for t,k,c in lengths],
          [k*radius for t,k,c in lengths],[c for t,k,c in lengths],12)


def wreath(m,xy,r,z,n=10):
    """Two ascending arcs of olives ending below the master sight."""
    x,y=xy
    for d in (-1,1):
        def pt(t,rad):return (x+d*rad*sin(t),y-rad*cos(t))
        for j in range(n):
            a=.051+2.91*j/n
            relief_leaf(m,pt(a,r*.91),pt(a+3.27/n,r*.955),
                        r*.058,z,r*.046,(gold,copper,gold)[j%3],d*.16,5)
    bead(m,x,y-r*.935,r*.052,z+.003,gold)


def _joint():

    m=Mesh()
    # Deep jambs, abaci and ogee-like inset strips.
    for d in (-1,1):
        m.box((d*1.387,-.04,0),(.374,2.92,.456),oxide)
        for y,b,h,c in [(-1.38,.54,.24,sea),(-1.235,.49,.05,gold),(-1.159,.45,.11,patina),
                        (1.21,.46,.07,copper),(1.31,.5,.135,sea),(1.40,.51,.04,gold)]:
            m.box((1.45*d,y,0),(b,h,b+.112),c)
        for j,x in enumerate([1.224,1.28,1.305,1.36,1.49,1.522,1.55]):
            color=[gold,patina,sea,copper,copper,sea,patina][j]
            m.box((x*d,.041,0),(.031,2.29,.501+.03*(j%3)),color)
        for j in range(9):
            y=-.973+j*.25
            x=1.425*d
            cut(m,[(x-.047,y),(x,y-.119),(x+.047,y),(x,y+.119)],.239,patina,.013)
            bead(m,x,y,.023,.246,gold,7)
        for s in (-1,1):
            m.cyl((d*1.427,s*.302,.225),(d*1.427,s*.302,.365),.037,oxide,10)
        spindle(m,d*1.427,-.352,.352,.371)
        for y in (-.302,.302):
            hoop(m,.05,.011,.247,copper,14,1.427*d,y)
    # The arched pediment spans the rectangular opening.
    for j in range(17):
        def p(u,z):
            return (1.644*u,1.728+.731*(1-u*u),z)
        u=-1+j*2/17
        v=u+2/17
        q=[(u*1.644,1.422),(v*1.644,1.422),p(v,0)[:2],p(u,0)[:2]]
        cut(m,q,.216,[oxide,sea,oxide][j%3],.432)
        a,b=u+.005,v-.005
        h,i=p(a,0)[1],p(b,0)[1]
        cut(m,[(a*1.644,h-.175),(b*1.644,i-.175),(b*1.644,i),(a*1.644,h)],.30,patina,.60)
        a,b=u+.012,v-.012
        cut(m,[(a*1.644,1.535),(b*1.644,1.535),(b*1.644,i-.186),(a*1.644,h-.186)],.243,oxide,.038)
        bead(m,1.644*(u+v)/2,(h+i)*.5-.085,.031,.31,gold)
    path=[(1.644*u,1.738+.731*(1-u*u),.30) for u in ((j/17-1) for j in range(35))]
    crown(m,path,.032,gold,8)
    m.box((0,1.472,0),(3.34,.096,.57),copper)
    m.box((0,1.483,.289),(3.31,.024,.02),gold)
    m.box((0,-1.5,0),(2.45,.028,.542),gold)
    # Swallow attended by two emerging fronds. The outer fan marks the
    # ends of each branch and stays within the tympanum's curved arch.
    for d in (-1,1):
        relief_leaf(m,(.28*d,1.598),(1.49*d,1.604),.068,.251,.038,
                    gold,.068*d,11)
        for j in range(5):
            x=.384+.154*j
            y=2.162-.066*j-.008*j*j
            relief_leaf(m,(x*d,1.669),((x+.153)*d,y),
                        .071,.255,.077,patina if j%2 else sea,.135*d,7)
        for j in range(4):
            x=.509+.155*j
            y=1.934-.039*j-.004*j*j
            relief_leaf(m,(x*d,1.671),((x+.132)*d,y),.047,.279,.041,
                        copper,-.084*d,6)
        # Patinated toes on each of the jambs.
        calcify(m,(1.18*d,-1.247),(1.636*d,-1.247),.328,.031,11+d)
        calcify(m,(1.18*d,-1.493),(1.673*d,-1.493),.327,.09,14+d)
    turn(m,[(0,.239,umber),(.371,.239,sea),(.339,.33,gold),(.311,.349,copper),
            (.301,.329,blue),(0,.329,oxide)],36,0,1.91)
    mark(m,0,(0,1.91),.337,.292)
    for j in range(24):
        f=frame(j*tau/24,1,0,1.91)
        cut(m,[f(q) for q in [(.292,0),(.31,.015),(.319,0),(.31,-.015)]],.352,honey)
    return m
def _wheel():
    m=Mesh()
    oak='#80512f'
    varnish='#b27a43'
    pitch='#442c25'
    rng=Random(17)
    for z in (-.29,.29):
        turn(m,[(1.07,z-.037,wet),(1.21,z-.037,heart),(1.219,z+.035,wood),
                (1.21,z+.048,oak),(1.074,z+.048,heart),(1.063,z+.039,wet)],64,wear=.22)
        hoop(m,1.18,.017,z+.05,gold,48)
        hoop(m,1.09,.012,z+.046,patina,48)
    # A broken water line across the bucket bores. Each stave has a
    # planed fillet, worn copper binding and a repaired gusset beside it.
    for j in range(16):
        f=frame(tau*j/16)
        def timber(points,z,c,d):
            cut(m,[f(p) for p in points],z,c,d)
        color=tone(oak,rng.uniform(.84,1.16))
        # Bent scoops with a return lip. Five edge-joined battens carry
        # the weight of the water instead of a single solid slab.
        section=[(1.034,-.11),(1.21,-.076),(1.335,-.028),(1.428,.052),
                 (1.467,.141),(1.425,.16),(1.382,.098),(1.30,.033),(1.195,-.01),
                 (1.035,-.034)]
        for k in range(5):
            timber(section,-.15+.1*k,tone(color,rng.uniform(.81,1.13)),.098)
        timber([(1.406,.041),(1.452,.04),(1.49,.151),(1.437,.181),(1.394,.117)],.26,gold if j%4 else copper,.52)
        cheek=[(1.212,-.047),(1.346,.006),(1.442,.104),(1.427,.139),(1.3,.097),(1.169,.045)]
        for side in (-1,1):
            timber(cheek,.28 if side==1 else -.25,sea,.03)
            if side==1:
                for u,v in [(1.278,.022),(1.386,.083)]:bead(m,*f((u,v)),.019,.283,gold,6)
        # The curved bronze band keys the bucket to both timber rims.
        timber([(1.042,-.061),(1.217,-.038),(1.237,.004),(1.21,.06),(1.053,.046)],.36,oxide,.73)
        timber([(1.059,-.047),(1.212,-.031),(1.219,.006),(1.196,.047),(1.07,.033)],.368,patina,.012)
        x,y=f((1.138,0))
        bead(m,x,y,.034,.369,gold,7)
        for ridge in range(2):
            points=[]
            for n in range(9):
                r=1.123+.028*ridge+.004*sin(n*pi/5+j)
                points.append(f(rxy(.038+n*.039,r)))
            graver(m,points,[.001,.004,.005,.006,.004,.003,.003,.002,.001],.341,wet if ridge==0 else varnish)
        if j%2==0:
            # Haunched oak and a scrolled reinforcement on the torque face.
            timber([(.153,-.166),(.351,-.136),(.497,-.077),(.832,-.064),(1.092,-.136),
                    (1.13,.119),(.837,.064),(.502,.081),(.328,.132),(.153,.162)],.176,color,.352)
            timber([(.277,-.074),(.534,-.048),(.91,-.028),(1.035,0),(.906,.043),
                    (.54,.058),(.29,.094)],.185,wood,.024)
            timber([(.36,-.027),(1.026,-.007),(1.01,.007),(.372,.047)],.187,wet,.005)
            timber([(.677,-.096),(.76,-.096),(.76,.096),(.677,.096)],.21,sea,.42)
            bead(m,*f((.724,0)),.033,.214,gold)
            # A lightly sprung brace and a gusset along the upper edge.
            timber([(.56,.05),(.706,.047),(.846,.17),(1.03,.261),(1.044,.378),
                    (.888,.292),(.704,.151)],.096,heart,.199)
            timber([(.74,.128),(.956,.275),(.843,.242)],.099,copper,.005)
            relief_leaf(m,f((.316,.013)),f((.638,.008)),.041,.188,.029,copper,-.03,6)
            timber([(.898,-.062),(1.035,-.113),(1.082,-.031),(1.07,.058),
                    (.953,.063),(.89,.041)],.211,oxide,.422)
            bead(m,*f((.972,0)),.027,.216,copper,6)
    turn(m,[(0,-.81,pit),(.18,-.81,copper),(.18,-.24,oxide),(.37,-.24,sea),(.37,.26,patina),
            (.341,.294,gold),(.301,.31,sea),(.27,.273,oxide),(.196,.273,copper),
            (.171,.36,honey),(.16,.387,patina),(0,.387,oxide)],40)
    for j in range(8):
        bead(m,*rxy(tau*j/8,.234),.03,.28,gold)
        angle=tau*(j+.5)/8
        relief_leaf(m,rxy(angle,.182),rxy(angle,.268),.028,.274,.019,patina,.087,5)
    turn(m,[(0,.382,oxide),(.146,.382,copper),(.138,.428,gold),(.115,.441,ink),(0,.441,pit)],24)
    mark(m,0,(0,0),.445,.107)
    return m


def _gate():
    m=Mesh()
    for j in range(-6,7):
        x=j*.19
        m.cyl((x,-1.46,0),(x,1.46,0),.042 if abs(j)<6 else .082,sea,8)
        for y in (-1.14,.904):
            m.cyl((x,y-.044,0),(x,y+.044,0),.067,copper,8,.081)
        for y in (-1.29,1.052):
            bead(m,x,y,.035,.118,gold,6)
    for y in (-1.423,-1.29,1.052,1.418):
        m.box((0,y,0),(2.5,.15,.196),oxide)
        m.box((0,y-.057,.101),(2.5,.025,.017),gold)
        m.box((0,y+.057,.101),(2.5,.025,.017),patina)
    for j in range(-6,6):
        x=(j+.5)*.19
        for y in (-.99,.712,1.234):
            cut(m,[(x-.086,y),(x,y+.123),(x+.086,y),(x,y-.123)],.025,patina,.05)
    for d in (-1,1):
        # Branches sweep upwards and terminate in rolled swallow feathers.
        for s in (-1,1):
            arc=[]
            for k in range(10):
                t=k/9
                x=.193+.956*t
                y=-.17+s*(.068+.58*t+.136*sin(t*pi))
                arc.append((x*d,y,.111))
            crown(m,arc,.032,sea,8)
            for j in range(3):
                x=.351+j*.204
                t=(x-.193)/.956
                y=-.17+s*(.068+.58*t+.136*sin(t*pi))
                relief_leaf(m,(x*d,y),((x+.192)*d,y+s*(.303-.016*j)),.052,.096,.039,
                            patina,-.054*d*s,6)
                relief_leaf(m,((x+.014)*d,y+.007*s),((x+.263)*d,y-.065*s),
                            .043,.096,.049,copper,.086*d*s,5)
        for j in range(6):
            x=(j+.5)*.19*d
            cut(m,[(x-.035,.713),(x,.791),(x+.035,.713),(x,.652)],.03,ink)
        calcify(m,(d*.096,-1.447),(d*1.2,-1.447),.113,.063,74+d)
    turn(m,[(0,.044,pit),(.386,.044,oxide),(.383,.122,sea),(.337,.158,patina),
            (.304,.167,gold),(.287,.177,blue),(0,.177,oxide)],40,0,-.171)
    mark(m,0,(0,-.171),.183,.261)
    wreath(m,(0,-.171),.358,.169,9)
    return m

def build():
    return {name:finish(globals()['_'+name](),name!='swallow',2 if name in ('dial','collar') else .85) for name in
            'dial collar joint spout wheel gate stamp swallow'.split()}



