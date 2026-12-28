-- Before You Wake, instrumented desktop comparison.
-- Launch on a fresh game. The camera moves solely through the action map.
local g,r=kaiju.game,kaiju.render
local report={views={}}
g.pause()
g.resize{width=1920,height=1080}
g.step(4)
g.press('Return')
g.press('Tab')
g.step(6)
report.capabilities=r.capabilities{}
report.settings=r.settings{}.effective
local function study(name,w,h,count)
    r.profile{frames=2,settle=10}
    local s=g.state()
    local frame=s.framebuffer
    assert(frame.width==w and frame.height==h,"Unsettled resize before "..name)
    local profile=r.profile{frames=count,settle=24}
    local traces,cache,slow={},0,0
    for _,sample in ipairs(profile.samples) do
        local shadow=sample.localShadows
        cache=cache+shadow.cached
        slow=slow+shadow.deferred
        traces[#traces+1]={wallMS=sample.wallMS,gpuMS=sample.gpuMS,shadows=shadow.draws,
            instances=sample.rayTracing.instances}
    end
    local final=profile.samples[#profile.samples]
    g.checkpoint{name=name,width=w,height=h}
    report.views[name]={eye=s.camera.position,target=s.camera.lookAt,framebuffer=frame,
        gameplay=s.gameplay,rays=final.rayTracing,frames=#profile.samples,samples=traces,
        localShadows=final.localShadows,cachedFaces=cache,deferredFaces=slow,metrics=profile.metrics}
end
local function compare(view)
    study(view..'-rays',1920,1080,60)
    r.configure{rayTracing={enabled=false}}
    study(view..'-raster',1920,1080,60)
    r.reset{}
end
compare('bath')
g.hold('W',90)
g.hold('Left',12)
g.step(12)
compare('cascade')
g.press('Escape')
g.press('5')
g.press('Return')
g.resize{width=1280,height=720}
g.step(8)
study('cascade-low',1280,720,60)
return report

