-- Migrate the first vertex-alpha prototype to Studio's ray-compatible products.
-- The indirect and albedo textures share unmodified UV0, as required for rays.
local m,p=kaiju.material,kaiju.params()
local d=m.open{path=p.path}
for _,v in ipairs(d.source.document.parameters) do
    if v.id=='apron' then return {id=d.id,revision=d.revision} end
end
assert(#d.protections==0 and #d.locks==0)
local edits={}
local function push(e) edits[#edits+1]=e end
local function node(id,op,...)
    push{op='node.add',node={id=id,op=op,args={...}}}
    return id
end
local function output(pin,value)
    push{op='connect',source=value,pin=pin,target='@output'}
end
local function texture(id,asset,label)
    push{op='parameter.add',parameter={id=id,type=id=='filter' and 'sampler' or 'texture2d',asset=asset,group='Bake',label=label}}
    push{op='node.add',node={id=id,op='param',ref=id}}
    if id~='filter' then
        return node(id..'Sample','sample',id,'filter','uv0')
    end
end
local foliage=p.kind=='Myrtle'
local bronze=p.kind=='Bronze'
local retain={paint=true,pigment=true,tint=true,body=true,bounce=true,roughness=true,metallic=true}
for i=#d.source.document.nodes,1,-1 do
    local n=d.source.document.nodes[i]
    if not retain[n.id] then push{op='node.remove',id=n.id} end
end
if not foliage then
    push{op='parameter.remove',id='contrast'}
    push{op='parameter.remove',id='scale'}
end
push{op='node.add',node={id='uv0',op='uv'}}
texture('filter','Linear','Filter')
local light=node('irradiance','rgb',texture('apron',p.maps.Return,'Diffuse return field'))
output('emission',node('bouncedLight','mul','body',node('indirect','mul',light,'bounce')))
if not foliage then
    local key=bronze and 'Patina' or 'Calcite'
    local grain=node('colour','rgb',texture('grain',p.maps[key],'Mineral deposit'))
    output('color',node('surfacing','mul','body',grain))
    output('normal_map',texture('relief',p.maps[key..'Relief'],'Pores and etching'))
end
output('roughness','roughness')
if bronze then
    push{op='response.set',response={id='polish',description='Brighten the areas where a hand rests',tracks={
        {parameter='roughness',keys={{position=0,mode='smooth',value={.36}},{position=1,mode='smooth',value={.18}}}},
        {parameter='metallic',keys={{position=0,mode='smooth',value={.76}},{position=1,mode='smooth',value={.96}}}}
    }}}
end
push{op='arrange'}
local q=m.patch{revision=d.revision,edits=edits}
assert(m.validate{}.valid)
m.save{revision=q.revision}
return {id=d.id,revision=q.revision}

