"""Periodic stone, patina and cirrus fields for the sanctuary's Studio graphs.

All fields are data in linear space. Coordinates and the generator seed fully
determine them. The central differences and all noise lattices wrap in X and Y.
"""
import numpy as np
from math import tau

def smooth(low,high,a):
    t=np.clip((a-low)/(high-low),0,1)
    return t*t*(3-2*t)

def normal(h,z):
    du=np.roll(h,1,1)-np.roll(h,-1,1)
    dv=np.roll(h,1,0)-np.roll(h,-1,0)
    v=np.stack((du,dv,np.full_like(du,z)),axis=-1)
    return .5+.5*v/np.linalg.norm(v,axis=-1,keepdims=True)

def material(kind,n):
    rng=np.random.default_rng({'Calcite':87043,'Patina':51327,'Myrtle':913644,'Cirrus':200410}[kind])
    y,x=(np.mgrid[:n,:n]+.5)/n
    def noise(w,h,u=x,v=y):
        # Quintic-smoothed lattice with periodic boundary conditions.
        cells=rng.standard_normal((h,w))
        a,b=u*w,v*h
        i,j=np.floor(a).astype(int),np.floor(b).astype(int)
        a,b=a-i,b-j
        a=a**3*(a*(a*6-15)+10)
        b=b**3*(b*(b*6-15)+10)
        def row(j):return (1-a)*cells[j%h,i%w]+a*cells[j%h,(i+1)%w]
        return ((1-b)*row(j)+b*row(j+1))*1.28
    def rgb(a):return np.expand_dims(a,2)
    def mix(a,b,t):return a*(1-rgb(t))+b*rgb(t)
    def reduce(a):
        k=n//(2 if kind!='Myrtle' else 1)
        return a.reshape(k,n//k,k,n//k,3).mean((1,3))
    def repeat(a):return np.tile(a,(4,4,1))
    grit=rng.standard_normal(x.shape)
    cloud=noise(4,5)
    if kind=='Cirrus':
        # Curved filaments over a less directional field of suspended droplets.
        # R, G and B encode wisps, accumulated vapour and illuminated margins.
        sweep=y+.012*cloud+.006*noise(10,8)+.0037*noise(17,21)+.0019*noise(47,53)+.0007*noise(89,113)
        shear=x+.021*noise(3,4)+.007*noise(14,11)+.005*noise(34,34)
        wisps=sum(m*noise(w,h,shear,sweep) for m,w,h in
                  ((.38,5,42),(.23,8,94),(.18,14,168),(.13,34,259),(.08,61,318)))
        twill=smooth(-.48,1.19,wisps+.28*noise(7,4)+.047*grit)
        high=smooth(-.4,.95,noise(4,7)+.27*noise(12,13))*.82
        puffs=sum(m*noise(w,h,shear,sweep) for m,w,h in
                  ((.51,11,13),(.31,21,27),(.21,39,48),(.13,77,82),(.09,128,136),(.057,227,246),(.025,410,386)))
        depth=smooth(.42,1.62,puffs+.025*grit)
        rim=(1-smooth(.48,.99,depth))*smooth(.05,.53,depth)
        yield kind,np.stack((high*twill,depth,rim),axis=2)
        return
    if kind=='Myrtle':
        # Soft mottling and branch veins on the projecting leaves and twigs.
        dy=y+.031*cloud+.017*noise(12,9)+.006*noise(37,31)
        vein=smooth(.88,1,abs(np.cos(tau*(dy*6-x))))
        w=cloud*.058+.072*noise(17,10)+.053*noise(44,39)+.027*grit+.11*vein
        yield kind+'Grain',repeat(np.stack((.89+1.23*w,.96+w,.79+.83*w),axis=2))
        return
    # A common crack network uses a displaced threshold field instead of
    # cellular cell-edge lines. Pits collect in broken, elongated clusters.
    fold=.047*noise(3,5)+.016*noise(9,13)+.004*noise(23,27)+.002*noise(53,59)
    u=x+.027*noise(6,4)+.004*noise(37,17)
    v=y+fold*.62
    relief=noise(13,11,u,v)
    fleck=noise(72,84)
    grain=noise(139,138)
    fault=noise(3,5,u,v)+.093*relief+.022*fleck+.013*grain
    fissure=(1-smooth(.016,.078,abs(fault)))*smooth(-.2,1.22,cloud)
    if kind=='Calcite':
        # Travertine growth across horizontal pressure bands. Oxidised iron
        # warms the seams. Leached voids contain cooler grey silt.
        bed=y+.023*np.sin(tau*(x+y))+.35*fold
        veins=(.44*noise(7,17,u,bed)+.32*noise(12,47,u,bed)
               +.17*noise(17,105,u,bed)+.114*noise(37,198,u,bed))
        deposits=smooth(.32,1.38,veins+.18*relief)
        washed=smooth(.22,1.29,.55*cloud+.34*relief+.51*veins+.17*fleck)
        cluster=smooth(-.59,1.21,.6*noise(18,38,u,bed)-veins+.39*fleck)
        a=noise(52,104,x,bed)+.29*grain+.19*grit
        pores=(.1+.9*cluster)*smooth(.99,1.87,a)
        scars=smooth(1.18,2.21,grain+.33*grit)*(.17+.83*cluster)
        voids=np.clip(.71*pores+.65*scars+.36*fissure,0,1)
        chalk=.942+.089*veins+.034*cloud+.052*relief+.034*fleck+.027*grain+.029*grit
        calcite=mix(np.array([1,.99,.961]),np.array([.804,.677,.482]),deposits)
        calcite=mix(calcite,np.array([.672,.704,.692]),washed*.36)
        colour=rgb(chalk)*calcite*rgb(1-.59*voids)
        height=.107*veins+.113*relief+.044*fleck+.021*grain+.014*grit-.24*pores-.153*scars-.163*fissure
        occ=1-.54*voids
        rough=.858+.067*cloud+.041*veins+.148*voids+.037*grit
        metal=np.ones_like(occ)
        depth=1.04
    else:
        # Oxide blooms, parallel bronze draw marks, random hammering and pits.
        scratch=noise(8,156,x,y+.005*noise(4,3))
        etch=noise(170,14,x+.007*noise(7,7),y)
        scale=.5*cloud+.39*relief+.31*noise(28,34,u,v)+.174*fleck+.135*grain+.093*grit
        verdigris=smooth(.33,1.37,scale)
        verdigris+=.11*fissure
        pits=smooth(1.69,2.49,grain+.4*grit)*(.32+.68*verdigris)
        metal=.841-.419*verdigris
        rough=.873+.153*verdigris+.039*relief+.035*fleck+.105*pits+.029*grit
        occ=1-.32*pits-.09*fissure
        oxide=mix(np.array([1,.994,.982]),np.array([.544,.903,1.07]),verdigris)
        body=.969+.047*etch+.034*scratch+.047*relief+.041*fleck+.038*grit-.33*pits-.064*fissure
        colour=oxide*rgb(body)
        height=.045*relief+.018*fleck+.019*scratch+.014*etch+.017*grit-.15*pits+.066*verdigris
        depth=.934
    orm=np.stack((occ,rough,metal),axis=2)
    yield kind,repeat(colour)
    yield kind+'Relief',repeat(normal(height,depth))
    yield kind+'Pores',repeat(reduce(np.clip(orm,0,1)))

def textures():
    # Cap memory at two 1536² and two 1024² maps plus the smaller mask maps.
    for name,n in [('Calcite',384),('Patina',256),('Myrtle',128),('Cirrus',768)]:
        for key,a in material(name,n):
            yield key,np.rint(np.clip(a,0,1)*255).astype(np.uint8)
