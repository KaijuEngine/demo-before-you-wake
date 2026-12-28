"""Sanctuary modelling primitives. Coordinates are metres, +Y vertical."""
import numpy as np, json, struct, math, functools
from math import pi,sin,cos
@functools.lru_cache(None)
def rgb(c):
    if isinstance(c,str):
        c=bytes.fromhex(c.lstrip('#'))
        return tuple(x/255 for x in c[:3])
    return c[:3]
class Mesh:
    def __init__(self):
        self.p=[];self.c=[];self.uv=[]
    def tri(self,a,b,c,color):
        self.p.extend((a,b,c));self.c.extend((rgb(tuple(color) if isinstance(color,list) else color),)*3)
        self.uv.extend(((0,1),(1,1),(1,0)))
    def triv(self,a,b,c,ca,cb,cc):
        self.p.extend((a,b,c));self.c.extend((rgb(ca),rgb(cb),rgb(cc)));self.uv.extend(((0,1),(1,1),(1,0)))
    def quad(self,a,b,c,d,color):
        self.tri(a,b,c,color);self.tri(a,c,d,color);self.uv[-3:]=[(0,1),(1,0),(0,0)]
    def box(self,center,size,color):
        x,y,z=center;l,h,w=[a/2 for a in size]
        v=[(x+dx*l,y+dy*h,z+dz*w) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)]
        for a,b,c,d in [(4,5,7,6),(1,0,2,3),(5,1,3,7),(0,4,6,2),(6,7,3,2),(0,1,5,4)]:
            self.quad(v[a],v[b],v[c],v[d],color)
    def cyl(self,a,b,radius,color,n=16,r2=None):
        d=np.subtract(b,a);l=np.linalg.norm(d)
        if l<1e-7:return
        d=d/l; u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u)
        def ring(p,r):return [p+(u*cos(i*2*pi/n)+v*sin(i*2*pi/n))*r for i in range(n)]
        A=ring(a,radius);B=ring(b,radius if r2 is None else r2)
        for i in range(n):
            self.quad(A[i-1],A[i],B[i],B[i-1],color)
            self.tri(a,A[i],A[i-1],color);self.tri(b,B[i-1],B[i],color)
    def tube(self,points,radius,color,n=8):
        for a,b in zip(points,points[1:]): self.cyl(a,b,radius,color,n)
    def ball(self,center,radii,color,n=12):
        x,y,z=center;w,h,d=radii if not np.isscalar(radii) else (radii,)*3
        for j in range(n//2+1):
            t=pi*(j/(n//2)-.5)
            ring=[(x+w*cos(t)*cos(i*2*pi/n),y+h*sin(t),z+d*cos(t)*sin(i*2*pi/n)) for i in range(n)]
            if j:
                for i in range(n):self.quad(prev[i],prev[i-1],ring[i-1],ring[i],color)
            prev=ring

# Keep a material's UVs when it carries an image-space design, liquid flow
# or a live camera. Mineral surfaces use the 16-cell cosine return atlas.
authored_uv={'sky','aegean','bath','cascade','jet','iris','face','tileface',
    'tumbler','ripples','beam','crest','window','springpool','weir','plume',
    'pelagos','spindrift','fontwater','sunlace','backwash','froth','drop'}
brass={'joint','spout','seal','gate','collar','dial','doorleaf','pipe',
    'manifold','handle','bell','cradle','wheel','shutterL','shutterR','weight',
    'catch','swift','aries','bee','bracket','rest','well','fret','bore'}

def box_uv(p,normal,key):
    # Orthographic projection in metres. Centre a whole triangle pair as
    # one island so the diagonal of a dressed stone is never a UV seam.
    tri=p.reshape(-1,3,3)
    means=normal.reshape(-1,3,3).mean(1)
    axis=np.abs(means).argmax(1)
    facing=np.sign(means[np.arange(len(tri)),axis])
    span=.77 if key in brass else 1.64
    u=np.where((axis==0)[:,None],-tri[:,:,2],tri[:,:,0])*facing[:,None]
    v=np.where((axis==1)[:,None],tri[:,:,2],-tri[:,:,1])
    rows=np.stack((u,v),axis=-1)/span
    lo=rows.min(1);hi=rows.max(1)
    pair=(np.all(tri[1:,0]==tri[:-1,0],axis=1)&
          np.all(tri[1:,1]==tri[:-1,2],axis=1)&
          (axis[1:]==axis[:-1])&(facing[1:]==facing[:-1]))
    ix=np.flatnonzero(pair)
    for target,op in ((lo,np.minimum),(hi,np.maximum)):
        target[ix]=target[ix+1]=op(target[ix],target[ix+1])
    mid=(lo+hi)*.5
    r=np.minimum(1,.954/np.maximum(.001,(hi-lo).max(1)))
    extent=(hi-lo)*r[:,None]*.5
    anchor=np.clip((mid+.371)%1,extent+.018,.982-extent)
    value=(rows-mid[:,None,:])*r[:,None,None]+anchor[:,None,:]
    return np.clip(value.reshape(-1,2),.014,.986).astype('f')

def atlas(uv,i):
    return ((uv+np.stack((i%4,i//4),axis=1))*.25).astype('f')

def indexed(p,n,c,uv):
    # Weld exact duplicates including every discontinuity, preserving the
    # first occurrence. Facet edges, baked colour and UV seams stay split.
    a=np.ascontiguousarray(np.hstack((p,n,c,uv)),dtype='<f4')
    a[a==0]=0
    keys=a.view(np.dtype((np.void,a.dtype.itemsize*a.shape[1]))).reshape(-1)
    _,first,mapping=np.unique(keys,return_index=True,return_inverse=True)
    order=first.argsort()
    indices=order.argsort()[mapping.reshape(-1)].astype('<u4')
    f=a[first[order]]
    return f[:,:3],f[:,3:6],f[:,6:10],f[:,10:],indices

def glb(path,meshes):
    buf=bytearray();doc=dict(asset=dict(version="2.0",generator="Krene"),scene=0,scenes=[dict(nodes=list(range(len(meshes))))],meshes=[],nodes=[],bufferViews=[],accessors=[])
    def acc(ar,kind):
        i=len(doc['accessors']);data=ar.tobytes()
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data);doc['accessors'].append(dict(bufferView=i,componentType=5126 if kind!='SCALAR' else 5125,count=len(ar),type=kind,min=ar.min(axis=0).reshape(-1).tolist(),max=ar.max(axis=0).reshape(-1).tolist()))
        return i
    for name,m in meshes.items():
        p=np.array(m.p,'f').reshape(-1,3,3);N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);L=np.linalg.norm(N,axis=1);keep=L>1e-10
        normal=(N[keep]/L[keep,None]).repeat(3,axis=0)
        if hasattr(m,'normals'): normal=m.normals.reshape(-1,3,3)[keep].reshape(-1,3).astype('f')
        p=p[keep].reshape(-1,3)
        color=np.clip(np.array(m.c,'f').reshape(-1,3,3)[keep].reshape(-1,3),0,1)
        linear=np.where(color<=.04045,color/12.92,((color+.055)/1.055)**2.4)
        # Lambertian first bounce, sunlit limestone apron occupying lower hemisphere.
        # Irradiance from an infinite diffuse plane is pi*L*(1-n.y)/2.
        bounce=(.53*.76*.68)*(1-normal[:,1:2])*.5
        if name in ('sky','sun','face','tileface','poppy'):bounce*=0
        uv=np.array(m.uv,'f').reshape(-1,3,2)[keep].reshape(-1,2)
        packed=getattr(m,'packed',False)
        if packed:
            linear=np.asarray(m.linear,'f').reshape(-1,3,4)[keep].reshape(-1,4)
        else:
            if name not in authored_uv and not getattr(m,'preserve_uv',False):
                i=np.rint(np.clip(bounce.reshape(-1,3).mean(axis=1)/(.53*.76*.68),0,1)*15).astype(np.int32).repeat(3)
                uv=atlas(box_uv(p,normal,name),i)
            linear=np.hstack((linear,1-bounce)).astype('f')
        p,normal,linear,uv,indices=indexed(p,normal,linear,uv)
        attrs=dict(POSITION=acc(p,'VEC3'),NORMAL=acc(normal,'VEC3'),COLOR_0=acc(linear,'VEC4'),TEXCOORD_0=acc(uv,'VEC2'))
        doc['nodes'].append(dict(name=name,mesh=len(doc['meshes'])))
        doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=acc(indices,'SCALAR'))]))
    doc['buffers']=[dict(byteLength=len(buf))]
    raw=json.dumps(doc,separators=(',',':')).encode();raw+=b' '*(-len(raw)%4)
    with open(path,'wb') as f:f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(buf),len(raw),b'JSON')+raw+struct.pack('<I4s',len(buf),b'BIN\0')+buf)




