"""Sanctuary Stage compiler. Intended for fresh design branches only."""
import math,random,json,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def load(name):return json.loads((root/'tools'/f'{name}.json').read_text(encoding='utf-8-sig'))
meshes,mats,fx=map(load,('meshes','materials','fx'))
import ward
wind=load('bent')['clip']
stems={'barley','oat','lavender','flaglily','sedge','chamomile'}
# Only detail accents receive distance culling. Never gate a puzzle or a major silhouette.
minor={'ostrakon0','ostrakon1','ostrakon2','pennywort','limemoss','windfall','olivewind','scree'}
hedges={'seasalt','wildrose','fern','thyme','grass','anemone'}|stems
fine={'looptool','sliptest','chalk','teaclay','spoon','pitcher','dish','countboard','debris','stamp'}
layout=[];draft='--layout' in sys.argv
coast=load('sunspots') if not draft and (root/'tools'/'sunspots.json').exists() else {}
scene=[];pending={};serial={};area=None
def add(key,name,p=(0,0,0),r=(0,0,0),s=(1,1,1),m='stone',act=None,fields=None,co=None,parent=None,**extras):
    serial[name]=serial.get(name,0)+1
    if serial[name]>1:name+=f' {serial[name]:02d}'
    if isinstance(r,(int,float)):r=(0,r,0)
    if isinstance(s,(int,float)):s=(s,s,s)
    obj=dict(name=name,rotation=r,position=p,scale=s)
    if parent or area:obj['parent']=parent or area
    kind=key
    if key not in ('effect','light','entity','camera','reference'):
        layout.append(dict(part=key,name=name,material=m,position=p,rotation=r,scale=s,parent=obj.get('parent'),action=act))
        baked=coast.get(name,{})
        selected=baked.get('part',key)
        if not draft and (selected not in meshes or m not in mats):raise KeyError((name,selected,m))
        kind='mesh';obj.update(mesh=meshes.get(selected,selected),material=mats.get(m,m))
        if baked.get('shader'):obj['shader']=baked['shader']
    if fields:obj['fields']=fields
    if key=='window':ward.dyes(obj)
    if key=='pearl':obj['shader']=dict(exposure=3.61,tint=[1,.82,.52])
    if key=='sunmirror':obj['shader']=dict(exposure=2.4,tint=[1,.77,.45])
    if key=='milkglass':obj['shader']={'glow':.37,'roughness':.54,'tint':[.72,.87,.82]}
    if key=='cartouche':obj['shader']={'roughness':.7,'metallic':.41}
    if key=='beam':obj['shader']={'exposure':.022}
    co=co or {}
    if key in minor|hedges|fine:
        co['byw.garden']=dict(Range=10.5 if key in minor else (21 if key in hedges else 18),WindRange=11.5)
        if key in stems and (key not in {'lavender','sedge'} or serial.get(name,1)%2):
            seed=random.Random(name)
            co['animationPlayer']=dict(Default='Meltemi',Autoplay=True,Speed=round(seed.uniform(.74,1.13),3),Mode='loop',StartTime=round((.22*p[0]+.14*p[2]+seed.uniform(-.28,.28))%12,3))
            co['animationClip']=dict(Name='Meltemi',Clip=wind)
    if act:co['byw.device']=dict(Role=act,**extras)
    if co:pending[name]=co
    scene.append([kind,obj])
    return name
def group(name):
    global area
    area=None
    area=add('entity',name,parent='Krene')
def floor(x,y,z,key='paving',sx=1,sz=1,title='Ashlar',act=''):
    yaw=(int((x*23+z*7)/5)%4)*90 if sx==sz and key in ('mosaic','paving') else 0
    return add(key,title,(x,y,z),yaw,(sx,1,sz),act=act or None,co={'byw.path':dict(Width=5*sx,Depth=5*sz)})
def mist(cue,pos,rot=0,delay=0):
    add('effect','Air - '+cue,pos,rot,fields={'Id':fx[dict(wheel='spout',basin='spray').get(cue,cue)]},co={'byw.mist':dict(Cue=cue,Delay=delay)})
def tile(name,p,rot,ch):
    bed=add('tilebed',name+' clay',p,rot)
    model=load('relief_maps')[ch]
    panel=add(model['key'],name,parent=bed,m='tile',co={'motion':dict(Id=model['id'],Output='texture',Width=512,Height=256,Slot=0,Autoplay=False),'byw.tile':dict(Channel=ch)})
    scene[-1][1]['textures']=[model['preview']]
    return panel
def dial(name,p,angle,role,setting,**extra):
    add('dial',name+' - escutcheon',p,angle,m='metal')
    return add('collar',name,p,angle,m='metal',act=role,Setting=setting,**extra)
def portal(name,p,rot,other,walk=False,role='',**extra):
    add('joint' if walk else 'spout',name+' - joint',p,rot,m='metal')
    if name in ('Home','Recovery','Mill','Jump','Return','Mouth','Lamp glass','Lantern','Pitch'):
        add('doorleaf' if walk else 'seal',name+' / closed',p,rot,1,'metal','seal',Target='@'+name)
    return add('face' if walk else 'iris',name,p,rot,(2.4,3,1) if walk else 1,'portal',act=role or None,co={'byw.portal':dict(Exit='@'+other if other else '',Width=2.4 if walk else 1.4,Height=3 if walk else 1.4,Walkable=walk,Pixels=768 if walk else 128,Range=12 if walk or name in ('Mouth','Mill') else 6,DistantHz=12 if walk else 9)},**extra)
def block(name,p,w,d):
    return add('entity',name,p,co={'byw.path':dict(Width=w,Depth=d,Barrier=True)})
add('entity','Krene')
group('01   /   Calidarium')
for z in (10,15):
    for x in (-5,0,5):
        floor(x,0,z,'mosaic')
        add('coffer','Vaulted soffit',(x,5.32,z))
        add('springpool','Cold spring',(x,.075,z),m='water')
        if z==15:add('repair','Rear coursing',(x,2.5,17.5),180)
    for x in (-7.5,7.5):
        add('wall','Bath lining',(x,2.5,z),90 if x<0 else -90)
for x in (-7.5,-3.25,3.25,7.5):
    add('column','Fluted capital',(x,0,7.5),0,(1,.65,1))
    block('Plinth',(x,0,7.5),.9,.9)
for x in (-5.375,0,5.375):add('arch','Reused arcade',(x,3.25,7.5),0,(.85 if x else 1.30,.73,1))
group('02   /   Bath of Swallows')
for z in (5,0,-5):
    for x in (-5,0,5):floor(x,0,z,'mosaic' if x==0 else 'paving')
for x in (-7.5,7.5):
    for z in (5,0,-5):
        add('wall','Seaward footing',(x,-2.59,z),90)
        add('column','Entasis',(x,0,z))
add('basin','Decorative pool',(-.55,0,7.3),0,.68)
block('Lip',(-.55,0,7.3),1.7,1.7)
for x in (-7.5,7.5):
    for z in (0,5,-5):add('beamstone','Entablature',(x,5.21,z),90)
out=(-3,2.1,5)
add('shelter','Swallow roost',(-3,0,5),45)
block('Roost',(-3,0,5),1.6,1.38)
add('pier','Wheel hub',(6,-8.1,.24),0,(.48,1,.5))
add('threshold','First step',(0,0,-5.95))
add('swallow','Ione / stonemason',out,45)
portal('Mouth',out,45,'Rain',False,'mouth')
portal('Rain',(1.68,7.43,-25),(-90,0,0),'Mouth',False,'fall')
add('weir','Broken spring',(1.68,7.43,-25),0,(1.47,.86,1.47),m='stream',act='cascade')
add('plume','Flying water',out,45,m='stream',act='jet')
add('poppy','Ten minutes',(1.68,13.1,-25),0,1.65,'foliage','poppy',Target='@Rain',Mate='@Mouth',Speed=7.35,DistantScale=2.55,InletPose=(32,0,0),FloatPose=(-11,0,82),SettleTime=.82)
add('petalring','A single ripple',(0,-.006,-.13),m='water',act='petalRing',Target='@Ten minutes',Radius=.69)
mist('intake',(1.68,7.43,-25));mist('spout',out,45);mist('basin',(-.56,.36,7.33))
mist('pollen',(0,2.3,5))
portal('Mill',(6,3.73,-1.78),-22,None,False,'mill')
add('plume','Mill race',(6,3.73,-1.78),-22,( .91,.54,.86),'stream','milljet')
mist('wheel',(6,3.73,-1.78),-22);mist('spray',(4.91,2.62,.95))
add('wheel','Noria',(6,1.84,1),0,1,'metal','wheel',Speed=46)
block('Axle',(6,0,1),2.75,1.4)
add('repair','Pump house',(5.6,2.43,-2.42))
block('Pump house wall',(5.6,0,-2.42),5,.8)
add('pedestal','Enamel workbench',(2.7,0,2.8))
block('Workbench',(2.7,0,2.8),3.8,.82)
dial('Spring collar',(1.7,1,3.23),0,'spring',0,Target='@Rain')
dial('Wheel collar',(3.58,1,3.23),0,'receiver',2,Target='@Mill')
tile('Pipe rubbing',(2.64,1.47,2.81),(-25,0,0),0)
add('request','Morning order',(2.63,.9,3.27),0,1.28,'stone','letter',Text='Wake me ten minutes before my wife. I owe her a flower.     /     Nikos')
portal('Arcade',(0,1.5,-5.95),0,'Balcony',True,'arch')
portal('Balcony',(-10,6.5,2),180,'Arcade',True,'upper')
add('gate','Sluice grille',(0,1.51,-5.45),0,1,'metal','gate',Speed=1.3)
floor(-10,5,0,'mosaic');floor(-10,5,-5)
group('Bath planting')
import grove,route
grove.plant(add)
route.furnish(add,group,floor,block,dial,portal,tile,mist)
import relics
relics.plant(add,group)
group('Horizon   /   The broken main')
for i in range(-5,6):
    x=i*5+2.5
    if i not in (-1,0):
        if i==-3:add('arch','Crossing span',(-10,6.7,-25),0,(2,1,1))
        elif i!=-2:add('arch','Aqueduct span',(x,6.7,-25))
        add('beamstone','Channel',(x,9.46,-25))
    if i not in (0,-2):
        add('pier','Aqueduct pier',(5*i,-3.3,-25))
add('pier','Eastern abutment',(30,-3.3,-25))
add('rupture','Fracture',(-.75,10.03,-25))
add('pier','Rupture spring',(-3.25,3.21,-25),0,(.68,.69,.78))
add('beamstone','Break lip',(.22,13.03,-25),0,(.65,.64,1))
add('beamstone','Broken saddle',(-.38,7.03,-25),0,(.615,.83,.87))
add('pier','Feeder pier',(-1.63,-3.59,-25),0,(.75,1.095,.75))
add('arch','Tributary',(-5.78,7.54,-25),0,(1,1,1))
add('beamstone','Northern feeder',(-5.78,10.31,-25))
add('spindrift','Basin rings',(-.55,.26,7.3),(-90,0,0),.78,'stream','froth')
add('outcrop','Root bed',(4.9,9.8,-25))
add('pine','The survivor',(4.9,9.8,-25),m='foliage')
add('sky','Attica',(0,0,0),m='dome')
add('pelagos','Aegean',(0,-3,0),m='pelagic')
import vista
vista.plant(add)
import tides
tides.plant(add,group)
import ruins,wilding,headlands
ruins.plant(add,group)
headlands.plant(add,group)
wilding.plant(add,group)
import figarium
figarium.plant(add,group)
import lacuna
lacuna.plant(add,group)
import terraces
terraces.plant(add,group)
import fresco
fresco.plant(add,group)
ward.plant(add,group)
import meridian
meridian.plant(add,group)
import capstan
capstan.plant(add,group)
import capparis
capparis.plant(add,group)
group('Sunlight   /   Vespers')
add('light','Vespers',(-18,28,11),(-39,-38,0),fields=dict(Type=0,Intensity=5.2,Diffuse=[1,.694,.404],Ambient=[.084,.121,.193],CastsShadows=True))
add('light','Apron bounce',(2.15,2.82,5.1),fields=dict(Type=1,Diffuse=[1,.77,.51],Intensity=.91,Range=4.9,CastsShadows=False))
add('light','Reflected teal',(0,3.35,12),fields=dict(Type=1,Intensity=2.35,Diffuse=[.28,.66,1],Range=9,CastsShadows=False))

group('Office   /   Last watch')
add('request','Last shift',(4.4,1.07,-1.94),0,1.32,'stone','letter',Text='Winter sleep. All addresses occupied. My wife made these maps so we could work in the dark.     /     Nikos')
add('entity','Cicadas',(8,3,-6))
add('entity','Breakers',(0,-5,-35))
add('entity','Resonance',co={'acoustics':dict(load('audio_fields'),fall='@Rain',mouth='@Mouth',wheel='@Noria',surf='@Breakers',insects='@Cicadas')})
add('camera','Nikos',(0,1.6,13),fields=dict(FOV=68,IsMainCamera=False,FarPlane=260),co={'byw.player':{},'byw.watch':{}})
import ostraca
ostraca.plant(add,group)
if draft:
    (root/'build').mkdir(exist_ok=True)
    (root/'build'/'layout.json').write_text(json.dumps(layout,indent=1),encoding='utf-8')
    print(len(layout),'placements')
    sys.exit()
def lua(o):
    if isinstance(o,dict):return '{'+','.join('['+lua(k)+']='+lua(v) for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)):return '{'+','.join(map(lua,o))+'}'
    return json.dumps(o,ensure_ascii=False)
script="""local s=kaiju.stage.current()
local old=s:find("Krene")
for _,e in ipairs(old) do if e.name=="Krene" then e:delete() end end
local nodes={}
local batch="""+lua(scene)+"""
for i,row in ipairs(batch) do
 local k,o=row[1],row[2]
 if o.parent then o.parent=assert(nodes[o.parent]) end
 for _,key in ipairs({'position','scale','rotation'}) do local p=o[key];o[key]=vec3(p[1],p[2],p[3]) end
 nodes[o.name]=s:create(k,o)
end
local details="""+lua(pending)+"""
for name,comps in pairs(details) do
 for _,fields in pairs(comps) do
  for k,v in pairs(fields) do
   if type(v)=='string' and string.sub(v,1,1)=='@' then fields[k]=assert(nodes[string.sub(v,2)],v).id end
  end
 end
 nodes[name].components=comps
end
s:create('reference',{name='Duty engineer',parent=nodes['Krene'],fields={Role='Watch',Target=nodes.Nikos.id,Component='byw.watch'}})
s:create('reference',{name='Listening points',parent=nodes['Krene'],fields={Role='Acoustics',Target=nodes.Resonance.id,Component='acoustics'}})
kaiju.material.bind{entity=nodes['Drawn milk glass'].id,response='morning',component='byw.transom',field='Illumination',min=0,max=1}
local refs=kaiju.stage.references{}
assert(refs.valid)
local result=s:summary()
if kaiju.params().save then s:save("Main") end
return result
"""
(root/'tools'/'main.lua').write_text(script,encoding='utf8')
print(len(scene),len(pending),len(script))




























