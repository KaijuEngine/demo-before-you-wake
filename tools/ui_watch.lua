local u=kaiju.ui
local p=kaiju.params()
local source=[==[<kui version="1">
  <prop name="closing" type="bool" default="false"/>
  <prop name="glints" type="bool" default="false"/>
  <prop name="opening" type="bool" default="true"/>
  <prop name="begin" type="string" default="Click to begin"/>
  <style>
    body { margin:0; color:#fff9e9; }
    .veil { position:absolute; left:0; top:0; width:107vh; height:100vh; }
    .bird { position:absolute; top:13vh; left:20.25vh; width:35vh; height:18.67vh; }
    .glints { opacity:0; animation:reflect 8s ease-in-out infinite; }
    @keyframes reflect {
      0%, 20%, 31%, 42%, 70%, 100% { opacity:0; }
      25%, 36%, 54% { opacity:.92; }
    }
    .title { position:absolute; top:33vh; left:8.25vh; width:59vh; height:18.94vh; }
    .line { position:absolute; left:4vh; width:67.5vh; text-align:center; }
    .rubric { top:55vh; font-size:1.9vh; color:#aadaD1; letter-spacing:4px; }
    .rule { position:absolute; left:24.75vh; width:26vh; height:1.82vh; top:60.3vh; }
    .begin { top:64.5vh; font-size:3.4vh; color:#fffae6; }
    .keys { top:71vh; color:#c9e4df; font-size:2.15vh; }
    .dedication { top:59.5vh; font-size:2.7vh; font-style:italic; color:#fff6db; }
    .again { top:69.5vh; font-size:2.8vh; color:#ffdfa0; }
    .credit { top:64.5vh; font-size:2.1vh; color:#c9e4df; }
    @media (max-height:670px) {
      .rubric {font-size:13px;letter-spacing:3px;}
      .keys, .credit {font-size:14px;}
      .begin {font-size:21px;}
      .dedication, .again {font-size:17px;}
    }
    @media (max-height:490px) {
      .rubric {font-size:11px;letter-spacing:2px;}
      .keys, .credit {font-size:12px;}
      .begin {font-size:18px;}
      .dedication, .again {font-size:14px;}
    }
    @media (max-width:75vh) {
      .veil { width:130vw; }
      .title { left:7vw; width:86vw; height:27.6vw; }
      .bird { left:26vw; width:48vw; height:25.6vw; }
      .line { left:2vw; width:96vw; }
      .rule { left:29vw; width:42vw; }
      .keys, .credit { font-size:3.6vw; }
    }
  </style>
  <body key="root">
    <img key="shore" class="veil" src="01a2b6bc-8fc7-71b5-a047-8a0de6eccb89"/>
    <img key="seal" if="opening" class="bird" src="01a2b6bc-90b0-750f-b952-ff38123c2c93"/>
    <img key="threshold" if="closing" class="bird" src="01a2b6c7-15bd-7ff2-980f-6f5d88643fb9"/>
    <img key="reflection" if="glints" class="bird glints" src="01a2b6c7-14c6-7fd9-b851-8ebb3d1caa86"/>
    <img key="title" class="title" src="01a2b6bc-91ba-7556-8579-6acb6fd5d51a"/>
    <div key="watch" class="line rubric" if="opening">THE SPRING WATCH</div>
    <div key="morning" class="line rubric" if="closing">THE FIRST MORNING</div>
    <img key="tide" class="rule" if="opening" src="01a2b6bc-929b-7769-8646-2f44da6fe749"/>
    <div key="prompt" class="line begin" if="opening">{begin}</div>
    <div key="help" class="line keys" if="opening">WASD    Walk       /       Esc    Settings</div>
    <div key="post" class="line dedication" if="closing">For the ones who waited up.</div>
    <div key="credit" class="line credit" if="closing">A game made with Kaiju Engine</div>
    <div key="replay" class="line again" if="closing">{begin}</div>
  </body>
</kui>]==]
local path="Content/UI/Watch.kui"
local d
if p.open then d=u.open{path=path}
elseif p.replace then
  d=u.open{path=path}
  d=u.patch{revision=d.revision,edits={{op="replace",value=source}}}
else d=u.create{path=path,source=source} end
if p.edit then d=u.patch{revision=d.revision,edits={{op="text", key=p.edit, value=p.value}}} end
local check = u.validate{data=p.data}
if p.save then u.save{revision=d.revision}
else
 kaiju.render.capture{target="ui",width=p.width or 1280,height=p.height or 720}
 u.preview{revision=d.revision,data=p.data}
end
return {valid=check.valid,revision=d.revision,path=path}
