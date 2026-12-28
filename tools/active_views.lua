-- Measure gameplay while the simulation and the detached views are advancing.
local g,r=kaiju.game,kaiju.render
local report={}
g.pause()
g.resize{width=1920,height=1080}
g.step(4)
g.press('Return')
local function live(name,w,h)
    g.step(6)
    r.profile{frames=3,settle=10}
    local start=g.state()
    assert(start.framebuffer.width==w and start.framebuffer.height==h)
    g.resume()
    local p=r.profile{frames=180,settle=30}
    g.pause()
    local stop=g.state()
    local samples={}
    for _,f in ipairs(p.samples) do
        samples[#samples+1]={gpuMS=f.gpuMS,wallMS=f.wallMS,shadows=f.localShadows.draws,
            instances=f.rayTracing.instances}
    end
    g.checkpoint{name=name,width=w,height=h}
    report[name]={metrics=p.metrics,quality=stop.gameplay.quality,framebuffer=stop.framebuffer,
        start=start.gameplay,stop=stop.gameplay,view=stop.camera,rays=p.samples[180].rayTracing,samples=samples}
    assert(stop.gameplay.time>start.gameplay.time,'Simulation failed to advance')
end
g.hold('W',75)
g.hold('Left',12)
live('mouth',1920,1080)
g.hold('Right',12)
g.hold('D',25)
g.hold('W',91)
g.hold('D',7)
g.hold('Down',21)
g.press('E')
g.hold('D',35)
g.press('Q')
assert(g.state().gameplay.wheel,'Pair failed to feed the wheel')
g.step(59)
g.hold('Up',21)
g.hold('A',66)
g.hold('W',125)
live('arcade',1920,1080)
g.press('Escape')
g.press('5')
g.press('Return')
g.resize{width=1280,height=720}
live('arcade-low',1280,720)
return report

