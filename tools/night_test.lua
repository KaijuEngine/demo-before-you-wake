-- Private lighting diagnostic. The copied Stage places Nikos at 5.28, 1.6, -30.
local g,r=kaiju.game,kaiju.render
local report={}
g.pause()
g.resize{width=1280,height=720}
g.step(3)
g.press('Return')
g.press('Tab')
g.step(5)
local function snap(name)
    local p=r.profile{frames=8,settle=8}
    local s=g.state()
    g.checkpoint{name=name,width=1280,height=720,entities={'Quill 0','Quill 1','Inspection lamp','Reveal'},fields={'active','position','rotation'}}
    report[name]={state=s.gameplay,view=s.camera,shadows=p.samples[8].localShadows,
        rays=p.samples[8].rayTracing,metrics=p.metrics}
end
snap('cold')
g.press('Q')
g.step(18)
g.hold('S',28)
g.hold('D',68)
g.hold('W',14)
g.step(8)
snap('before')
g.press('Q')
g.step(4)
snap('moving')
g.press('Q')
g.step(20)
g.hold('D',40)
g.step(8)
snap('half')
g.press('E'); g.step(18)
g.press('E'); g.step(18)
g.press('E')
g.hold('A',20)
g.hold('Up',5)
g.step(20)
snap('aligned')
g.hold('W',78)
g.hold('Up',13)
g.step(8)
snap('valve')
r.configure{rayTracing={enabled=false}}
snap('raster')
r.reset{}
g.press('Escape');g.press('5');g.press('Return')
g.step(7)
snap('low')
g.hold('Down',18)
g.hold('S',78)
g.hold('D',20)
g.press('Q')
g.step(18)
snap('misaligned')
return report

