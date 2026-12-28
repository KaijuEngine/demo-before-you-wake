-- Private instrumented comparison. Take the relocated weight and insert it.
local g,r=kaiju.game,kaiju.render
local report={}
g.pause()
g.resize{width=1280,height=720}
g.step(4)
g.press('Return')
g.press('Tab')
g.step(4)
local function snap(name)
    local p=r.profile{frames=20,settle=12}
    local s=g.state()
    g.checkpoint{name=name,width=1280,height=720,entities={'Western bell','Eastern bell','Ballast','Sounding weight'},fields={'active','position','rotation'}}
    report[name]={state=s.gameplay,view=s.camera,shadows=p.samples[20].localShadows,
        rays=p.samples[20].rayTracing,metrics=p.metrics}
end
local function use(key,down)
    g.hold('Down',down)
    if g.state().gameplay.prompt=='' then error('No target at '..g.state().gameplay.eye[1]) end
    g.press(key)
    g.hold('Up',down)
end
local function compare(name)
    snap(name)
    r.configure{rayTracing={enabled=false}}
    snap(name..'-raster')
    r.reset{}
end
use('F',20)
assert(g.state().gameplay.winding,'weight not collected')
g.hold('W',63)
use('F',27)
assert(g.state().gameplay.cradled,'weight not cradled')
g.hold('D',63)
use('E',13)
g.hold('A',19)
g.step(10)
snap('idle')
use('E',13)
assert(g.state().gameplay.pulse>0,'failed to start pulse')
g.hold('S',52)
g.step(34)
snap('travel')
g.step(95)
assert(g.state().gameplay.sync,'bells failed to synchronize')
compare('morning')
g.step(90)
snap('open')
return report
