-- Fired in Ione's workshop. Shapes are named for Motion FX editing.
-- See relief_maps.py for a closed-project rebuild and verification.
local p,m=kaiju.params(),kaiju.motion
local ch,paths=p.channel,p.paths
local saved={}
if p.exists then
 saved=m.open{path=p.path}
 local original=m.inspect().drawing
 assert(original.width==512 and original.height==256)
end
local shapes,tracks,params={},{},{}
local function ref(key) return {param=key} end
local function number(key,v,lo,hi)
 params[key]={type='number',min=lo or 0,max=hi or 1,default=v}
 return ref(key)
end
local function pigment(key,v)
 params[key]={type='color',default=v}
 return ref(key)
end
local cobalt=pigment('Cobalt','#113A62')
local ink=pigment('SocketInk','#062540')
local fired=pigment('FiredGold','#BC7531')
local butter=pigment('Ivory','#FFF1C6')
local sea=pigment('Patina','#206365')
local flash=pigment('Water',ch==2 and '#FFCB38' or '#47F9E2')
local ember=pigment('Ocher','#D7441A')
local bright=pigment('Sun','#FFFDCD')
local gold={linear={'#95602C','#F5C769'}}
local lapis={radial={'#184C70','#08213D'}}
local wash={radial={'#FFF4D4','#EDD29C'}}
local near=number('Near',ch==1 and 0 or 1)
local far=number('Far',ch==3 and .56 or 0)
local joint=number('Joint',ch==2 and .48 or 0)
local sel=number('Shortcut',ch==2 and 1 or 0)
local east=number('East',ch==1 and 0 or 1)
local west=number('West',0)
local latch=number('Latch',0)
local function add(id,kind,o)
 o.id=id o.type=kind shapes[#shapes+1]=o
 return o
end
local function disk(id,x,y,r,paint,alpha)
 return add(id,'circle',{x=x,y=y,radius=r,fill=paint,opacity=alpha})
end
local function band(id,x,y,w,h,paint)
 return add(id,'rect',{x=x,y=y,width=w,height=h,fill=paint})
end
local function stroke(id,cmd,w,paint,alpha)
 return add(id,'path',{commands=cmd,strokeWidth=w,stroke=paint,opacity=alpha,roundJoins=true,roundCaps=true})
end
local function daub(id,cmd,paint,alpha)
 return add(id,'path',{commands=cmd,strokeWidth=0,fill=paint,opacity=alpha})
end
local function animate(id,property,a,b,start,duration)
 tracks[#tracks+1]={id=id..'_'..property,target=id,property=property,from=a,to=b,
  start=start or 0,duration=duration or 1}
end
local function trail(id,cmd,progress,w,paint,start,duration,alpha)
 stroke(id,cmd,w,paint,alpha)
 animate(id,'trimEnd',0,progress,start,duration)
end
local function bed(id,cmd,width,alpha)
 stroke(id..'Edge',cmd,width+6,fired,alpha)
 stroke(id..'Fillet',cmd,width+3,gold,alpha)
 stroke(id..'Stone',cmd,width,ink,alpha)
 stroke(id..'Silt',cmd,width-7,sea,alpha)
end
local function thread(id,cmd,progress,alpha,start,duration)
 trail(id..'Water',cmd,progress,10,flash,start,duration,alpha)
 trail(id..'Milk',cmd,progress,3.3,bright,start,duration,alpha)
end
local function medallion(id,x,y,r,active)
 disk(id..'Outer',x,y,r,ink)
 disk(id..'Brass',x,y,r-2,gold)
 disk(id..'Face',x,y,r-6,lapis)
 if active then
  disk(id..'Arrive',x,y,r-5,bright,active)
  disk(id..'Strike',x,y,r-9,ember,active)
 end
end
local function shape(id,x,y,scale,angle,alpha,draw)
 local outer=shapes
 shapes={}
 draw()
 local children=shapes
 shapes=outer
 add(id,'group',{x=x,y=y,scale={scale,scale},rotation=angle,opacity=alpha,children=children})
end
local function half(id,s,colour,alpha)
 daub(id,{{'M',0,-8},{'Q',2*s,-8,4*s,-4},{'Q',10*s,-13,24*s,-13},
 {'Q',16*s,-3,5*s,3},{'L',11*s,18},{'L',0,8},{'Z'}},colour,alpha)
end
local function swallow(id,x,y,k,alpha)
 shape(id,x,y,k,0,alpha,function()
  half(id..'A',-1,butter)
  half(id..'B',1,butter)
 end)
end
local function ram(id,x,y,k,alpha)
 shape(id,x,y,k,0,alpha,function()
  for j=1,2 do
   local s=j==1 and -1 or 1
   stroke(id..'Horn'..j,{{'M',s*3,-3},{'C',s*12,-23,s*27,-8,s*16,2},
    {'C',s*11,6,s*6,1,s*12,-5}},5.6,butter)
  end
  daub(id..'FaceInk',{{'M',-8,-3},{'Q',0,-11,8,-3},{'L',4,13},{'Q',0,18,-4,13},{'Z'}},butter)
  disk(id..'Nose',0,11,2.1,ink)
 end)
end
local function bee(id,x,y,k,alpha)
 shape(id,x,y,k,0,alpha,function()
  for j=1,2 do
   local s=j==1 and -1 or 1
   daub(id..'Wing'..j,{{'M',s*5,0},{'C',s*12,-22,s*33,-7,s*15,-1},
    {'C',s*28,4,s*13,12,s*5,2},{'Z'}},butter)
   stroke(id..'Pin'..j,{{'M',0,-8},{'Q',s*4,-15,s*8,-15}},2.4,butter)
  end
  disk(id..'Head',0,-8,5,butter)
  daub(id..'Abdomen',{{'M',0,-5},{'C',10,-4,8,10,0,18},{'C',-8,10,-10,-4,0,-5},{'Z'}},butter)
  for i=0,1 do stroke(id..'Stripe'..i,{{'M',-7,1+6*i},{'L',7,1+6*i}},2.9,ink) end
 end)
end
local function collar(id,x,y,step)
 medallion(id,x,y,32)
 swallow(id..'Bird',x,y,.96,number(id..'Swallow',step==0 and 1 or 0))
 ram(id..'Goat',x,y,1.06,number(id..'Ram',step==1 and 1 or 0))
 bee(id..'Honey',x,y,.98,number(id..'Bee',step==2 and 1 or 0))
end

-- Twin running wavelets. Each pull of the brush is tapered, as on the cup.
band('Lip',0,0,512,256,ink)
band('Slip',4,4,504,248,gold)
band('Sea',7,7,498,242,cobalt)
band('Clay',13,32,486,192,fired)
band('Glaze',16,35,480,186,wash)
for row=0,1 do
 local s=row==0 and 1 or -1
 local y=row==0 and 30 or 226
 local wave={}
 local tips={}
 for i=0,11 do
  local x=s==1 and 16+i*40 or 496-i*40
  local l=i%3==0 and 18.5 or 17
  wave[#wave+1]={'M',x,y}
  wave[#wave+1]={'C',x+13*s,y-5*s,x+16*s,y-l*s,x+28*s,y-l*s}
  wave[#wave+1]={'Q',x+36*s,y-l*s,x+35*s,y-10*s}
  wave[#wave+1]={'C',x+31*s,y-14*s,x+23*s,y-6*s,x+40*s,y}
  wave[#wave+1]={'Q',x+23*s,y-1*s,x+25*s,y-12*s}
  wave[#wave+1]={'Q',x+18*s,y-2*s,x,y}
  wave[#wave+1]={'Z'}
  tips[#tips+1]={'M',x+4*s,y-8*s}
  tips[#tips+1]={'Q',x+9*s,y-18*s,x+16*s,y-17*s}
  tips[#tips+1]={'Q',x+12*s,y-10*s,x+4*s,y-8*s}
  tips[#tips+1]={'Z'}
 end
 daub('Tide'..row,wave,butter)
 daub('Seed'..row,tips,gold)
 local enter=ch==1 and 258 or 66
 local edge={{'M',495,y+s},{'L',enter+17,y+s},{'Q',enter,y+s,enter,y+17*s},
             {'L',enter,ch==1 and 75 or 128}}
 if ch==1 and row==1 then edge={{'M',495,y+s},{'L',17,y+s}} end
 if ch==2 then edge[#edge][2]=67 end
 stroke('Spine'..row,edge,5.5,cobalt)
 trail('Margin'..row,edge,1,2.7,flash,0,.48)
end
for edge=0,1 do
 local x=edge==0 and 26 or 486
 local s=edge==0 and 1 or -1
 for j=0,1 do
  local y=j==0 and 44 or 212
  local t=j==0 and 1 or -1
  daub('Petal'..edge..j,{{'M',x,y},{'Q',x+15*s,y+1*t,x+21*s,y+1*t},
   {'Q',x+9*s,y+6*t,x,y+21*t},{'Z'}},fired)
 end
end

if ch==0 then
 -- A falling spring can only pass a matched pair. Show both actual collars.
 bed('Pool',paths.pool,19)
 bed('Wheel',paths.mill,19)
 thread('Pool',paths.pool,near)
 thread('Wheel',paths.mill,joint)
 medallion('Feeder',65,128,38)
 local fall={}
 for i=0,2 do
  local x=52+i*10
  fall[#fall+1]={'M',x-5,111}
  fall[#fall+1]={'Q',x+4,111,x+4,119}
  fall[#fall+1]={'L',x+4,135}
 end
 stroke('Cascade',fall,5,bright)
 stroke('Surf',{{'M',44,142},{'Q',54,137,65,142},{'Q',74,147,86,141}},4,flash)
 medallion('Basin',439,77,35,east)
 for i=0,1 do
  local y=81+i*8
  stroke('Ripple'..i,{{'M',421,y},{'Q',429,y-6,439,y},{'Q',449,y+5,457,y}},4,butter)
 end
 daub('Tear',{{'M',439,57},{'Q',451,74,439,75},{'Q',427,74,439,57},{'Z'}},bright)
 medallion('BirdSeal',276,77,29)
 swallow('Swallow',276,77,.91)
 medallion('Mill',439,179,36,latch)
 shape('Noria',439,179,1,0,nil,function()
  disk('Oaks',0,0,22,butter)
  disk('Hollow',0,0,18,ink)
  local bars={}
  for i=0,3 do
   local a=i*math.pi/4
   local x,y=24*math.cos(a),24*math.sin(a)
   bars[#bars+1]={'M',-x,-y}
   bars[#bars+1]={'L',x,y}
  end
  stroke('Spokes',bars,4.5,butter)
  disk('Hub',0,0,6,gold)
 end)
 animate('Noria','rotation',0,number('Turn',0,0,360),.44,.56)
 collar('Source',220,179,0)
 collar('Outlet',330,179,2)
 for j=0,1 do
  local x=262+26*j
  local s=j==0 and 1 or -1
  stroke('Join'..j,{{'M',x-1*s,162},{'L',x+7*s,179},{'L',x-1*s,196}},4,ink)
 end
 disk('BusyDot',275,179,12,ember,number('Busy',0))
 stroke('BusySlash',{{'M',269,185},{'L',281,173}},4.5,bright,ref('Busy'))

elseif ch==1 then
 -- The deep left fall and shallow right fall leave the same inclined mouth.
 -- Each painted arc is an inference. Its wet length follows the live weight.
 local shallow=number('Shallow',1)
 local busy=number('Busy',0)
 local fall=number('Drop',0)
 local lower=number('Lower',0)
 for i,name in ipairs({'deep','shallow'}) do
  local selected=i==1 and sel or shallow
  local x=i==1 and 67 or 166
  local y=i==1 and 189 or 148
  local line=paths[name]
  bed('Well'..i,line,21)
  trail('Ready'..i,line,selected,6,flash)
  trail('Sink'..i,line,i==1 and fall or lower,13,bright)
  for j=1,(i==1 and 4 or 2) do
   local yy=y-j*17
   stroke('Measure'..i..'Cut'..j,{{'M',x-24,yy},{'L',x-18,yy}},3.6,fired)
  end
  medallion('WellRing'..i,x,y,16)
  disk('Mouth'..i,x,y,9,bright,selected)
  disk('MouthCore'..i,x,y,4,ink)
  medallion('Register'..i,x,75,32,selected)
  if i==1 then swallow('DeepStamp',x,75,.92) else ram('LowStamp',x,75,1.06) end
 end
 bed('Descent',paths.short,14)
 bed('Ascent',paths.long,14)
 thread('Ascent',paths.long,joint)
 thread('Descent',paths.short,far)
 -- Descriptive raised chisel marks below the rim denote the near miss.
 for i=0,2 do
  local x,y=435+4*i,138+20*i
  stroke('Impact'..i,{{'M',x-6,y-3},{'L',x+6,y+3}},6,ember)
 end
 stroke('MarkWall',{{'M',456,117},{'L',456,195},{'L',386,195}},5,fired)
 medallion('Catch',439,81,35,latch)
 disk('CatchRim',439,81,19,butter)
 disk('CatchCentre',439,81,14,ink)
 disk('CatchPin',439,81,8,bright)
 medallion('Pitch',258,178,26,east)
 stroke('PitchAxis',{{'M',248,188},{'L',268,168},{'L',256,168},{'M',268,168},{'L',268,180}},4,butter)
 medallion('Weight',258,78,28)
 disk('BrassWeight',258,80,15,gold)
 disk('Thumb',253,75,5,bright)
 stroke('WeightGrip',{{'M',251,66},{'Q',258,54,265,66}},4,gold)
 stroke('Stop',{{'M',246,166},{'L',270,190},{'M',246,190},{'L',270,166}},8,ember,busy)
 for i=0,2 do
  local y=114+i*12
  stroke('Fall'..i,{{'M',248,y},{'L',258,y+6},{'L',268,y}},4.5,fired)
 end

elseif ch==2 then
 -- A moving notch on each shutter matches the relief in plaster when upright.
 local open=number('Aligned',0)
 bed('Dawn',paths.left,17)
 bed('Dusk',paths.right,17)
 thread('Dawn',paths.left,near)
 thread('Dusk',paths.right,joint)
 medallion('Beacon',67,128,38,sel)
 bee('Lantern',67,128,1.07)
 for j=0,7 do
  local a=(j+.5)*math.pi*.25
  local dx,dy=math.cos(a),math.sin(a)
  stroke('Ray'..j,{{'M',67+41*dx,128+41*dy},{'L',67+50*dx,128+50*dy}},4.3,fired)
 end
 for i=1,2 do
  local halfName=i==1 and 'Left' or 'Right'
  local y=i==1 and 79 or 177
  local s=i==1 and -1 or 1
  local done=i==1 and east or west
  medallion(halfName,220,y,34,done)
  shape(halfName..'Shutter',220,y,1,number(halfName..'Rotation',i==1 and 0 or 135,-360,360),nil,function()
   half(halfName..'Pinion',s,butter)
   daub(halfName..'Index',{{'M',0,-28},{'L',-5,-19},{'L',5,-19},{'Z'}},bright)
  end)
  daub(halfName..'Alignment',{{'M',220,y-35},{'L',213,y-43},{'L',227,y-43},{'Z'}},fired)
 end
 medallion('Shadow',399,128,70)
 disk('Light',399,128,59,bright,sel)
 shape('Relief',399,125,2.32,0,nil,function()
  half('LeftGuide',-1,fired,.6)
  half('RightGuide',1,fired,.6)
  half('LeftQuill',-1,ink,east)
  half('RightQuill',1,ink,west)
 end)
 disk('ValveRim',399,128,14,bright,open)
 disk('ValvePlate',399,128,10,ember,open)
 disk('ValveOpened',399,128,7,flash,latch)
 disk('ValveHub',399,128,4,ink,open)
else
 -- West and east are named by their host's arrival fields. The third
 -- channel is the shortcut and only spans the gap after a successful pairing.
 bed('Far',paths.far,18)
 bed('Near',paths.near,18)
 bed('Joint',paths.joint,18,sel)
 thread('Far',paths.far,far)
 thread('Near',paths.near,near)
 thread('Joint',paths.joint,joint)
 for _,x in ipairs({236,366}) do
  medallion('Collar'..x,x,181,18)
  disk('Link'..x,x,181,9,bright,sel)
  disk('Aperture'..x,x,181,4,cobalt)
 end
 medallion('Feeder',64,131,34)
 swallow('Stamp',64,131,.98)
 for i=1,2 do
  local key=i==1 and 'East' or 'West'
  local y=i==1 and 75 or 181
  local active=i==1 and east or west
  medallion(key,439,y,35,active)
  stroke(key..'Bell',{{'M',423,y+9},{'Q',428,y+5,428,y-4},{'C',428,y-19,450,y-19,450,y-4},
      {'Q',450,y+5,455,y+9},{'L',423,y+9}},4.3,butter)
  disk(key..'Clapper',439,y+15,3.1,bright)
  disk(key..'Loop',439,y-16,3.1,bright)
  for j=0,1 do
   local s=j==0 and -1 or 1
   stroke(key..'Resonance'..j,{{'M',439+39*s,y-14},{'Q',439+48*s,y,439+39*s,y+14}},4.5,ember,active)
  end
 end
 for i=1,3 do
  local x=281+20*(i-1)
  disk('Vent'..i,x,150,6,sea)
  disk('Fired'..i,x,150,6,ember,latch)
 end
end
local source={version=1,width=512,height=256,duration=1,fps=30,parameters=params,shapes=shapes,
 tracks=tracks,moments={{id='Fork',time=.20},{id='Strike',time=1}}}
if p.exists then
 source.version=nil
 m.patch{revision=saved.draftRevision,edits={{op='document.update',values=source}}}
else
 m.draw(source)
end
local v=m.validate{times={0,.2,.52,.88,1}}
if not v.valid or not p.publish then return v end
return m.save{path=p.path,revision=saved.revision}

