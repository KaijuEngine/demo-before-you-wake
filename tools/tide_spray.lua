-- Before You Wake. Continuous local-space particle sets for both valved
-- outlets. All layers follow the same Density control in the VFX inspector.
local p=kaiju.params()
local f=kaiju.vfx
local d=f.open{path=p.path}
local layers={}
local function add(name,rate,life,velocity,spread,shape,size,opacity,color,aspect,light)
 local l={name=name,space='local',capacity=math.ceil(rate*life[2])+3,lifetime=life,rate=rate,
  velocity=velocity,spread=spread,bindings={{parameter='Density',target='rate'}},
  appearance={shape=shape,size=size,color=color,opacity=opacity,aspect=aspect,emission=light,
    softDistance=.035,sizeRange={.61,1},opacityRange={.73,1}}}
 layers[#layers+1]=l
 return l
end
local cool={'#C7F4F4','#E9FFFF','#92D7E5'}
local airy={'#A2D9E5','#CCF2EE','#FFEACA'}
local warm={'#FFE1A9','#FFFFEA','#BAE8F0'}
local gravity={0,-9.81,0}
local function curl(layer,n)
 layer.motion={{type='curl',strength=n,frequency=1.45,speed=.57,seed=137}}
end
if p.name=='SilverFall' then
 local thread=add('Silver threads',142,{.29,.32},{0,-5.23,0},{.22,.28,.22},'spark',{.014,.032,.013},{0,.88,1,.91,0},cool,14,1.95)
 thread.emission={shape='ring'} thread.radius=.55 thread.offset={0,2.18,0} thread.acceleration=gravity
 local lip=add('Pouring lip',79,{.70,.82},{.52,-2.57,0},{.44,.14,.38},'spark',{.036,.029,.017},{0,.9,.91,.44,0},airy,4.8,1.52)
 lip.offset={0,5.39,0} lip.radius=.47 lip.acceleration=gravity
 local cones=add('Refraction',29,{.19,.32},{0,.51,0},{.57,.41,.49},'glow',{.023,.11,.013},{0,.69,0},warm,1,1.74)
 cones.emission={shape='ring'} cones.radius=.49 cones.appearance.blend='additive'
 local skim=add('Stripping',13,{.37,.7},{.07,.67,.14},{.31,.58,.41},'smoke',{.35,.76,1.03},{0,.33,.19,0},airy,1,1.36)
 skim.radius=.5 curl(skim,.26)
elseif p.name=='SwallowJet' then
 local throat={{-.37,.01,0},{-.28,.21,0},{-.03,.27,0},{.17,.24,0},{.34,.02,0},{.17,-.24,0},{0,-.29,0},{-.34,-.14,0},{-.37,.01,0}}
 local streak=add('Re-entry',93,{.46,.67},{0,.07,5.24},{.48,.57,.73},'spark',{.018,.046,.021},{0,.98,.81,.63,0},cool,4.41,1.75)
 streak.emission={shape='path',path=throat} streak.acceleration=gravity
 local pearls=add('Heavy beads',78,{.46,.63},{0,-.16,5.09},{1.12,.87,.87},'spark',{.017,.034,.021},{0,.93,.88,.78,0},warm,1.66,2.24)
 pearls.emission={shape='path',path=throat} pearls.acceleration=gravity
 local air=add('Entrained air',23,{.28,.48},{0,.1,4.56},{.56,.69,.51},'smoke',{.16,.32,.51},{0,.21,.17,0},airy,1.52,1.02)
 air.emission={shape='path',path=throat} air.acceleration=gravity
elseif p.name=='CisternSpray' then
 local drops=add('Splash',138,{.36,.59},{0,2.51,0},{1.95,.91,1.63},'spark',{.023,.041,.027},{0,.86,.88,.85,0},cool,2.39,1.76)
 drops.radius=.27 drops.acceleration=gravity
 local mist=add('Veil',27,{.58,1.09},{.31,.55,.19},{.49,.38,.54},'smoke',{.26,.62,.98},{0,.26,.17,.08,0},airy,1.22,1.32)
 mist.radius=.47 curl(mist,.48)
 local foam=add('White churn',67,{.12,.27},{.12,.79,.08},{1.12,.64,1.12},'smoke',{.16,.31,.35},{0,.59,.38,0},cool,1.1,1.45)
 foam.emission={shape='ring'} foam.radius=.38 foam.acceleration=gravity
 local glints=add('Prisms',51,{.31,.49},{0,2.22,0},{1.86,.97,1.85},'glow',{.02,.042,.02},{0,.75,.57,0},warm,1,2.5)
 glints.appearance.blend='additive' glints.radius=.31 glints.acceleration=gravity
else error('Unrecognized hydraulic source') end
f.replace{source={version=1,name=p.name,seed=4832,layers=layers,
 parameters={{name='Density',type='float',min=0,max=1,default=1}}}}
assert(f.validate().valid)
return f.save{path=d.path}

