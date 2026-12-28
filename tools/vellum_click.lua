-- Click the settings buttons on a real, paused native frame.
local g=kaiju.game
g.pause()
g.resize{width=1280,height=720}
local function shot(name)
    for i=1,5 do g.step(1) end
    g.checkpoint{name=name}
end
local function click(x,y)
    g.input{actions={{type="mouse_move",x=x,y=y},{type="mouse_click",button="left",x=x,y=y,hold_frames=3}},settle_frames=3}
end
g.step(4)
g.press("Return")
g.step(18)
g.press("Escape")
shot("pause")
local start=g.state().gameplay.quality
click(141,295)
click(126,412)
shot("changed")
assert(g.state().gameplay.mode==2 and g.state().gameplay.quality==(start+1)%3,"setting click")
click(126,547)
shot("armed")
g.press("Backspace")
shot("clear")
click(640,360)
shot("resume")
assert(g.state().gameplay.mode==1,"resume click")
return true

