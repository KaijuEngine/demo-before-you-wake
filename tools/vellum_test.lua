local g=kaiju.game
g.pause()
g.resize{width=1280,height=720}
local function shot(name) return g.checkpoint{name=name} end
local function hold(key,n) g.hold(key,n) end
local function step(n) g.step(n) end
for i=1,4 do step(1) end
shot("cover")
g.press("Return")
hold("W",75)
shot("waterfall")
hold("Down",36)
step(100)
shot("poppy")
g.press("F")
hold("Up",36)
hold("D",25)
hold("W",91)
hold("D",7)
hold("Down",21)
shot("prompt")
g.press("E")
hold("D",17)
g.press("E")
step(35)
assert(string.find(g.state().gameplay.note,"Nikos"),"Tile missing")
shot("signed")
g.press("E")
step(3)
g.press("H")
step(6)
shot("hint")
g.press("Escape")
step(6)
shot("pause")
return true

