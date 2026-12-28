"""Plant colonies, tide lines and the broken slipware at the edge of the paths.
A mesh is the indivisible head of one plant or a single scatter stamp.
All rotations on Stage are in degrees about Y. Units are metres.
"""
from math import sin,cos,sqrt,tau,pi,atan2
from random import Random
from craft import Mesh,rgb
from stone import mix,value


def curl(m,rng,x,z,size,yaw,colour,breadth=.13,lift=.01):
    # Short, boat-shaped lamina with a stem emerging from the weathered base.
    U=rng.uniform
    curl=U(.03,.17)
    tilt=U(-.060,.060)
    bend=U(-.09,.09)
    def point(t,w):
        width=(sin(t*pi)**.79)*breadth if 0<t<1 else .005
        xx=size*(t-.5)
        zz=size*(w*width+sin(pi*t)*bend)
        h=lift+size*(curl*((t-.49)*2)**2+abs(w)*width*.27+tilt*w*sin(t*pi))
        return (x+xx*cos(yaw)-zz*sin(yaw),h,z+zz*cos(yaw)+xx*sin(yaw))
    # Face towards the sky. Broken colour on one side catches light.
    for j in range(4):
        t=j*.25
        a,b=point(t,0),point(t+.25,0)
        for sign in (-1,1):
            u,v=point(t,sign),point(t+.25,sign)
            c=value(colour,1 if sign==1 else .83)
            vein=mix(c,'#eed68b',.45)
            tip=mix(c,'#55351f',.32 if j==3 else .04)
            if sign>0:
                m.triv(a,u,v,vein,c,tip)
                m.triv(a,v,b,vein,tip,c)
            else:
                m.triv(a,v,u,vein,tip,c)
                m.triv(a,b,v,vein,c,tip)
    m.tri(point(0,-1),point(0,1),point(-.17,0),'#6c501f')


def chaff(seed,n,fig=False):
    # Caught in an eddy against a wall. Spare swept leaves in the lee.
    rng=Random(seed);U=rng.uniform;m=Mesh()
    warm=['#965531','#b16f32','#e6ad47','#bd892d','#b3a261','#736f32','#857249','#ba8348']
    for i in range(n):
        t=U(-1,1)
        x=t*.92
        z=rng.gauss(0,.10 if i%5 else .32)+.18*t*t
        s=U(.056,.144)*(1 if fig else .82)
        a=U(-.74,.74)+(.75*pi if i%3 else .05)+(t*.6)
        col=rng.choice(warm)
        curl(m,rng,x,z,s,a,col,.175 if fig else .106,.006)
        if fig and i%3==0:
            for side in (-1,1):
                b=a+.77*side
                curl(m,rng,x+s*.26*sin(a)*side,z-s*.26*cos(a)*side,s*.67,a-.67*side,value(col,.81),.22,.008)
    return m


def nodule(m,rng,x,z,radius,h,ratio,c):
    # A slumped rosette or a stone worn smooth on its upper face.
    a=rng.uniform(-3.14,3.14)
    rim=[];shoulder=[]
    for j in range(7):
        b=a+j*tau/7
        r=radius*rng.uniform(.73,1.19)
        u,v=r*cos(b),r*ratio*sin(b)
        rim.append((x+u,-.011,z+v))
        shoulder.append((x+.77*u,h*rng.uniform(.38,.79),z+.77*v))
    lo=value(c,.42);hi=value(c,1.12)
    for j,p in enumerate(rim):
        t,s=shoulder[j-1],shoulder[j]
        m.triv(p,rim[j-1],t,lo,lo,c)
        m.triv(p,t,s,lo,c,c)
        m.triv((x+.13*radius,h,z),s,t,hi,c,c)


def drift(seed,growth=False):
    m=Mesh()
    rng=Random(seed);U=rng.uniform
    colours=['#564e3b','#dac494','#b0906b','#b69671','#846856','#e9cc8e','#a55f3f']
    if growth:colours=['#997f44','#8b8538','#585c24','#63602b','#455624','#6a7428']
    for i in range(45 if growth else 29):
        x=U(-1,1)
        x=x*abs(x)
        z=rng.gauss(0,(.086 if i%6 else .19)*(.5+.6*abs(x)))
        r=U(.015,.114)*(.18+.88*(1-abs(x))**2) if growth else U(.005,.058)*(.38+.78*rng.random()**2)
        r=max(.009,r)
        nodule(m,rng,x,z,r,r*U(.28,.69),U(.44,1.24),rgb(rng.choice(colours)))
    return m


def cymbalaria(seed):
    """A trailing colony of ivy-leaved toadflax with small violet flowers."""
    rng=Random(seed);U=rng.uniform;m=Mesh()
    for i in range(5):
        a=i*tau/5+U(-.27,.27)
        rad=U(.27,.49)
        base=(0,.013,0)
        t=0
        for j in range(1,6):
            t+=U(.12,.26)
            b=a+.33*sin(t*tau+seed)
            node=(cos(b)*rad*t,.018+.015*sin(t*pi),sin(b)*rad*t)
            m.cyl(base,node,.0031,'#706a35',4)
            base=node
            for side in (-1,1):
                yaw=b+side*U(.39,1.36)
                r=U(.022,.068)*(1.17-.56*t)
                x=node[0]+r*cos(yaw);z=node[2]+r*sin(yaw)
                h=node[1]+r*U(.39,.88)
                tip=(x,h,z)
                m.cyl(node,tip,.0019,'#85963c',3)
                c=mix('#36521a','#90b030',U(.05,.72))
                # five-lobed scallop with a warm, veined hollow at its centre
                ring=[]
                for k in range(12):
                    u=(k-5.5)*.423
                    d=r*(1 if k%2 else .71)*(.8+.26*cos(u))
                    ring.append((x+d*cos(yaw+u),h+r*(.18+.19*abs(sin(u))),z+d*sin(yaw+u)))
                    if k:m.triv(tip,ring[k],ring[k-1],mix(c,'#d8de70',.69),c,value(c,.72))
            if j in [1,3] and i%2:
                p=(x,h+.076,z)
                m.cyl(node,p,.0018,'#718326',4)
                for k in range(5):
                    t0=k*tau/5
                    def petal(delta,scale):
                        return (x+.014*scale*cos(t0+delta),p[1]+.009*scale,z+.014*scale*sin(t0+delta))
                    m.triv(p,petal(.65,1),petal(0,1.36),'#fff1a4','#b99dfa','#eed0ff')
                    m.triv(p,petal(0,1.36),petal(-.65,1),'#eecd6b','#d8c4ff','#7e65bf')
    return m


def sherd(seed, piece):
    """One individually movable weathered rim with irregular broken edges."""
    rng=Random(seed)
    m=Mesh()
    size=(.78,.58,.93)[piece]
    layers=[(0,'#913e2a'),(.12,'#b56e43'),(.21,'#dfb489'),(.28,'#5e402d'),(.3,'#f8ecd2'),(.38,'#17374c'),(.5,'#e6d0a1'),(.6,'#b6743e'),(.67,'#116676'),(.77,'#e5c796'),(.90,'#aa5e34'),(1,'#ab623c')]
    def point(i,t,inner):
        a=(i-4)*.176
        taper=.47+.36*cos(a*3.4)+.24*sin(a*8)
        x=.155*sin(a)+.013*sin(t*14+a*7)*abs(i-4)*.2
        z=(.12*t*taper+.017*cos(a*8))-.03
        y=.004+.16*(1-cos(a))+.017*t*t+.012*inner
        return (x*size,y*size,z*size)
    for j in range(1,len(layers)):
        a,b=layers[j-1][0],layers[j][0]
        for i in range(8):
            c=layers[j][1]
            if j==7 and i%2:c='#234758'
            for k in range(2):
                l,r=(i,i+1) if k else (i+1,i)
                m.quad(point(l,a,k),point(l,b,k),point(r,b,k),point(r,a,k),c if k else '#883f2b')
        for i in [0,8]:
            l,r=(0,1) if i==0 else (1,0)
            m.quad(point(i,a,l),point(i,b,l),point(i,b,r),point(i,a,r),'#c06f4b')
    for t in [0,1]:
        for i in range(8):
            l,r=(0,1) if t else (1,0)
            m.quad(point(i,t,l),point(i+1,t,l),point(i+1,t,r),point(i,t,r),'#89482c')
    return m


def ripple():
    m=Mesh()
    for r,width,colour in [(1,.008,'#d9ffff'),(.729,.012,'#b7e7eb')]:
        def p(t,r,y):return (cos(t)*r,y,sin(t)*r)
        for j in range(91):
            t=j*tau/91
            u=(j+1)*tau/91
            if cos(t*9+r*3)<-.72:continue
            m.quad(p(t,r-width,-.002),p(u,r-width,-.002),p(u,r,.014),p(t,r,.014),colour)
            m.quad(p(t,r,.014),p(u,r,.014),p(u,r+width,-.002),p(t,r+width,-.002),colour)
    return m

def build():
    return dict(petalring=ripple(),olivewind=chaff(749,27),windfall=chaff(751,14,True),
                scree=drift(40),limemoss=drift(81,True),pennywort=cymbalaria(424),
                **{'ostrakon'+str(i):sherd(633+i,i) for i in range(3)})


def plant(add,group):
    def patches(mesh,caption,entries,mat='stone'):
        for x,y,z,a,s in entries:add(mesh,caption,(x,y,z),a,s,mat)
    group('Wind   /   At the margins')
    patches('olivewind','Olive leaves',[
        (-5.05,0,2.27,24,1.36),(-3.98,0,1.49,-35,1),(-4.71,0,4.96,118,1),
        (-1.96,0,3.74,74,1.25),(-.68,0,6.31,178,.81),(1.41,0,3.61,12,.91),
        (2.54,0,2.13,-8,1.29),(1.04,0,-3.26,151,.85),
        (-15.09,5,-1.99,155,.96),(-9.46,5,-.78,-51,.91),
        (-16.69,5,-4.59,75,1.2),(-8.24,5,-8.21,-81,.67),(-8.25,5,-10.91,-112,1.22),
        (-9.18,5,-29.53,69,.88),(17.25,0,-17.26,28,1.34),(9.55,0,-6.14,164,.84),
        (15.61,0,-8,-117,.72),(20.38,0,-11.33,91,.83),
        (-34.92,0,-1.7,-58,1.1),(-33.62,0,-4.81,6,1),(-36.39,0,-4.12,43,1.55),
        (-30.81,0,-5.84,178,.74)],'foliage')
    patches('windfall','Spent fig leaves',[
        (3.69,0,-34.87,25,1.25),(5.63,0,-33.08,112,1.27),(5.91,0,-30.38,86,.56),
        (3.5,0,-25.13,116,1.25),(6.62,0,-25.62,164,1.03),(7.18,0,-29.27,26,.94),
        (12.45,0,-30.43,192,1.23),(14.06,0,-27.05,169,.99),(16.13,0,-28.24,102,1.6),
        (15.52,0,-31.1,63,1.08),(13.87,0,-24.02,30,.94)],'foliage')
    group('Edges   /   Gravel and wall flowers')
    for j,(x,y,z,a,s) in enumerate([
        (-4.47,0,3.53,5,1.04),(-2.49,0,3.76,158,1),(-2.5,0,6.74,92,.76),
        (3.55,0,7.46,176,1.52),(4.5,0,3.48,97,.89),(5.98,0,-1.53,182,1.18),
        (-3.27,0,-1.49,-8,.72),(-4.71,0,-4.49,5,1.39),(-1.5,0,-6.34,98,1),
        (-8.49,5,1.85,-8,1.15),(-8.51,5,-4.71,86,1.45),(-14.01,5,-2.97,162,1.01),
        (-13.39,5,-6.49,-95,1.12),(-11.47,5,-12.31,170,.87),(-9.44,5,-24.37,126,1.23),
        (-11.52,5,-30.67,31,.75),(4.51,0,-31.69,89,1.04),(4.49,0,-36.29,16,.99),
        (7.49,0,-29.51,78,.72),(12.39,0,-34.51,0,1.03),(15.75,0,-27.49,90,.97),
        (12.78,0,-25.32,55,.6),(8.42,0,-7.49,187,1.13),(16.49,0,-8.69,81,1.08),
        (15.61,0,-14.76,189,.58),(9.46,0,-15.54,18,1),(16.52,0,-17.47,94,1.16),
        (-34.49,0,-4.08,85,1.25),(-30.88,0,-5.51,11,.91),(-35.41,0,-2.49,-4,.59)]):
        add('scree','Wind-polished chips',(x,y,z),a,s)
        if j%3!=1:add('limemoss','Calcite cushion',(x+.055,y,z-.05),a+164,s*.97,'foliage')
        if j%3==0 or j in (4,7,17,19,22,28):
            add('pennywort','Wall toadflax',(x-.05,y,z+.06),127*j,s,'foliage')
    group('The potter   /   Scatter of old slipware')
    for j,(x,y,z,a,s) in enumerate([
        (-2.16,0,4.13,17,1.4),(-2.416,0,3.96,65,1),(-2.33,0,4.25,118,.8),
        (-13.26,5,-2.33,65,.77),(-13.35,5,-2.075,111,1.4),
        (-34.15,0,-5.63,56,1),(-34.11,0,-5.44,91,.7),(-34.26,0,-5.47,-55,1.21)]):
        add('ostrakon'+str(j%3),'Broken rim',(x,y,z),a,s)


