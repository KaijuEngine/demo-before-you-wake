-- One-time migration of the first WebGPU proof. New palette assets include decode.
local m=kaiju.material
local d=m.open{path='Content/Beyond.material'}
for _,n in ipairs(d.source.document.nodes) do
    if n.id=='decode' then return {id=d.id,revision=d.revision} end
end
local q=m.patch{revision=d.revision,edits={
    {op='node.add',node={id='decode',op='srgb_to_linear',args={'sampleRGB'}}},
    {op='connect',target='body',pin='a',source='decode'},
    {op='arrange'}
}}
assert(m.validate{}.valid)
m.save{revision=q.revision}
return {id=d.id,revision=q.revision}
