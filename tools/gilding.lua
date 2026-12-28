-- Studio migration. All renderer source and response tracks stay editable.
local m,p=kaiju.material,kaiju.params()
local dome=p.kind=='Aether'
local d
if p.exists then d=m.open{path=p.path}
else assert(dome) d=m.create{} end
assert(#d.protections==0 and #d.locks==0)
local edits={}
local function push(e) edits[#edits+1]=e end
local function node(id,op,...)
    local n={op=op,id=id}
    if select('#',...)>0 then n.args={...} end
    push{op='node.add',node=n}
    return id
end
local function c(id,value)
    push{op='node.add',node={op='const',id=id,type='float',value={value}}}
    return id
end
local function control(id,label,group,value,lo,hi)
    local q={id=id,label=label,group=group,type='float',default={value}}
    if type(value)=='table' then q.type='color' q.default=value end
    if type(value)=='string' then q.type=id=='filter' and 'sampler' or 'texture2d' q.default=nil q.asset=value end
    if lo then q.range={lo,hi} end
    push{op='parameter.add',parameter=q}
    push{op='node.add',node={id=id,op='param',ref=id}}
    return id
end
local function output(pin,value)
    push{op='connect',source=value,pin=pin,target='@output'}
end
local function tex(id,label,map,uv)
    assert(map,'Missing texture '..label)
    control(id,label,'Surface maps',map)
    return node(id..'Sample','sample',id,'filter',uv)
end
local function add(id,a,b)return node(id,'add',a,b)end
local function mul(id,a,b)return node(id,'mul',a,b)end
local function mix(id,a,b,t)return node(id,'mix',a,b,t)end
local function sub(id,a,b)return node(id,'sub',a,b)end
local function contains(id)
    for _,v in ipairs(d.source.document.parameters) do if v.id==id then return true end end
    return false
end
if dome then
    if p.exists then return {id=d.id,revision=d.revision} end
    push{op='settings',settings={name='Aether - the last daylight',domain='unlit',pbr=false,shadows=false,twoSided=true,blend='opaque'}}
    push{op='node.remove',id='base'}


    local zenith=control('zenith','Zenith','Sky',{.006,.173,.375})
    local coast=control('horizon','Sea haze','Sky',{.52,.745,.89})
    local sunset=control('amber','Sunlight','Sun',{1,.55,.121})
    local vapour=control('cloud','Edge light','Clouds',{1.25,1.095,.967})
    local energy=control('exposure','Sky radiance','Sky',1,0,4)
    -- The camera direction is perspective-correct even off-centre in an opening.
    local eye=node('eye','view')
    local ray=mul('ray',node('viewer','xyz',eye),c('reverse',-1))
    local x=node('east','x',ray)
    local y=node('altitude','y',ray)
    local z=node('north','z',ray)
    local elev=node('sine','saturate',y)
    local curvature=control('falloff','Gradient curve','Sky',.166,.1,1.5)
    local fade=node('fade','pow',elev,curvature)
    local sky=mix('dome',coast,zenith,fade)
    local degree=c('radians',.01745329252)
    local az=mul('bearing',control('azimuth','Azimuth in degrees','Sun',43,-180,180),degree)
    local el=mul('height',control('elevation','Elevation in degrees','Sun',23,1,85),degree)
    local horizontal=mul('distance',node('cosEl','cos',el),'reverse')
    local solar=node('vector','vec3',mul('sunX',node('sinAz','sin',az),horizontal),node('sunY','sin',el),mul('sunZ',node('cosAz','cos',az),horizontal))
    local cosine=node('alignment','saturate',node('solarCosine','dot',ray,solar))
    local aureole=node('aureole','pow',cosine,c('slope',7))
    local halo=node('halo','pow',cosine,c('haloWidth',192))
    local disk=node('disk','smoothstep',c('rim',.999904),c('edge',.999965),cosine)
    local sun=mul('rays',sunset,add('sunshine',mul('airborne',aureole,control('haze','Horizon scatter','Sun',.398,0,3)),mul('beam',halo,control('bloom','Halo','Sun',2.22,0,6))))
    local base=add('clearAir',sky,sun)
    -- Intersect the look vector with a cirrus sheet, smoothly thinning it
    -- below ~3 degrees above the horizon to suppress subpixel aliasing.
    control('filter','Filtering','Clouds','Linear')
    local sheet=control('level','Cloud layer','Clouds',.29,.025,.6)
    local scale=node('perspective','div',sheet,add('depth',elev,c('lapse',.113)))
    local drift=mul('drift',node('seconds','time'),control('breeze','Cloud drift','Clouds',.00016,-.002,.002))
    local u=add('horizontal',mul('eastward',x,scale),add('wind',c('offsetX',.37),drift))
    local v=add('vertical',mul('northward',z,scale),c('offsetZ',.73))
    local ambient=tex('cirrus','Cirrus, vapour and rim',p.maps.Cirrus,node('map','make_uv',u,v))
    local high=mul('high',node('filaments','x',ambient),control('wisps','Cirrus amount','Clouds',.53,0,1.5))
    local rolling=mul('rolling',node('droplets','y',ambient),control('cumulus','Cloud mass','Clouds',.671,0,1.5))
    local density=node('opacity','saturate',add('cloudDepth',high,rolling))
    local cover=mul('cover',density,node('heightFade','smoothstep',c('sea',.027),c('air',.21),elev))
    local partial=mul('litRim',node('rimLight','z',ambient),c('silver',.61))
    local light=add('cotton',mul('cloudTop',vapour,add('contrast',partial,c('glow',.6))),mul('backlight',sun,c('warmth',.55)))
    local lit=mix('layer',base,light,cover)
    local direct=mul('direct',control('sun','Solar disc','Sun',{8,5.26,2.32}),disk)
    output('color',mul('light',add('radiance',lit,direct),energy))
    push{op='response.set',response={id='day',description='Toward evening',tracks={
        {parameter='exposure',keys={{position=0,mode='smooth',value={1}},{position=1,mode='smooth',value={.62}}}},
        {parameter='haze',keys={{position=0,mode='smooth',value={.398}},{position=1,mode='smooth',value={1.29}}}}
    }}}
elseif p.kind=='Myrtle' then
    if contains('cuticle') then return {id=d.id,revision=d.revision} end
    local membrane=tex('cuticle','Leaf veins and wax',p.maps.MyrtleGrain,'uv0')
    output('color',mul('canopy','body',node('veins','rgb',membrane)))
else
    if contains('pores') then return {id=d.id,revision=d.revision} end
    local bronze=p.kind=='Bronze'
    local pores=tex('pores','Occlusion, roughness and metal',p.maps[bronze and 'PatinaPores' or 'CalcitePores'],'uv0')
    output('occlusion',node('cavities','x',pores))
    output('roughness',mul('finish',mul('polish','roughness',node('abraded','y',pores)),c('tooth',bronze and 1.23 or 1.19)))
    output('metallic',mul('alloy','metallic',node('substrate','z',pores)))
end
push{op='arrange'}
local q=m.patch{revision=d.revision,edits=edits}
local valid=m.validate{}
assert(valid.valid)
if p.exists then m.save{revision=q.revision} else m.save{revision=q.revision,path=p.path} end
return {id=d.id,revision=q.revision}
