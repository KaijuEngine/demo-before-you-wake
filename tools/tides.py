"""Geometry for the sanctuary's hydraulic display.
+Y is up, +Z the swallow's forward, and quantities are local metres. The water
surface uses independent normals and UV0, which must survive craft.glb.
"""
import math
from random import Random
from math import pi,tau,sin,cos,sqrt,exp
import numpy as np
from craft import Mesh, rgb

def color(t,a,b):
    t=min(1,max(0,t))
    return tuple(x+(y-x)*t for x,y in zip(rgb(a),rgb(b)))

def field():
    m=Mesh()
    m.preserve_uv=True
    m.normals=[]
    return m

def grid(m,rows,cols,fn,flip=False,wrap=False):
    data=[[fn(j/cols,i/rows) for j in range(cols+1)] for i in range(rows+1)]
    P,UV,C=[np.asarray([[q[j] for q in row] for row in data],float) for j in range(3)]
    u,v=np.gradient(P,axis=1),np.gradient(P,axis=0)
    if wrap:
        u[:,-1]=u[:,0]=(P[:,1]-P[:,-2])*.5
    N=np.cross(u,v) * (-1 if flip else 1)
    norm=np.linalg.norm(N,axis=2,keepdims=True)
    N/=np.maximum(norm,1e-10)
    N[norm[...,0]<1e-10]=[0,1,0]
    i,j=np.mgrid[:rows,:cols]
    order=[0,3,2,2,1,0] if flip else [0,1,2,2,3,0]
    ix=i[...,None]+np.array([0,0,1,1])[order]
    jx=j[...,None]+np.array([0,1,1,0])[order]
    for samples,out in ((P,m.p),(UV,m.uv),(C,m.c),(N,m.normals)):
        out.extend(samples[ix,jx].reshape(-1,samples.shape[-1]).tolist())

def open_sea():
    m=field()
    # Nested spacing, with most of the mesh inside the navigable footprint.
    def axis(u):
        u=2*u-1
        return 51*u+99*u**7
    def sample(u,v):
        x=axis(u)
        z=axis(v)-6
        h=.041*sin(.57*x-.24*z+.8*sin(.06*z))+.052*sin(.34*x+.54*z)+.018*cos(z*1.71-.44*x)
        # Sand and posidonia beds meet at the base of the aqueduct.
        d=math.hypot(.84*x,z+4)
        beach=.89*exp(-((d-15)/8.5)**2)
        # Fine limestone silt shelves briefly reappear around each islet.
        for ax,az,a,b in [(-46,-31,12,9),(-45,11,14,8),(46,-8,13,8),
                         (38,42,12,9),(5,56,15,10),(-25,49,15,13)]:
            coast=math.hypot((x-ax)/a,(z-az)/b)
            if coast<2.0:
                beach=max(beach,.59*exp(-((coast-1.03)/.44)**2))
        wave=sin(.33*x+.21*z+cos(.23*z))*cos(.11*x-.24*z)
        ripples=.26*sin(.18*x-.04*z+1.47*cos(.23*z))+.16*cos(.074*x+.18*z)
        c=color(beach*(.94+.26*wave+ripples),'#062869','#00B6A8')
        c=color((1+wave)*beach*.21,c,'#5DDAB4')
        c=color((d-56)/58,c,'#172F65')
        return (x,h,z),(x+220,z+210),c
    grid(m,106,108,sample,flip=True)
    return m

def pool():
    m=field()
    def sample(u,v):
        x,z=(u-.5)*5,(v-.5)*5
        h=.003*sin(u*tau*3+.3*sin(v*tau))*cos(2*tau*v)+.004*cos((u+v)*tau*2)
        c=color(.36+.18*sin(u*tau*2+2*cos(v*tau))+.24*cos((u+v)*tau),'#005069','#10B2B2')
        return (x,h,z),(x+10,z+10),c
    grid(m,20,20,sample,flip=True)
    return m

def font():
    m=field()
    def sample(u,v):
        r=.003+.956*v
        x,z=cos(u*tau)*r,sin(u*tau)*r
        h=.009*sin(v*24+sin(u*tau*3))*v+.017*exp(-((v-.97)/.02)**2)
        c=color(v*.77+.1*sin(5*u*tau)*v,'#007A72','#0A425A')
        return (x,h,z),(x+8,z+8),c
    grid(m,20,56,sample,wrap=True)
    return m

def race(fall):
    # One coherent body with breaking lamellae at the edges. UV.y increases
    # with time of flight. The opening of either source is deliberately dark.
    m=field()
    rng=Random(3408 if fall else 7065)
    def center(t):
        if fall:
            # Starts at the ragged lip, falling from y=13.16 to 7.43.
            # x,z scale 1.47, Y scale .86 on the authored entity.
            # Pull the crest forward past the split before it starts to fall.
            return (-.29*exp(-t*41)+.092*sin(2.95*t),6.70*(1-t)+.04*exp(-t*33),.032*sin(t*5))
        return (0,-2.06*t*t,3.42*t)
    def point(t,ang,width,vert,lateral=0):
        x,y,z=center(t)
        a=cos(ang)*width
        b=sin(ang)*vert
        if fall:
            angle=1.22*exp(-t*39)
            return (x+a*cos(angle)+lateral,y+a*sin(angle),z+b)
        # Rotate the section into the changing tangent of a gravitational arc.
        slope=1.205*t
        theta=math.atan(slope)
        return (x+a+lateral,y+b*cos(theta),z+b*sin(theta))
    def radius(t,s):
        r=(.352-.116*t**.54) if fall else (.364-.142*t*t)
        offset=(.04*sin(4*s+.74*sin(4*t))+.024*sin(9*s-2.7*t)+.028*cos(3*s+1.7*t)
         +.021*sin(15*s+4.1*t+.6*cos(7*s-10*t))+.012*cos(21*s+18*t))
        return r+offset*(.76+.66*t*t)
    def section(u,t):
        s=u*tau
        r=radius(t,s)
        p=point(t,s,r*1.08,r*(.79 if fall else .87))
        v=(2.04*(sqrt(.2+t)-sqrt(.2)) if fall else t*1.33)
        froth=.13+.17*t+.13*sin(s*7+1.3*sin(t*5))+.11*cos(3*s+4*t)+.055*sin(22*s+11*t)
        c=color(froth,'#006671' if fall else '#00545E','#94DACC')
        return p,(u,v),c
    grid(m,53,50,section,wrap=True)
    for i in range(22 if fall else 19):
        # Torn edges, each tapered where it leaves or rejoins the main sheet.
        arc=i*tau/(22 if fall else 19)+rng.uniform(-.13,.13)
        start=rng.choice([0,0,.12,.24,.38,.56])+rng.uniform(0,.05)
        stop=min(1,start+rng.uniform(.25,.87))
        bow=rng.uniform(.023,.129)
        half=rng.uniform(.058,.29)
        phase=rng.uniform(0,tau)
        strength=rng.uniform(.22,.83)
        def fringe(u,q):
            t=start+(stop-start)*q
            spread=half*(.015+sin(pi*q)**.66)
            ang=arc+.07*sin(6*t+phase)+(u-.5)*spread*2
            r=radius(t,ang)+.007+bow*(sin(q*pi)**.74)+.022*sin(14*t+phase+4*u)
            p=point(t,ang,r*1.12,r*(.76 if fall else .85))
            v=2.04*(sqrt(.2+t)-sqrt(.2)) if fall else t*1.33
            c=color(strength+.12*sin(q*5+phase)+.14*cos(u*4),'#228483','#D0EDE5')
            return p,(2+.999*u,v+phase*.12),c
        grid(m,19,4,fringe)
    return m

def froth():
    m=field()
    rng=Random(5297)
    # Local XY rotated -90 degrees about X in Stage. Leave sparse gaps in
    # the crown. This mesh shares the physical valve state with the jet.
    for j in range(25):
        start=j*tau/25
        ang=rng.uniform(.15,.68)
        a=rng.uniform(.10,.38)
        r=rng.uniform(.19,.59)
        h=rng.uniform(.028,.19)
        shift=rng.random()
        def sheet(u,q):
            s=start+ang*u+.06*sin(tau*u*q)
            radius=a+r*q
            z=.012+sin(q*pi)*h*(.72+.36*sin(9*u+shift))-.032*q
            p=(cos(s)*radius,sin(s)*radius,z)
            c=color(.77-.29*q+.15*sin(14*u),'#2C8D88','#F4FFF8')
            return p,(4+.999*u,q*.58+shift),c
        grid(m,7,5,sheet)
    for j in range(15):
        start=rng.uniform(0,tau)
        span=rng.uniform(.3,1.64)
        base=rng.uniform(.62,1.085)
        phase=rng.uniform(0,1)
        def scallop(u,q):
            angle=start+u*span
            radius=base+sin(angle*4+j)*.032+(.022+.05*q)*sin(u*pi)
            y=.003+.008*cos(angle*13+q)
            return (cos(angle)*radius,sin(angle)*radius,y),(4+.999*u,q*.3+phase),color(.27+q*.3,'#277F7B','#C6F3EB')
        grid(m,1,13,scallop)
    return m

def sunlight():
    # Additive light projection hugs the recessed panels and structural ribs.
    # A wider wash at the source dies out in the shaded back of the bath.
    m=field()
    def pane(x,z,wide,deep,h,strength):
        def corner(u,v):
            X=x+(u-.5)*wide;Z=z+(v-.5)*deep
            return (X,h,Z),(X*.16+.15+Z*.031,Z*.19-.36-X*.052),tuple(strength*t for t in (.86,.91,.79))
        grid(m,1,1,corner)
    for i in range(4):
        for j in range(4):
            x,z=(i-1.5)*1.25,(j-1.5)*1.25
            pane(x,z,.81,.81,-.195,1)
            for s in (-1,1):
                pane(x+s*.565,z,.117,1.248,-.425,.84)
                pane(x,z+s*.565,1.01,.117,-.425,.86)
    return m

def build():
    parts=dict(springpool=pool(),pelagos=open_sea(),weir=race(True),plume=race(False),
               fontwater=font(),spindrift=froth(),sunlace=sunlight())
    for m in parts.values():
        m.normals=np.asarray(m.normals,'f')
        assert np.isfinite(m.normals).all()
    return parts

def plant(add,group):
    group('Fluid surfaces   /   Filtered sunlight')
    add('fontwater','Reservoir in the bronze rim',(-.55,.248,7.3),m='water')
    for x in (-5,0,5):
        for z in (10,15):
            add('sunlace','Caustic tracery',(x,5.32,z),m='caustic')

if __name__=='__main__':
    for name,m in build().items():
        print(name,len(m.p)//3,'triangles |',np.amin(m.p,axis=0),'to',np.amax(m.p,axis=0))

