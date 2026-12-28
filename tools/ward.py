"""The two cliff wards. A bay of six lights is one maintenance circuit."""
from math import sin,cos,tau,pi
from random import Random
from craft import Mesh,rgb
from stone import mix,value

def opal(m):
    # Luminous gradient from amber below the transom to cool green shadows.
    # The masked edges are opaque to make the silhouette legible from shore.
    for j in range(6):
        x=(j-2.5)*.86
        low,hi=('#a45530','#ffe291') if j in (0,3,4) else ('#c38341','#ffe9bd')
        if j==1:low,hi='#a7784a','#fbefd4'
        def row(a,b,w,v,c,d):
            L=(x-w,a,.114);R=(x+w,a,.114)
            U=(x-v,b,.114);V=(x+v,b,.114)
            m.triv(L,R,V,c,c,d)
            m.triv(L,V,U,c,d,d)
        row(-.451,-.326,.256,.266,low,hi)
        row(-.326,.17,.266,.266,hi,mix(low,hi,.61))
        row(.17,.235,.266,.257,mix(low,hi,.61),low)
        row(.284,.364,.259,.228,hi,hi)
        row(.364,.464,.228,.075,hi,low)
        for edge in (-1,1):
            u=x+.31*edge
            m.quad((u-.017,-.48,.13),(u+.017,-.48,.13),(u+.017,.18,.13),(u-.017,.18,.13),'#cc7327')
        if j in (1,2,4):
            # A few narrow vents, only partially open.
            u=x+.118
            m.quad((u-.034,-.448,.132),(u+.034,-.448,.132),(u+.034,.236,.132),(u-.034,.236,.132),'#a35538')


def dyes(obj):
    """Window-specific exposure is independent of the crest material."""
    x,y,z=obj['position']
    tint=Random(211+round(x*41)+round(y*80)+round(z*21))
    # Retain the same starting pulse. Some rooms face the blue of the sea.
    tones=[[1,.78,.53],[1,.93,.74],[1,.95,.87],[.86,.97,1],[1,.77,.46]]
    obj['shader']=dict(exposure=round(tint.uniform(1.33,2.84),3),tint=tint.choice(tones))


def rainpier():
    m=Mesh()
    # Buttress and water leader connect the four deep bands of ocean glass.
    bands=[(-1.5,-1.0,.76,1.32,'#647370'),(-1.,-.64,.66,1.23,'#7b725f'),
           (-.64,8.1,.462,.821,'#aa9571'),(8.1,8.31,.65,1.09,'#7c624e'),
           (8.31,8.54,.82,1.27,'#d1b891'),(8.54,8.74,.78,1.19,'#694737')]
    for a,b,w,z,c in bands:m.box((0,(a+b)/2,z*.48),(w,b-a,z),c)
    for j in range(4):
        y=2.38*j
        m.box((0,y+.612,.567),(.69,.214,1.046),'#cca475')
        m.box((0,y+.806,.447),(.532,.141,1.026),'#863a2c')
        m.box((0,y+.973,.687),(.55,.167,.319),'#645947')
        for side in [-1,1]:
            m.box((side*.222,y,.731),(.06,1.14,.202),'#ddbc8e')
    m.cyl((0,-1.2,1.06),(0,8.524,1.06),.112,'#31504b',8)
    for j in range(4):
        y=2.38*j
        m.cyl((0,y+.584,1.06),(0,y+.734,1.06),.132,'#cda263',8)
    return m


def corbel():
    m=Mesh()
    # Five voussoirs per bay. The intrados is cooler than the light-touched
    # face. A ledge separates the crown from the old upper inspection walk.
    for i in range(13):
        a,b=.013+i*pi/13,(i+1)*pi/13-.013
        def point(t,u,z):return (u*cos(t),u*.24*sin(t),z)
        for depth,colour in ((.757,'#d4bd9b'),(.22,'#735d47')):
            m.quad(point(a,1.88,depth),point(a,2.3,depth),point(b,2.3,depth),point(b,1.88,depth),colour)
        for r,c in [(1.88,'#8c6540'),(2.3,'#b19c74')]:
            m.quad(point(b,r,.22),point(a,r,.22),point(a,r,.757),point(b,r,.757),c)
        for t in [a,b]:
            m.quad(point(t,1.88,.22),point(t,2.3,.22),point(t,2.3,.757),point(t,1.88,.757),'#9e7754')
    m.box((0,.467,.44),(.36,.34,.737),'#a16b36')
    m.box((0,.463,.813),(.252,.244,.073),'#295357')
    for side in [-1,1]:
        m.box((side*2.1,-.063,.389),(.503,.135,.87),'#c69f74')
    return m


def sheaf():
    """A plant rooted in cracks of the inspection walk. Silhouette at 40 m."""
    m=Mesh()
    rng=Random(175)
    U=rng.uniform
    for k in range(9):
        x=U(-.92,.92)
        end=U(.51,1.82)
        
        angle=U(-.42,.42)
        x1=x+.21*sin(angle*10)
        m.cyl((x1,-.052,-.45),(x1,.038,.126),.038,"#5b5c2e",5)
        for i in range(12):
            u=i/11
            x0=x+.21*sin(angle*10+u*3)+angle*u
            y=.038-u*end
            z=.15+.049*cos(u*6+angle)
            for side in [-1,1]:
                s=(1.1-u*.38)*U(.087,.211)
                tip=(x0+s*side,y-s*1.8,z+U(.053,.146))
                col=mix('#324828','#9a9d3a',U(.0,.69))
                a=(x0,y,z-.08)
                m.triv(a,tip,(x0-side*s*.42,y-.13,z+.131),value(col,.53),col,value(col,.81))
                m.triv(a,(x0+s*side*1.14,y-.068,z+.092),tip,value(col,.53),value(col,.87),col)
    return m


def build():
    return dict(rainpier=rainpier(),rainarch=corbel(),saltweed=sheaf())


def plant(add,group):
    group('Under the cliffs   /   High water')
    for side,n,origin,y,z in [(-1,6,0,-1.42,32),(1,10,-15,-1.55,-50)]:
        yaw=180 if side<0 else 0
        for i in range(n+1):
            x=origin+i*5
            if i%2==0:
                add('rainpier','Ancient rain leader',(x,y,z+.03*side),yaw)
            if i<n:
                add('rainarch','Arch over the headwall',(x+2.5,y+7.704,z),yaw)
        for i in range(n//2):
            x=origin+10*i+(.51 if i%2 else 8.91)
            top=7.34 if side>0 else y+8.86
            add('saltweed','Seaside rue',(x,top,z+side*(1.26 if side>0 else 1.07)),yaw,(1.36,.83+.33*(i%2),1),'foliage')


