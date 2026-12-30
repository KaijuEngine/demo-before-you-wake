local input = kaiju.input
local map = input.current()
local controls = {
  {"forward","W"}, {"back","S"}, {"left","A"}, {"right","D"},
  {"interact","E"}, {"carry","F"}, {"rotate","Q"}, {"hint","H"}, {"reset","R"},
  {"pause","Escape"}, {"begin","Enter"}, {"hud","Tab"},
  {"lookLeft","Left"}, {"lookRight","Right"}, {"lookUp","Up"}, {"lookDown","Down"},
  {"quieter","Minus"}, {"louder","Equal"},
  {"sensitivityDown","1"}, {"sensitivityUp","2"},
  {"narrow","3"}, {"wide","4"}, {"quality","5"}, {"motion","6"},
  {"captions","7"}, {"illumination","G"}, {"restart","8"}, {"cancel","Backspace"}
}
local names = {}
for _,a in ipairs(map.actions) do names[a.name] = true end
for _,c in ipairs(controls) do
  if not names[c[1]] then
    table.insert(map.actions,{name=c[1],bindings={{key=c[2]}}})
  end
end
for _,c in ipairs({{"lookX","pan_x"},{"lookY","pan_y"}}) do
  if not names[c[1]] then
    table.insert(map.actions,{name=c[1],bindings={{gesture=c[2]}}})
  end
end
local check = input.validate{actions=map.actions}
assert(check.valid, check.error)
if kaiju.params().save then input.save{revision=map.revision,actions=map.actions} end
return check
