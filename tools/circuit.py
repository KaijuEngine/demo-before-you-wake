from craft import *
def build():
    d={}
    def mesh(k):d[k]=Mesh();return d[k]
    m=mesh('window')
    import ward
    ward.opal(m)
    m=mesh('crest')
    for i in range(6):m.ball((0,0,i*.06),(.115,.076-i*.009,.073),'#9bffff',8)
    m=mesh('shaft')
    for i in range(24):
        def p(r,h,k=0):
            a=(i+k)*pi/12;return r*sin(a),h,r*cos(a)
        for a,b,c,e,col in [(1,-.32,1,.05,'#c8945b'),(1,.05,.81,.05,'#dfcbab'),(.81,.05,.81,-6,'#5f5244'),(.81,-6,.9,-6,'#ad8641'),(.9,-6,.93,-.32,'#a88863')]:
            m.quad(p(a,b),p(a,b,1),p(c,e,1),p(c,e),col)
        if i%4==0:
            for j in range(5):m.cyl(p(.8,-j-1),p(.8,-j-1,1),.03,'#eda854',8)
    m=mesh('bridge')
    for i in range(20):
        m.box((0,-.225,-i*.5-.25),(3.56,.45,.49),('#d8c6aa','#ecddc1','#cbad89')[i%3])
        for x in (-1.68,1.68):
            m.box((x,.03,-i*.5-.25),(.19,.08,.5),'#508481')
            if i%2==0:m.cyl((x,0,-i*.5-.25),(x,.58,-i*.5-.25),.049,'#977348',10)
    for x in (-1.68,1.68):
        m.cyl((x,.58,0),(x,.58,-10),.051,'#c2954c',12)
        m.box((x,-.52,-5),(.29,.29,10),'#765337')
    m.cyl((-2,-.27,0),(2,-.27,0),.31,'#ab7840',24)
    m=mesh('beam')
    m.cyl((0,0,0),(0,0,-6.43),.05,'#fff4ba',16,1.9)
    m=mesh('ceramic')
    for i in range(16):
        m.box(((i-7.5)*.2,0,0),(.196,3,.11),('#a3c7c3','#95aea5','#bdd4c4')[i%3])
        m.box(((i-7.5)*.2,0,.054),(.019,3,.015),'#64817a')
    return d

