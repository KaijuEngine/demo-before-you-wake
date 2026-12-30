-- Compare the same camera, including the actual diffuse dispatch flag.
local g=kaiju.game
g.pause()
g.resize{width=1280,height=720}
local function settle(n) for i=1,n do g.step(1) end end
local function shot(name)
    settle(10)
    g.checkpoint{name=name,entities={"Nikos"},fields={"position"}}
    local s=kaiju.render.settings{}
    local r=s.rayTracing
    return {quality=g.state().gameplay.quality,baked=s.effective.bakedGI and s.effective.bakedGI.enabled,
            live=s.effective.rayTracing.globalIllumination,dispatched=r.dispatched,
            traced=r.globalIllumination,reflections=r.reflections,backend=r.activeBackend}
end
local out={device=kaiju.render.capabilities{}}
assert(out.device.indirectEnabled and not out.device.forced,
       "Run on a GI-capable desktop without a KAIJU_RAY_TRACING override")
settle(4)
g.press("Return")
g.hold("W",25)
out.start=shot("01-baked")
g.press("Escape")
out.menu=shot("02-settings")
g.input{actions={{type="mouse_click",button="left",x=124,y=508}},settle_frames=2}
out.toggle=shot("03-realtime-settings")
g.press("Escape")
out.live=shot("04-realtime")
g.press("Escape")
g.press("5")
out.low=shot("05-low-realtime")
g.press("G")
out.lowBaked=shot("06-low-baked")
g.press("5")
g.press("5")
g.press("Escape")
out.restored=shot("07-restored")
assert(out.start.baked and not out.start.traced, "Did not start baked")
assert(out.toggle.traced and not out.toggle.baked and out.live.live, "Click did not switch to GI rays")
assert(out.low.quality==0 and out.low.traced and not out.low.reflections, "Low mode lost GI or kept reflections")
assert(out.lowBaked.baked and not out.lowBaked.traced, "Shortcut did not restore probes")
assert(out.restored.baked and not out.restored.traced and out.restored.quality==2, "Unexpected high lighting")
return out
