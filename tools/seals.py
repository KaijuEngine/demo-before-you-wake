"""Bronze civic covers. Keep their front relief below the moving joint rail."""
from math import pi
from craft import Mesh
from devices import (mark,turn,hoop,bead,blue,sea,ink,shell,honey,oxide,gold,cos,sin,tau,
                     copper,umber,patina,tone,cut,frame,relief_leaf,finish,wreath,calcify,graver,rxy)

def register(index):
    m=Mesh()
    turn(m,[(0,-.032,ink),(.376,-.032,oxide),(.397,-.011,copper),(.399,.012,gold),
            (.384,.027,patina),(.351,.032,gold),(.332,.025,ink),(.325,.015,blue),(0,.015,blue)],36)
    for j in range(18):
        f=frame(j*tau/18)
        cut(m,[f(p) for p in [(.337,0),(.36,-.026),(.379,0),(.36,.026)]],.034,oxide)
        if j%3==0:
            x,y=f((.36,0))
            bead(m,x,y,.015,.036,copper)
    mark(m,index,(0,0),.024,.30)
    return finish(m)


def closed():
    m=Mesh()
    # Twelve interlocking leaves. A radial ray of daylight glances off
    # the bright edges where the leaves slide over each other.
    turn(m,[(0,-.03,ink),(.72,-.03,ink),(.72,0,sea),(.63,.018,ink),(0,.018,ink)],40)
    for i in range(12):
        f=frame(tau*i/12)
        panel=[(.195,.027),(.539,.169),(.669,.297),(.522,.471),(.424,.402),(.15,.126)]
        cut(m,[f(p) for p in panel],.027,oxide if i%3 else sea,.013,ink)
        graver(m,[f(p) for p in panel[:3]],[.004,.012,.004],.031,copper if i%3 else honey)
        x,y=f((.491,.309))
        bead(m,x,y,.023,.034,gold,6)
    hoop(m,.603,.013,.042,gold,36)
    turn(m,[(0,.02,sea),(.25,.02,oxide),(.242,.062,honey),(.215,.067,blue),(0,.067,blue)],24)
    mark(m,0,(0,0),.072,.18)
    # Struts make the closed mechanism legible from the service path.
    for j in range(6):
        x,y=rxy(j*tau/6,.62)
        m.cyl((x,y,-.048),(0,0,-.048),.027,oxide,6)
    m.cyl((0,0,-.105),(0,0,-.036),.13,copper,12,.18)
    m.cyl((0,0,-.127),(0,0,-.092),.086,patina,8)
    return finish(m)


def door():
    m=Mesh()
    brass='#bf985e'
    # Broad oxidised panels. Long stepped upper rushes recall the
    # swallow's carved wing. The panels meet behind the central register.
    for d in (-1,1):
        for i in range(6):
            x=(i+.5)*.2*d
            m.box((x,0,.015),(.193,3,.05),sea if i%4<2 else oxide)
            for y in (-1.38,-.78,.78,1.38):
                m.box((x,y,.052),(.2,.091,.02),ink)
                bead(m,x,y,.022,.071,gold)
        for y in (-1.438,-.832,.832,1.438):
            m.box((d*.6,y,.068),(1.144,.022,.024),brass)
        for s in (-1,1):
            # Recessed panel with canted edges, pierced with pairs of wings.
            panel=[(.088,.881),(1.051,.881),(1.097,.932),(1.097,1.241),(1.05,1.291),
                   (.136,1.291),(.087,1.235)]
            cut(m,[(d*x,s*y) for x,y in panel],.067,oxide,.034,patina)
            cut(m,[(d*(.59+(x-.59)*.941),s*(1.086+(y-1.086)*.861))
                   for x,y in panel],.072,ink,.009,copper)
            for i in range(4):
                a=(d*(.579-.108*i),s*1.058)
                b=(d*(.969-.023*i),s*(1.223-.086*i))
                relief_leaf(m,a,b,.059,.074,.047,patina if i%2==0 else sea,-.121*s*d,6)
            # Central wing guards in the deep verdigris of the frame.
            for i in range(3):
                a=(.536*d,s*(.075+.058*i))
                b=((1.101-.067*i)*d,s*(.26+.197*i))
                relief_leaf(m,a,b,.081,.055,.05,oxide if i%2 else patina,.084*d*s,6)
        calcify(m,(1.149*d,-1.46),(.107*d,-1.46),.081,.031,19+d)
        calcify(m,(.1*d,-.73),(1.073*d,-.73),.043,.037,25+d)
    for x in (-1.14,-.035,.035,1.14):m.box((x,0,.055),(.038,3,.04),brass)
    turn(m,[(0,.07,sea),(.603,.07,oxide),(.59,.113,sea),(.478,.132,gold),
            (.46,.14,umber),(.438,.121,blue),(0,.121,blue)],48)
    mark(m,2,(0,0),.128,.419)
    wreath(m,(0,0),.586,.135,11)
    # Honeybee feelers and golden enamel wings.
    for s in (-1,1):
        graver(m,[(.043*s,.196),(.072*s,.26),(.159*s,.285)],
               [.009,.008,.005],.135,shell)
        bead(m,.159*s,.285,.012,.14,gold,7)
        graver(m,[(.11*s,.018),(.234*s,.08),(.329*s,.153)],
               [.006,.016,.004],.139,blue)
        graver(m,[(.117*s,-.068),(.186*s,-.089),(.256*s,-.114)],
               [.005,.013,.004],.139,blue)
    # The service side is a braced sliding cover. No handle faces the
    # locked back, to keep the destination and the adjustment side distinct.
    begin=len(m.p)
    for d in (-1,1):
        x=.587*d
        for y in (-1.291,-.326,.326,1.291):
            m.box((x,y,.021),(1.139,.112,.061),oxide)
            m.box((x,y-.027,.062),(1.102,.019,.029),copper)
            for k in range(4):
                bead(m,x+d*(k-1.5)*.29,y+.016,.023,.059,gold,6)
        for y in (-.791,.791):
            sign=1 if y>0 else -1
            plate=[(.125,.427),(.242,.427),(1.09,1.125),
                   (1.09,1.212),(.956,1.212),(.125,.535)]
            cut(m,[(u*d,v*sign) for u,v in plate],.048,sea,.047,oxide)
            for j in range(3):
                t=j/2
                bead(m,(.213+.761*t)*d,(.516+.619*t)*sign,.034,.057,copper,7)
        for x in (.091*d,1.108*d):
            m.box((x,0,.063),(.071,2.903,.037),patina)
            m.box((x,0,.087),(.015,2.92,.014),gold)
        calcify(m,(d*.116,-1.28),(d*1.098,-1.28),.071,.019,58+d)
    turn(m,[(0,.086,ink),(.283,.086,sea),(.254,.125,gold),
            (.231,.134,copper),(.211,.126,oxide),(0,.126,ink)],32)
    for j in range(5):
        a=j*tau/5
        relief_leaf(m,rxy(a,.055),rxy(a+.65,.19),.041,.131,.032,
                    patina,.174,5)
    bead(m,0,0,.061,.133,copper)
    m.p[begin:]=[(-x,y,-z) for x,y,z in m.p[begin:]]
    return finish(m)


def build():
    models={key:register(index) for index,key in enumerate(('swift','aries','bee'))}
    models['seal']=closed()
    models['doorleaf']=door()
    m=models['froth']=Mesh()
    for i in range(7):
        hoop(m,.18+.15*i,.009,.013,'#a1ded0',40)
    m=models['drop']=Mesh()
    m.ball((0,0,0),(.043,.14,.043),'#cbfffc',8)
    return models

