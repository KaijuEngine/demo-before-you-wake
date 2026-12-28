local u=kaiju.ui
local p=kaiju.params()
local source=[==[<kui version="1">
  <style>
    body { margin:0; color:#fffaed; }
    .reticle { position:absolute; left:50%; top:50%; width:22px; height:22px; margin-left:-11px; margin-top:-11px; }
    .fill { position:absolute; left:0; top:0; width:100%; height:100%; }
    .band { box-sizing:border-box; position:absolute; left:17%; width:66%; }
    label { display:block; width:100%; text-align:center; }
    .instruction { bottom:15vh; left:24%; width:52%; padding:1.4vh 6vw; }
    .instruction label { font-size:2.55vh; }
    .compact { left:32%; width:36%; padding:1.2vh 4vw; }
    .short { left:37%; width:26%; padding:1.2vh 3vw; }
    .sound { bottom:4vh; padding:1.1vh 7vw; }
    .sound label { color:#d6eee7; font-size:2.5vh; font-style:italic; }
    .echo { left:26%; width:48%; padding:1.1vh 5vw; }
    .tile { top:7vh; left:22%; width:56%; background-color:rgba(248,232,201,.98); padding:3vh 4.4vw 2.4vh 4.4vw; }
    .left { position:absolute; top:0; left:.2vw; width:2.35vw; height:100%; }
    .right { position:absolute; top:0; right:.2vw; width:2.35vw; height:100%; }
    .line { position:absolute; left:3vw; width:50vw; height:1px; background-color:#af7545; }
    .head { top:1vh; }
    .foot { bottom:1vh; }
    .message { font-size:3.15vh; color:#0a3136; }
    .rubric { font-size:2.12vh; color:#9a311c; letter-spacing:3px; margin-top:.9vh; }
    @media (max-width:150vh) {
      .band { width:86%; left:7%; }
      .compact { left:24%; width:52%; }
      .short { left:31%; width:38%; }
      .echo { left:17%; width:66%; }
      .tile { width:74%; left:13%; padding:2.7vh 6vw 2.3vh 6vw; }
      .line { width:68vw; }
    }
    @media (max-height:700px) {
      .band { width:88%; left:6%; padding:7px 9vw; }
      .compact { left:19%; width:62%; padding:7px 6vw; }
      .short { left:27%; width:46%; padding:7px 4.5vw; }
      .echo { left:15%; width:70%; padding:7px 7vw; }
      .tile { width:80%; left:10%; padding:14px 5vw 12px 5vw; }
      .line { width:74vw; }
      .instruction { bottom:calc(4vh + 64px); }
      .instruction label { font-size:16px; }
      .sound label { font-size:15px; }
      .message { font-size:19px; }
      .rubric { font-size:14px; }
    }
    @media (max-height:450px) {
      .band { width:96%; left:2%; padding:4px 9vw; }
      .compact { left:10%; width:80%; padding:4px 9vw; }
      .short { left:23%; width:54%; padding:4px 5.5vw; }
      .echo { left:7%; width:86%; padding:4px 9vw; }
      .tile { top:4vh; width:88%; left:6%; padding:10px 5vw 8px 5vw; }
      .line { width:82vw; }
      .instruction { bottom:calc(4vh + 54px); }
      .instruction label { font-size:14px; }
      .sound label { font-size:13px; }
      .message { font-size:16px; }
      .rubric { font-size:13px; }
    }
    @media (max-width:90vh) {
      .band { left:3vw; width:94vw; padding:1vh 10vw; }
      .instruction { bottom:17vh; }
      .instruction label { font-size:4.1vw; }
      .sound label { font-size:3.7vw; }
      .tile { top:6vh; left:4vw; width:92vw; padding:2.5vh 7vw 2.1vh 7vw; }
      .left, .right { width:4vw; }
      .line { width:82vw; left:5vw; }
      .message { font-size:4.4vw; }
      .rubric { font-size:3.5vw; }
    }
    .afloat { bottom:81vh; }
  </style>
  <body key="root">
    <div key="dot" bind="dot" class="reticle">
      <img key="bearing" class="fill" src="01a2b6bc-9656-78a9-92fe-b165350141f1"/>
    </div>
    <div key="instruction" id="instruction" bind="instruction" class="band instruction">
      <img key="touch" class="fill" src="01a2b6bc-9569-7863-9493-3734fb04a4da"/>
      <label key="prompt" bind="prompt">E / Q    Spring   /   Swallow</label>
    </div>
    <div key="sound" id="sound" bind="sound" class="band sound">
      <img key="echo" class="fill" src="01a2b6bc-947b-793d-89db-0a3e3474bced"/>
      <label key="caption" bind="caption">Two quick taps. One slow.</label>
    </div>
    <div key="tile" bind="tile" class="band tile">
      <div key="intaglio" bind="intaglio" class="fill"><img key="stamp" class="fill" src="01a2b6bc-9768-7707-add5-b88020ce8457"/></div>
      <img key="west" class="left" src="01a2b6bc-9387-795a-827d-2d5f39fef312"/>
      <img key="east" class="right" src="01a2b6bc-9387-795a-827d-2d5f39fef312"/>
      <div key="upper" class="line head"></div>
      <div key="lower" class="line foot"></div>
      <label key="note" bind="note" class="message">Wake me ten minutes before my wife. I owe her a flower.</label>
      <label key="rubric" bind="rubric" class="rubric">NIKOS</label>
    </div>
  </body>
</kui>]==]
local path="Content/UI/Letters.kui"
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
