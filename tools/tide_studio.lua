-- Before You Wake. Material Studio recipes for open water, spouts and ceiling light.
local m,p=kaiju.material,kaiju.params()
local coast=p.name=='Salt'
local sea=p.name=='Windward' or coast
local jet=p.name=='Spring'
local beam=p.name=='Flecks'
local response=sea and 'wind' or (jet and 'pressure' or 'spray')
local d=p.exists and m.open{path=p.path} or m.create{preset='unlit'}
assert(#d.protections==0 and #d.locks==0)
if p.inspect then
 local report=m.validate{}
 assert(report.valid)
 local profile=m.profile{}
 local states=m.response_states{states={{name='Idle',inputs={[response]=0}},{name='Flow',inputs={[response]=.5}},{name='Surge',inputs={[response]=1}}}}
 return {cost=profile.cost,id=d.id,revision=d.revision,states=states.states}
end
local edits,tracks={},{}
local function edit(e) edits[#edits+1]=e end
local nodes={}
for i=1,#d.source.document.nodes do nodes[d.source.document.nodes[i].id]=true end
local function card(n)
 edit{op=nodes[n.id] and 'node.replace' or 'node.add',node=n}
 nodes[n.id]=nil
 return n.id
end
local function val(id,op,...)
 local args={...}
 if #args==0 then return card{id=id,op=op} end
 return card{id=id,op=op,args=args}
end
local function out(key,id) edit{op='connect',target='@output',pin=key,source=id} end
local function track(id,v,w)
 tracks[#tracks+1]={parameter=id,keys={{position=0,mode='smooth',value={v}},{position=1,mode='smooth',value={w}}}}
end
local seen={}
for _,x in ipairs(d.source.document.parameters or {}) do
 seen[x.id]=true
 if x.id=='tideField' and not p.replace then return {id=d.id} end
end

local function control(id,group,label,v,lo,hi)
 local x={id=id,label=label,group=group,type='float',default={v}}
 if type(v)=='table' then x.type='color' x.default=v end
 if type(v)=='string' then x.type=id=='filter' and 'sampler' or 'texture2d' x.asset=v x.default=nil end
 if lo then x.range={lo,hi} end
 edit{op=seen[id] and 'parameter.replace' or 'parameter.add',parameter=x}
 seen[id]=nil
 return card{id=id,op='param',ref=id}
end
local function mul(id,x,y) return val(id,'mul',x,y) end
local function add(id,x,y) return val(id,'add',x,y) end
local function sub(id,x,y) return val(id,'sub',x,y) end
local function mix(id,x,y,t) return val(id,'mix',x,y,t) end
local function uv(id,x,y) return val(id,'make_uv',x,y) end
local function x(id,v) return val(id,'x',v) end
local function y(id,v) return val(id,'y',v) end
local function z(id,v) return val(id,'z',v) end
local function a(id,v) return val(id,'w',v) end
local function sat(id,v) return val(id,'saturate',v) end
local function inv(id,v) return val(id,'one_minus',v) end
local function smooth(id,l,h,v) return val(id,'smoothstep',l,h,v) end
local constants={}
local function c(v)
 if not constants[v] then
  local id='k'..tostring(v):gsub('[-]','m'):gsub('[.]','p')
  constants[v]=card{id=id,op='const',type='float',value={v}}
 end
 return constants[v]
end
local function scale(id,x,v) return mul(id,x,c(v)) end
local function sample(id,vec) return val(id,'sample','tideField','filter',vec) end
edit{op='settings',settings={name=coast and 'Salt - Aegean' or jet and 'Spring - vanishing water' or (sea and 'Windward - plunge basin' or 'Return - scattered sunlight'),
 domain=beam and 'unlit' or 'surface',pbr=not beam,blend=beam and 'additive' or coast and 'opaque' or 'transparent',twoSided=not sea,shadows=false}}
control('tideField','Current','Surface and caustics',jet and p.images.Runlets or p.images.Brine)
control('filter','Current','Sampling','Linear')
local tex=val('coordinates','uv')
local U=x('across',tex)
local V=y('along',tex)
local vertex=val('paint','vertex_color')
local speed=control('speed','Current','Drift',jet and 2.3 or .33,0,5)
local t=mul('phase',speed,val('timeOfDay','time'))
local body=mul('body',control('tint','Body','Pigment multiplier',{1,1,1}),val('pigment','rgb',vertex))
if beam then
 local vector=uv('travel',scale('headway',t,.109),scale('creep',t,-.121))
 local q=sample('focus',add('slow',tex,vector))
 local B=sample('refraction',sub('fast',scale('fine',tex,1.38),scale('back',vector,.46)))
 local flecks=mul('positive',a('gather',q),a('dispersal',B))
 local pool=mul('light',control('exposure','Finish','Reflected light',.62,0,4),flecks)
 out('color',mul('sunspots',body,pool))
 track('exposure',.36,1.1)
else
 local milk=control('milk','Current','Aeration',jet and {.76,.84,.79} or {.54,.74,.69})
 local foam=control('foam','Current','White water',jet and .74 or .23,0,1)
 local alpha=not coast and control('opacity','Current','Coverage',jet and .50 or .52,0,1)
 local rough=control('roughness','Finish','Roughness',jet and .245 or coast and .246 or .178,.05,1)
 out('metallic',control('metallic','Finish','Metallic',0,0,1))
 local strength=control('amplitude','Current','Chop',jet and .29 or .19,0,.50)
 local spec=control('sun','Radiance','Sun glitter',jet and .94 or coast and 1.23 or .62,0,4)
 local normal=val('facing','normal')
 local view=val('eye','view')
 local fresnel=val('fresnel','fresnel',normal,view,c(jet and 2.7 or 3.25))
 local pos=val('position','position')
 local q,r,foamMask,opacity,brightness,shade,shift
 if jet then
  -- Both spout meshes use time of flight as their V coordinate. The
  -- field therefore accelerates through the full bend without UV sliding.
  local advect=sub('downstream',V,t)
  -- Frayed edges are in the second U band. The impact crown is in the
  -- fourth band. They share the central current but tear at different rates.
  local strip=val('lace','step',c(1.5),U)
  local crown=val('impact','step',c(3.5),U)
  local width=val('localWidth','fract',U)
  local part=mix('drift',U,scale('stretch',width,.219),strip)
  q=sample('core',uv('advection',part,advect))
  local run=sub('eddyDrift',scale('curl',V,1.79),scale('pull',t,1.55))
  local flow=add('spiral',scale('wind',part,2.24),scale('turbulence',x('bias',q),.042))
  r=sample('film',uv('eddy',flow,run))
  local pale=add('foamLine',scale('litA',a('white',q),.82),scale('litB',a('beads',r),.58))
  foamMask=mul('foaming',smooth('ventilation',c(.12),c(.84),add('foot',pale,scale('bubblesAtFoot',crown,.33))),foam)
  local lead=z('thickness',q)
  local edge=add('depthAndRim',mix('depth',c(.46),c(1.34),lead),scale('rim',fresnel,.18))
  local continuous=sat('transmission',add('combined',mul('bulk',alpha,edge),scale('frothWeight',foamMask,.65)))
  local broken=smooth('gaps',c(.25),c(.82),add('traces',lead,scale('flecks',foamMask,.52)))
  local veil=mul('silk',val('torn','sin',scale('spanWidth',width,3.141593)),broken)
  opacity=mul('disrupted',continuous,mix('filmThickness',c(1),veil,strip))
  local scattered=mix('underwater',body,milk,scale('lit',foamMask,.86))
  shade=mul('tonal',scattered,mix('fourthWall',c(.47),c(1.04),z('glaze',r)))
  local flash=add('sprayLines',scale('aerated',foamMask,.47),scale('grazing',mul('edge',fresnel,lead),.27))
  brightness=mul('scattering',milk,mul('light',spec,flash))
  local phase=sub('phaseShift',scale('span',V,13),scale('speedShift',t,13))
  local roll=val('jostle','sin',add('buckle',phase,scale('transverse',U,18)))
  shift=mul('inflate',val('localNormal','object_normal'),scale('rattle',mul('chop',strength,roll),.061))
 else
  -- The sea writes depth, so aerial perspective and specular highlights
  -- are resolved at the wave surface, even with a very distant sky dome.
  local wind=uv('current',scale('tide',t,.057),scale('ripples',t,.175))
  local field=scale('repeat',tex,coast and .111 or .4)
  q=sample('slopes',add('windward',field,wind))
  local small=val('reflected','rotate_uv',scale('capillary',field,coast and 2.23 or 1.5),c(coast and .4 or 1.570796))
  r=sample('counter',sub('leeward',small,scale('backwash',wind,.56)))
  local xq=sub('pitch',x('slopeX',q),c(.5))
  local yq=sub('roll',y('slopeY',q),c(.5))
  local altitude=sat('viewHeight',y('above',view))
  local edge=add('sunVector',scale('sunWest',x('fromEast',view),.682),scale('sunNorth',z('fromSouth',view),.731))
  local silver=mul('glare',smooth('sparkles',c(.79),c(.985),edge),inv('steep',smooth('up',c(.56),c(.82),altitude)))
  local chop=add('glints',xq,scale('lean',yq,.6))
  local sparks=smooth('windows',c(.26),c(.59),add('rippling',chop,scale('breakup',sub('gradient',x('windlets',r),c(.5)),.56)))
  local profile=mul('bright',silver,add('reflection',scale('shine',sparks,2.2),c(.018)))
  local spark=mul('sunlit',control('morning','Radiance','Sun color',{1,.728,.39}),profile)
  local sky=control('cloud','Radiance','Sky reflection',{.116,.271,.331})
  local ridge=mul('luminous',sky,scale('glimmer',fresnel,coast and .38 or .52))
  local flare=add('light',ridge,mul('day',spec,spark))
  local shadow=mix('undulation',c(.68),c(1.09),z('surface',q))
  local p1=val('power','sin',add('offset',add('break',scale('chord',V,1.256637),scale('slant',U,coast and .52 or 1.256637)),scale('period',t,2.97)))
  local p2=val('rollover','sin',sub('wake',add('windWave',scale('chop',V,2.513274),scale('glissade',U,coast and -.34 or -1.256637)),scale('rake',t,4.2)))
  local h=mul('surgeHeight',add('slope',p1,scale('crossSea',p2,.36)),scale('swell',strength,coast and .42 or .033))
  if coast then
   local froth=mul('lather',smooth('crest',c(.73),c(.99),'surface'),smooth('breaks',c(.51),c(.87),z('cap',r)))
   foamMask=mul('foaming',foam,froth)
   local scattered=mul('silt',control('diffusion','Body','Scattered light',.27,0,.7),body)
   brightness=add('clear',flare,scattered)
   shift=val('displace','vec3',c(0),h,c(0))
  else
   -- Bath and basin tiles have UVs >1.2. Exclude tumblers from displacement.
   local basin=val('wet','step',c(1.2),U)
   local refract=mul('focus',a('converge',q),a('caustic',r))
   foamMask=mul('foaming',foam,refract)
   local path=scale('flood',fresnel,.41)
   opacity=mix('contain',c(.58),sat('sides',add('rim',add('channelWater',alpha,path),scale('lightField',refract,.22))),basin)
   local caustic=mul('whitecap',milk,scale('returnLight',refract,.88))
   brightness=mul('clear',add('shimmer',flare,caustic),basin)
   shift=val('displace','vec3',c(0),mul('level',h,basin),c(0))
  end
  shade=mix('colour',mul('teal',body,shadow),milk,foamMask)
 end
 local function component(id,op)
  local A=val(id..'A',op,q)
  local B=val(id..'B',op,r)
  local field=mix(id..'gradient',A,B,c(.38))
  return add(id..'ripple',c(.5),mul(id..'lift',strength,sub(id..'signed',field,c(.5))))
 end
 out('position',add('surfaceShift',pos,shift))
 out('color',shade)
 out('emission',brightness)
 out('roughness',mix('bubbles',rough,c(.43),foamMask))
 out('normal_map',val('relief','vec4',component('east','x'),component('north','y'),c(1),c(1)))
 if opacity then out('opacity',opacity) end
 track('speed',jet and 2.3 or .33,jet and 3.4 or .76)
 track('foam',jet and .74 or .23,jet and 1 or .54)
end
for i=#d.source.document.nodes,1,-1 do
 local id=d.source.document.nodes[i].id
 if nodes[id] then edit{op='node.remove',id=id} end
end
for id,_ in pairs(seen) do edit{op='parameter.remove',id=id} end
edit{op='response.set',response={id=response,description='Local response - '..response,tracks=tracks}}
edit{op='arrange'}
local patch=m.patch{revision=d.revision,edits=edits}
local report=m.validate{}
if not report.valid then return {diagnostics=report.diagnostics} end
if p.exists then m.save{revision=patch.revision} else m.save{path=p.path} end
return {revision=patch.revision}
