"""Island chain, rock shoulders, terraced hamlets and the recovery portico.

New geometry is confined to these named mesh assets. The portico's moving
light panes belong to the pressure mechanism in Sanctuary. Units are metres.
"""
from random import Random
from math import pi, tau, sin, cos, sqrt, atan2, degrees
from craft import Mesh
from botany import V, X, Y, Z, bough, panel, mix, rgb, tint, spoke, feather


def headland(distant):
    """Folded ridgelines in amber air. Lower slopes vanish in the sea haze."""
    rng=Random(707 if distant else 980)
    U=rng.uniform
    m=Mesh()
    n=165 if distant else 143
    # Shoulder, fractured caldera and trailing spur. Leave a broad saddle
    # on the near coast. Upper faces are angular, talus slopes more gradual.
    ridge=([(-1,.004),(-.97,.08),(-.91,.13),(-.79,.16),(-.73,.23),(-.57,.39),
         (-.43,.29),(-.29,.61),(-.22,.54),(-.13,.72),(-.074,.98),(-.022,.75),
         (.04,.83),(.17,.39),(.26,.32),(.42,.24),(.48,.36),(.57,.31),
         (.61,.16),(.78,.12),(.85,.146),(.97,.036),(1,.004)] if distant else
         [(-1,.004),(-.924,.063),(-.814,.071),(-.74,.33),(-.59,.42),(-.54,.36),
          (-.48,.37),(-.39,.16),(-.24,.08),(-.12,.11),(-.05,.29),(.06,.33),
          (.18,.64),(.25,.71),(.34,.54),(.41,.73),(.49,.79),(.531,.55),
          (.65,.52),(.76,.31),(.92,.19),(.935,.04),(1,.003)])
    low,high,shade,bluff,glint=map(rgb,('e4d6c6','aab3c7','a6b1c6','e7cdb6','edd8bf')
        if distant else ('becac9','74949b','78879b','beb1a2','cfb295'))
    def clamp(v):return max(0.,min(1.,v))
    def profile(t):
        for (x,y),(a,b) in zip(ridge,ridge[1:]):
            if t<=a:return y+(b-y)*(t-x)/(a-x)
        return 0.
    for i in range(n+1):
        t=i*2/n-1
        cliff=clamp(.49+.36*cos(t*44)+.31*sin(t*77)+.12*sin(t*123))
        jag=.027*sin(t*39)+.021*sin(t*75)+.011*cos(t*21)+.011*cos(t*197)+U(-.014,.014)
        h=max(.006,profile(t)+jag*min(1.,7*(1.-abs(t))))
        lateral=.77+.18*cos(t*21)+.19*sin(53*t)
        row=[]
        for j,(alt,depth) in enumerate(((-.10,.88),(.12,.70),(.31,.53),(.58,.32),
                         (.83,.16),(1.,0))):
            f=alt if j==5 else alt+U(-.06,.055)
            x=t+.044*sin(t*11+alt*.5)*(1.-abs(t))
            y=h*f*17.4 if alt>0 else -1.97
            z=(depth*lateral*(.46+.54*h)+.05*cos(t*33+f)+U(-.017,.017))*16
            pt=V(x*48,y,z)
            eroded=clamp(.52+.28*sin(17.*t+depth*.87)+.22*cos(27.*t+f*2.24)+.14*sin(117*t))
            c=mix(shade,high,clamp(.34+cliff*.61))
            c=mix(c,bluff,eroded*(.23 if distant else .21))
            c=mix(c,glint,.24*clamp(2.*(cliff-.5))*f)
            c=mix(low,c,clamp(.04+y*(.051 if distant else .078)))
            row.append((pt,tint(c,U(.983,1.012) if distant else U(.965,1.023))))
        if i:
            for j in range(1,len(row)):
                panel(m,prev[j-1],row[j-1],row[j],prev[j])
        prev=row
    return m


def portico():
    """One bay contains six berths. The moving glass remains a separate asset."""
    m=Mesh()
    m.box((0,0,-1.31),(5,2.38,2.55),'#776d61')
    m.box((0,0,-.01),(4.997,1.17,.05),'#142631')
    # Bronze ribs fall in the gaps of the six panes on the Stage.
    for x in (-1.72,-.86,0,.86,1.72):
        m.box((x,0,.119),(.167 if x else .245,1.183,.255),'#335151')
    for x in (-2.415,2.415):
        m.box((x,0,.215),(.162,2.36,.478),'#bda580')
        m.box((x,.466,.28),(.169,.178,.625),'#b58658')
    m.box((0,.305,.163),(4.88,.047,.079),'#553d2c')
    # Deep horizontal courses, chamfered copper lintel and a drip edge.
    m.box((0,.868,.008),(4.984,.53,.153),'#9e876b')
    m.box((0,.603,.152),(4.978,.118,.391),'#706049')
    m.box((0,.684,.19),(4.98,.108,.51),'#e2c698')
    m.box((0,1.134,.096),(4.987,.104,.387),'#71665a')
    m.box((0,-.837,.025),(4.984,.584,.097),'#997557')
    m.box((0,-.587,.171),(4.993,.159,.451),'#d3bea0')
    m.box((0,-.748,.08),(4.977,.16,.284),'#465552')
    m.box((0,-1.07,.044),(5,.194,.48),'#62756b')
    m.box((0,-1.03,.196),(5,.09,.346),'#d3c9a3')
    # A bronze lozenge echoes the repeated civic pattern on the parapet.
    for x in (-1.72,-.86,0.,.86,1.72):
        y=.935
        z=.096
        k=.31 if x else .39
        m.quad((x-k,y,z),(x,y-.144,z),(x+k,y,z),(x,y+.144,z),'#294b4f')
        m.quad((x-k*.64,y,z+.012),(x,y-.083,z+.012),(x+k*.64,y,z+.012),
               (x,y+.083,z+.012),'#b78951')
    return m


def breakwater():
    """Wave-cut ledge. The same section carries a narrow inspection walk."""
    m=Mesh()
    m.box((0,.075,-1.32),(4.995,.50,4.62),'#81715e')
    m.box((0,.34,-1.31),(4.986,.17,4.99),'#c4b494')
    m.box((0,-.16,-1.20),(4.999,.17,4.31),'#655f4f')
    for j in range(6):
        x=-2.08+.832*j
        m.box((x,.476,-1.31),(.823,.138,5.10),'#d4c3a7' if j%2 else '#c5b290')
        m.box((x,.184,.961),(.302,.154,.288),'#c7b68e')
    return m



def myrtle():
    """Wind-sheared foliage. Keep the sky visible between silver sprays."""
    m=Mesh()
    rng=Random(79)
    U=rng.uniform
    bark=rgb('685b4e')
    trunk=[Y*-.42,X*.12+Y*.62,Y*1.21]
    bough(m,rng,trunk,[.22,.14,.105],bark,6,.22)
    for i in range(5):
        d=spoke(i*2.4)
        p=d*U(.42,.96)+Y*U(1.76,2.39)
        bough(m,rng,[trunk[1],p],[.112,.045],bark,4,.14,False)
        for j,(y,r) in enumerate(((-.48,.36),(-.12,1.),(.45,.63))):
            row=[]
            for k in range(6):
                pt=p+spoke(tau*k/6+.52*j)*r*U(.68,1.19)+Y*(y+U(-.19,.19))
                c=mix(rgb('284946'),rgb('879257'),j*.4+U(.03,.24))
                row.append((pt,c))
            for k in range(6):
                if j>0:
                    panel(m,prev[k-1],prev[k],row[k],row[k-1])
                if j==2:
                    m.triv(p+Y*.69,row[k-1][0],row[k][0],rgb('95a36d'),row[k-1][1],row[k][1])
                elif j==0:
                    m.triv(p-Y*.5,row[k][0],row[k-1][0],rgb('22483c'),row[k][1],row[k-1][1])
                else:
                    q=row[k][0]
                    spike=spoke(k*tau/6)
                    m.triv(q,row[k-1][0],q+Y*.63+spike*.29,row[k][1],row[k-1][1],rgb('9caa6b'))
            prev=row
    # A loose second leaf layer breaks up the continuous canopy.
    for k,(base,c) in enumerate(list(zip(m.p,m.c))[::11]):
        if base[1]<1.61 or k%4==1:continue
        sprig=spoke(U(0,tau))
        span=spoke(k*1.7)*U(.112,.236)
        root=base-Y*.27
        tip=base+sprig*U(.13,.46)+Y*U(.08,.31)
        l=(root+tip)*.5
        silver=mix(tint(c,1.21),rgb('c4bb7f'),.29)
        panel(m,(root,tint(c,.64)),(l+span,c),(tip,silver),(l-span,tint(c,1.12)),True)
    return feather(m,.77,.18)


def pinet():
    """Narrow wind-sheared silhouette for village lanes."""
    m=Mesh()
    rng=Random(293)
    U=rng.uniform
    bough(m,rng,[Y*-.32,Y*.79],[.13,.08],rgb('413e38'),5)
    for j in range(12):
        a=j/11
        radius=.024+.59*sin(pi*a**.66)**.82
        row=[]
        for i in range(8):
            d=spoke(tau*i/8+.39*j)
            pt=Y*(.47+a*5.27+U(-.12,.12))+d*radius*U(.78,1.22)+X*(.19*a*a)
            row.append((pt,tint(rgb('26423b'),U(.63,1.26)+a*.14)))
        if j:
            for i in range(8):
                panel(m,prev[i-1],prev[i],row[i],row[i-1])
                a0,c=row[i-1]
                m.triv(a0,row[i][0],a0+Y*.52,c,row[i][1],rgb('535e36'))
        prev=row
    return feather(m,.75,.03)


def house():
    """A limewashed Aegean house with deep-set shutters and a tiled saddle."""
    m=Mesh()
    m.box((0,.41,0),(4.4,5.38,3.8),'#dfd4bf')
    m.box((0,2.98,0),(4.68,.18,4.07),'#c9b89e')
    m.box((1.52,3.57,-1.06),(.44,1.26,.46),'#e5dbca')
    m.box((1.52,4.17,-1.06),(.51,.17,.54),'#b16547')
    for s in [-1,1]:
        face=Z*(s*1.91)
        for x in [-1.31,.02,1.29]:
            door=x==.02
            m.box(face+X*x+Y*(1.06 if door else 1.65),(.78,2.22 if door else 1.17,.074),'#41656a')
            m.box(face+X*x+Y*(1.09 if door else 1.67),(.53,1.98 if door else .99,.103),'#203b46')
            m.box(face+X*x+Y*2.32,(.91,.13,.19),'#e9d0ae')
        m.quad(V(-2.39*s,3.05,s*2.11),V(2.39*s,3.05,s*2.11),V(2.39*s,3.95,0),V(-2.39*s,3.95,0),
               '#a55d46' if s>0 else '#984b36')
        m.tri(V(s*2.2,3.03,s*1.9),V(s*2.2,3.03,-s*1.9),V(s*2.2,3.95,0),'#d2b890')
        m.box((s*2.21,1.63,.33),(.092,1.18,.82),'#335558')
        for x in (-1.31,1.29):
            for k in (-1,1):
                m.box(face+X*(x+k*.48)+Y*1.65,(.19,1.16,.182),'#4e8079')
        m.box(face+Y*.44,(4.52,.18,.63),'#b6a78f')
    m.box((0,3.95,0),(4.94,.14,.19),'#ca8060')
    return m


def build():
    parts={'islet':headland(True),'cape':headland(False)}
    parts.update({f.__name__:f() for f in (portico,breakwater,myrtle,pinet,house,tholos,foam)})
    return parts



def tholos():
    """Circular lantern on the southern headland. Copper seam ribs, fluted posts."""
    m=Mesh()
    def turn(profile,count):
        for i,(r,h,c) in enumerate(profile):
            row=[(Y*h+spoke(tau*j/count)*r,c) for j in range(count)]
            if i:
                for k in range(count):
                    panel(m,prev[k-1],prev[k],row[k],row[k-1])
            prev=row
    turn([(4,-2,'#847668'),(4,.1,'#bdab92'),(3.67,.1,'#ebdfbd'),
          (3.67,.38,'#bcaa8f'),(3.44,.39,'#e6d2aa'),(3.44,.59,'#c1ad8e')],24)
    m.cyl((0,.57,0),(0,.596,0),3.44,'#e3cfb6',24)
    for j in range(10):
        d=spoke(j*tau/10)
        p=d*2.88
        m.cyl(p+Y*.59,p+Y*4.43,.276,'#e8d8b7',12,.232)
        m.cyl(p+Y*4.42,p+Y*4.65,.232,'#d4be9e',12,.417)
        m.cyl(p+Y*.59,p+Y*.82,.401,'#decba8',12,.318)
        m.cyl(p+Y*4.61,p+Y*4.79,.43,'#ae9672',9)
    turn([(3.24,4.78,'#a58f75'),(3.31,4.97,'#d2b686'),(3.21,5,'#986a4e'),
          (3.19,5.28,'#bf8e60'),(3.46,5.34,'#ebcf9b'),(3.56,5.46,'#cfc09f'),
          (3.55,5.49,'#548579'),(2.96,6.03,'#3e645b'),(1.85,6.62,'#639185'),
          (.41,6.96,'#9ab9a5'),(.23,7.04,'#b79351')],24)
    m.cyl((0,4.78,0),(0,4.85,0),3.25,'#694733',24)
    m.cyl((0,6.95,0),(0,7.67,0),.35,'#ad782d',10,.025)
    return m


def foam():
    """Broken rows of spindrift where sea meets the cliff base."""
    m=Mesh()
    rng=Random(104)
    for j in range(2):
        for i in range(56):
            if rng.random()<.29:
                continue
            a=tau*i/56
            def point(t,r):
                return V(14.4*r*cos(t),0,-9*r*sin(t))
            d=1.+j*.11+rng.uniform(-.09,.07)
            width=rng.uniform(.013,.058)
            t=a+rng.uniform(.043,.18)
            m.quad(point(a,d),point(a,d+width*.32),point(t,d+width),point(t,d),
                   '#caece6' if j==0 else '#a2d9d4')
    return m




def plant(add):
    """Place in the horizon group. No role, collision or active pane required."""
    from headlands import highpoint, terrace, HILLS
    rng=Random(565)
    U=rng.uniform
    # The distant ridge is projected into the pale sky material. Shorter,
    # deeper capes preserve large intervals of open water on both sides.
    for j,(angle,scale,h) in enumerate((
            (-161,.96,1.13),(-114,1.17,.63),(-68,.82,1.09),(-24,1.06,1.14),
            (25,1.18,.85),(72,.96,1.32),(121,1.21,1.19),(161,.91,.53))):
        t=angle*pi/180
        add('islet','Across the strait',(-101*sin(t),-3,-101*cos(t)),angle,(scale,h,.57),'sky')
    for angle,scale,h in ((-168,.76,.97),(-88,.77,.68),(-43,.81,1.26),(-7,.71,.59),
                          (64,.84,.89),(106,.82,1.07),(153,.68,.83)):
        t=angle*pi/180
        add('cape','Spur of the caldera',(-82*sin(t),-3,-82*cos(t)),angle,(scale,h,.69),'sky')
    for i in range(10):
        x=-12.5+5*i
        for j in range(4):
            add('portico','Ward facing the sea',(x,-1.55+2.38*j,-50))
        add('breakwater','Poros sea defence',(x,-3.24,-50))
        add('breakwater','Inspection walk',(x,6.92,-50))

    # Place each unrelated asset against the highest actual triangle, never
    # against a bounding box. Changes to the limestone seed propagate here.
    terraces=[
        # x, z, width, height, depth, settlement profile
        (-27,-62,.88,.97,1.03,'orchard'),(-11,-62,.88,1.31,.93,'village'),
        (7,-61.5,.92,.95,.98,'village'),(27,-61.7,1.08,1.16,.99,'orchard'),
        (44,-54,.86,.76,.83,'village'),(-53,-37,.94,.97,.97,'orchard'),
        (-49,15,.99,.92,.91,'village'),(59,-17,.87,.68,.91,'orchard'),
        (38,42,.86,.89,1.04,'orchard'),(5,56,1.07,.76,1.03,'lantern'),
        (-25,49,1.08,.67,1.36,'village')]
    for i,(x,z,sx,sy,sz,kind) in enumerate(terraces):
        key=tuple(HILLS)[(i+1)%3]
        hill=terrace(HILLS[key])
        add(key,'Beds of calcareous tufa',(x,-9,z),0,(sx,sy,sz))
        add('foam','Spindrift',(x,-2.93,z),0,(sx,1,sz),'sky')
        def ground(u,v):
            return (x+sx*u,sy*highpoint(hill,u,v)-9,z+sz*v)
        if kind=='lantern':
            add('tholos','Beacon of the second watch',ground(-5.4,-.58),18,1.23)
        if kind=='village':
            for u,v in [(-5.3,-.84),(.29,.36),(7.71,-.51)]:
                add('house','Watchkeepers’ houses',ground(u,v),U(-14,14),U(.74,.99))
        for i,(u,v) in enumerate(((-10.1,-.88),(-6.2,2.82),(-1.58,-2.86),
                                  (3.23,2.22),(7.87,2.96),(9.06,-3.92),(10.68,1.1))):
            if kind=='lantern' and i<3:
                continue
            p=ground(u+U(-.51,.51),v+U(-.51,.51))
            if p[1] < -2.44:
                continue
            needle=i in (0,2,3,6) if kind=='village' else i in (0,1)
            add('pinet' if needle else 'myrtle','Cypress row' if needle else 'Silver grove',
                p,U(0,360),U(.61,1.07) if needle else U(.78,1.35),'foliage')
    for x in (-12.5,-10.2,8.1,23.2,25.1,31.6):
        add('pinet','Procession',(x,7.42,-50.19),U(0,360),U(.49,.85),'foliage')


    for x,width,length in ((-13.42,2.21,2.0),(-11.69,1.34,1.28),(14.98,1.89,1.67),(32.43,2.46,1.99)):
        add('caper','Caper above the vaults',(x,7.41,-48.86),0,(width,length,1.4),'foliage')

