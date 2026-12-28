-- Before You Wake. Run the instrumented entry Stage paused at 20 Hz.
local g = kaiju.game
local part=kaiju.params().section or "bath"
assert(part=="bath" or part=="weigh" or part=="night" or part=="theatre" or part=="harbour" or part=="recovery" or part=="answer" or part=="all","Unknown route section")
g.pause()
g.resize{width=1280, height=720}

-- Keep gameplay timing in 60 Hz units. The driver runs a coarser fixed
-- simulation to fit the editor's 30-second wall-clock limit.
local stepDuration=g.state().simulation.step
local function ticks(n) return math.max(1,math.floor(n/(stepDuration*60)+.5)) end
local function hold(key,n) g.hold(key,ticks(n)) end
local function step(n) g.step(ticks(n)) end

local function state()
    return g.state().gameplay
end

local function snap(name, entities)
    if part=="all" and name~="pressure" then return {} end
    return g.checkpoint{
        name=name, entities=entities or {"Ten minutes","Sluice grille","Noria"},
        fields={"active","position","rotation"}
    }.entities
end

local function bath()
    -- Separate ticks give newly realised render targets a chance to bind.
    for i=1,4 do step(1) end
    g.press("Return")
    hold("W",75)
    snap("waterfall")
    hold("Down",36)
    step(100)
    snap("poppy")
    g.press("F")
    hold("Up",36)
    assert(state().flower, "Flower not picked up")

    hold("D",25)
    hold("W",91)
    hold("D",7)
    hold("Down",21)
    assert(string.find(state().prompt,"Spring"),"Missing spring collar")
    g.press("E")
    assert(not state().wheel, "Mismatched collars raised the grille")
    hold("D",17)
    g.press("E")
    step(35)
    assert(string.find(state().note,"Nikos"),"Tile missing")
    snap("request", {"Morning order","Spring collar","Wheel collar"})
    g.press("E")
    hold("D",18)
    g.press("Q")
    assert(state().wheel, "Matching collars did not feed the wheel")
    step(59)
    local lifted=snap("pressure")["Sluice grille"].position[2]
    assert(lifted>1.51, "The grille did not lift")
    hold("Up",21)
    hold("A",66)
    hold("W",125)
    snap("arcade", {"Arcade","Sluice grille"})
    hold("W",91)
    local at=state()
    assert(at.room==1 and at.eye[2]>6 and at.look[3]<-.98, "Missed upper arcade")
    return lifted
end

-- Each move uses real key input through the input map. Read the eye position back so a
-- changed wall or walkable width fails at the obstructed leg.
local function check(ok, message)
    local at=state()
    if not ok then
        error(message.." ("..at.eye[1]..", "..at.eye[2]..", "..at.eye[3]..") "..(at.prompt or "").." "..(at.caption or ""))
    end
end
local function wait(frames)
    while frames>0 do
        local n=math.min(120,frames)
        step(n)
        frames=frames-n
    end
end
local function face(south)
    if (state().look[3]>0)~=south then hold("Right",120) end
    check(math.abs(state().look[3])>.99, "Did not turn")
end
local function walk(axis,goal)
    local s=state()
    local delta=goal-s.eye[axis]
    local frames=math.floor(math.abs(delta)*60/3.2+.5)
    local positive=(delta>0)==(s.look[3]<0)
    local key=axis==1 and (positive and "D" or "A") or (positive and "S" or "W")
    while frames>0 do
        local n=math.min(frames,120)
        hold(key,n)
        frames=frames-n
    end
    check(math.abs(state().eye[axis]-goal)<.14,"Blocked on axis "..axis.." at goal "..goal)
end
local function x(goal) walk(1,goal) end
local function z(goal) walk(3,goal) end
local function use(key,down,times)
    if down~=0 then hold(down>0 and "Down" or "Up",math.abs(down)) end
    check(state().prompt~="", "No prompt for "..key)
    for i=1,times or 1 do
        g.press(key)
        if times and i<times then wait(21) end
    end
    if down~=0 then hold(down>0 and "Up" or "Down",math.abs(down)) end
end

local function weigh()
    local function retrieve()
        z(-2.54)
        use("F",21)
        check(state().winding,"Counterweight missing")
    end
    local entities={"Sounding weight","Pivoting main"}
    -- Hints progress through three levels. Reset must keep the earlier
    -- room's repair and inventory, reset position and close the note.
    local previous=""
    for i=1,3 do
        g.press("H")
        check(state().note~="" and state().note~=previous,"Hint did not advance")
        previous=state().note
    end
    g.press("R")
    local reset=state()
    check(reset.room==1 and reset.wheel and reset.flower and reset.note=="","Reset lost progress")
    retrieve()
    z(-6.54)
    use("F",26)
    check(not state().winding,"Weight still held at shallow shaft")
    wait(95)
    snap("shallow",entities)
    wait(159)
    check(not state().bridge,"Shallow throw moved bridge")
    retrieve()
    x(-12.19)
    z(-4.16)
    use("Q",13)
    x(-14.4)
    z(-6.45)
    use("F",26)
    check(not state().winding,"Weight still held at deep shaft")
    wait(364)
    check(state().bridge,"Deep throw missed the catch")
    z(-4.28)
    x(-10)
    retrieve()
    x(-8.32)
    hold("Right",69)
    hold("Down",12)
    snap("balcony", {"Arcade","Noria","Sluice grille"})
    hold("Up",12)
    hold("Left",69)
    z(-10.42)
    x(-10)
    snap("bridge",entities)
    z(-29.96)
    x(5.22)
end

local function night()
    use("Q",3)
    check(state().lit,"Lamp not powered")
    z(-28.52)
    x(8.93)
    z(-29.26)
    local shutters={"Quill 0","Quill 1","Reveal"}
    snap("shadow-wrong",shutters)
    check(not state().revealed,"Valve revealed before shutters aligned")
    use("Q",10,2)
    x(11.07)
    use("E",10,3)
    x(10)
    hold("Up",8)
    wait(45)
    check(state().revealed,"No shadow reveal")
    snap("shadow",shutters)
    hold("Down",8)
    z(-28.4)
    x(14)
    face(true)
    use("E",6)
    wait(35)
    check(state().ione and string.find(state().note,"husband"),"Missing address tile")
    snap("ione",shutters)
    g.press("E")
    x(10)
    face(false)
    z(-33.42)
    hold("Up",18)
    snap("valve",shutters)
    g.press("E")
    hold("Down",18)
    check(state().night,"Valve failed to open")
    face(true)
    z(-20)
end

local function theatre()
    local bells={"Western bell","Eastern bell","Ballast"}
    local function prime()
        x(12.5)
        z(-17.25)
        use("E",13)
        check(state().pulse>0,"No starting pulse")
    end
    prime()
    wait(381)
    check(not state().sync,"Bells latched on unbalanced splitter")
    x(14.84)
    use("F",27)
    check(state().cradled,"Weight absent from cradle")
    prime()
    wait(172)
    snap("gap",bells)
    wait(217)
    check(not state().sync,"Bells latched before shortcut")
    x(11.46)
    use("E",13)
    prime()
    wait(163)
    check(state().sync,"Bells did not latch")
    snap("morning",bells)
end

local function harbour()
    local bells={"Western bell","Eastern bell","Ballast"}
    x(15.75)
    snap("beside",bells)
    x(18.7)
    face(false)
    z(-22.12)
    x(22.14)
    snap("cliff",bells)
    x(18.7)
    z(-20.5)
    x(15.75)
    face(true)
    z(-11.3)
    snap("released",bells)
    x(12.55)
    z(-13.48)
    snap("resonance",bells)
    z(-11.3)
    x(12.97)
    z(-3.82)
    x(0)
    z(1.34)
    x(-3.23)
    face(false)
    use("Q",8)
    check(state().door,"Joint did not release")
    x(-4.65)
    snap("home",{"Home","Recovery"})
    hold("W",64)
    check(state().room==5,"Did not reach recovery")
end

local function recovery()
    x(-32.56)
    z(-3.42)
    use("E",13)
    check(state().placed,"Poppy missing from cup")
    hold("Down",13)
    snap("cup",{"Chipped lip","Heating return","Ten minutes"})
    hold("Up",13)
    x(-31.44)
    use("E",3)
    wait(21)
    use("E",3)
    wait(315)
    local room={"Chipped lip","Heating return","Ten minutes"}
    snap("answer",room)
    wait(275)
    check(state().answered,"No distant reply")
end

local function answer()
    local room={"Chipped lip","Heating return","Ten minutes"}
    x(-32)
    face(true)
    hold("W",111)
    check(state().room==4,"Did not emerge in courtyard")
    face(false)
    snap("return",room)
    x(-.42)
    z(1.5)
    hold("Right",18)
    hold("Up",8)
    snap("sun",room)
    wait(611)
    check(state().mode==3,"Credits did not roll")
    snap("credits",room)
end

-- Each request has a 30 s real-time limit. The companion driver keeps a
-- single game alive and submits the seven sections in order.
local grille
if part=="all" or part=="bath" then grille=bath() end
if part=="all" or part=="weigh" then weigh() end
if part=="all" or part=="night" then night() end
if part=="all" or part=="theatre" then theatre() end
if part=="all" or part=="harbour" then harbour() end
if part=="all" or part=="recovery" then recovery() end
if part=="all" or part=="answer" then answer() end
local finish=state()
local replay
if part=="answer" then
    g.press("Return")
    wait(10)
    replay=state()
    check(replay.room==0 and replay.mode==1 and not replay.wheel and not replay.bridge and
          not replay.flower and not replay.sync and not replay.answered,"Replay retained the old watch")
    snap("replay")
end
return {grille=grille, watch=finish, replay=replay}

