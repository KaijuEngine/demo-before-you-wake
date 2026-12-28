local u=kaiju.ui
local p=kaiju.params()
local source=[==[<kui version="1">
  <prop name="sensitivity" type="string" default="100%"/>
  <prop name="fov" type="string" default="68"/>
  <prop name="volume" type="string" default="90%"/>
  <prop name="quality" type="string" default="High"/>
  <prop name="motion" type="string" default="Off"/>
  <prop name="captions" type="string" default="On"/>
  <prop name="confirm" type="string" default="Replay from the bath"/>
  <prop name="resume" type="string" default="Click to resume"/>
  <action name="explain"/>
  <action name="clearHelp"/>
  <action name="settingDown"/>
  <action name="adjust"/>
  <prop name="guide" type="string" default="Click or press a key"/>
  <style>
    body { margin:0; background-color:rgba(4,17,23,.52); color:#fff7df; }
    .veil { position:absolute; top:0; left:0; width:140vh; height:100vh; }
    .card { position:absolute; top:4vh; left:8vh; width:72vh; height:92vh; background-color:rgba(4,26,34,.77); }
    .panel { position:absolute; top:0; left:7%; width:86%; height:100%; }
    .seal { position:absolute; right:0; top:3.2vh; height:10vh; width:18.75vh; }
    .heading { position:absolute; left:0; top:3vh; width:70%; font-size:4.5vh; }
    .rubric { position:absolute; left:.2%; top:10vh; width:70%; letter-spacing:3px; font-size:1.85vh; color:#eac27c; }
    .rule { position:absolute; width:100%; height:1px; background-color:#496b69; }
    .ruleA { top:15vh; }
    .ruleB { top:32.4vh; width:20%; }
    .ruleLeft { left:0; }
    .ruleRight { right:0; }
    .guide { position:absolute; display:block; left:20%; width:60%; top:30.75vh; text-align:center; font-size:2.08vh; color:#ecbe82; }
    .ruleC { top:68vh; }
    .edge { position:absolute; width:100%; height:2px; background-color:#c79458; }
    .top { top:0; }
    .bottom { bottom:0; }
    .control { position:absolute; width:32%; font-size:2.25vh; }
    .legend { position:absolute; top:0; left:0; width:43%; color:#b7e2db; text-align:center; background-color:#1d474e; }
    .action { position:absolute; top:0; left:51%; width:49%; color:#f5ecd9; }
    .row { position:absolute; width:100%; left:0; height:4.35vh; font-size:2.6vh; }
    .number { position:absolute; box-sizing:border-box; margin:0; padding:0; border:0px solid transparent; top:0; height:4vh; font-size:2.38vh; text-align:center; color:#fff2ca; background-color:#2a5258; cursor:pointer; border-radius:3px; }
    .solo { left:0; width:13.8%; }
    .first { left:0; width:6.4%; }
    .second { left:7.4%; width:6.4%; }
    .number:hover, .number:focus-visible { color:#08232e; background-color:#f4cf8b; }
    .number:active { color:#fff8dd; background-color:#af4a2a; }
    .number.keydown { color:#102d36; background-color:#ffe2ad; }
    .resume:hover { color:#ffd39a; }
    .name { position:absolute; top:0; left:16.5%; width:59%; }
    .value { display:block; position:absolute; top:0; right:0; width:26%; color:#ffd490; text-align:right; }
    .restart { top:70vh; font-size:2.38vh; color:#ffab8d; }
    .restart .name { display:block; width:83%; }
    .tide { position:absolute; top:77vh; width:40%; left:30%; height:1.68vh; }
    .resume { position:absolute; left:0; top:81vh; width:100%; text-align:center; font-size:3.25vh; }
    .control0 { top:17vh; left:0%; }
    .control1 { top:17vh; left:34%; }
    .control2 { top:17vh; left:68%; }
    .control3 { top:22vh; left:0%; }
    .control4 { top:22vh; left:34%; }
    .control5 { top:22vh; left:68%; }
    .control6 { top:27vh; left:0%; }
    .control7 { top:27vh; left:34%; }
    .control8 { top:27vh; left:68%; }
    .sensitivity { top:35.00vh; }
    .fov { top:40.45vh; }
    .volume { top:45.90vh; }
    .quality { top:51.35vh; }
    .motion { top:56.80vh; }
    .captions { top:62.25vh; }
    @media (max-height:640px) {
      .card { left:5vh; width:450px; }
      .rubric { font-size:12px; letter-spacing:2px; }
      .heading { font-size:26px; }
      .control { font-size:14px; }
      .row { font-size:16px; }
      .number { font-size:15px; height:4.3vh; }
      .guide { font-size:13px; top:30.6vh; }
      .restart { font-size:15px; }
      .resume { font-size:20px; }
    }
    @media (max-height:450px) {
      .heading { font-size:20px; }
      .rubric { font-size:11px; }
      .control { font-size:13px; }
      .row { font-size:14px; }
      .legend { background-color:transparent; }
      .control0, .control1, .control2 { top:16.5vh; }
      .control3, .control4, .control5 { top:21vh; }
      .control6, .control7, .control8 { top:25.5vh; }
      .number { font-size:13px; height:4.65vh; }
      .guide { font-size:12px; top:30.2vh; }
      .restart { font-size:13px; }
      .resume { font-size:17px; }
    }
    @media (max-width:480px), (max-width:85vh) {
      .card { left:2vw; width:96vw; }
      .heading { font-size:6vw; }
      .seal { width:24vw; height:12.8vw; }
      .rubric { font-size:3vw; letter-spacing:1px; }
      .control { font-size:3.3vw; }
      .row { font-size:3.8vw; }
      .number { font-size:3.6vw; }
      .guide {font-size:3vw;}
      .restart { font-size:3.5vw; }
      .resume { font-size:4.5vw; }
    }
  </style>
  <body key="root">
    <img key="shore" class="veil" src="01a2b6bc-8fc7-71b5-a047-8a0de6eccb89"/>
    <div key="card" class="card">
      <div key="upper" class="edge top"></div>
      <div key="lower" class="edge bottom"></div>
      <div key="panel" class="panel">
        <img key="seal" class="seal" src="01a2b6bc-90b0-750f-b952-ff38123c2c93"/>
        <div key="headline" class="heading">Watch paused</div>
        <div key="rubric" class="rubric">SETTINGS   /   CONTROLS</div>
        <div key="ruleA" class="rule ruleA"></div>
        <div key="ruleB" class="rule ruleB ruleLeft"></div>
        <div key="ruleD" class="rule ruleB ruleRight"></div>
        <label key="guide" bind="guide" class="guide">{guide}</label>
        <div key="ruleC" class="rule ruleC"></div>
      <div key="slot0" class="control control0">
        <div key="control0" class="legend">WASD</div>
        <div key="action0" class="action">Walk</div>
      </div>
      <div key="slot1" class="control control1">
        <div key="control1" class="legend">Mouse</div>
        <div key="action1" class="action">Look</div>
      </div>
      <div key="slot2" class="control control2">
        <div key="control2" class="legend">Tab</div>
        <div key="action2" class="action">HUD</div>
      </div>
      <div key="slot3" class="control control3">
        <div key="control3" class="legend">E</div>
        <div key="action3" class="action">Use</div>
      </div>
      <div key="slot4" class="control control4">
        <div key="control4" class="legend">Q</div>
        <div key="action4" class="action">Turn</div>
      </div>
      <div key="slot5" class="control control5">
        <div key="control5" class="legend">F</div>
        <div key="action5" class="action">Carry</div>
      </div>
      <div key="slot6" class="control control6">
        <div key="control6" class="legend">H</div>
        <div key="action6" class="action">Hint</div>
      </div>
      <div key="slot7" class="control control7">
        <div key="control7" class="legend">R</div>
        <div key="action7" class="action">Reset</div>
      </div>
      <div key="slot8" class="control control8">
        <div key="control8" class="legend">Esc</div>
        <div key="action8" class="action">Pause</div>
      </div>
      <div key="sensitivity" class="row sensitivity">
        <button key="sensitivityDownButton" id="sensitivityDown" class="number first" data-action="sensitivityDown" data-help="Lower sensitivity"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">1</button>
        <button key="sensitivityUpButton" id="sensitivityUp" class="number second" data-action="sensitivityUp" data-help="Raise sensitivity"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">2</button>
        <div key="sensitivityTitle" class="name">Sensitivity</div>
        <label key="sensitivityValue" bind="sensitivityValue" class="value">{sensitivity}</label>
      </div>
      <div key="fov" class="row fov">
        <button key="narrowButton" id="narrow" class="number first" data-action="narrow" data-help="Narrow the field of view"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">3</button>
        <button key="wideButton" id="wide" class="number second" data-action="wide" data-help="Widen the field of view"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">4</button>
        <div key="fovTitle" class="name">Field of view</div>
        <label key="fovValue" bind="fovValue" class="value">{fov}</label>
      </div>
      <div key="volume" class="row volume">
        <button key="quieterButton" id="quieter" class="number first" data-action="quieter" data-help="Lower volume"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">-</button>
        <button key="louderButton" id="louder" class="number second" data-action="louder" data-help="Raise volume"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">+</button>
        <div key="volumeTitle" class="name">Volume</div>
        <label key="volumeValue" bind="volumeValue" class="value">{volume}</label>
      </div>
      <div key="quality" class="row quality">
        <button key="qualityButton" id="quality" class="number solo" data-action="quality" data-help="Cycle image quality"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">5</button>
        <div key="qualityTitle" class="name">Quality</div>
        <label key="qualityValue" bind="qualityValue" class="value">{quality}</label>
      </div>
      <div key="motion" class="row motion">
        <button key="motionButton" id="motion" class="number solo" data-action="motion" data-help="Toggle reduced motion"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">6</button>
        <div key="motionTitle" class="name">Reduced motion</div>
        <label key="motionValue" bind="motionValue" class="value">{motion}</label>
      </div>
      <div key="captions" class="row captions">
        <button key="captionsButton" id="captions" class="number solo" data-action="captions" data-help="Toggle sound captions"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">7</button>
        <div key="captionsTitle" class="name">Captions</div>
        <label key="captionsValue" bind="captionsValue" class="value">{captions}</label>
      </div>
        <div key="restart" class="row restart">
                  <button key="restartButton" id="restart" class="number solo" data-action="restart" data-help="Restart this watch"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">8</button>
          <label key="confirm" bind="confirm" class="name">{confirm}</label>
        </div>
        <img key="flourish" class="tide" src="01a2b6bc-929b-7769-8646-2f44da6fe749"/>
        <div key="resume" class="resume">{resume}</div>
      </div>
    </div>
  </body>
</kui>]==]
local path="Content/UI/Interval.kui"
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
