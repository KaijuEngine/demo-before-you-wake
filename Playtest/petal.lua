-- Before You Wake, opening study. Run the instrumented game at 60 Hz.
-- Record the same Stage object on either side of the bronze arch.
local g=kaiju.game
local result={}
g.pause()
g.resize{width=1280,height=720}
g.step(4)
g.press("Return")
g.press("Tab")
local function state() return g.state().gameplay end
local function untilTime(t)
    local dt=g.state().simulation.step
    local n=math.floor((t-state().time)/dt+.5)
    if n>0 then g.step(n) end
end
local function record(name)
    local s=state()
    local q=g.checkpoint{name=name,width=1280,height=720,
        entities={"Ten minutes","Rain","Mouth"},fields={"position","rotation","active"}}
    result[name]={time=s.time,eye=s.eye,look=s.look,flower=s.flower,position=q.entities["Ten minutes"].position}
    return result[name].position
end
g.hold("W",72)
g.hold("Up",5)
local high=record("01-lip")
untilTime(1.93)
local fall=record("02-drop")
untilTime(2.19)
local approach=record("03-ring")
untilTime(2.32)
local emerging=record("04-beak")
untilTime(2.54)
local floating=record("05-spray")
g.hold("Down",34)
local landing=record("06-landing")
untilTime(3.95)
local resting=record("07-water")
assert(high[2]>fall[2] and fall[2]>approach[2],"gravity before the joint")
assert(high[3]<-24 and emerging[3]>5 and floating[3]>emerging[3],"forward motion through the joint")
assert(math.abs(resting[2]-.079)<.015,"not settled on the surface")
g.press("F")
assert(state().flower,"flower not collected")
g.step(5) -- let the visibility change reach the presented frame
record("08-pocket")
return result
