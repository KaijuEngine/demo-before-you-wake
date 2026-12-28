"""Courtyard and fault-line flora. Every plant has its own Stage pivot."""
from math import sin, cos, tau, pi, sqrt
from random import Random
from craft import Mesh
from botany import V, X, Y, Z, bough, feather, mix, tint, rgb, panel, spoke


def blade(m,a,b,c,ca,cb,cc,underside=.86):
    m.triv(a,b,c,ca,cb,cc)
    # Myrtle shades both faces. One leaf avoids duplicate depth writes.


def cypress(seed=95):
    """Italian cypress. A dense central column and small overlapping sprays.

    The outer two orders of sprays are open so sunlight can pass through
    their tips. All crown normals are softened towards the full tree volume.
    """
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    bark=rgb('645348')
    bough(m,rng,[Y*-.08,Y*.12,X*.035+Y*.57,Y*1.46],[.24,.165,.145,.093],bark,13,.24)
    begin=len(m.p)
    night=rgb('193931')
    jade=rgb('396041')
    sun=rgb('8d994d')
    steps,n=31,13
    for j in range(steps):
        t=j/(steps-1)
        r=.709*sin(pi*t**.65)**.61+.014*(1+t)
        p=Y*(.79+6.06*t)+X*(.045*sin(7*t)+.073*t)
        row=[]
        for i in range(n):
            a=tau*(i+.36*j+U(-.14,.14))/n
            d=spoke(a)
            u=Y.cross(d)
            b=U(.8,1.06)
            foot=p+d*(r*b)+Y*U(-.092,.071)
            c=tint(mix(night,jade,U(.16,.53)+t*.21),U(.84,1.06))
            row.append((foot,c))
            side=u*U(-.114,.114)
            aim=d*r*U(.06,.22)+side*(.9-t*.67)+Y*U(.18,.36)*(1-.25*t)
            w=u*min(.083,r*.32)*U(.72,1.33)
            light=tint(mix(jade,sun,U(.03,.24)+.3*t),U(.76,1.12))
            # Loosely feather the volume with overlapping upright sprigs.
            # Each cluster has its own pitch, density and olive highlights.
            for sign in (-1,1):
                direction=d*U(.032,.088)+w*sign*1.23
                base=foot
                end=base+aim+direction*U(.4,1.73)
                mid=mix(base,end,.48)+d*.044
                k=w*sign
                short=base-d*.025+k*.29
                tip=mid+k*U(.59,1.71)+Y*U(.037,.15)
                m.triv(base,mid-k,end,c,jade,light)
                m.triv(base,end,mid+k,c,light,mix(jade,light,.41))
                m.triv(short,mid,tip,c,jade,light)
                m.triv(short,tip,mid+k*1.38,c,light,mix(c,jade,.62))
            if (i+j)%2==0:
                spur=foot+aim*1.41+d*.074
                m.triv(foot-w*.64,foot+w*.64,spur,jade,c,tint(light,1.08))
        for i in range(n):
            if j>0:
                panel(m,last[i-1],last[i],row[i],row[i-1])
            if j==steps-1:
                m.triv(p+Y*.24,row[i-1][0],row[i][0],jade,row[i-1][1],row[i][1])
        last=row
    feather(m,.87,-.05)
    # The sun sees each fan as a soft volume. A modest inclination towards
    # the outside steadies the tips as they recede into a few pixels.
    for i in range(begin,len(m.p)):
        x,y,z=m.p[i]
        n=m.normals[i]
        out=V(x-.06,.14+y*.022,z).unit()
        side=1 if sum(a*b for a,b in zip(n,out))>0 else -1
        m.normals[i]=(V(*n)*.39+out*(.87*side)).unit()
    return m


def grass(seed=63):
    """A clump of salt meadow grass. Place it ankle-deep or in paving cracks."""
    rng=Random(seed)
    U=rng.uniform
    m=Mesh()
    for i in range(39):
        t=i*2.4
        d=spoke(t)
        side=Y.cross(d)
        base=spoke(U(0,tau))*U(.005,.088)-Y*.018
        w=U(.004,.010)
        yellow=i%7==0
        tip=rgb('dfb55c') if yellow else rgb('b0b94e')
        body=tint(rgb('8e943c') if yellow else rgb('507737'),U(.67,1.05))
        h=U(.17,.44)
        reach=U(.069,.294)
        bend=U(.23,.72)
        for j in range(4):
            f=j/3
            c=tint(mix(body,tip,f*f),.45+f*.64)
            p=base+Y*(h*f*(1-bend*f*f))+d*(reach*f*f)+side*(sin(f*2.3)*.02)
            a=w*(1-f*.93)
            pair=((p-side*a,c),(p+side*a,c))
            if j:
                panel(m,prev[0],prev[1],pair[1],pair[0])
            prev=pair
        if yellow:
            end=base+Y*(h+.12)+d*reach*.65
            blade(m,base-side*.003,base+side*.003,end,body,body,tip)
            for j in range(3):
                a=mix(base,end,.72+j*.092)
                blade(m,a-d*.007,a+d*.007,a+Y*.063+side*.014,tip,body,tip)
    return feather(m,.72,.51)


def olive(seed=127):
    """Grafted olive. Sculpted spiral wound facing the bath, split heartwood,
    fruiting shoots in opposite pairs, pale lamina on the outermost tips.
    """
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    heart=rgb('493930')
    bark=rgb('766252')
    silver=rgb('a29984')

    def knotwood(path,radii,c,turn,n=14):
        """Longitudinal strips spiral with the wood, opening to reveal fissures."""
        taper=[U(.72,1.06) if i%3==0 else U(.96,1.17) for i in range(n)]
        grain=[U(.72,1.24) if i%3 else U(.39,.77) for i in range(n)]
        angles=[(i+U(-.27,.27))*tau/n for i in range(n)]
        u=Z
        rings=[]
        for j,(p,r) in enumerate(zip(path,radii,strict=True)):
            t=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).unit()
            if abs(sum(k*l for k,l in zip(t,u)))>.97:
                u=X if abs(t[0])<.92 else Y
            v=t.cross(u).unit()
            u=v.cross(t)
            ring=[]
            for i in range(n):
                a=angles[i]+turn*j+U(-.13,.13)*tau/n
                d=u*cos(a)+v*sin(a)
                swell=taper[i]+U(-.09,.09)+sin(3*a+j*.41)*.118
                p0=p+d*(swell*r)
                hue=tint(mix(c,silver,U(.02,.29)),grain[i]*U(.77,1.21))
                ring.append((p0,hue))
            rings.append(ring)
        for j,ring in enumerate(rings[1:],1):
            prev=rings[j-1]
            if n==12:
                # Rounded burls between the angular changes of direction.
                before=rings[max(0,j-2)]
                after=rings[min(len(rings)-1,j+1)]
                mid=[((prev[i][0]+ring[i][0])*.5625-(before[i][0]+after[i][0])*.0625,
                      mix(prev[i][1],ring[i][1],.5)) for i in range(n)]
                for i in range(n):
                    panel(m,prev[i-1],prev[i],mid[i],mid[i-1])
                prev=mid
            for i in range(n):
                panel(m,prev[i-1],prev[i],ring[i],ring[i-1])
        for i in range(n):
            m.triv(p,ring[i-1][0],ring[i][0],heart,ring[i-1][1],ring[i][1])

    trunk=[V(.05,-.15,.04),V(.01,.16,0),V(.149,.48,-.07),V(.21,.76,-.08),
           V(.045,1.14,.04),V(-.13,1.31,.15),V(-.08,1.63,.16),V(.14,1.91,.04),
           V(.04,2.22,.14),V(-.05,2.51,.26)]
    knotwood(trunk,[.47,.41,.314,.261,.331,.263,.235,.219,.128,.061],heart,.156,24)

    # Heavy lateral roots merge into unequal, sinuous ribs. A gap in the
    # fluting on the bath side of the tree exposes a hollow, fire-dark centre.
    for i in range(8):
        t=i*tau/8+.17
        w=U(.73,1.18)
        n=rng.randrange(7,10)
        path=[p+spoke(t+.39*j+.16*sin(1.62*j+i))*((.396,.353,.28,.244,.291,.234,.19,.16,.091)[j])
              for j,p in enumerate(trunk[:n])]
        path[0]=spoke(t)*U(.73,1.04)-Y*.103
        bark0=mix(bark,silver,U(.01,.37))
        radii=[r*w*U(.84,1.18) for r in (.141,.143,.126,.113,.142,.117,.081,.069,.034)[:n]]
        knotwood(path,radii,bark0,.213,9)

    # The old graft is nearly healed. Cambium lips converge on a bark eye.
    center=V(.128,1.276,-.306)
    long=V(-.52,.86,.17).unit()
    across=long.cross(Z).unit()
    deep=across.cross(long)
    for j,(w,h,depth,albedo) in enumerate(((.18,.338,-.162,bark),(.136,.277,.003,silver),
                                           (.096,.215,.031,bark),(.052,.123,-.007,heart),
                                           (.041,.111,-.054,rgb('201820')))):
        ring=[]
        for i in range(15):
            t=tau*i/15
            p=center+across*(cos(t)*w*(1+.17*sin(2*t)))+long*(h*sin(t))-deep*(depth+U(-.012,.012))
            ring.append((p,tint(albedo,U(.76,1.23))))
        if j:
            for i in range(15):
                panel(m,prev[i],prev[i-1],ring[i-1],ring[i])
        prev=ring
    for i in range(15):
        m.triv(center+deep*.044,ring[i][0],ring[i-1][0],heart*.36,heart*.31,heart*.39)

    def bud(p,t,length,c):
        d = spoke(t)
        u = Y.cross(d)
        radius = length*.127
        w = (u+Y*U(-.46,.46))*radius
        end = p + d*length + Y*U(-.092,.074)
        mid = mix(p,end,.48) + Y*U(-.009,.036)
        base=mix(c,heart,.44)
        bright=tint(mix(c,rgb('c3c89c'),U(.15,.61)),U(.8,1.08))
        # Fold along the midrib. The smaller convex lobe catches a silver rim.
        m.triv(p,mid-w,end,base,c,bright)
        m.triv(p,end,mid+w+Y*.009,base,bright,bright)

    def spray(base,q,a,nodes):
        radial=spoke(a)
        w=Y.cross(radial)*.009
        bent=mix(base,q,.52)+Y*U(.04,.20)
        c=tint(rgb(rng.choice(['566e40','547448','7a8a52','67824b','668458'])),U(.74,1.1))
        panel(m,(base-w,bark),(base+w,heart),(bent+w*.56,c),(bent-w*.56,bark))
        m.triv(bent-w*.56,bent+w*.56,q,bark,c,c)
        for knot in range(nodes):
            f=(knot+.68)/nodes
            p=mix(base,bent,f*2) if f<.5 else mix(bent,q,f*2-1)
            for s in (-1,1):
                bud(p,a+U(.37,1.42)*s,U(.15,.26),c)
        return bent

    # Each scaffold has its own graft point and crotch. A few low bends cast
    # shadows on the gnarled trunk, leaving openings to the sea between limbs.
    scaffolds=[(5,.34,1.91,2.65),(4,3.02,1.77,2.31),(6,2.14,1.27,2.59),
               (5,4.17,1.93,2.97),(7,1.27,1.42,3.39),(7,5.6,1.72,3.01),
               (8,3.81,1.42,3.61),(8,.33,1.06,3.88)]
    for i,(root,angle,reach,height) in enumerate(scaffolds):
        d=spoke(angle)
        side=Y.cross(d)
        start=trunk[root]
        end=Y*height+d*reach-X*.111
        path=[start]
        for j in range(1,6):
            f=j/6
            p=mix(start,end,f)+d*(.25*sin(f*pi))+side*U(-.175,.16)
            path.append(p+Y*(U(-.087,.133)-.166*sin(pi*f)))
        path.append(end)
        k=U(.8,1.25)*(1-.079*(root-5))
        knotwood(path,[.182*k,.145*k,.109*k,.088*k,.097*k,.05*k,.018],
                 mix(bark,heart,U(.12,.47)),.199,12)

        # Water shoots on vigorous low boughs and short lateral spurs inside.
        for j in (2,3,4):
            start=path[j]
            for side0 in (-1,1):
                q=start+side*(U(.18,.55)*side0)+Y*U(.14,.52)
                spray(start,q,angle+side0*1.21,5)

        for j in range(6):
            t=(j-2.5)*.344
            tip=end+side*t+d*U(-.54,.21)+Y*U(-.41,.37)
            if j==2:
                tip=mix(path[2],end,.23)+Y*U(.44,.86)
            joint=path[2 if j==2 else 4+j%3]
            bend=mix(joint,tip,.28)+d*.094-Y*.029
            mid=mix(joint,tip,.65)+Y*U(-.11,.19)
            bough(m,rng,[joint,bend,mid,tip],[.059,.041,.026,.007],bark,5,.26,False)
            for l in range(7):
                a=l*2.4+angle
                radial=spoke(a)
                base=mix(mid,tip,U(.54,.99))
                q=tip+radial*U(.37,.77)+Y*U(-.53,.59)
                bent=spray(base,q,a,6)
                if l==2 and j in (0,4):
                    for offset in (-.032,.047):
                        p=bent+radial*offset
                        bough(m,rng,[p,p-Y*.021,p-Y*.051],[.006,.021,.005],
                              rgb(rng.choice(['5a5831','38302b','803944'])),4,.08)
    # Small twigs push up through the old fork, partly veiling the bright sky.
    for i in range(5):
        d=spoke(i*2.4)
        p=trunk[5+i%2]
        bend=p+Y*.28+d*.26
        tip=p+Y*U(.46,.81)+d*U(.36,.71)
        bough(m,rng,[p,bend,tip],[.045,.021,.006],bark,5,.2,False)
        for j in range(6):
            a=j*2.4+i
            q=tip+spoke(a)*U(.18,.53)+Y*U(-.18,.47)
            spray(mix(bend,tip,U(.28,1)),q,a,5)
    return feather(m,.77,.31)


def fig(seed=201):
    """Place at a masonry wall base. Roots run down +Z face and out along floor."""
    rng=Random(seed)
    U=rng.uniform
    m=Mesh()
    bark=rgb('84766a')
    p=V(.11,2.91,.14)
    bough(m,rng,[V(-.46,1.25,.11),V(-.17,1.89,.22),V(.23,2.43,.12),p,p+Y*.38],[.13,.21,.28,.23,.08],bark,15,.23)
    for i in range(10):
        s=1 if i%2 else -1
        x=U(.1,1.68)*s
        base=V(x,.03,U(.06,.46))
        path=[p,V(x*.31+.12,2.45,.11),V(.42*x+s*U(-.12,.48),1.88,.15),
              V(x*.71-.17,1.16,U(.05,.28)),V(x*.74,.38,.1),base,
              base+V(s*.32,.006,.48),base+V(s*U(.42,1.17),-.07,U(.62,1.32))]
        bough(m,rng,path,[.18,.14,.11,.096,.13,.093,.044,.01],bark*U(.81,1.1),9,.13)
        for j in (2,3,4):
            start=path[j]
            d=V(s*U(-.39,.46),-.43,.03)
            bough(m,rng,[start,start+d,path[j+1]+d+Y*.22],[.044,.031,.009],bark,5,.16)
    for i in range(7):
        s=1 if i%2 else -1
        tip=p+V(s*U(.23,1.89),U(.58,1.29),U(.12,1.04))
        a=mix(tip,p,.4)+Y*U(-.4,.41)
        bough(m,rng,[p,a,tip],[.157,.094,.041],bark,8)
        for j in range(3):
            leaf=tip+spoke(j*2.4+i)*U(.35,.65)+Y*U(-.12,.37)
            bough(m,rng,[a,tip,leaf],[.065,.035,.013],bark,5)
            for k in range(5):
                d=spoke(k*tau/5+j*2.4)
                u=Y.cross(d)
                height=U(.04,.22)
                green=tint(rgb('467039'),U(.67,1.21))
                pale=tint(rgb('82994b'),U(.74,1.23))
                center=leaf+d*.127+Y*height
                m.triv(leaf,center+u*.022,center-u*.022,green*.45,green,green)
                # Connected five-lobed leaf, a cupped edge and a pale network
                # of veins moving outwards from the petiole.
                veins=[]
                for l in range(-2,3):
                    axis=d*cos(l*.74)+u*sin(l*.74)
                    w=Y.cross(axis)
                    length=.32-.048*abs(l)
                    end=center+axis*length-Y*(length*U(.24,.43))
                    upper=mix(center,end,.74)+Y*.027
                    veins += [mix(center,end,.47)-w*.061,upper-w*.074,end,upper+w*.074]
                hub=center+Y*.047+d*.049
                for n,v in enumerate(veins):
                    m.triv(hub,veins[n-1],v,pale,green,pale if n%4==2 else green)
    return feather(m,.86,.33)


def caper(seed=8):
    """Capparis spinosa. Round leaves, pale translucent blooms, purple stamens."""
    m=Mesh()
    rng=Random(seed)
    U=rng.uniform
    stem=rgb('806041')
    for i in range(9):
        s=1 if i%2 else -1
        height=U(.39,1.32)
        x=U(.06,.88)*s
        start=X*U(-.21,.21)
        path=[start]
        for j in range(1,8):
            f=j/7
            p=start+V(x*sqrt(f)+sin(f*7)*.058,-height*f*f+.137*sin(3*f),.21*sin(f*2)+.09)
            path.append(p)
            for k in (-1,1):
                d=V(U(.043,.125)*k,U(-.124,.092),U(.053,.149))
                across=d.cross(Z).unit()*U(.04,.078)
                c=tint(rgb('3b6947'),U(.69,1.26))
                t=tint(rgb('91ae54'),U(.68,1.07))
                mid=p+d*.61+Y*.026
                ring=[p,p+d*.19-across*.83,mid-across,
                      p+d*1.13-across*.69,p+d*1.26-Y*.023,
                      p+d*1.11+across*.73,mid+across,p+d*.23+across*.77]
                center=mid+Z*.027
                for l,b in enumerate(ring):
                    m.triv(center,ring[l-1],b,mix(c,t,.54),
                           mix(c,t,sin((l-1)*.393)*.72),mix(c,t,sin(l*.393)*.72))
            if j==4 and i%2:
                center=p+Z*.167
                m.triv(p-Y*.007,p+Y*.007,center,c,c,t)
                cream=rgb('fff0cb')
                rose=rgb('dd7ba5')
                for k in range(4):
                    a=k*tau/4+i
                    d=(X*cos(a)+Y*sin(a))*.064
                    u=Z.cross(d)*.64
                    panel(m,(center+u*.39,cream),(center-u*.39,cream),
                          (center+d-u+Z*.017,cream),(center+d+u+Z*.013,rgb('fffacb')))
                    m.triv(center+d-u+Z*.017,center+d+u+Z*.013,center+d*1.42,cream,cream,rose)
                for k in range(13):
                    d=V(cos(k*2.4),sin(k*2.4),0)
                    tip=center+Z*.087+d*U(.029,.068)
                    w=Z.cross(d)*.004
                    m.triv(center,tip-w,tip+w,cream,rose,rgb('901457'))
        bough(m,rng,path,[.014,.012,.011,.009,.008,.006,.005,.002],stem,3)
    return feather(m,.86,.35)


def build():
    return {f.__name__:f() for f in (olive, cypress, fig, grass, caper)}



def plant(add, column_x=3.25):
    """Plant the opening court in the current Stage group. Units in metres."""
    def tree(key,name,x,z,yaw,scale,diameter):
        add(key,name,(x,0,z),yaw,scale,'foliage',
            co={'byw.path':dict(Width=diameter,Depth=diameter,Barrier=True)})
    tree('olive','Grafted scion',-5.73,3.63,-53,1.12,.78)
    tree('cypress','Saltward cypress',6.64,-4.76,37,1.15,.52)
    tree('cypress','Its younger twin',5.37,-5.87,144,.84,.38)
    tree('cypress','Sentry by the catchment',-5.14,-5.08,-116,.87,.46)
    # Water drips from the joint beside the abacus. Clusters thin out towards
    # the central arch to keep the aqueduct and tree visible on first approach.
    for x,y,z,r,s in (
         (-column_x-.21,4.94,7.85,-2,1.28),(-column_x+.39,4.93,7.82,8,.79),
         (column_x,4.92,7.85,0,1.13),(column_x+.74,4.95,7.81,0,1.43),
         (column_x-.12,4.95,7.15,180,.96),(-column_x,4.87,7.16,183,1.22),
         (3.93,4.85,-2.07,-5,1.15),(4.57,4.89,-2.07,0,.68),
         (5.77,9.69,-24.48,0,1.92)):
        add('caper','Salt caper',(x,y,z),r,s,'foliage')
    rng=Random(2023)
    # Reed clumps catch in the gaps beside the limestone footings.
    for x,z,s in ((-column_x,8.14,1.41),(column_x,8.12,1.26),(-4.06,4.93,1.8),
                  (-1.51,7.37,.82),(5.02,-2.,1.49),(-5.22,3.26,1.73),
                  (6.03,-4.68,1.28),(-5.48,-5.21,1.9),(4.9,2.42,.86)):
        for j in range(3):
            scale=s*rng.uniform(.74,1.16)*(1-j*.23)
            add('grass','Gilded awns',(x+(j-1)*.34,0,z+rng.uniform(-.1,.1)),
                rng.randrange(360),(scale*1.24,scale,scale*1.24),'foliage')
