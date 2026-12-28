"""Ione's pressure relief. Metres, +Z faces reader, origin on glazed face.

CommonMain.kmotion paints the 512 x 256 design. The coordinates here
emboss the same pipe routes in fired clay. Retain full-rectangle UV0.
"""
from random import Random
from math import cos, sin, pi
import numpy as np
from craft import Mesh, rgb


def relief():
    # Sample at six logical pixels. Keep this mesh below 8K triangles.
    width, height = 88, 44
    y, x = np.mgrid[0:height+1, 0:width+1]
    x, y = x * (512 / width), y * (256 / height)
    z = 0.0009*np.sin(x*.045+0.9*np.sin(y*.04)) + 0.0004*np.cos(y*.12)
    # Shallow thumb impressions, each terminal cupped inside the palm ring.
    for cx, cy, r in [(64,131,31),(439,75,31),(439,181,31),(236,181,15),(366,181,15)]:
        d = np.hypot(x-cx,y-cy)
        z += .006*np.exp(-((d-r)/6)**2) + .004*np.exp(-((d-r*.6)/13)**2)
    dist = np.full_like(x,512)
    for branch in (
        [(88,131),(143,131),(157,128),(169,118),(195,86),(206,77),(221,75),(415,75)],
        [(143,131),(157,134),(169,145),(194,172),(203,179),(213,181),(415,181)],
        [(236,181),(236,121),(366,121),(366,181)]):
        for (a,b),(c,d) in zip(branch,branch[1:]):
            dx, dy = c-a, d-b
            t = np.clip(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy),0,1)
            dist = np.minimum(dist,np.hypot(x-a-dx*t,y-b-dy*t))
    z += .010*np.exp(-(dist/10)**2)
    z += .003*np.exp(-((np.abs(y-128)-106)/7)**2)
    slope_y, slope_x = np.gradient(z, -.8/height, 1.6/width)
    norm = np.stack([-slope_x,-slope_y,np.ones_like(z)],2)
    norm /= np.linalg.norm(norm,axis=2,keepdims=True)
    i, j = np.mgrid[0:height,0:width]
    m=Mesh()
    idx = (i[...,None]+[1,1,0,1,0,0], j[...,None]+[0,1,1,0,1,0])
    m.p = np.stack([x/320-.8,.4-y/320,z],2)[idx].reshape(-1,3)
    m.uv = np.stack([x/512,y/256],2)[idx].reshape(-1,2)
    m.c = np.ones_like(m.p)
    m.normals = norm[idx].reshape(-1,3)
    return m


def mount():
    # The bevel is worn through to grogged terracotta in short runs.
    m=Mesh()
    rng = Random(807)
    m.box((0,0,-.052),(1.678,.878,.094),'#964830')
    # Profile sweeps anticlockwise. Each band carries hand-varied slip.
    sections=[
        (.796,.396,-.013,'#92704D'),
        (.799,.399,.001,'#F9E8B5'),
        (.808,.408,.011,'#DDD0A3'),
        (.816,.416,.013,'#287477'),
        (.823,.423,.010,'#D8CAB0'),
        (.836,.436,.007,'#BCA581'),
        (.850,.450,-.009,'#AB6549'),
        (.850,.450,-.084,'#BA7251'),
        (.838,.438,-.098,'#774B30')]
    def ring(w,h,z):
        corners=[(-w,-h),(w,-h),(w,h),(-w,h),(-w,-h)]
        for i,(a,b) in enumerate(corners[:-1]):
            c,d=corners[i+1]
            n=76 if i%2==0 else 38
            for j in range(n):
                yield (a+(c-a)*j/n,b+(d-b)*j/n,z)
    rings=[]
    for k,(a,b,z,color) in enumerate(sections):
        pts=[]
        for j,(x,y,h) in enumerate(ring(a,b,z)):
            wear=min(abs(j-v) for v in (19,69,80,122,126,185,205))
            chip = (1-wear/2.5)*.013 if wear<2.5 and 3<=k<=6 else 0
            pts.append((x,y,h - chip + rng.uniform(-.001,.001)))
        rings.append(pts)
    for k,(A,B) in enumerate(zip(rings,rings[1:])):
        for j in range(len(A)):
            exposed = A[j][2] < sections[k][2]-.004
            c = '#B35D40' if exposed else sections[k][3]
            s = rng.uniform(.935,1.04)
            m.quad(A[j-1],B[j-1],B[j],A[j],tuple(s*v for v in rgb(c)))
    for x in (-.82,.82):
        for y in (-.42,.42):
            m.cyl((x,y,.008),(x,y,.017),.026,'#173B40',24)
            m.cyl((x,y,.017),(x,y,.021),.021,'#D69E45',24,.019)
            m.ball((x,y,.021),(.014,.014,.006),'#F2C076',14)
    return m



def request():
    """Embossed address tablet with a stamped front and scribed reverse."""
    from devices import cut, mark, oval, hoop
    m=Mesh()
    # A broken corner interrupts the three stepped bands.
    def silhouette(w,h,cutaway):
        return [(-w+.012,-h), (w-.012,-h),(w,-h+.012),(w,h-cutaway),
                (w-.014,h-cutaway*.68),(w-cutaway*.66,h-.012),(w-cutaway,h),
                (-w+.016,h),(-w,h-.016),(-w,-h+.012)]
    cut(m,silhouette(.225,.17,.034),.009,'#A75535',.029,'#BA6440')
    cut(m,silhouette(.222,.167,.034),.013,'#E4BD77',.005,'#CCA569')
    cut(m,silhouette(.215,.16,.033),.015,'#174160',.002,'#D9B570')
    cut(m,silhouette(.208,.153,.029),.016,'#EFB871',.001,'#D3A55D')
    cut(m,silhouette(.204,.149,.028),.017,'#FFE7AF',.001,'#FFD695')
    cut(m,oval(0,.014,.144,.11,48),.019,'#2A8273',.003,'#1D5365')
    cut(m,oval(0,.014,.135,.101,48),.020,'#F2AB4F',.002,'#1D5365')
    cut(m,oval(0,.014,.131,.097,48),.022,'#113452',.002,'#966344')
    mark(m,0,(0,.014),.024,.112,color='#FFF1BB')
    for i in range(9):
        y=.108-abs(i-4)*.004
        x=.026*(i-4)
        m.cyl((x,-y,.016),(x,-y,.021),.005,'#B77640',9)
    for x in (-.18,.18):
        for y in (-.128,.128):
            m.cyl((x,y,.016),(x,y,.019),.012,'#183C4B',22)
            hoop(m,.011,.002,.019,n=22,x=x,y=y)
        # Two small indexing tabs to align the tablet in darkness.
        for j in (-1,1):
            m.box((x,j*.014,.018),(.012,.02,.007),'#C47541')
    # Incised guide rules for the archivist on the reverse side.
    m.box((0,0,-.020),(.41,.296,.003),'#F4D496')
    for row in range(5):
        m.box((0,.09-row*.043,-.0218),(.366,.002,.001),'#B98B5C')
    return m


def tumbler():
    """Vertical profile of a thread-wound glass. A quiet meniscus rests at .176 m."""
    from devices import turn
    m=Mesh()
    turn(m,[(0,0,'#2C645F'),(.061,0,'#699995'),(.067,.008,'#D0EFE4'),(.067,.016,'#6A9A94'),
            (.062,.019,'#2C7778'),(.074,.205,'#ACC9B8'),(.075,.208,'#BDEEE4'),
            (.073,.211,'#E9FFF4'),(.069,.210,'#8DBBB7'),(.068,.205,'#326667'),
            (.057,.029,'#377C73'),(0,.025,'#286768')],n=48,wear=.19)
    for i in range(4):
        y=.048+i*.024
        r=.063+.00168*i
        turn(m,[(r,y,'#34756D'),(r+.0027,y+.002,'#AADAD3'),(r+.0029,y+.004,'#C8FCF5'),
                (r,y+.007,'#3D908C')],n=40)
    turn(m,[(0,.174,'#196666'),(.066,.174,'#328485'),(.066,.179,'#A5D8CB'),
            (.061,.176,'#3D9697'),(0,.176,'#54AAAE')],n=48)
    m.p=[(x,z,-y) for x,y,z in m.p]
    return m


def ripples():
    from devices import turn
    m=Mesh()
    for r in (.039,.061):
        turn(m,[(r-.002,.1765,'#296778'),(r+.002,.1765,'#93B6AC'),
                (r+.001,.1786,'#BCD8D0'),(r-.001,.1786,'#799FAD')],n=44)
    m.p=[(x,z,-y) for x,y,z in m.p]
    return m


def build():
    return {'tileface':relief(),'tilebed':mount(),'tumbler':tumbler(),'ripples':ripples(),'request':request()}

if __name__=='__main__':
    for key,m in build().items():
        p=np.asarray(m.p).reshape(-1,3,3)
        N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        if key=='tileface':
            assert np.all(N[:,2]>0)
            assert len(p)<8192
            assert np.allclose(np.linalg.norm(m.normals,axis=1),1)
        print(key, len(p), 'triangles')


