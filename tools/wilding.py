"""Vegetation study for the sanctuary.

Metres, Y up, +Z toward the visitor. All roots and climbing stems originate
on the placement surface. Every plant has an independent pivot in Stage.
Use Myrtle for these opaque, two-sided leaves. Random seeds affect one
species only. Preserve the mesh keys when revising an established garden.
"""
from math import cos, sin, tau, pi, sqrt
from random import Random

from craft import Mesh
from botany import X, Y, Z, V, bough, feather, mix, tint, rgb, panel, spoke

GOLDEN = pi * (3 - sqrt(5))
SHADOW = rgb('253627')
LITTER = rgb('786042')
REED = rgb('647934')


def stroke(m, points, widths, across, foot, tip):
    """An opaque curling blade or stem, with a fine point at the end."""
    for j, (p, w) in enumerate(zip(points, widths, strict=True)):
        f = j / (len(points) - 1)
        c = mix(foot, tip, f)
        if w == 0:
            m.triv(last[0][0], last[1][0], p, last[0][1], last[1][1], c)
        else:
            ribbon = ((p - across*w, c), (p + across*w, c))
            if j:
                panel(m, last[0], last[1], ribbon[1], ribbon[0])
            last = ribbon


def lance(m, p, length, across, keel, body, edge):
    """A single long leaf with an open, pointed keel."""
    knee = p + length*.46 + keel
    end = p + length
    m.triv(p, knee - across, end, body*.61, body, edge)
    m.triv(p, end, knee + across, body*.61, edge, mix(body, edge, .43))


def turf(m, rng, pos, rx, rz, h, c):
    """A rooted cushion tapering to a ragged edge, visible below the blades."""
    U = rng.uniform
    n = 7
    center = pos + Y*h
    for j in (0,2):
        row = []
        for i in range(n):
            t = tau*(i + j*.32 + U(-.17,.17))/n
            r = U(.78, 1.15) * (1 - j*.18)
            p = pos + V(rx*r*cos(t), h*(U(.45,1.04) if j else -.24), -rz*r*sin(t))
            row.append((p, tint(c, U(.72,1.24)*(.47+.24*j))))
        for i in range(n):
            if j:
                panel(m, prev[i-1], prev[i], row[i], row[i-1])
            if j == 2:
                m.triv(center, row[i-1][0], row[i][0], c, row[i-1][1], row[i][1])
        prev = row


def awn(m, rng, base, d, h, gold):
    """Curved barley stem and two ranks of seeds with long golden bristles."""
    u = Y.cross(d)
    v = (Y + d*.29)*h
    a = base + v*.61 - d*.051
    b = base + v*.91
    end = b + v*.14 + d*.054
    stroke(m, (base,a,b,end), (.005,.004,.003,.001), u, REED, gold)
    stroke(m, (base,a,b,end), (.004,.003,.002,.001), d, REED, gold)
    for j in range(7):
        t = j/7
        p = mix(b, end, t)
        turn = (1 - 2*(j%2))*(.82-.27*t)
        v = u*turn + d*.41
        width = (1.25-t*.59)*.011
        peak = p + v*.023 + Y*.032
        tip = peak + v*.021 + Y*rng.uniform(.029,.073)
        m.triv(p, peak-v*width, peak+v*width, LITTER, gold*.87, gold)
        m.triv(peak, peak+v*width*.4, tip, gold*.92, gold, tint(gold,1.16))


def meadow(seed, wet=False):
    """Meander of tall sedge or dry foxtail grass tracing a paving joint."""
    rng = Random(seed)
    U = rng.uniform
    m = Mesh()
    foot = rgb('163628') if wet else rgb('49472a')
    palette = (('346739','588433','457637','65943c','709541') if wet else
               ('597334','81893a','777833','8c853f','928635','648434'))
    sun = rgb('cce36b') if wet else rgb('edc66d')
    for i in range(7):
        t = (i-3)/3
        p = V(.92*t,0,U(-.12,.12)+.095*cos(4*t))
        k = U(.71,1.08)*(1-.51*t*t)
        turf(m,rng,p,.28,.23*k,.102*k,mix(foot,REED,.35))
        for j in range(23):
            a = GOLDEN*j+U(-.29,.29)
            d = spoke(a)
            u = Y.cross(d)
            r = U(.08,.67)
            base = p + d*(.31*r) - Y*.012
            blade = rgb(rng.choice(palette))*U(.78,1.21)
            h = U(.29,.74)*k*(1.42 if wet else 1.0)*(1.14-r*.68)
            w = U(.012,.026)*(1.13 if wet else .85)
            lean = U(.8,1.32)*(.07+r*.46)
            wind = X*U(.024,.123) + d*lean
            bend = U(.12,.79)*r
            tip = mix(blade, sun, U(.36,.97))
            root = mix(blade,foot,.76)
            # The upright centre blades catch sun, the longer outside leaves
            # turn down under the weight of water. No camera-facing cards.
            q = base + Y*(h*.47) + wind*.12
            middle = base + Y*(h*.82) + wind*.59
            end = base + Y*(h*(1.13-bend)) + wind
            if j%4==2 or h<.185:
                # Small outer leaves use one bend at the shoulder.
                mid = mix(q,middle,.52)
                panel(m,(base-u*w,root),(base+u*w,root),(mid+u*w*.87,blade),(mid-u*w*.87,blade))
                m.triv(mid-u*w*.87,mid+u*w*.87,end,blade,blade,tip)
                continue
            panel(m,(base-u*w,root),(base+u*w,root),(q+u*w,blade),(q-u*w,blade))
            panel(m,(q-u*w,blade),(q+u*w,blade),(middle+u*w*.66,blade),(middle-u*w*.66,tip))
            m.triv(middle-u*w*.66,middle+u*w*.66,end,tip,blade,tip)
        if i in (1,2,4,5):
            for j in range(2):
                awn(m,rng,p + X*(.085*j),spoke(GOLDEN*(i+j)),U(.65,.95)*k,
                    rgb('deba62') if not wet else rgb('c5b67d'))
    return feather(m,.87,.16)


def lavender(seed=229):
    """French lavender, silver needles, purple whorls, paired upright flags."""
    rng = Random(seed)
    U = rng.uniform
    m = Mesh()
    tint0 = rgb('52705a')
    tint1 = rgb('a3b28b')
    turf(m,rng,V(0,0,0),.35,.31,.18,rgb('3f563a'))
    for i in range(27):
        d = spoke(i*GOLDEN)
        u = Y.cross(d)
        radius = sqrt((i+.2)/27)
        p = d*(.23*radius)
        h = (.84-radius*.37)*U(.88,1.17)
        leaning = d*(.09+.19*radius) + X*.04
        a = p + Y*(h*.48) + leaning*.29
        b = p + Y*(h*.87) + leaning*.84
        end = p + Y*h + leaning
        stroke(m,(p,a,b,end),(.008,.005,.003,.002),u,LITTER,tint1)
        for j in range(7):
            f = U(.18,.55)
            source = mix(p,a,f*2) if f<.5 else mix(a,b,2*f-1)
            axis = spoke(j*GOLDEN+i)
            lance(m,source,Y*U(.1,.24)+axis*.114,Y.cross(axis)*.018,
                  Y*.057,tint0,tint1*U(.78,1.12))
        if i%3 == 2:
            continue
        purple = rgb(rng.choice(['7a509c','493281','5a4093','7c50af','6750ac']))
        petal = rgb(rng.choice(['e1bdea','d291ff','be9ffa']))
        for j in range(4):
            f = j*.245
            center = mix(b,end,f)
            for k in range(3):
                along = spoke(tau*k/3 + j*1.03 + i)
                w = Y.cross(along)*(.021-.0018*j)
                pt = center + along*.02
                tip = center + along*.035 + Y*.039
                m.triv(center-Y*.017,pt-w,pt+w,purple*.67,purple,purple)
                m.triv(pt-w,tip,pt+w,purple,petal,purple)
        for k in (-1,1):
            axis = u*k
            lance(m,end-Y*.018,Y*.064+axis*.028,d*.011,axis*.015,purple,petal)
    return feather(m,.73,.16)


def fern(seed=609):
    """Glaucous fern rosette. Paired, tapered pinnae emerge from each rib."""
    m = Mesh()
    rng = Random(seed)
    U = rng.uniform
    turf(m,rng,V(0,0,0),.2,.18,.11,rgb('315331'))
    for i in range(15):
        d = spoke(GOLDEN*i)
        u = Y.cross(d)
        k = i/14
        height = U(.62,1.26)*(1-.52*k)
        length = U(.82,1.14)*(.37+.63*k)
        def stem(t):
            return d*(length*t**1.52) + Y*(height*(1.92*t-(1+k*.55)*t*t))
        points = [stem(j/7) for j in range(8)]
        stroke(m,points,[.008*(1-.88*j/7) for j in range(8)],u,SHADOW,rgb('b2b257'))
        green = mix(rgb('186240'),rgb('749539'),U(.13,.73))
        light = mix(rgb('7db460'),rgb('b9cf71'),U(0,.61))
        for j in range(11):
            t = .16+j*.074
            a = stem(t)
            w = .135*sin(pi*t)**.82
            for side in (-1,1):
                offset = u*(side*w)
                tip = d*.083 + offset - Y*.018
                rise = mix(green,light,t*.63)
                lance(m,a,tip,d*(w*.22),Y*.042,green*.8,rise)
                if 1<j<9:
                    foot = a+offset*.43+d*.036
                    m.triv(foot-d*.019,foot+d*.019,foot+offset*.35+Y*.034,green,rise,light)
    return feather(m,.85,.18)



def fan(m, p, shape, middle, tip, tint0):
    """Differently lit upper and lower lobes meet along a central vein."""
    for j in range(len(shape)):
        a, ca = shape[j-1]
        b, cb = shape[j]
        m.triv(p, a, b, middle, mix(tint0,tip,ca), mix(tint0,tip,cb))


def scallop(m, rng, p, outer, size, body, w, dense=False):
    """Juvenile ivy. The tip turns away from the wall to drain after rain."""
    d = (outer*.52 - Y*.89 + w*rng.uniform(-.42,.42)).unit()
    u = w*size
    axis = d*size
    lift = outer*size
    olive = mix(body,rgb('bace65'),rng.uniform(.14,.51))
    foot = body*.71
    shape = [(p,0.0),
             (p-u*.29-axis*.067-lift*.053,.21),
             (p-u*.48+axis*.285-lift*.039,.45)]
    if dense:
        shape += [(p-u*.27+axis*.34,.14),
                  (p-u*.394+axis*.64-lift*.043,.68),
                  (p-u*.174+axis*.566,.39)]
    shape += [(p+axis*.966-lift*.13,.85)]
    if dense:
        shape += [(p+u*.143+axis*.567,.44),
                  (p+u*.38+axis*.66-lift*.04,.73),
                  (p+u*.297+axis*.35,.32)]
    shape += [(p+u*.438+axis*.286-lift*.023,.54),
              (p+u*.28-axis*.09-lift*.074,.15)]
    middle = p + axis*.32 + lift*.117
    fan(m,middle,shape,mix(body,olive,.39),olive,foot)
    if dense:
        # Pale vein, near the camera. Keep it part of the folded lamina.
        m.triv(p+lift*.001, middle+lift*.004-u*.023, middle+lift*.004+u*.023,
               body,olive,olive)
        m.triv(middle+lift*.004-u*.023,p+axis*.966-lift*.13,middle+lift*.004+u*.023,
               olive,olive*.83,olive)


def ivypaint(rng, sun):
    deep = rng.choice(['11392b','214b32','1c4938','265436','235032'])
    light = rng.choice(['5f8538','698632','649249','809338','8a953b'])
    return mix(rgb(deep),rgb(light),sun*rng.uniform(.7,1.0))


def hedera(seed=7, long=False):
    """Branches spread along the coping before cascading out over the edge."""
    m = Mesh()
    rng = Random(seed)
    U = rng.uniform
    count = 5 if long else 8
    stolon = []
    for i in range(count):
        a = i/(count-1)
        side = 1 if i%2 else -1
        x = (2*a-1)*(.42 if long else 1.02)
        drop = (3.46 if long else 2.38)*U(.67,1.16)
        drop *= 1-.66*abs(1.52*a-.4)
        phase = U(0,tau)
        freq = U(4,12)
        start = X*(x*.85)-Z*U(.21,.37)
        stolon.append(start)
        def position(t):
            bow = (.26 + .061*cos(t*3.7+phase)) * (1-.58*t)
            return V(x + side*(.2*t+.08*sin(freq*t+phase)),
                     .069*cos(t*3.4)-t*drop,
                     bow+U(-.041,.041))
        n = 13 if long else 9
        path = [start, V(x*.89,.057,-.091)]
        path += [position(j/n) for j in range(n+1)]
        stem = mix(rgb('754c2c'),rgb('5b6434'),U(0,1))
        # A tapered cylindrical root takes a rounded bend over the lip.
        if i%5==1:
            bough(m,rng,path,[.018*(1-.92*j/(n+2)) for j in range(n+3)],stem,3,.08,False)
        else:
            stroke(m,path,[.012*(1-.79*j/(n+2)) for j in range(n+3)],X,stem,rgb('82914b'))
        # The sharp tips turn bronze. Paired shoots at the shoulder shade
        # the lower ranks, which emerge alone from alternate nodes.
        for j,p in enumerate(path[1:]):
            t = j/(n+1)
            sun = .95-t*.56+U(-.12,.15)
            signs = (1,-1) if not long and (j<5 or j==6) else (side*(1-2*(j%2)),)
            for s in signs:
                d = (X*(s*U(.29,1.65))+Z).unit()
                size = U(.185,.328)*(1-.59*t) * (.79 if long else 1)
                q = p + d*(size*.42) + Y*(size*U(-.095,.37))
                body = ivypaint(rng,sun)
                m.triv(p-Y*.006,p+Y*.006,q,stem,body,body)
                scallop(m,rng,q,d,size,body,Y.cross(d),j%5==2)
                if j in (1,3) and not long:
                    u = Y.cross(d)
                    r = p + u*(size*.49*s) - Y*U(.05,.14)
                    m.triv(p-u*.005,p+u*.005,r,stem,body,body)
                    scallop(m,rng,r,d,size*.91,body*.69,u)
        # Bare weathered tendrils among the leaves.
        if long or i%3==0:
            a0 = path[n//2]
            end = a0-Y*U(.65,1.64)
            small = [mix(a0,end,j/12)+X*(.09*sin(j*.73))*side for j in range(13)]
            stroke(m,small,[.0053*(1-j/12) for j in range(13)],X,stem,rgb('ad8354'))
    # The parent runner links every root on the lip, including at a corner.
    stroke(m,stolon,[.018]*len(stolon),Z,rgb('996845'),LITTER)
    return feather(m,.76,.26)


def rooted(seed=871,post=False):
    """Ivy climbing ashlar or following the exact entasis of a Tuscan column."""
    m = Mesh()
    rng = Random(seed)
    U = rng.uniform
    for i in range(5):
        h = (4.4 if post else 3.4)*U(.5,.98)
        if i==0:
            h = 4.44 if post else 3.74
        x = (i-2)*.52
        side = -1 if i%2 else 1
        phase = U(-.35,.36)
        def path(t):
            y = t*h
            if post:
                # Clear the square base and torus while establishing roots.
                a = phase+i*.88+t*(5.1+phase*2.6)+.22*sin(t*12+phase)
                normal = spoke(a)
                r = .374-y*.014+max(0,.6-y)*.48
                p = normal*r+Y*y
                return p,normal
            return V(x*t+.19*sin(t*7+phase)+.095*cos(t*12+i),
                     y,.062+.026*sin(t*8.9+i)), Z
        points = [path(j/16)[0] for j in range(17)]
        bough(m,rng,points,[.019*(1-.051*j) for j in range(17)],
              rgb('664934'),3,.12,False)
        for j in range(21):
            f = j/21
            segment = int(f*16)
            p = mix(points[segment],points[segment+1],f*16-segment)
            n = path(f)[1]
            w = Y.cross(n)
            u = i+j
            for sign in ((1,-1) if j%3!=1 else (side,)):
                direction = (n+w*(sign*U(.21,.94))).unit()
                size=U(.162,.289)*(1-.54*f*f)
                q = p+direction*.061+w*(U(.02,.13)*sign)
                body = ivypaint(rng,U(.12,.53)+.42*f)
                m.triv(p-Y*.008,p+Y*.008,q,SHADOW,SHADOW,body)
                scallop(m,rng,q,direction,size,body,Y.cross(direction),u%7==0)
    return feather(m,.82,.21)


def anemone(seed=122):
    """A patch of spring anemones, low to the stone with wind-drawn stems."""
    m = Mesh()
    rng = Random(seed)
    U = rng.uniform
    turf(m,rng,V(0,0,0),.25,.23,.062,rgb('618044'))
    for i in range(8):
        d=spoke(i*GOLDEN)
        p=d*U(.061,.33)
        h=U(.24,.51)
        bend=V(.067+h*.073,h*.61,U(-.06,.06))
        tip=p+Y*h+X*.11+d*U(-.07,.05)
        bough(m,rng,[p,p+bend,tip],[.005,.004,.003],rgb('739447'),3,.09,False)
        axis=(Y+d*U(.22,1.02)).unit()
        u=axis.cross(Z).unit()
        v=axis.cross(u)
        red=rgb(rng.choice(['c83016','eb4b1f','bc2f1d','e95323','fb7139']))
        dark=rgb('421924')
        for j in range(6):
            a=j*tau/6+.43*i
            radial=u*cos(a)+v*sin(a)
            width=axis.cross(radial)*.036
            outer=tip+radial*U(.059,.073)+axis*U(.016,.041)
            mid=mix(tip,outer,.59)-axis*.013
            edge=mix(red,rgb('ffb55c'),.31)
            m.triv(tip,mid-width,mid+width,dark,red,red)
            panel(m,(mid-width,red),(mid+width,red),(outer+width*.5,edge),(outer-width*.5,edge))
        bough(m,rng,[tip,tip+axis*.017],[.018,.014],dark,7,.07)
        for j in range(7):
            angle=j*tau/7+i
            radial=u*cos(angle)+v*sin(angle)
            q=tip+axis*.015+radial*.019
            w=axis.cross(radial)*.004
            m.triv(q-w,q+w,q+axis*.009,rgb('d29526'),rgb('ffbc50'),rgb('fff2a4'))
        for j in range(10):
            along=spoke(GOLDEN*j+i)
            turn=Y.cross(along)
            p0=p+Y*.03
            lance(m,p0,along*.154+Y*U(.061,.204),turn*.033,Y*.064,REED,rgb('91ac54'))
    return feather(m,.84,.32)



def thyme(seed=940):
    """Low silver thyme follows a damp stone seam. Tiny warm flecks catch light."""
    m = Mesh()
    rng = Random(seed)
    U = rng.uniform
    for i in range(5):
        k = .68+.32*sin(i*1.5)
        p = X*((i-2)*.319) + Z*U(-.11,.11)
        turf(m,rng,p,.296,.205*k,.061*k,rgb('44562d'))
        for j in range(13):
            d = spoke(GOLDEN*j)
            u = Y.cross(d)
            h = k*U(.061,.157)
            a = p + d*U(0,.205)
            v = a+Y*h+d*.113
            body = tint(rgb('647c43'),U(.61,1))
            mint = tint(rgb('abbc6c'),U(.67,1.19))
            lance(m,a,v-a,u*.034,Y*.037,body,mint)
            for sign in (-1,1):
                b = mix(a,v,.49)
                lance(m,b,u*(.079*sign)+Y*.055,d*.023,Y*.027,body,mint)
            if i+j in (6,10):
                petal=rgb('edd7cd')
                for l in range(3):
                    along=spoke(l*tau/3+j)
                    tip=v+Y*.027+along*.029
                    width=Y.cross(along)*.021
                    m.triv(v,tip-width,tip+width,rgb('a77585'),petal,petal)
    return feather(m,.81,.26)


def iris(seed=517):
    """Yellow flags, pale standards and folded falls in the shallows."""
    rng = Random(seed)
    U = rng.uniform
    m=Mesh()
    from capparis import sword,yellow_flag
    green=rgb('38693b')
    jade=rgb('93b247')
    for i in range(8):
        d=spoke(GOLDEN*i)
        u=Y.cross(d)
        p=d*U(.03,.31)-Y*.015
        h=U(.6,.94)
        tip=p+Y*h+d*.139
        for j in range(-3,4):
            length=U(.53,.88)*(1-.05*abs(j))
            v=Y*length+d*(j*.092)+u*U(-.064,.064)
            sword(m,p,v,d,u,green,jade*U(.71,1.06))
        if i%2:
            continue
        bough(m,rng,[p, mix(p,tip,.57)+d*.05,tip],[.011,.008,.007],green,4,.06)
        yellow_flag(m,tip,i)
    return feather(m,.87,.28)


def chamomile(seed=318):
    """Loose white stars beside springs and in silt caught by the stepped seats."""
    rng = Random(seed)
    U = rng.uniform
    m = Mesh()
    stem, glint = rgb('5d7729'),rgb('b2bf73')
    ivory,cream = rgb('fffced'),rgb('ede5ac')
    gold,brown = rgb('ffc530'),rgb('a4541b')
    for i in range(11):
        d=spoke(i*GOLDEN)
        u=Y.cross(d)
        p=d*U(.037,.39)-Y*.006
        h=U(.19,.46)
        tip=p+Y*h+d*U(.08,.18)+X*.043
        bend=mix(p,tip,.56)+d*.039
        stroke(m,(p,bend,tip),(.005,.004,.002),u,stem*.58,glint)
        stroke(m,(p,bend,tip),(.004,.003,.002),d,stem,glint)
        for j in range(4):
            along=spoke(i*.84+j*GOLDEN)
            a=mix(p,bend,U(.04,.92))
            lance(m,a,along*.103+Y*.08,Y.cross(along)*.012,Y*.046,stem,glint)
        n=(Y+d*U(.31,1.08)).unit()
        v=n.cross(u)
        k=U(.81,1.28)
        for j in range(10):
            t=tau*j/10+i
            axis=u*cos(t)+v*sin(t)
            end=tip+axis*(k*.052)+n*U(-.009,.018)
            mid=mix(tip,end,.67)+n*(.007*k)
            w=n.cross(axis)*(.011*k)
            m.triv(tip,mid-w,mid+w,cream,ivory,cream)
            m.triv(mid-w,end,mid+w,ivory,ivory,cream)
            a=tip+axis*(.017*k)+n*.008
            b=tip+(u*cos(t+tau/10)+v*sin(t+tau/10))*(.017*k)+n*.008
            m.triv(a,b,tip+n*(.019*k),brown,gold,gold)
    return feather(m,.78,.31)


def build():
    return dict(sedge=meadow(70,True), barley=meadow(42), oat=meadow(578),
                lavender=lavender(), fern=fern(), flaglily=iris(), anemone=anemone(),
                thyme=thyme(), drape=hedera(), braid=hedera(131,True),
                ivy=rooted(), spiral=rooted(3,True), chamomile=chamomile())


def plant(add, group):
    """Editable drifts with a pivot at the stone seam, wall contact or root.

    Every row is (key, x, y, z, yaw, scale). An anisotropic scale changes
    spread or drop without moving the root. The red anemones grow outside
    the bath, leaving the opening flower as a single clear point of red.
    """
    names = dict(chamomile='Chamomile', sedge='Sea rush', flaglily='Yellow flag', ivy='Climbing ivy',
                 drape='Atlantic ivy', braid='Pendant roots', spiral='Bound shaft',
                 fern='Maidenhair', lavender='Wild lavender', anemone='Windflower',
                 thyme='Silver thyme', oat='Wild oat', barley='Wall barley')

    def garden(title, rows):
        group('Garden   /   '+title)
        for key,x,y,z,yaw,scale in rows:
            add(key,names[key],(x,y,z),yaw,scale,'foliage')

    # Ankle-deep. A low patch beside the pool lip leaves the landing area
    # for the flower open. The broad clusters form a frame around the split.
    garden('Cold spring',[
        ('sedge',-4.51,-.008,8.45,-16,(1.26,1.12,1.34)),
        ('flaglily',-3.82,-.008,8.51,31,1.03),
        ('fern',-5.25,0,8.25,47,1.23),
        ('sedge',-2.62,-.008,8.06,23,(.78,.77,.97)),
        ('flaglily',-2.19,-.008,7.91,118,.66),
        ('sedge',-1.66,-.008,7.2,86,(.54,.45,.43)),
        ('sedge',4.13,-.008,8.37,-10,(1.37,.99,1.1)),
        ('flaglily',3.42,-.008,8.37,124,.91),
        ('fern',5.72,-.008,8.2,136,1.12),
        ('sedge',6.61,-.008,9.52,77,(1.32,1.48,1.31)),
        ('sedge',-6.74,-.008,12,108,(1.74,1.41,1.21)),
        ('flaglily',-6.48,-.008,11.21,64,1.37),
        ('fern',-6.56,-.008,16.27,165,1.48),
        ('fern',5.97,-.008,16.48,1,1.31),
        ('sedge',4.72,-.008,16.46,0,1.31),
        ('sedge',-4.38,-.008,16.53,171,(1.48,1.2,1.02)),
        ('flaglily',-3.26,-.007,16.27,114,.79),
        ('sedge',-6.83,-.009,14.23,92,(1.41,.92,.72)),
        ('chamomile',-5.69,-.005,15.92,78,(1.49,1.26,1.24)),
        ('chamomile',-5.17,-.007,15.97,152,.83),
        ('sedge',6.76,-.009,15.46,63,(.97,1.3,.88)),
        ('chamomile',6.09,-.007,15.74,146,1.1),
        ('flaglily',4.81,-.006,16,63,.87),
        ('chamomile',3.63,-.007,16.41,118,.91),
        ('ivy',-5.55,0,17.08,180,(1.5,1.26,1.4)),
        ('ivy',7.09,0,13.28,-90,(1.41,1.14,1.23)),
        ('braid',-7.06,4.93,12.28,90,(1.5,.86,.83)),
        ('drape',6.11,4.97,17.1,180,1.47),
        ('drape',-3.96,5.02,7.83,-4,(1.32,.92,.76)),
        ('braid',3.56,5.01,7.83,8,(1.36,.81,.68)),
        ('drape',5.17,5.04,7.79,1,(1.19,.62,.67)),
        ('spiral',-3.25,0,7.5,44,(1,.65,1)),
    ])

    garden('Olive and wheel',[
        ('drape',3.22,5,7.17,180,(1.42,.91,.93)),
        ('braid',-2.94,4.99,7.16,183,(1.26,.63,.93)),
        ('barley',-3.67,0,5.84,6,(1.01,.97,.82)),
        ('thyme',-2.02,0,5.75,21,.81),
        ('lavender',-4.54,0,5.83,19,.93),
        ('oat',-5.81,0,4.81,44,1.31),
        ('barley',-6.39,0,3.12,75,1.12),
        ('anemone',-5.04,0,2.98,76,.92),
        ('lavender',-5.05,0,3.42,80,1.24),
        ('lavender',-5.47,0,3.01,166,.87),
        ('thyme',-5.91,0,2.44,164,1.05),
        ('thyme',-3.56,0,3.92,-18,.79),
        ('spiral',-7.5,0,0,155,1),
        ('drape',-7.00,5.49,3.47,90,1.5),
        ('braid',-7.0,5.52,-1.28,90,1.26),
        ('drape',7.02,5.46,4.65,-90,(1.29,1.12,1)),
        ('braid',7.02,5.47,3.55,-90,(.93,.87,.7)),
        ('spiral',7.50,0,5,-72,1),
        ('barley',6.74,0,5.53,14,1.09),
        ('oat',6.71,0,3.93,73,1.14),
        ('lavender',5.75,0,4.83,35,1.27),
        ('lavender',5.97,0,4.31,69,.94),
        ('thyme',5.42,0,3.09,29,1.27),
        ('barley',4.58,0,2.83,58,(.79,.93,.82)),
        ('thyme',3.83,0,3.26,0,.74),
        ('thyme',1.29,0,3.27,7,.54),
        ('oat',1.23,0,2.42,-52,(.56,.52,.67)),
        ('chamomile',-4.39,0,4.62,8,.88),
        ('thyme',-4.62,0,4.08,24,.64),
        ('chamomile',5.27,0,3.85,65,1.13),
        ('sedge',6.74,0,1.43,1,(.83,.89,.83)),
        ('fern',4.38,0,-1.57,15,.62),
        ('drape',3.89,4.91,-2.08,1,(.84,1.16,.64)),
        ('braid',7.13,4.91,-2.14,0,(1,.84,.79)),
        ('ivy',3.53,0,-2.07,0,(.49,1.21,.82)),
        ('oat',3.46,0,-1.57,12,.84),
        ('thyme',3.44,0,-.94,151,.65),
        ('barley',2.93,0,-4.05,72,1.03),
        ('lavender',2.26,0,-4.7,0,1.1),
        ('thyme',1.88,0,-5.36,174,.72),
        ('oat',-2.67,0,-5.59,6,(.91,.82,1.2)),
        ('lavender',-2.18,0,-5.01,26,.91),
        ('barley',-5.4,0,-4.57,14,1.51),
        ('thyme',-5.6,0,-.41,5,.57),
        ('oat',-6.34,0,-.63,57,.79),
        ('lavender',-6.23,0,-.25,-36,1.07),
        ('drape',5.84,4.91,-2.77,180,(1.46,1.5,.95)),
        ('oat',5.56,0,-4.97,-49,1.26),
    ])

    # Keep the return course, the plate rims and the arc of the weight bare.
    garden('Shaft garden',[
        ('braid',-16.96,10.45,-1.08,90,1.14),
        ('drape',-16.94,10.48,-7.18,90,(1.47,1.41,.96)),
        ('spiral',-17.45,5,0,46,1),
        ('drape',-14.11,9.93,2.39,180,(1.54,1.02,.82)),
        ('oat',-15.94,5,2.13,171,(1.42,.79,.75)),
        ('chamomile',-14.72,5,2.04,89,1.03),
        ('thyme',-13.86,5,2.19,177,.93),
        ('anemone',-16.84,5,1.83,144,.89),
        ('thyme',-11.65,5,2.12,4,.65),
        ('chamomile',-8.04,5,1.62,83,1.21),
        ('thyme',-8.14,5,1.04,64,.93),
        ('chamomile',-8.07,5,-5.82,87,1.06),
        ('ivy',-8.47,5,2.33,180,(.82,1.32,1)),
        ('barley',-16.52,5,-.25,67,.95),
        ('thyme',-14.68,5,-2.01,4,.59),
        ('barley',-16.68,5,-4.31,79,1.16),
        ('anemone',-16.28,5,-5.12,44,1.05),
        ('lavender',-16.51,5,-5.63,32,1.32),
        ('oat',-16.92,5,-6.91,96,(1.01,.82,.84)),
        ('thyme',-13.23,5,-6.02,5,.57),
        ('oat',-8.02,5,-3.27,75,(1.12,.81,.81)),
        ('lavender',-8.18,5,-2.43,71,.9),
        ('thyme',-7.95,5,-6.45,84,.87),
        ('thyme',-14.96,5,-7.63,13,.74),
        ('barley',-13.14,5,-11.92,0,1.08),
        ('oat',-8.08,5,-11.95,0,(.65,.81,.84)),
        ('drape',-7.39,4.99,-4.4,90,1.43),
        ('braid',-7.47,4.97,.26,90,(1.32,1.19,1)),
        ('drape',-10,4.95,2.48,0,(1.9,1.4,1)),
    ])

    garden('Pine breach',[
        ('braid',-22.38,9.77,-24.51,0,(1.84,.81,1.24)),
        ('drape',-20.13,9.73,-24.49,1,(1.42,1.18,.96)),
        ('ivy',-20.01,6.63,-24.52,0,(1.1,.74,1.07)),
        ('barley',-18.81,9.75,-24.92,4,(1.41,1.2,1.2)),
        ('braid',-18.44,9.73,-24.47,-1,(1.72,1.06,.92)),
        ('thyme',-18.04,9.76,-24.61,-3,1.1),
        ('barley',-15.52,9.76,-24.91,171,.84),
        ('drape',-14.78,9.74,-24.52,0,(1.65,1.46,.86)),
        ('braid',-13.08,9.76,-24.48,0,(1.74,1.23,.92)),
        ('drape',-7.24,10.59,-24.49,2,(1.04,.94,.82)),
        ('braid',-7.67,10.59,-24.45,-2,(1.19,1.27,.86)),
        ('drape',-4.38,10.58,-24.48,0,(1.09,.82,.75)),
        ('braid',-2.81,10.27,-24.57,0,(1.11,.83,.77)),
        ('drape',-.63,13.2,-24.52,0,(.88,.76,.93)),
        ('thyme',-.86,13.23,-24.74,3,.65),
        ('oat',5.32,9.74,-25,9,1.15),
        ('drape',6.13,9.73,-24.49,0,(1.17,1.09,1.25)),
        ('braid',6.53,9.78,-24.56,1,(1.23,1.47,1.22)),
        ('drape',14.81,9.75,-24.5,1,(1.51,1.14,1.15)),
        ('oat',-11.94,5,-23.86,76,(1.08,1.12,.82)),
        ('lavender',-11.71,5,-23.37,25,1.33),
        ('barley',-8.12,5,-23.64,83,(1.16,.95,.81)),
        ('anemone',-8.48,5,-23.71,26,.85),
        ('drape',-12.32,9.75,-25.53,180,(1.23,.94,.85)),
        ('barley',-11.95,5,-29.71,98,(1.64,1.4,1)),
        ('lavender',-11.23,5,-30.43,46,1.26),
        ('oat',-9.24,5,-32.05,9,(1.23,1.35,.94)),
        ('braid',-6.37,8.43,-31.61,-90,(1.18,.87,.93)),
        ('drape',-2.83,6.68,-28.5,-90,(.83,.79,.82)),
        ('braid',.7,5.01,-31.44,-90,(1.14,.59,.87)),
        ('thyme',-5.86,4.1,-31.28,90,(.76,1.26,.53)),
        ('fern',-7.88,5,-31.11,172,.69),
    ])

    # Nothing grows in the technician's light cone. Side roots indicate where
    # the plaster gives way to moist rock, leaving the swallow reveal legible.
    garden('A cool place',[
        ('ivy',5.73,0,-36.55,0,(1.17,1.24,.84)),
        ('braid',6.89,4.99,-36.54,0,(1.31,.86,.8)),
        ('fern',4.98,0,-35.31,35,1.23),
        ('fern',4.08,0,-34.31,-91,1.06),
        ('drape',15.88,4.97,-36.56,0,(1.47,1.26,.94)),
        ('fern',15.95,0,-35.83,149,1.49),
        ('fern',16.19,0,-29.97,81,.88),
        ('sedge',16.41,0,-28.63,-80,(1.34,.82,1.04)),
        ('ivy',15.74,0,-22.97,180,(1.54,1.27,1)),
        ('drape',5.79,4.94,-22.97,180,(1.24,.75,1.21)),
        ('fern',4.76,0,-23.48,-28,.85),
        ('spiral',7.4,0,-25,99,1),
        ('fern',7.12,0,-25.37,14,.93),
        ('drape',6.35,4.97,-22.23,0,1.32),
        ('braid',13.66,4.94,-22.22,0,(1.6,1.2,.92)),
    ])

    # Raked treads follow the setting-out radius of the tribune, in metres.
    # Front, rear and outside seam plants stay clear of the water courses.
    def tread(key, row, angle, scale):
        t = angle*tau/360
        r = 8.32+.924*row
        return (key,12.5+r*sin(t),.506+.42*row,-12.5+r*cos(t),angle,scale)

    garden('Morning terraces',[
        tread('thyme',0,69,(1.32,1.21,.71)),
        tread('chamomile',0,74,.92),
        tread('barley',1,78,(1.33,.84,.81)),
        tread('thyme',1,85,(1.14,.74,.86)),
        tread('oat',0,100,(1.03,.88,.71)),
        tread('anemone',0,95,1.09),
        tread('thyme',0,107,.84),
        tread('chamomile',1,119,.94),
        tread('lavender',1,123,1.13),
        ('braid',7.07,2.96,-8.82,180,(.67,.42,.82)),
        ('drape',18.04,2.96,-8.8,180,(.56,.44,.67)),
        ('barley',5.93,0,-21.53,7,1.48),
        ('lavender',7.38,0,-21.71,-47,1.37),
        ('thyme',13.28,0,-21.87,14,.94),
        ('oat',17.48,0,-21.86,-8,1.51),
        ('barley',21.38,0,-18.61,99,(1.49,1.54,1.1)),
        ('oat',21.43,0,-14.91,87,(1.64,1.09,1)),
        ('lavender',21.83,0,-12.19,116,1.41),
        ('barley',21.37,0,-9.91,84,(1.76,1.29,1.4)),
        ('anemone',21.19,0,-8.96,49,1.32),
        ('oat',20.88,0,-6.57,21,1.24),
        ('barley',18.87,0,-3.37,6,1.43),
        ('lavender',17.38,0,-3.61,26,1.02),
        ('oat',8.27,0,-3,4,(1.26,1.23,1)),
        ('drape',9.6,-.13,-2.33,0,(1.4,.93,.93)),
        ('drape',20.93,-.11,-2.35,0,(1.53,.86,.87)),
        ('thyme',8.99,0,-9.06,56,.73),
        ('thyme',17.99,0,-7.97,174,.64),
    ])
    garden('The quiet sill',[
        ('barley',-35.94,0,-2.88,37,1.28),
        ('lavender',-35.48,0,-3.36,-25,1.07),
        ('thyme',-34.94,0,-3.41,32,.84),
        ('ivy',-35.6,0,-7.12,0,(1.15,1.26,.92)),
        ('braid',-29.06,4.97,-7.12,0,(1.34,.92,1.03)),
        ('drape',-27.32,5.36,-6.94,0,(1.13,1.02,.89)),
        ('barley',-28.93,5.364,-7.18,176,(.89,.72,.83)),
        ('oat',-28.94,0,-6.43,22,1.14),
        ('thyme',-29.87,0,-6.49,0,1.19),
    ])
