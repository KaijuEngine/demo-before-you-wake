"""Rebuild the source GLBs, integrate the sky, and trace reflected sunlight.

Invoke with a closed project. This prepares source data in Imports, then
reimport through refresh.py. The first creation of the Lumen group also
requires imports.py --prepared. See GARDEN.md for the full sequence.
"""
import argparse, importlib, json, math, os, struct, subprocess, sys
from pathlib import Path
from time import perf_counter
import numpy as np
from craft import Mesh,glb,atlas,authored_uv

root=Path(__file__).resolve().parents[1]
out=root/'build'/'Atelier'
out.mkdir(exist_ok=True,parents=True)
report=dict()
# Source direction is the inverse of lighting.Profile.Sun (43 / 23).
sun=np.array([.628,.391,-.673],dtype='f')
sun/=np.linalg.norm(sun)
albedo_max=np.array([.94,.94,.94])
subjects={'stone','metal','foliage'}
plaza={'paving','mosaic'}
kinetic={'seal','arch','home','recovery','upper','wing0','wing1','wheel','vault','poppy','weight','gate','nightgate','bellA','bellB','bridge','split','reading','jet','milljet','crest','froth','tile','lamp','shaftend0','shaftend1'}
keep_clean={'windlass','riser','tileface0','tileface1','tileface2','shutterL','shutterR','seal','beam','sky','poppy','tileface','yeast','tumbler','glass','window','crest','ripples','beam','gate'}
# Integrate nearby shelter as colour on architecture. Treat foliage as
# thin, two-sided geometry with more transmitted skylight.
distant={'islet','cape','house','myrtle','pinet','cliff','tholos','portico','breakwater','foam'}

def prepare(rebuild=False):
    # Keep any newly generated source separate from imported, baked meshes.
    # A file written by this stage can always be rebuilt from its Python recipe.
    result={}
    for group in ('stone','masonry','shore','devices','fixtures','inlay','circuit','machines','seals','glaze','botany','grove','vista','wilding','ruins','headlands','relics','tides','lacuna','terraces','fresco','ostraca','maps','figarium','ward','meridian','capstan','capparis'):
        if not (root/'tools'/(group+'.py')).exists():continue
        path=out/(group.title()+'.glb')
        sources=[root/'tools'/(group+'.py'),root/'tools/craft.py']
        if group in ('grove','vista','wilding','headlands','figarium','capparis'):sources.append(root/'tools/botany.py')
        if group=='wilding':sources.append(root/'tools/capparis.py')
        if group=='circuit':sources.append(root/'tools/ward.py')
        if group in ('masonry','shore','ruins'):sources.append(root/'tools/stone.py')
        if group in ('glaze','inlay','seals','relics','meridian','capstan'):sources.append(root/'tools/devices.py')
        if rebuild or not path.exists() or any(f.stat().st_mtime>path.stat().st_mtime for f in sources):
            print('modelling',group,flush=True)
            module=importlib.import_module(group)
            glb(path,module.build())
        result[group.title()]=read(path)
    # The original plain stock blocks have no surface instances in Main.
    return result

def read(path):
    raw=path.read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:end])
    def attr(idx):
        a=doc['accessors'][idx];v=doc['bufferViews'][a['bufferView']]
        d,w={5126:('f',4),5125:('I',4),5123:('H',2)}[a['componentType']]
        cols={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']]
        offset=end+8+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,dtype='<'+d,offset=offset,count=cols*a['count']).reshape(-1,cols)
    result={}
    for item in doc['meshes']:
        prim=item['primitives'][0]
        values=np.column_stack([attr(prim['attributes'][k]) for k in ['POSITION','NORMAL','COLOR_0','TEXCOORD_0']])
        data=values[attr(prim['indices']).reshape(-1)]
        assert np.isfinite(data).all(),item['name']
        result[item['name']]=data
    return result

def packed(a):
    m=Mesh()
    m.p=a[:,:3]
    m.normals=a[:,3:6]
    m.linear=a[:,6:10]
    m.c=a[:,6:9]
    m.uv=a[:,10:]
    m.packed=True
    return m

def project(d):
    x,y,z=map(math.radians,d['rotation'])
    a,b,c=np.cos((x,y,z));i,j,k=np.sin((x,y,z))
    m=np.array([[b*c,-b*k,j],[a*k+i*j*c,a*c-i*j*k,-i*b],[i*k-a*j*c,i*c+a*j*k,a*b]],dtype='f')
    return np.array(d['position'],'f'),np.array(d['scale'],'f'),m.T

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def world(a,xf):
    at,sc,rot=xf
    return (a[:,:3]*sc)@rot+at,unit((a[:,3:6]/sc)@rot)

def triangles(p,color):
    return np.hstack((p.reshape(-1,9),np.clip(color.reshape(-1,3,3).mean(axis=1),0,albedo_max))).astype('f')

def trace(label,geo,probes,samples,local=False):
    # Write once. BVH and strata are deterministic and independent of thread count.
    count=sum(map(len,geo));n=sum(map(len,probes))
    with (out/'query.bin').open('wb') as f:
        f.write(struct.pack('<IIII3f',count,n,samples,int(local),*sun))
        for g in geo:g.astype('<f4',copy=False).tofile(f)
        for v in probes:v.astype('<f4',copy=False).tofile(f)
    start=perf_counter()
    subprocess.run([root/'build'/'lumen.exe',out/'query.bin',out/'result.bin'],check=True)
    answer=np.fromfile(out/'result.bin',dtype='<f4').reshape(-1,5)
    assert len(answer)==n and np.isfinite(answer).all()
    report[label]=dict(triangles=count,points=n,rays=n*samples,time=round(perf_counter()-start,3),
        median=np.median(answer,axis=0).tolist(),p05=np.percentile(answer,5,axis=0).tolist(),
        p95=np.percentile(answer,95,axis=0).tolist())
    return np.split(answer,np.cumsum([len(p) for p in probes[:-1]]))

def detail(parts,kinds,samples):
    geometry=[];queries=[];links={}
    for name,a in parts.items():
        if kinds.get(name) not in subjects or name in keep_clean|distant|plaza|authored_uv:continue
        # Distribute the isolated parts on a wide grid to capture only their
        # own mineral occlusion, independent of placement or world lighting.
        cell=len(geometry)
        if np.ptp(a[:,:3],axis=0).max()>24:continue
        delta=np.array([(cell%8-4)*30,(cell//64-1)*30,((cell//8)%8-4)*30],'f')
        geometry.append(triangles(a[:,:3]+delta,a[:,6:9]))
        q,reverse=np.unique(np.round(a[:,:6],4),axis=0,return_inverse=True)
        q[:,:3]+=delta
        queries.append(q)
        links[name]=reverse.reshape(-1)
    results=trace('detail',geometry,queries,samples,True)
    for (name,rev),values in zip(links.items(),results):
        a=parts[name]
        factor={'foliage':.29,'metal':.47,'stone':.58}[kinds[name]]
        vis=values[rev,3]
        # Quantize at source to keep the archive small and make fine joints
        # less sensitive to sample count.
        v=np.round(np.clip(1-factor*(1-vis**1.28),.32,1)*36)/36
        a[:,6:9]*=v[:,None]

def split_top(a):
    # Subdivide upper-facing stone only. Keep mortar joints and borders.
    tri=a.reshape(-1,3,12)
    keep=(tri[:,:,1].min(1)>-.03)&(tri[:,:,4].mean(1)>.77)
    result=[tri[~keep]]
    tri=tri[keep]
    for _ in range(16):
        d=np.linalg.norm(tri[:,:,:3]-np.roll(tri[:,:,:3],-1,axis=1),axis=2)
        must=d.max(axis=1)>.385
        result.append(tri[~must])
        if not must.any():break
        i=d[must].argmax(1)
        ids=(i[:,None]+np.arange(3))%3
        q=tri[must][np.arange(len(i))[:,None],ids]
        u,v,w=q[:,0],q[:,1],q[:,2]
        mid=(u+v)*.5
        tri=np.concatenate([np.stack([u,mid,w],axis=1),np.stack([mid,v,w],axis=1)])
    else:raise ValueError("Oversized paving element")
    return np.ascontiguousarray(np.concatenate(result).reshape(-1,12))

def area_samples(p,n,npoints):
    # Oversample player-facing sides of architectural blocks. Never infer
    # surface orientation from bounding boxes.
    tri=p.reshape(-1,3,3)
    areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    normals=n.reshape(-1,3,3)
    w=areas*np.where(normals[:,:,1].mean(axis=1)<-.55,.23,1.)
    cdf=w.cumsum(dtype='d')
    i=cdf.searchsorted((np.arange(npoints)+.5)/npoints*cdf[-1])
    q=(np.arange(npoints)+.5)
    u,v=np.sqrt((q*.6180339887)%1),(q*.754877666)%1
    b=np.stack([1-u,u*(1-v),u*v],axis=1).astype('f')[:,:,None]
    return np.hstack([(tri[i]*b).sum(1),unit((normals[i]*b).sum(1))])


def colour_adjustment(a):
    # Irradiance transfer scales the warm apron atlas. Keep the light
    # control independent of sky occlusion and dynamic light intensity.
    avg=a.mean(0)
    energy=float(np.dot(avg[:3],[.31,.57,.12]))
    contact=float(avg[3]);sky=float(avg[4])
    shelter=min(1.,.29+1.47*sky+.76*energy)
    return dict(bounce=round(min(1.24,.14+energy*6.9),4),
        tint=[round(x,4) for x in (.69+.30*shelter,.742+.256*shelter,.819+.181*shelter)])

def floor_paint(a,values):
    # Contact is baked into the vertex colours, actual incident first-bounce
    # strength into the Return texture's 16 atlas entries. Down-facing and
    # unexposed edges use the ordinary material.
    face=a[:,4]>.77
    vis=values[:,3]
    skylight=np.clip(.12+values[:,4]*1.52,0,1)
    colour_bleed=np.clip(values[:,:3]@np.array([.31,.57,.12]),0,.62)
    occlusion=np.clip(.23+.77*vis**1.43,.28,1)
    cold=np.outer(1-skylight,[.236,.179,.085])
    factor=(1-cold)*occlusion[:,None]
    # Apply a small, local age variation so identical marble slabs have
    # different flecks at the foot of each tree.
    a[face,6:9]*=(np.round(factor[face]*80)/80)
    energy=np.clip(colour_bleed.reshape(-1,3).mean(1)*.79,0,.53*.76*.68)
    index=np.rint(energy/(.53*.76*.68)*15).astype('i').repeat(3)
    cells=np.floor(a[:,10:]*4)
    uv=atlas(a[:,10:]*4-cells,index)
    top=face.reshape(-1,3).all(1).repeat(3)
    a[top,10:]=uv[top]
    a[top,9]=1-energy.repeat(3)[top]

def light(scene,parts,samples):
    plates={key:split_top(parts[key]) for key in plaza}
    layers=[]
    geometry=[];queries=[];floors={};tuning={}
    for d in scene:
        key,name=d['part'],d['name']
        if (d['material'] not in subjects or key in distant|keep_clean|authored_uv
            or d.get('action') in kinetic or key not in parts or d['parent']=='Krene'):continue
        # The floor atlas maps each paving placement back to its own source.
        a=parts[key]
        xf=project(d)
        p,n=world(a,xf)
        color=a[:,6:9]
        if d['material']=='metal':color=color*.27
        geometry.append(triangles(p,color))
        if key in plaza:
            slab=plates[key].copy()
            p,n=world(slab,xf)
            q,back=np.unique(np.round(np.hstack((p,n)),4),axis=0,return_inverse=True)
            idx='lithos%03d'%len(floors)
            floors[idx]=slab
            layers.append((d,idx,back.reshape(-1)))
        else:
            q=area_samples(p,n,min(264,max(42,int(np.sqrt(len(a))))))
            layers.append((d,None,None))
        queries.append(q)
    answers=trace('island',geometry,queries,samples)
    for (d,plate,back),values in zip(layers,answers):
        if plate:
            floor_paint(floors[plate],values[back])
            tuning[d['name']]=dict(part=plate,source=d['part'])
        else:
            shader=colour_adjustment(values)
            if d['material']=='metal':
                shader['tint']=[round(.62+.38*c,4) for c in shader['tint']]
                shader['bounce']=max(.69 if d['part'] in ('collar','dial','escutcheon','fret') else .49,shader['bounce'])
            tuning[d['name']]=dict(shader=shader)
    return floors,tuning

def publish(groups):
    for group,parts in groups.items():
        path=root/'Imports'/(group+'.glb')
        glb(path,{key:packed(value) for key,value in parts.items()})
        print(group,len(parts),'parts',sum(len(a)//3 for a in parts.values()),'triangles',path.stat().st_size,'bytes')

def main(detail_rays,world_rays,rebuild):
    # Validate that the baked data comes from exactly the same placements
    # that will be sent to the Stage authoring API.
    subprocess.run([sys.executable,root/'tools/sanctuary.py','--layout'],check=True)
    layout=json.loads((root/'build/layout.json').read_bytes())
    kinds={d['part']:d['material'] for d in layout}
    subprocess.run(['go','build','-C',root/'src','-o',root/'build/lumen.exe',root/'tools/lumen.go'],check=True)
    groups=prepare(rebuild)
    parts={k:a for group in groups.values() for k,a in group.items()}
    assert sum(map(len,groups.values()))==len(parts),'duplicate key across GLBs'
    missing=kinds.keys()-parts.keys()-{'block','slab'}
    if missing:raise ValueError(missing)
    if detail_rays>0:detail(parts,kinds,detail_rays)
    if world_rays>0:
        floors,tuning=light(layout,parts,world_rays)
        groups['Lumen']=floors
    else:
        tuning={}
    publish(groups)
    (root/'tools/sunspots.json').write_text(json.dumps(tuning,indent=1),encoding='utf-8')
    report.update(sun=sun.tolist(),placements=len(tuning),parts=len(parts))
    (root/'Evidence').mkdir(exist_ok=True)
    (root/'Evidence/Diffuse.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--detail-rays',type=int,default=64)
    p.add_argument('--world-rays',type=int,default=128)
    p.add_argument('--rebuild',action='store_true')
    main(**vars(p.parse_args()))












