from craft import *
def build():
    parts={}
    def part(name):
        parts[name]=Mesh()
        return parts[name]
    m=part('face')
    m.quad((-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),'#ffffff')
    m=part('iris')
    for i in range(48):
        t=i*pi/24;s=t+pi/24
        m.tri((0,0,0),(.7*cos(t),.7*sin(t),0),(.7*cos(s),.7*sin(s),0),'#ffffff')
        m.uv[-3:]=[(.5,.5),(.5+.5*cos(t),.5-.5*sin(t)),(.5+.5*cos(s),.5-.5*sin(s))]
    m=part('sky')
    def sky(i,j):
        a=i*pi/40;t=(j-4)*pi/32
        d=(cos(a)*cos(t),sin(t),sin(a)*cos(t))
        sunset=max(0,-.68*d[0]+.25*d[1]-.69*d[2])
        f=max(d[1],0)**.55
        c=np.array([1.0,.92,.77])*(1-f)+np.array([.13,.52,.82])*f
        c=c+np.array([.58,.33,.11])*sunset**18
        return tuple(185*x for x in d),tuple(c)
    for i in range(80):
        for j in range(20):
            a,b,c,d=sky(i,j),sky(i+1,j),sky(i+1,j+1),sky(i,j+1)
            for v in [(a,b,c),(a,c,d)]:m.triv(*(r[0] for r in v),*(r[1] for r in v))
    for key,L,n in [('aegean',220,72),('bath',5,12)]:
        m=part(key)
        def wave(i,j):
            x=(i/n-.5)*L;z=(j/n-.5)*L;v=sin(.7*i+3*j)*.5+sin(i*1.3+j*7)*.5
            return (x,v*(.13 if n>20 else .01),z),(.085+v*.05,.46+v*.11,.56+v*.10)
        for i in range(n):
            for j in range(n):
                a,b,c,d=wave(i,j),wave(i,j+1),wave(i+1,j+1),wave(i+1,j)
                for v in [(a,b,c),(a,c,d)]:m.triv(*(r[0] for r in v),*(r[1] for r in v))
    for key in ('cascade','jet'):
        m=part(key)
        def point(i,j):
            t=j/24;s=i*pi/16
            r=(.41+.06*sin(i*7+t*6)+.023*cos(i*5+t*7))*(1-.38*t)
            x=r*cos(s);y=r*sin(s)
            if key=='jet':return (x,y-2.08*t*t,3.4*t)
            return (x,6.7*(1-t),y)
        for i in range(32):
            for j in range(24):
                c=(.30+.28*sin(i*3)**4,.72+.15*cos(i*3)**2,.84+.14*cos(i*3)**2)
                m.quad(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),c)
        for i in range(15):
            path=[]
            for j in range(25):
                p=point(i*2+.4,j);path.append(tuple(x*1.08 if k==0 else x for k,x in enumerate(p)))
            m.tube(path,.009,'#f2fffb',4)
    from stone import basin
    parts['basin']=basin()
    return parts
