-- Trace the sanctuary as a single fixed sky visibility field.
-- Leave direct shadows and camera AO independent. Preserve the native RT profile.
local r=kaiju.render
local function scope(platform)
    local where={platform=platform}
    local opts={stage=true,platform=platform,skylight={resolution=48,distance=58}}
    r.configure(opts)
    r.bake{platform=platform,center={-6,3,-11}}
    local s=r.settings(where)
    assert(s.bake.matches and s.effective.skylight.mode=="baked")
    return {skylight=s.effective.skylight,rays=s.effective.rayTracing,grid=s.bake}
end
local a=scope("windows")
local b=scope("")
r.save{}
return {desktop=a,default=b}
