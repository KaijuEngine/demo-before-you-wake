"""Ione's three fired reliefs, to be imported together as Maps.glb.

512 x 256 measured strokes double as Motion paths in relief_maps.lua.
Theatre uses the original crest and relief from Glaze.glb.
"""
import numpy as np
from craft import Mesh

# M, L, Q and C are the Motion pen commands. Coordinates are logical pixels.
paths = [
    dict(pool=[['M',65,128],['L',115,128],['C',160,128,149,77,200,77],['L',439,77]],
         mill=[['M',65,128],['L',115,128],['C',160,128,149,179,200,179],['L',439,179]]),
    dict(deep=[['M',67,75],['L',67,189]],
         shallow=[['M',166,75],['L',166,148]],
         long=[['M',258,178],['Q',347,43,439,81]],
         short=[['M',258,178],['Q',329,104,439,169]]),
    dict(left=[['M',67,128],['C',127,128,151,79,215,79],['L',260,79],['Q',283,79,309,99],['L',360,128]],
         right=[['M',67,128],['C',127,128,151,177,215,177],['L',260,177],['Q',283,177,309,157],['L',360,128]]),
    dict(near=[['M',67,131],['L',143,131],['Q',159,131,169,118],['L',195,86],['Q',203,75,221,75],['L',435,75]],
         far=[['M',67,131],['L',143,131],['Q',159,131,169,145],['L',194,172],['Q',202,181,213,181],
              ['L',236,181],['L',236,121],['L',366,121],['L',366,181],['L',434,181]],
         joint=[['M',67,131],['L',143,131],['Q',159,131,169,145],['L',194,172],['Q',202,181,213,181],['L',434,181]])
]

palm_rings = [
    [(65,128,35),(439,77,34),(439,179,35),(276,77,29),(220,179,31),(330,179,31)],
    [(67,75,32),(166,75,32),(67,189,17),(166,148,17),(258,178,23),(439,81,35)],
    [(67,128,36),(220,79,34),(220,177,34),(399,128,68)],
]


def samples(path):
    pos = np.asarray(path[0][1:],dtype=float)
    yield pos
    for op,*points in path[1:]:
        curve = np.vstack([pos,np.reshape(points,(-1,2))])
        for t in np.linspace(0,1,2 if op=='L' else 20)[1:]:
            pts = curve
            while len(pts)>1:
                pts = pts[:-1]*(1-t)+pts[1:]*t
            yield pts[0]
        pos = curve[-1]


def relief(channel,width=88,height=44):
    y,x=np.mgrid[0:height+1,0:width+1]
    x,y=x*(512/width),y*(256/height)
    z=.0009*np.sin(x*.045+.9*np.sin(y*.04+channel))+.0004*np.cos(y*.12)
    dist=np.full_like(x,512)
    for path in paths[channel].values():
        pen=list(samples(path))
        for a,b in zip(pen,pen[1:]):
            dx,dy=b-a
            t=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1)
            dist=np.minimum(dist,np.hypot(x-a[0]-dx*t,y-a[1]-dy*t))
    z+=.009*np.exp(-(dist/10)**2)
    for cx,cy,r in palm_rings[channel]:
        d=np.hypot(x-cx,y-cy)
        z+=.0078*np.exp(-((d-r)/6)**2)+.003*np.exp(-((d-r*.6)/14)**2)
    z+=.003*np.exp(-((np.abs(y-128)-107)/7)**2)
    sy,sx=np.gradient(z,-.8/height,1.6/width)
    normals=np.stack([-sx,-sy,np.ones_like(z)],2)
    normals/=np.linalg.norm(normals,axis=2,keepdims=True)
    i,j=np.mgrid[0:height,0:width]
    idx=(i[...,None]+[1,1,0,1,0,0],j[...,None]+[0,1,1,0,1,0])
    mesh=Mesh()
    mesh.p=np.stack([x/320-.8,.4-y/320,z],2)[idx].reshape(-1,3)
    mesh.uv=np.stack([x/512,y/256],2)[idx].reshape(-1,2)
    mesh.normals=normals[idx].reshape(-1,3)
    mesh.c=np.ones_like(mesh.p)
    # Preserve a continuous face from edge to edge. A plate isn't a rock atlas.
    mesh.preserve_uv=True
    mesh.packed=True
    mesh.linear=np.ones((len(mesh.p),4),dtype='f')
    return mesh


def build():
    return {'tileface'+str(i):relief(i) for i in range(3)}

