"""The pumping figs. Author one rooted section at a time, in metres.

Each part has a stable local pivot. The shafts use the architectural column
centre at floor level. The boughs run from the thick end towards +X. Draping
plants start in a wet seam and face +Z. Their two-sided Myrtle finish takes
colour and roughness from the project's editable foliage material.
"""
from math import atan2, sin, cos, pi, tau, sqrt
from random import Random

from craft import Mesh
from botany import V, X, Y, Z, bough, feather, mix, panel, rgb, spoke, tint

BARK = rgb('877361')
LIME = rgb('b7ac90')
DARK = rgb('493935')
GREEN = rgb('557237')
MOSS = rgb('8e9d47')
NIGHT = rgb('173d2d')
GOLDEN = pi*(3-sqrt(5))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def curve(knots,steps=2):
    """A drawn centreline with Catmull-Rom interpolation through each knot."""
    path=[]
    for j in range(len(knots)-1):
        a,b,c,d=(knots[max(0,min(j+i,len(knots)-1))] for i in (-1,0,1,2))
        for k in range(steps):
            f=k/steps
            path.append(mix(b,c,f*f*(3-2*f))+
                        ((c-a)*(1-f)-(d-b)*f)*(.5*f*(1-f)))
    return path+[knots[-1]]


def cane(m,rng,knots,radii,shade=BARK,n=10,steps=2,grooves=.16,twist=.095):
    """Buckled, streaked root with a continuous grain winding around each bend."""
    U=rng.uniform
    path=curve(knots,steps)
    widths=curve(radii,steps)
    u=Z
    ridges=[U(-1,.95) if i%3 else U(-1,-.57) for i in range(n)]
    angles=[tau*(i+U(-.21,.21))/n for i in range(n)]
    stripes=[mix(shade,LIME,U(.0,.34)) for i in range(n)]
    for j,(p,r) in enumerate(zip(path,widths,strict=True)):
        t=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).unit()
        if abs(dot(u,t))>.976:
            u=Y if abs(t[1])<.93 else X
        v=t.cross(u).unit()
        u=v.cross(t)
        row=[]
        f=j/(len(path)-1)
        for i in range(n):
            a=angles[i]+twist*j
            d=u*cos(a)+v*sin(a)
            g=ridges[i]+.27*sin(3*a+.39*j)+U(-.21,.21)
            r1=max(.001,r)*(1+grooves*g)
            col=tint(stripes[i],(1+g*grooves*1.87)*U(.88,1.1))
            if i%5==1 and r>.033:
                col=tint(col,.62+.28*sin(a+j*.19)**2)
            if g>0 and sin(a*3+6*f)>.74 and r>.054:
                col=mix(col,GREEN,.32)
            row.append((p+d*r1,col))
        if j:
            for i in range(n):
                panel(m,last[i-1],last[i],row[i],row[i-1])
                if r>.047 and (j*43+i*163)%37<4 and i%2:
                    # Irregular seams of pale wood emerge at the bark surface.
                    a,b=last[i-1][0],last[i][0]
                    c,d=row[i][0],row[i-1][0]
                    normal=(b-a).cross(d-a).unit()
                    lo=mix(a,b,.26)
                    hi=mix(d,c,.65)
                    bend=mix(a,c,.36)+normal*.006
                    width=(c-d)*.104
                    m.triv(lo,bend-width,hi,DARK,shade,DARK)
                    m.triv(lo,hi,bend+width,DARK,shade,mix(shade,LIME,.69))
        else:
            for i in range(n):
                m.triv(p,row[i][0],row[i-1][0],DARK,row[i][1],row[i-1][1])
        last=row
    for i in range(n):
        m.triv(p,row[i-1][0],row[i][0],DARK,row[i-1][1],row[i][1])
    return path


def hair(m,rng,path,radius,shade):
    """Fine dangling radicles with kinks and pale tips. Do not billboard."""
    U=rng.uniform
    t=(path[-1]-path[0]).unit()
    w=t.cross(Y if abs(t[1])<.92 else X).unit()
    v=t.cross(w)
    turn=U(0,tau)
    for j,p in enumerate(path):
        f=j/(len(path)-1)
        a=turn+f*U(1.12,1.41)
        d=(w*cos(a)+v*sin(a))*(radius*(1-f*.84))
        c=mix(shade,LIME,f**4*.63)
        row=[(p-d,c),(p+d,c)]
        if j:
            panel(m,last[0],last[1],row[1],row[0])
        last=row


def spurs(m,rng,p,d,length,count=3):
    """Bare forked twigs at the edge of the living canopy."""
    U=rng.uniform
    v=d.cross(X if abs(d[0])<.53 else Z).unit()
    end=p+d*length
    elbow=mix(p,end,.46)+v*(.18*length)
    bough(m,rng,[p,elbow,end],[.019,.011,.004],BARK,4,.15,False)
    for j in range(count):
        s=1 if j%2 else -1
        a=mix(elbow,end,U(0,.91))
        b=a+(d*.37+v*(U(.21,.51)*s))*length
        tip=b+d*U(.02,.13)
        hair(m,rng,[a,b,tip],.007,DARK)
        u=Y.cross(v)*.012
        m.triv(b-u,b+u,tip+v*.023,BARK,BARK,LIME)


def moss(m,rng,p,width,rise,d,n=11):
    """Velvet cushions dusted with bright spore stalks, projected along d."""
    U=rng.uniform
    u=d.cross(Y if abs(d[1])<.89 else X).unit()
    v=d.cross(u)
    hub=p+d*rise*.83
    for j in range(2):
        row=[]
        for i in range(n):
            a=(tau/n)*(i+.29*j+U(-.14,.14))
            r=width*(1-j*.34)*U(.63,1.29)
            q=p+(u*(.55*cos(a))+v*(1.13*sin(a)))*r+d*rise*((-.48,.64)[j]+U(-.26,.16))
            c=tint(mix(NIGHT,GREEN,U(.04,.25)+j*.51),U(.74,1.14))
            row.append((q,c))
            if j:
                stem=q+d*U(.009,.038)+u*U(-.026,.024)
                m.triv(q-u*.009,q+u*.009,stem,c,GREEN,MOSS)
                m.triv(stem,stem+v*.008,stem+d*.012,GREEN,MOSS,rgb('cba350'))
                if i%2==1:
                    low=q-Y*(.045+width*.61)+d*rise*.26
                    m.triv(q-u*.02,q+u*.02,low,c,GREEN,NIGHT)
        if j:
            for i in range(n):
                panel(m,last[i-1],last[i],row[i],row[i-1])
                m.triv(row[i-1][0],row[i][0],hub,row[i-1][1],row[i][1],GREEN)
        last=row


def shaft(y,a):
    """Follow the pump hall's square abacus, torus and tapered fluted shaft."""
    d=spoke(a)
    corner=max(abs(d[0]),abs(d[2]))
    r=(.51/corner if y>=4.83 else .476 if y>=4.74 else .363 if y>=4.44
       else .356-.013*max(0,y-.75) if y>.45 else .393 if y>.29
       else .459 if y>.18 else .505/corner)
    return d*r+Y*y


def embrace(seed=8,upper=False):
    """A double root prising apart the old capital. Pivot at the column base."""
    rng=Random(seed)
    U=rng.uniform
    m=Mesh()
    # Drawn in height and azimuth, with enough freedom for the stone to show.
    if upper:
        line=[(5.16,-1.4),(4.89,-1.61),(4.77,-1.75),(4.57,-1.72),
              (4.34,-1.31),(4.02,-1.17),(3.64,-1.59),(3.33,-1.97),
              (3.07,-2.15),(2.73,-2.38),(2.44,-2.17),(2.19,-1.91)]
    else:
        line=[(5.16,-2.87),(4.91,-2.93),(4.73,-2.74),(4.55,-2.41),
              (4.32,-2.33),(3.94,-2.21),(3.71,-1.77),(3.29,-1.44),
              (3.06,-1.53),(2.86,-1.32),(2.51,-.71),(2.19,-.65),
              (1.78,-.81),(1.43,-1.22),(1.14,-1.35),(.85,-1.78),
              (.64,-2.13),(.43,-2.07),(.265,-2.17),(.15,-2.13)]
    knots=[]
    radii=[]
    for j,(y,a) in enumerate(line):
        f=j/(len(line)-1)
        swell=1+.34*sin(j*2.16)+.65*max(0,2.5-j)/3
        r=(.089 if upper else .121)*swell*(1-f*.74)
        base=shaft(y,a)+spoke(a)*(.49*r)
        if upper and f>.82:
            base-=spoke(a)*(.2*(f-.82))
        knots.append(base)
        radii.append(r)
    if not upper:
        knots += [V(-.41,.053,.577),V(-.57,.011,.69),V(-.82,-.045,.74)]
        radii += [.069,.04,.006]
    path=cane(m,rng,knots,radii,BARK,14,2,.219,.127)
    # A companion root lifts off the stone and reattaches lower on the shaft.
    for j in (0,1,2):
        end=(1,.72,.58)[j]
        stop=int(end*len(line))
        sign=(-1,1,1)[j]
        points=[]
        gauge=[]
        for i,(y,a) in enumerate(line[:stop]):
            f=i/(stop-1)
            b=a+sign*(sin(f*pi)*(.38+j*.48)+.18*cos(y*3+j))
            r=(.069-.014*j)*U(.69,1.31)*(1-f*.86)
            p=shaft(y,b)+spoke(b)*(r*.46+.03*sin(8*f))
            if i==0:
                p=knots[0]+spoke(b)*.07
            points.append(p)
            gauge.append(r)
        cane(m,rng,points,gauge,mix(BARK,LIME,.1+j*.19),6,2,.18,.141)
        for k in range(3,stop-1,4):
            shag=points[k]
            y,a=line[k]
            q=shaft(y-.29,a+sign*.67)
            hair(m,rng,[shag,mix(shag,q,.49)+spoke(a)*.078,q],.012,BARK)
    # The cable divides at worn joints, throwing one foot around the other
    # side of the helix or disappearing into a fluting.
    for i in range(2,len(line)-2,3):
        p=knots[i]
        y,a=line[i]
        s=-1 if i%2 else 1
        foot=[]
        for j in range(6):
            f=j*.2
            t=a+f*s*U(.72,1.21)
            q=shaft(max(0,y-.061-.39*f),t)
            foot.append(q+spoke(t)*(.054-.068*f))
        cane(m,rng,[p]+foot,[.041,.038,.024,.021,.014,.009,.003],
             mix(BARK,DARK,.23),5,1,.12)
        if i%2==0 or upper:
            normal=spoke(a)
            moss(m,rng,p+normal*radii[i]*.65,.084,.024,normal,8)
    # A few loose tips below the abacus. All are above head level.
    for i in range(9):
        p=path[3+i%5]
        d=V(U(-.33,.28),-1,U(.15,.36))
        end=p+d*U(.21,1.2)
        q=[mix(p,end,j/7)+X*(.022*sin(j*1.41)) for j in range(8)]
        hair(m,rng,q,U(.003,.011),DARK)
    return feather(m,.83,.22)


def span(seed=221,long=False):
    """A bent lintel of interwoven fig wood, from the wall to the column."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    if long:
        knots=[V(0,-.07,0),V(.43,-.045,.19),V(.71,.077,.29),
               V(1.12,-.13,.28),V(1.48,-.37,.106),V(1.89,-.28,-.12),
               V(2.19,-.09,-.26),V(2.51,-.06,-.158),V(2.83,-.18,.067),
               V(3.33,-.34,.15),V(3.69,-.23,.13),V(4.04,-.04,.33),
               V(4.39,.057,.19),V(4.77,-.017,.14),V(5,.063,0)]
        radii=[.144,.154,.109,.084,.074,.065,.057,.051,.056,.044,.037,.032,.025,.019,.009]
    else:
        knots=[V(0,-.19,0),V(.08,.14,.03),V(.14,.38,.26),V(.28,.69,.35),
               V(.62,.96,.26),V(.99,1.11,.03),V(1.36,1.32,-.08),
               V(1.69,1.62,.02),V(2.01,1.64,.22),V(2.26,1.49,.35),
               V(2.79,1.42,.26),V(3.13,1.59,.034),V(3.43,1.51,-.11),
               V(3.71,1.64,.028),V(4.04,1.84,.083),V(4.25,1.91,0)]
        radii=[.231,.242,.197,.152,.183,.159,.114,.093,.132,.112,.101,.083,.094,.058,.046,.042]
    cane(m,rng,knots,radii,mix(BARK,LIME,.19),9 if long else 11,2,.19,.104)
    for i in range(3):
        points=[]
        widths=[]
        for j,p in enumerate(knots):
            f=j/(len(knots)-1)
            k=sin(f*pi)
            a=.74*j+i*2.21
            r=radii[j]*(1+.56*k)+k*(.15 if i==2 else .025)
            direction=(Z*cos(a)+Y*sin(a))
            q=p+direction*r
            if i==2 and j%7==2:
                q+=Y*.18
            points.append(q)
            widths.append((.47 if i==2 else .64)*radii[j]*U(.62,1.13))
        # Narrow companion roots follow the knots, thicker trunks bow
        # between them. Keep the detail on faces seen from the floor.
        steps=1 if long or i==2 else 2
        cane(m,rng,points,widths,mix(BARK,LIME,.12*i),6,steps,.18,-.09)
        for j in range(3,len(knots)-1,4):
            start=points[j]
            d=V(U(-.5,.72),-1,U(-1,.81)).unit()
            spurs(m,rng,start,d,U(.27,.47))
            for k in range(2):
                end=start+d*U(.04,.26)-Y*U(.27,1.02)
                root=[mix(start,end,l/8)+Z*(.014*sin(l*.91)) for l in range(9)]
                hair(m,rng,root,.008,DARK)
    for i in range(2,len(knots)-2,3):
        d=V(0,-1,U(.13,.91)).unit()
        moss(m,rng,knots[i]+d*(radii[i]*.76),radii[i]*1.62,.046,d)
    return feather(m,.84,.31)


def fissure(seed=314):
    """Dry fig roots worked into lime and mortar. The wall lies in the XY plane."""
    rng=Random(seed)
    U=rng.uniform
    m=Mesh()
    trunk=[V(.24,5.34,-.04),V(.16,4.74,.094),V(.086,4.63,.128),
           V(-.113,4.35,.095),V(-.07,3.91,.08),V(.208,3.62,.18),
           V(.231,3.37,.14),V(.12,3.14,.085),V(-.08,2.92,.11),
           V(.019,2.59,.092),V(-.091,2.49,.079),V(-.036,2.25,.051),
           V(.16,1.95,.068),V(.32,1.67,.086),V(.22,1.52,-.047)]
    radii=[.137,.157,.113,.118,.099,.139,.097,.064,.079,.046,.057,.039,.026,.018,.006]
    cane(m,rng,trunk,radii,mix(BARK,DARK,.27),12,2,.2,.17)
    for i,(start,x,end) in enumerate(((1,-1.42,3.74),(2,.95,2.91),(4,-.91,1.65),
                                      (5,1.34,1.21),(7,-.72,.03),(8,.86,-.06),
                                      (9,.22,.074),(2,.41,.026))):
        p=trunk[start]
        w=U(.028,.082)
        c=mix(BARK,LIME,U(.05,.37))
        side=1 if x>0 else -1
        m0=U(.26,.91)
        phase=U(0,tau)
        points=[p]
        widths=[w*1.51]
        for j in range(1,12):
            f=j/11
            shift=(1-f)*p[0]+x*f**m0+.13*sin(8*f+phase)*sin(f*pi)
            h=(1-f)*p[1]+f*end+.087*sin(11*f)
            radius=w*(1-.92*f)*U(.81,1.13)
            z=radius*.98+U(-.024,.069)
            if j==11:
                z=-.057 if end>0 else .389
            q=V(shift,h,z)
            points.append(q)
            widths.append(radius)
        cane(m,rng,points,widths,c,6,2,.165,-.14)
        for k in (2,4,7,9):
            base=points[k]
            q=base+V(U(.13,.44)*side,-.05,U(-.045,.011))
            tip=q+V(.07*side,-U(.14,.4),-.068)
            mid=mix(q,tip,.56)+X*U(-.05,.04)
            hair(m,rng,[base,q,mid,tip],.013,BARK)
        if i in (0,3,4,6):
            for k in range(2,7,2):
                if k!=4:
                    moss(m,rng,points[k],U(.046,.095),U(.026,.043),Z,8)
        if i in (1,2):
            spurs(m,rng,points[6],V(.24*side,-.47,.67).unit(),.32)
    return feather(m,.78,.29)


def lace(seed=41):
    """Bursting southward from a wet return, swallowed by the next course."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    # The younger wood branches at the broken edge of the limewash.
    forks=[
        [(.31,5.28,-.04),(.19,4.91,.11),(.21,4.52,.096),(.11,4.32,.046),
         (.16,4.04,.132),(.11,3.79,.052),(-.06,3.72,.07),(-.29,3.37,.065),
         (-.51,3.18,.038),(-.68,2.87,.079),(-.74,2.49,.045),(-.58,2.08,.048),
         (-.61,1.76,.014),(-.92,1.52,.034),(-1.09,1.31,-.046)],
        [(.14,4.16,.076),(.25,3.91,.042),(.24,3.65,.066),(.46,3.36,.08),
         (.71,3.24,.052),(.92,3.09,.061),(1.05,2.86,.039),(1.01,2.64,.041),
         (1.19,2.47,.022),(1.44,2.44,-.031)],
        [(.17,3.82,.066),(-.1,3.54,.132),(-.21,3.19,.063),(-.32,2.91,.055),
         (-.37,2.63,.021),(-.47,2.52,.094),(-.64,2.49,.072),(-.93,2.43,.047),
         (-1.04,2.29,.038),(-1.18,2.12,.042),(-1.28,1.88,-.071)]
    ]
    for i,rows in enumerate(forks):
        knots=[V(*p) for p in rows]
        start=(.116,.066,.074)[i]
        radii=[start*U(.71,1.26)*(1-.85*j/len(knots)) for j in range(len(knots))]
        c=mix(BARK,DARK,U(.08,.34))
        cane(m,rng,knots,radii,c,9,2,.179,-.081)
        roots=[]
        for j,knot in enumerate(knots):
            a=j*.83+i
            roots.append(knot+V(cos(a)*.081,.044*sin(a),.039))
        roots[-1]=knots[-1]
        cane(m,rng,roots,[r*.51 for r in radii],LIME,5,1,.142,.25)
        for j in range(2,len(knots)-1,2):
            base=knots[j]
            s=-1 if i!=1 else 1
            end=base+V(U(.17,.52)*s,U(-.33,-.13),-.127)
            arc=[base,mix(base,end,.29)+Y*.056,
                 mix(base,end,.64)+Z*.029,end]
            bough(m,rng,arc,[.021,.013,.008,.003],c,4,.14,False)
            if j%4:
                moss(m,rng,base,.077,.036,Z,7)
                for l in range(3):
                    a=base-Y*.03+X*U(-.035,.027)
                    b=a+V(U(-.061,.062),U(-.38,-.13),.017)
                    hair(m,rng,[base,mix(a,b,.41)+X*.019,b],.006,BARK)
        if i==1:
            spurs(m,rng,knots[4],V(.42,-.74,.57).unit(),.47)
    return feather(m,.81,.24)


def fruit(m,rng,p,d,full):
    """A pair of small pear-shaped figs with star-shaped eyes."""
    U=Random(rng.randrange(1<<20)).uniform
    u=Y.cross(d).unit()
    n=10
    for side in (1,-1):
        k=U(.82,1.16)*(.83 if side==1 else 1)
        h=U(.035,.066)+(.024 if side==-1 else 0)
        a=p+u*(side*.046)+d*U(.028,.075)-Y*h
        body=rgb(rng.choice(('543356','844a56','6a424c') if full else
                            ('6e8634','738745','9c9340')))
        bough(m,rng,[p,a],[.006,.004],GREEN,3,.02,False)
        ribs=[U(.91,1.06) for i in range(n)]
        for j,(r,v) in enumerate(((.009,.001),(.018,.019),(.036,.044),
                                  (.041,.065),(.031,.081),(.007,.089))):
            q=a-Y*(v*k)+u*(v*side*.127)
            ring=[]
            for i in range(n):
                angle=i*tau/n
                direction=spoke(angle)
                shading=(.21,.51,.89,1,.81,.73)[j]
                shade=mix(MOSS,body,shading)
                c=tint(shade,ribs[i]*U(.83,1.13))
                ring.append((q+direction*(r*k*ribs[i]),c))
            if j:
                for i in range(n):
                    panel(m,ring[i-1],ring[i],last[i],last[i-1])
            last=ring
        for i in range(n):
            m.triv(q+Y*.005,ring[i][0],ring[i-1][0],DARK,body,rgb('ac704d'))


def blade(m,rng,p,d,length,fold,k=5):
    """A palmate leaf. Trace the lobes outward from the petiole, indenting
    each sinus. The underside has a raised yellow-white network of veins.
    """
    U=rng.uniform
    # A tangent frame keeps leaves attached at any local branch pitch.
    u=Y.cross(d).unit()
    n=d.cross(u).unit()
    axis=(d+n*fold).unit()
    up=axis.cross(u).unit()
    pale=tint(rgb('b8c874'),U(.74,1.07))
    shade=rgb(rng.choice(('275138','1b4331','416235','325d38','425e32')))
    young=tint(rgb(rng.choice(('81a247','729544','91a444','5b8443','7b9737'))),U(.66,1.18))
    rim=mix(young,pale,U(.09,.27))
    radius=length*U(.79,.94)
    tip=p+d*(length*.46)+up*(length*.19)
    center=mix(p,tip,.86)
    stem=up*.003
    m.triv(p-u*.005,p+u*.005,center,shade,shade,pale)
    m.triv(p-stem,p+stem,center,shade,shade,pale)
    # Uneven tooth tips give the edge a broken highlight in the green.
    ring=[]
    lobe_tips=[]
    for i in range(k):
        h=i-(k-1)*.5
        angle=h*(.866 if k==5 else 1.02)
        e=axis*cos(angle)+u*sin(angle)
        f=up.cross(e)
        r=radius*(1-.21*abs(h))*U(.9,1.14)
        w=radius*.195*(1-.069*abs(h))*U(.91,1.14)
        low=center+e*(r*.33)-f*(w*.83)+up*(length*.053)
        high=center+e*(r*.63)-f*w+up*(length*.076)
        point=center+e*r-up*(length*U(.06,.22))
        right=center+e*(r*.62)+f*w+up*(length*.044)
        shoulder=center+e*(r*.38)+f*(w*.76)+up*(length*.06)
        ring += [(low,shade),(high,young),(point,rim),(right,young),(shoulder,shade)]
        lobe_tips.append((point,high,right))
    base=center-axis*(radius*.12)
    ring=[(base,shade)]+ring
    for i,(q,c) in enumerate(ring):
        m.triv(center,ring[i-1][0],q,mix(shade,young,.42),ring[i-1][1],c)
    veins=mix(young,pale,.64)
    for i,(q,left,right) in enumerate(lobe_tips):
        mid=mix(center,q,.64)
        w=up.cross(q-center).unit()*(.013*length)
        m.triv(center-w-up*.001,center+w-up*.001,q-up*.0005,veins,veins,young)
        if k==5 and 0<i<4:
            for edge in (left,right):
                a=mix(center,mid,.72)
                b=mix(mid,edge,.84)
                m.triv(a-w-up*.001,a+w-up*.001,b-up*.002,veins,young,rim)


def scion(seed=522,young=False):
    """Fresh branches below a coffer, bearing bronze buds and pale fruit scars."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    base=V(0,.066,-.04)
    num=3 if young else 5
    for i in range(num):
        t=(i-(num-1)*.5)*.546+U(-.19,.19)
        d=V(sin(t),0,cos(t))
        side=Y.cross(d)
        elbow=base+d*.19+side*.082-Y*U(.029,.28)
        p=base+d*U(.31,.68)-Y*U(.17,.53)
        q=p+d*U(.08,.29)-side*.15+Y*U(-.06,.14)
        tip=q+d*.13+Y*U(.067,.219)
        stalk=[base,elbow,p,q,tip]
        bough(m,rng,stalk,[.034,.029,.019,.013,.006],mix(BARK,GREEN,.33),6,.21)
        count=4 if young else 6
        for j in range(count):
            f=1.1+j*(2.83/count)
            sign=1-2*(j%2)
            k=int(f)
            point=mix(stalk[k],stalk[k+1],f-k)
            axis=(d*.49+side*(sign*U(.43,1))+Y*U(-.81,.13)).unit()
            size=U(.19,.31)*(1-.038*j)
            blade(m,rng,point,axis,size,U(-.52,.18),3 if j%3==1 else 5)
        if not young and i in (1,3):
            fruit(m,rng,p,d,i==3)
        for sign in (-1,1):
            end=tip+Y*.071+d*.053+side*(sign*.021)
            m.triv(tip-side*.009,tip+side*.009,end,
                   rgb('8c6444'),rgb('b57651'),rgb('ddaa64'))
    return feather(m,.77,.32)


def veil(seed=783):
    """Dark hanging rootlets, dry thread tips and a green moss lip."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    for j in range(7):
        x=(j-3)*.154
        k=1-.41*(j/3-1)**2
        p=V(x,.024,U(-.086,.086))
        moss(m,rng,p,.21*k,.118*k,Y*(-1),8)
        end=Y*(-1)
        for i in range(4):
            d=spoke(GOLDEN*i+j)
            a=p+d*U(.04,.16)
            h=U(.33,1.59)*k**2
            wind=V(U(-.061,.063),0,U(-.107,.087))
            c=rgb(rng.choice(('7a6240','604729','4f432e','766342')))
            phase=U(-1,1)
            points=[a]
            for l in range(1,11):
                f=l*.1
                v=d*(sin(f*9+phase)*.029)
                points.append(a+v+wind*f+end*(h*f))
            hair(m,rng,points,U(.004,.013),c)
            if i==1:
                a=points[4]
                b=a+wind*.4-Y*.23
                hair(m,rng,[a,mix(a,b,.64)+X*.016,b],.006,c)
            if i%2:
                continue
            for l in range(1,5):
                sign=-1 if l%2 else 1
                a=points[l]
                side=Y.cross(d)*.027
                q=a+d*(sign*U(.034,.118))
                tip=q-Y*U(.039,.104)
                m.triv(a,q-side,tip,NIGHT,GREEN,MOSS)
                m.triv(a,tip,q+side,NIGHT,MOSS,GREEN)
    return feather(m,.69,.36)


def spleenwort(seed=571):
    """Maidenhair ferns. Opposed, fan-shaped pinnules sprout from dark rachises."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    moss(m,rng,V(0,0,0),.169,.059,Z,10)
    for i in range(7):
        a=GOLDEN*i
        d=V(cos(a),sin(a)*.78,.5).unit()
        u=d.cross(Z).unit()
        extent=U(.34,.56)
        drop=U(.19,.47)
        stem=[d*(extent*f)+Y*(.073*sin(f*pi)-drop*f*f)-Z*(.036*(1-f))
              for f in (0,.125,.24,.35,.48,.61,.74,.87,1)]
        for j in range(1,len(stem)):
            a,b=stem[j-1],stem[j]
            h=(b-a).unit()
            w=Z.cross(h).unit()
            for off in (w*.005,h.cross(w)*.004):
                panel(m,(a-off,DARK),(b-off,DARK),(b+off,BARK),(a+off,BARK))
        body=mix(GREEN,NIGHT,U(.05,.51))
        light=tint(rgb('abc669'),U(.62,1.02))
        for j in range(2,9):
            h=(stem[j]-stem[j-1]).unit()
            n=Z.cross(h).unit()
            for sign in ((1,-1) if j%2 else (1-2*(j//2%2),)):
                p=stem[j]
                k=1.29-j*.093
                forward=h*.056+n*(sign*.079)
                w=Z.cross(forward).unit()*(.033*k)
                mid=p+forward*(k*.51)+Z*.014
                rim=p+forward*(k*.91)
                # Slightly cleft margins and the turned-over point of each fan.
                points=[(p,NIGHT),(mid-w*.58,body),(rim-w,light),
                        (rim+forward*.11,light),(rim+w*.75,light),
                        (mid+w*.66,body)]
                center=mid+Z*.009
                for l,(q,c) in enumerate(points):
                    prev,c0=points[l-1]
                    m.triv(center,prev,q,mix(body,light,.34),c0,c)
    return feather(m,.75,.28)


def comb(seed=591):
    """Thin curling moss scales and radiating fronds caught in the mortar."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    deep=rgb('25372a')
    moss=rgb('596635')
    tip=rgb('8d9342')
    for j in range(16):
        x=(j-7.5)*.081
        k=U(.46,1.03)*(1-.69*(x/.7)**2)
        p=V(x,.012*sin(19*x)+U(-.014,.015),-.018)
        hub=p+Z*U(.028,.044)
        rim=[]
        for i in range(8):
            a=tau*i/8
            d=V(cos(a),sin(a),0)
            w=V(-sin(a),cos(a),0)
            r=k*U(.065,.184)
            q=p+V(d[0],d[1]*.52,0)*r
            rim.append(q)
            # Give each scallop a different pitch and a minute gold edge.
            c=tint(mix(moss,deep,U(.07,.65)),U(.73,1.13))
            mid=hub+d*r*.31+Z*.009
            leaf=hub+d*r*.62-Y*U(.01,.09)+Z*U(-.009,.015)
            m.triv(hub,mid-w*.021,leaf,deep,c,mix(c,tip,.29))
            m.triv(hub,leaf,mid+w*.018,c,tip,c)
        for i in range(8):
            m.triv(hub,rim[i-1],rim[i],moss,deep,deep)
        if j%3==0:
            for s in (-1,1):
                stem=[hub,hub+V(.029*s,.06,.024),hub+V(.044*s,.09,.054)]
                hair(m,rng,stem,.004,DARK)
                m.triv(stem[-1]-X*.005,stem[-1]+X*.005,stem[-1]+Y*.013,BARK,MOSS,rgb('c18a48'))
    return feather(m,.75,.36)


def mantle(seed=331):
    """A second generation clasping an old fig. Seat on a Grove fig's pivot.
    The broad central fork and outer secondary roots follow the standing
    tree's knees, peel away from it and burrow through the courses again.
    """
    rng=Random(seed)
    U=rng.uniform
    m=Mesh()
    # Surface tangencies on the old root fan. The strip winds across a
    # different sequence of knees on each side of the trunk.
    strips=[
        [( .34,3.29,.29),( .11,2.86,.23),( .16,2.51,.34),(-.02,2.32,.24),
         (-.19,2.18,.28),(-.39,1.82,.25),(-.36,1.51,.25),(-.51,1.21,.26),
         (-.46,.84,.26),(-.58,.6,.17),(-.31,.31,.23),(-.34,.1,.34),
         (-.55,.04,.52),(-.75,.025,.79),(-.9,-.02,.97)],
        [(-.64,3.48,.36),(-.23,3.13,.42),(.012,2.87,.28),(.34,2.57,.27),
         (.47,2.18,.19),(.44,1.83,.22),(.26,1.52,.28),(.39,1.21,.18),
         (.31,.92,.23),(.54,.57,.19),(.62,.32,.29),(.69,.16,.41),
         (.91,.07,.68),(1.08,-.04,1.01)],
        [(.04,2.91,.28),(-.08,2.73,.22),(-.47,2.44,.28),(-.76,2.03,.23),
         (-.89,1.92,.28),(-1.12,1.66,.27),(-1.29,1.53,.36),(-1.39,1.21,.31),
         (-1.24,.86,.28),(-1.37,.51,.16),(-1.61,.23,.41),(-1.71,.057,.54),
         (-1.66,.018,.78),(-1.93,-.033,.99)],
        [(.18,3.14,.19),(.28,2.87,.31),(.43,2.71,.33),(.69,2.39,.15),
         (.71,2.24,.22),(.82,1.93,.19),(.72,1.73,.27),(.87,1.43,.33),
         (.82,1.24,.36),(.88,.83,.2),(1.05,.54,.28),(1.18,.22,.2),
         (1.27,.07,.21),(1.63,.042,.66),(1.73,-.02,.79)],
        [(-.07,2.92,.37),(.073,2.72,.42),(.13,2.36,.31),(.45,2.16,.28),
         (.52,1.99,.25),(.56,1.78,.27),(.66,1.51,.24),(.57,1.12,.33),
         (.41,.86,.24),(.46,.51,.23),(.59,.32,.26),(.61,.18,.37),
         (.74,.11,.49),(.71,.045,.69),(.82,-.01,.81)],
        [(.18,2.84,.24),(.05,2.58,.32),(-.21,2.29,.27),(-.34,1.99,.22),
         (-.57,1.87,.31),(-.88,1.5,.25),(-.86,1.24,.32),(-.91,1.02,.27),
         (-.84,.72,.22),(-.82,.44,.17),(-1.03,.28,.33),(-1.08,.1,.49),
         (-1.31,.053,.76),(-1.43,-.02,1.01)]
    ]
    for i,strip in enumerate(strips):
        points=[V(*p) for p in strip]
        n=len(points)
        radii=[]
        for j in range(n):
            f=j/(n-1)
            r=(.129 if i in (0,1,4) else .08)*U(.64,1.24)*(1-.58*f)
            if j<2:
                r*=.78
            if j==n-1:
                r=.004
            radii.append(r)
        c=tint(mix(DARK,LIME,U(.31,.79)),U(.76,1.15))
        cane(m,rng,points,radii,c,7,2,.235,U(.04,.16))
        for j in range(3,n-3,3):
            f=j/(n-1)
            p=points[j]
            t=points[j+1]
            side=1 if (j+i)%2 else -1
            a=mix(p,t,.57)+X*(.153*side)+Z*.043
            b=mix(t,points[j+2],.71)+X*(.097*side)
            end=points[j+2]-Z*.037
            bough(m,rng,[p,a,b,end],[.027,.021,.011,.004],
                  mix(c,LIME,.26),4,.17,False)
            w=Y*U(.044,.19)
            hair(m,rng,[a,a-w+X*.014,a-w*2],.006,BARK)
        if i in (0,2,3,5):
            j=(3,4,6,8,7,4)[i]
            p=points[j]+Z*(radii[j]*.77)
            moss(m,rng,p,.122,.033,Z,8)
            for j in range(5):
                a=j*GOLDEN
                d=V(.73*cos(a),.42*sin(a)-.07,.57).unit()
                blade(m,rng,p,d,U(.121,.212),U(-.3,.16),3)
        if i==4:
            fruit(m,rng,points[5]+Z*.072,Z,True)
    # Loose ribs binding the older root fan. They taper out as wet marks
    # in the creases and split into tendrils just above the waterline.
    for i,(start,stop) in enumerate(((0,5),(4,1),(3,4),(2,5),(5,0))):
        path=[]
        widths=[]
        for j in range(10):
            f=j/9
            a=V(*strips[start][2+j])
            b=V(*strips[stop][2+j])
            t=.36+.28*sin(7*f+i)+.24*f
            center=mix(a,b,t)
            q=center+Z*(.079*sin(pi*f)**.41)+X*U(-.047,.044)
            if j==0:
                q=a
            if j==9:
                q=b
            path.append(q)
            widths.append(U(.018,.039)*(1.09-.54*f))
        cane(m,rng,path,widths,mix(BARK,LIME,U(.18,.75)),5,1,.18,.21)
        for j in (2,5):
            a=path[j]
            q=a+V(.08*cos(j+i),-.13,.035)
            b=mix(q,path[j+1],.5)
            hair(m,rng,[a,q,b,path[j+1]],.009,DARK)
    return feather(m,.77,.34)


def build():
    """Stable GLB mesh keys shared by the discrete Stage instances below."""
    return dict(figbrace=embrace(), figanklet=embrace(201,True),
                figarch=span(), figbeam=span(170,True), figfissure=fissure(),
                figshoot=scion(), figtip=scion(118,True), figveil=veil(),
                figlace=lace(), figfern=spleenwort(), figmoss=comb(), figmantle=mantle())


def plant(add,group):
    """Sculpt the visitors' approach, the reading desk and the gold light.
    The inspection beam and the clear wall between the two back columns have
    no new plants. The exit between the two southern columns stays open.
    """
    def put(key,name,p,yaw=0,s=1):
        add(key,name,p,yaw,s,'foliage')

    def arch(name,x,z,x1,z1):
        dx,dz=x1-x,z1-z
        yaw=atan2(-dz,dx)*360/tau
        put('figarch',name,(x,3.23,z),yaw,(sqrt(dx*dx+dz*dz)/4.25,1,1))

    group('Pumping figs   /   Green vault')
    # Three existing wall figs reach the coffer grid, then follow the water
    # back to the first column of the inner ambulatory.
    arch('West crown',3.24,-35.17,7.4,-35)
    arch('East crown',16.82,-28.94,12.6,-30)
    arch('Stair crown',3.23,-24.16,7.4,-25)
    put('figbeam','Well timber',(7.4,4.952,-30),90)
    put('figbeam','Aerial timber',(12.6,4.934,-30),-90)
    put('figbrace','Binding the capital',(7.4,0,-30),-17)
    put('figbrace','Bracing the pier',(12.6,0,-35),104)
    put('figanklet','East springing',(12.6,0,-30),38)
    put('figanklet','Above the lantern',(7.4,0,-35),-17)
    put('figanklet','Exit abacus',(12.6,0,-25),-105)
    put('figveil','Water threads',(7.39,5.017,-31.21),79,(1.21,.88,.94))
    put('figveil','Hanging roots',(12.56,5.013,-28.29),-83,(1.57,1.16,1.1))
    put('figveil','Summer curtain',(15.08,5.026,-29.99),1,(1.36,.91,1))
    put('figveil','Stair fringe',(5.46,5.019,-24.98),22,(1.22,.74,1))

    group('Pumping figs   /   Mortar beds')
    put('figmantle','Eastern mantle',(16.94,0,-29),-90,1.12)
    put('figmantle','Western mantle',(3.1,0,-35),90,1.12)
    put('figmantle','Beside the stairs',(3.08,0,-24),90,1.12)
    put('figfissure','Dark fissure',(17.11,0,-33.88),-90,(1.17,1,.92))
    put('figlace','Winter silt',(14.68,0,-36.551),0,(.97,1,1.21))
    put('figfissure','Split plaster',(2.89,0,-25.92),90,(.93,1,.87))
    put('figmoss','Damp course',(14.9,2.491,-36.543),0,(1.22,.89,.91))
    put('figmoss','Wet return',(17.089,3.328,-34.56),-90,(1.64,1,1))
    put('figmoss','Sea air',(17.091,1.224,-28.17),-90,.94)
    put('figmoss','Salts in the plaster',(4.71,2.913,-36.546),0,(1.27,.83,.92))
    put('figfern','Lime fern',(17.086,2.57,-33.91),-90,1.24)
    put('figfern','Spray fern',(14.72,2.72,-36.52),5,.86)
    put('figfern','Stair fern',(2.89,1.82,-26.04),90,1.21)
    put('figfern','Fluted fern',(7.333,2.097,-29.69),-14,.72)
    put('figfern','At the capital',(12.84,4.513,-29.777),39,1.04)

    group('Pumping figs   /   Second crop')
    put('figshoot','The first honey figs',(7.21,4.47,-29.76),-33,1.41)
    put('figtip','Young leaves',(7.68,4.63,-30.04),123,1.13)
    put('figtip','Clinging to daylight',(7.03,4.57,-30.04),-106,1.36)
    put('figshoot','Lit from below',(12.69,4.54,-29.69),9,1.32)
    put('figtip','Out of season',(12.36,4.18,-29.77),-73,1.19)
    put('figshoot','Through the tiles',(14.13,4.96,-29.97),150,1.32)
    put('figtip','Over the first shift',(14.61,3.68,-36.529),-21,1.14)
    put('figshoot','Across the brick',(17.036,3.91,-33.47),-86,1.62)
    put('figshoot','In the chink',(12.88,4.36,-35.01),68,1.22)
    put('figtip','Under the honey figs',(16.68,2.71,-28.88),-111,1.12)
    put('figtip','Young heartwood',(3.49,1.79,-34.71),84,.73)
    put('figtip','Spring leaves',(7.51,4.63,-34.71),25,.83)
    put('figtip','Serpentine',(12.25,4.83,-25.17),-105,.92)
    put('figshoot','Last of the fruit',(5.31,4.96,-25),4,1.29)
