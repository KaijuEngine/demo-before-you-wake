-- Material Studio recipes for Before You Wake. Edit saved graphs in Studio.
local m, p = kaiju.material, kaiju.params()
local k = p.key
local path = 'Content/'..p.file..'.material'
local names = {
    stone = 'Travertine - cut across the spring', metal = 'Bronze - worn shoulders',
    foliage = 'Leaf - olive & myrtle', water = 'Sea - windward', stream = 'Rill - aerated',
    beam = 'Lamp - scattered light', glow = 'Habitation - alabaster',
    tile = 'Slip - inspection glaze', portal = 'Joint - beyond', sky = 'Air - Aegean'
}
assert(names[k], 'Unknown material')
local response = ({stone='wetness', metal='polish', foliage='thaw', tile='read', portal='transit',
    water='wind',stream='pressure',sky='day',glow='light',beam='focus'})[k]

local function review(d)
    local check = m.validate{}
    if not check.valid then return {diagnostics=check.diagnostics} end
    local profile = m.profile{}
    local states = m.response_states{states={{name='At rest',inputs={[response]=0}},
        {name='Half',inputs={[response]=.5}},{name='Full',inputs={[response]=1}}}}
    return {instructions=profile.instructions,samples=profile.textureSamples,instance=profile.instanceBytes,
        variants=profile.variants,states=states.states,revision=d.revision,id=d.id}
end

if p.mode=='inspect' or p.mode=='tune' or p.mode=='preview' then
    local d = m.open{path=path}
    if p.mode=='tune' then
        local result=m.patch{revision=d.revision,edits={{op='set', id=p.param, value=p.value}}}
        assert(m.validate{}.valid)
        m.save{revision=result.revision}
        return {revision=result.revision}
    end
    local info=review(d)
    info.controls=d.source.document.parameters
    if p.mode=='preview' then m.preview{mesh=p.mesh or 'sphere'} end
    return info
end

local d = m.create{}
local edits={}
local function push(e) edits[#edits+1]=e end
local function node(id,op,...)
    local args={...}
    local n={id=id,op=op}
    if #args>0 then n.args=args end
    push{op='node.add',node=n}
    return id
end
local function number(id,value)
    push{op='node.add',node={id=id,op='const',type='float',value={value}}}
    return id
end
local function control(id,label,group,x,lo,hi)
    local t={id=id,label=label,group=group,type='float',default={x}}
    if type(x)=='table' then t.default=x; t.type='color' end
    if type(x)=='string' then t.asset=x; t.default=nil; t.type=id=='linear' and 'sampler' or 'texture2d' end
    if lo then t.range={lo,hi} end
    push{op='parameter.add',parameter=t}
    push{op='node.add',node={id=id,op='param',ref=id}}
    return id
end
local function out(pin,source) push{op='connect',target='@output',pin=pin,source=source} end
local function times(id,a,b) return node(id,'mul',a,b) end
local function plus(id,a,b) return node(id,'add',a,b) end
local function mix(id,a,b,t) return node(id,'mix',a,b,t) end
local function uv(id,u,v) return node(id,'make_uv',u,v) end
local function inv(id,a) return node(id,'one_minus',a) end
local tracks={}
local function track(target,a,b)
    if type(a)=='number' then a={a};b={b} end
    tracks[#tracks+1]={parameter=target,keys={{position=0,mode='smooth',value=a},{position=1,mode='smooth',value=b}}}
end

local lit = k=='stone' or k=='metal' or k=='foliage' or k=='water' or k=='stream' or k=='tile'
local two = k=='foliage' or k=='water' or k=='stream' or k=='sky' or k=='beam'
local blend = k=='beam' and 'additive' or ((k=='water' or k=='stream') and 'transparent' or 'opaque')
push{op='settings',settings={name=names[k],domain=lit and 'surface' or 'unlit',pbr=lit,
    shadows=lit and blend=='opaque',twoSided=two,blend=blend}}

local tint=control('tint','Pigment multiplier','Body',{1,1,1})
local rgb
if k=='tile' or k=='portal' then
    local map=control('baseMap','Live colour · slot 0','Source',k=='tile' and 'square.png' or 'blank_square.png')
    local sampler=control('linear','Filtering','Source','Linear')
    rgb=node('sampleRGB','rgb',node('picture','sample',map,sampler,node('uv','uv')))
    rgb=node(k=='tile' and 'fired' or 'decode','srgb_to_linear',rgb)
else
    rgb=node('pigment','rgb',node('paint','vertex_color'))
end
local albedo=times('body',rgb,tint)
local function bounce(value)
    local strength=control('bounce','Diffuse return','Bake',1,0,2)
    local energy=inv('fluence',node('stored','w','paint'))
    out('emission',times('indirect',value,times('returned',strength,energy)))
end
local function coordinates()
    local pt=node('point','position')
    local x,y,z=node('east','x',pt),node('up','y',pt),node('north','z',pt)
    return x,y,z
end
local function sheen(rough,metal)
    local r=control('roughness','Roughness','Finish',rough,.05,1)
    local b=control('metallic','Metallic','Finish',metal,0,1)
    out('metallic',b)
    return r
end
if k=='stone' or k=='metal' then
    local bronze=k=='metal'
    local x,y,z=coordinates()
    local rough=sheen(bronze and .36 or .71,bronze and .76 or .01)
    -- Oblique projection keeps continuity through the corners of cut blocks.
    local u=plus('joint',x,times('course',y,number('dip',.73)))
    local v=plus('ashlar',z,times('bed',y,number('fall',-.61)))
    local coord=uv('basis',u,v)
    local scale=control('scale','Grain per metre','Mineral',bronze and 11 or 3.6,.3,40)
    local coarse=node('inclusion','noise',times('aggregate',coord,scale))
    local band=plus('band',y,plus('seam',times('waver',coarse,number('slump',.021)),times('fault',v,number('slope',.075))))
    local beds=uv('beds',times('slant',u,number('pitch',4.1)),times('deposition',band,number('lamina',bronze and 120 or 32)))
    local grain=node('vein','noise',beds)
    local detail=times('detail',coord,number('density',bronze and 109 or 74))
    local fine=node('pointillism','noise',detail)
    local pits=node('pits','smoothstep',number('worn',.55),number('broken',.94),fine)
    local far=node('smooth','smoothstep',number('near',.16),number('far',.87),times('span',node('footprint','fwidth',v),'density'))
    local pores=mix('honed',pits,number('average',.20),far)
    local veins=mix('variegation',coarse,grain,number('balance',.42))
    local weather=mix('surface',veins,pores,number('pores',.46))
    local contrast=control('contrast','Veining depth','Mineral',bronze and .48 or .32,0,1)
    local gain=plus('chalk',times('staining',node('offset','sub',number('mean',.34),weather),contrast),number('unit',1))
    local colour=times('stone',albedo,gain)
    out('color',colour)
    out('roughness',mix('pitted',rough,number('dust',.93),times('cracks',pores,contrast)))
    bounce(colour)
    if bronze then
        track('roughness',.36,.18);track('metallic',.76,.96);track('contrast',.48,.19)
    else
        track('roughness',.71,.16);track('tint',{1,1,1},{.58,.68,.72})
    end
elseif k=='foliage' then
    out('color',albedo);out('roughness',sheen(.69,0));bounce(albedo)
    track('tint',{1,1,1},{1.14,1.22,.88})
elseif k=='tile' then
    out('color',albedo);out('roughness',sheen(.24,0))
    out('emission',times('underside',albedo,control('slip','Read in shade','Glaze',.22,0,1)))
    track('slip',.22,.58)
elseif k=='stream' or k=='water' then
    local fall=k=='stream'
    local x,y,z=coordinates()
    local rough=sheen(fall and .21 or .14,0)
    local speed=control('speed','Drift','Current',fall and 2.3 or .33,0,5)
    local t=times('phase',node('clock','time'),speed)
    local across=fall and plus('across',x,z) or x
    local along=fall and y or z
    local u=times('u',across,number('width',fall and 21.8 or .85))
    local v=plus('v',times('lengthwise',along,number('length',fall and 1.1 or 2.15)),t)
    local swells=node('swells','noise',uv('ribs',u,v))
    local stream=plus('rolling',v,times('turbulence',swells,number('bend',1.4)))
    local waves=node('waves','noise',times('chop',uv('wavelet',plus('rake',u,stream),v),number('pitch',2.91)))
    local slope=mix('skin',swells,waves,number('ripple',.40))
    local ridge=node('ridge','smoothstep',number('hollow',.55),number('peak',.85),slope)
    local foam=control('foam','White water','Current',fall and .74 or .29,0,1)
    local milk=control('milk','Aeration','Current',{.83,.99,1})
    local sparkle=times('crest',ridge,foam)
    local colour=mix('liquid',albedo,milk,sparkle)
    out('color',colour)
    out('emission',times('caustic',milk,times('silver',sparkle,number('shine',fall and .55 or .26))))
    out('roughness',mix('bubbles',rough,number('spray',.47),sparkle))
    local amp=control('amplitude','Chop','Current',fall and .12 or .18,0,.32)
    local half=number('middle',.5)
    local nx=plus('eastward',half,times('dx',node('break','sub',swells,half),amp))
    local ny=plus('northward',half,times('dy',node('ebb','sub',waves,half),amp))
    local one=number('one',1)
    out('normal_map',node('relief','vec4',nx,ny,one,one))
    local alpha=control('opacity','Coverage','Current',fall and .62 or .72,0,1)
    out('opacity',mix('coverage',alpha,one,sparkle))
    track('speed',fall and 2.3 or .33,fall and 3.4 or .76)
    track('foam',fall and .74 or .29,fall and 1 or .54)
else
    local power=({glow=3.2,beam=.16,portal=1,sky=1})[k]
    local powerControl=control('exposure','Radiance','Light',power,0,8)
    out('color',times('light',albedo,powerControl))
    track('exposure',power,k=='sky' and .64 or (k=='portal' and 1.15 or power*1.62))
end
push{op='node.remove',id='base'}
push{op='response.set',response={id=response,description='Local response - '..response,tracks=tracks}}
push{op='arrange'}
local patch=m.patch{revision=d.revision,edits=edits}
local info=review(patch)
if not info.diagnostics and p.mode=='save' then m.save{path=path,revision=patch.revision} end
return info



