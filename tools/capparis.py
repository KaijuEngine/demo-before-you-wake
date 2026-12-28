"""Caper bushes on the salt side of the parapet. Y is up, Z points out."""
from math import cos,sin,pi,tau
from random import Random
from craft import Mesh
from botany import V,X,Y,Z,spoke,bough,mix,panel,feather,rgb,tint

def spoon(m,foot,reach,spread,keel,base,lip):
    """A rib and four pairs of edge points, folded into a loose cup."""
    a=foot
    ridge=reach*.47+foot+keel*.13
    for s in (-1,1):
        rows=[(a,base)]
        for x,t,k in ((.17,.24,.25),(.48,.52,.65),(.81,.457,.82),(.937,.307,.72)):
            rows.append((foot+reach*x+spread*(s*t)+keel*k,mix(base,lip,x)))
        rows.append((foot+reach+keel*.44,lip))
        for u,v in zip(rows,rows[1:]):
            if s<0:u,v=v,u
            m.triv(ridge,u[0],v[0],mix(base,lip,.32),u[1],v[1])

def blossom(m,rng,p):
    u=Z*.81+Y*.59
    v=u.cross(X)
    for i in range(4):
        t=i*pi*.5+rng.uniform(.13,.69)
        d=X*cos(t)+v*sin(t)
        spoon(m,p,d*.041+u*.016,u.cross(d)*.044,u*.012,rgb('c69b76'),rgb('fff8dd'))
    # Slender amethyst stamens, opening out from a single white point.
    for i in range(14):
        t=2.4*i
        a=(X*cos(t)+v*sin(t))*(.025*(1-i/22))
        tip=p+u*rng.uniform(.034,.048)+a
        mid=p+u*.021+a*.23
        arm=X*.0013
        panel(m,(p-arm,rgb('fff0cc')),(p+arm,rgb('fff0cc')),
              (mid+arm,rgb('ebadc4')),(mid-arm,rgb('ebadc4')))
        panel(m,(mid-arm,rgb('ebadc4')),(mid+arm,rgb('ebadc4')),
              (tip+arm,rgb('b13e82')),(tip-arm,rgb('b13e82')))
        m.tri(tip-X*.002,tip+Y*.0042,tip+X*.002,'#ecaf4b')

def tuft(seed,fall):
    rng=Random(seed)
    U=rng.uniform
    m=Mesh()
    deep=rgb('293d24')
    olive=rgb('73854a')
    for j in range(6):
        a=pi*(j+.63)/6
        b=X*cos(a)+Z*sin(a)
        length=U(.21,.48)
        h=U(.129,.32)
        trail=U(.12,.46) if fall else U(0,.04)
        path=[]
        for i in range(11):
            t=i/10
            p=b*(length*t)+Y*(h*sin(t*2.43)-trail*t*t)
            p+=X*(.017*sin(t*8+j)*t)+Z*(.135*(1-(1-t)**3) if fall else 0)
            path.append(p)
            if i<2:continue
            handed=(-1)**i
            d=b.cross(Y)*handed+Y*U(-.36,.53)+b*U(.17,.9)
            d=d.unit()
            l=U(.053,.092)*(1-.41*t*t)
            c=mix(deep,olive,U(.15,.65)+t*.31)
            spread=(Y+b*.25).cross(d).unit()
            spoon(m,p,d*l,spread*(l*.859),(Y+b)*.014,c*.58,tint(c,U(1.1,1.68)))
            if (i==7 and j%2==seed%2) or (i==10 and j==2):
                blossom(m,rng,p+Y*.005)
        bough(m,rng,path,[.009-.00071*k for k in range(11)],rgb('805134'),4,.06)
    return feather(m,.61,.42)

def build():
    return dict(seasalt=tuft(191,True),wildrose=tuft(313,False))

def plant(add,group):
    group('Garden   /   In the salt joints')
    # Drape over the inner coping towards the ascending footpath.
    for z,n,s in ((1,0,.89),(.05,-6,.72),(-3.98,12,1.27),(-5.01,-7,.84),(-9.0,6,1.06)):
        add('seasalt','Salt caper',(-7.72,5.852,z),-90+n,s,'foliage')
    for x,y,z,t,s in (
        (-3.35,0,7.051,148,.78),(3.66,.055,7.84,62,.97),
        (3.79,.018,2.41,177,.81),(4.19,.011,2.41,147,.58),
        (-4.91,.009,4.88,54,.91),(-4.97,.006,5.19,123,.58),
        (1.81,.009,-5.46,15,.87),(-1.97,.009,-5.8,-8,.83),
        (-10.88,5,-6.43,32,.9),(-13.31,5,-5.96,-14,.78),
        (-16.94,5,.016,133,.93),(-17.18,5,-4.51,26,1.16),
        (-10.75,5,-32.24,9,.73),(-11.31,5,-32.28,25,.86),
        (10.81,0,-15.51,215,1.11),(11.14,0,-15.53,145,.66),
        (13.37,0,-15.44,150,.72),(15.85,0,-8.21,278,1.08),
        (7.07,0,-8.17,275,.89),(-33.13,.004,-5.3,15,.83),
        (-30.89,.004,-5.24,12,.7),(-30.68,.004,-5.44,71,.56)):
        add('wildrose','Caper blossom',(x,y,z),t,s,'foliage')


def sword(m,base,v,d,u,green,shade):
    last=None
    for k,wide in enumerate((.012,.021,.026,.025,.022,.017,.008,.00021)):
        t=k/7
        mid=base+v*t+d*(.057*t*t)+Y*(.04*sin(pi*t)-.023*t**5)
        across=u*cos(t*.92)+d*sin(t*.92)
        keel=d*cos(t*.92)-u*sin(t*.92)
        glow=mix(green*.54,shade,t**1.54)
        cur=((mid-across*wide,glow*.88),(mid+keel*(wide*.29),tint(glow,1.12)),(mid+across*wide,glow))
        if last:
            for l in (0,1):panel(m,last[l],last[l+1],cur[l+1],cur[l])
        last=cur

def yellow_flag(m,tip,index):
    """Folded falls with oxblood guides and narrow inner standards."""
    from wilding import stroke,lance
    saffron=rgb('f39d23')
    yolk=rgb('ffd131')
    lemon=rgb('fff079')
    butter=rgb('fff1a3')
    copper=rgb('994920')
    for j in range(3):
        a=spoke(j*tau/3+index)
        u=Y.cross(a)
        # Rows of a recurved sepal. Bend the shoulders back at the fold.
        for high in (False,True):
            d=spoke(j*tau/3+index+pi/3) if high else a
            v=Y.cross(d)
            last=None
            if high:
                rows=[(0,.004,.005),(.012,.029,.013),(.008,.053,.019),(.014,.077,.018),(.031,.092,.012),(.039,.096,.004)]
            else:
                rows=[(0,.002,.006),(.024,.025,.011),(.044,.032,.021),(.064,.028,.035),
                      (.08,.014,.036),(.087,-.007,.029),(.09,-.022,.02),(.088,-.029,.009),(.084,-.032,.002)]
            for k,(r,h,w) in enumerate(rows):
                p=tip+d*r+Y*h
                if high:p+=v*(.004*sin(index+k*.58))
                row=[]
                for raw in (-1,-.53,0,.53,1):
                    centre=abs(raw)<.10
                    edge=abs(raw)>.8
                    pigment=mix(saffron,butter if high else lemon,min(1.,k*.22))
                    if not high and centre and 1<=k<=3:pigment=yolk
                    c=pigment if edge else mix(pigment,yolk,.51)
                    fold=(Y*.36-d*.43 if high else Y)*((.004 if centre else -.003 if edge else 0)+sin(k*1.21+raw*3.1+j)*.0034)
                    row.append((p+v*(raw*w)+fold,c))
                if k:
                    for i in range(4):panel(m,last[i],last[i+1],row[i+1],row[i])
                last=row
        for side in (-1,1):
            for q in range(2):
                p=tip+a*.032+Y*.034+u*(side*.005)
                mid=tip+a*.046+Y*.036+u*(side*(.01+.004*q))
                end=tip+a*.06+Y*.033+u*(side*(.013+.011*q))
                stroke(m,[p,mid,end],[.00084,.0011,0],u,copper,saffron)
        lance(m,tip+Y*.01,Y*.023+a*.064,u*.012,Y*.019,yolk,butter)
    m.ball(tip+Y*.022,(.009,.026,.009),'#f6bb25',6)

