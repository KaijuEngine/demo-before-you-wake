-- Separate ray-compatible material graphs, with shared relief convention.
local p,m=kaiju.params(),kaiju.material
local d=m.create{}
local glass=p.label=='Hyalos'
local ink=p.label=='Ostraca'
local edits={}
local function edit(e) edits[#edits+1]=e end
local function op(id,name,...)
 local node={id=id,op=name}
 if select('#',...)>0 then node.args={...} end
 edit{op='node.add',node=node}
 return id
end
local function out(name,source)
 edit{op='connect',source=source,target='@output',pin=name}
end
local function control(id,label,kind,value,hi)
 local s={id=id,label=label,type=kind,group='Kiln'}
 if kind=='texture2d' or kind=='sampler' then s.asset=value
 elseif kind=='float' then s.default={value}; s.range={0,hi or 1}
 else s.default=value end
 edit{op='parameter.add',parameter=s}
 edit{op='node.add',node={id=id,op='param',ref=id}}
 return id
end
edit{op='settings',settings={name=ink and 'Ostraca - carbon and slip' or glass and 'Hyalos - drawn milk glass' or 'Opus - swallows over the bay',domain='surface',pbr=true,shadows=true,twoSided=glass,blend='opaque'}}
local tint=control('tint','Kiln tint','color',{1,1,1})
local rough=control('roughness','Polish','float',glass and .38 or .61)
local emission=control('glow','Light behind the pane','float',ink and .114 or glass and .72 or .042,2)
local metal=control('metallic','Mineral sheen','float',glass and .03 or .074)
local filter=control('filter','Sampling','sampler','Linear')
local uv=op('uv','uv')
local color=control('albedo','Enamel','texture2d',p.maps.Inlay)
local relief=control('relief','Chisel marks','texture2d',p.maps.Cut)
local decoded=op('decode','srgb_to_linear',op('kiln','rgb',op('sampled','sample',color,filter,uv)))
local pigment=op('body','mul',tint,op('grain','rgb',op('paint','vertex_color')))
local base=op('finished','mul',pigment,decoded)
out('color',base);out('emission',op('through','mul',emission,base))
out('normal_map',op('cut','sample',relief,filter,uv))
out('roughness',rough);out('metallic',metal)
edit{op='node.remove',id='base'}
local function track(id,a,b)
 return {parameter=id,keys={{position=0,mode='smooth',value={a}},{position=1,mode='smooth',value={b}}}}
end
edit{op='response.set',response={id=ink and 'carbon' or glass and 'morning' or 'damp',description=ink and 'Show the dark slip after washing' or glass and 'Admit light from the room' or 'Carry a sheen of water',tracks={
 track('roughness',glass and .38 or .61,glass and .29 or .21),track('glow',ink and .07 or glass and .45 or .04,ink and .226 or glass and 1.31 or .074)}}}
edit{op='arrange'}
local r=m.patch{revision=d.revision,edits=edits}
assert(m.validate{}.valid)
m.save{path=p.path,revision=r.revision}
return true

