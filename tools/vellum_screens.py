"""Kaiju UI Studio design masters. Replaceable illustrations and live bindings."""
def watch():
    return """<kui version="1">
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
    <img key="shore" class="veil" src=":Seaward:"/>
    <img key="seal" if="opening" class="bird" src=":Porcelain:"/>
    <img key="threshold" if="closing" class="bird" src=":Threshold:"/>
    <img key="reflection" if="glints" class="bird glints" src=":Glint:"/>
    <img key="title" class="title" src=":FirstLight:"/>
    <div key="watch" class="line rubric" if="opening">THE SPRING WATCH</div>
    <div key="morning" class="line rubric" if="closing">THE FIRST MORNING</div>
    <img key="tide" class="rule" if="opening" src=":Tide:"/>
    <div key="prompt" class="line begin" if="opening">{begin}</div>
    <div key="help" class="line keys" if="opening">WASD    Walk       /       Esc    Settings</div>
    <div key="post" class="line dedication" if="closing">For the ones who waited up.</div>
    <div key="credit" class="line credit" if="closing">A game made with Kaiju Engine</div>
    <div key="replay" class="line again" if="closing">{begin}</div>
  </body>
</kui>"""

def letters():
    return """<kui version="1">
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
      <img key="bearing" class="fill" src=":Bearing:"/>
    </div>
    <div key="instruction" id="instruction" bind="instruction" class="band instruction">
      <img key="touch" class="fill" src=":Touch:"/>
      <label key="prompt" bind="prompt">E / Q    Spring   /   Swallow</label>
    </div>
    <div key="sound" id="sound" bind="sound" class="band sound">
      <img key="echo" class="fill" src=":Sounding:"/>
      <label key="caption" bind="caption">Two quick taps. One slow.</label>
    </div>
    <div key="tile" bind="tile" class="band tile">
      <div key="intaglio" bind="intaglio" class="fill"><img key="stamp" class="fill" src=":Intaglio:"/></div>
      <img key="west" class="left" src=":FiredSlip:"/>
      <img key="east" class="right" src=":FiredSlip:"/>
      <div key="upper" class="line head"></div>
      <div key="lower" class="line foot"></div>
      <label key="note" bind="note" class="message">Wake me ten minutes before my wife. I owe her a flower.</label>
      <label key="rubric" bind="rubric" class="rubric">NIKOS</label>
    </div>
  </body>
</kui>"""

def interval():
    rows=[
        ('sensitivity','1 / 2','Sensitivity'),
        ('fov','3 / 4','Field of view'),
        ('volume','- / +','Volume'),
        ('quality','5','Quality'),
        ('motion','6','Reduced motion'),
        ('captions','7','Captions'),
    ]
    helpkeys=[('WASD','Walk'),('Mouse','Look'),('Tab','HUD'),
              ('E','Use'),('Q','Turn'),('F','Carry'),
              ('H','Hint'),('R','Reset'),('Esc','Pause')]
    changes=[
        [('1','sensitivityDown','Lower sensitivity'),('2','sensitivityUp','Raise sensitivity')],
        [('3','narrow','Narrow the field of view'),('4','wide','Widen the field of view')],
        [('-','quieter','Lower volume'),('+','louder','Raise volume')],
        [('5','quality','Cycle image quality')],
        [('6','motion','Toggle reduced motion')],
        [('7','captions','Toggle sound captions')],
        [('8','restart','Restart this watch')],
    ]
    def keycaps(i):
        output=''
        for n,(key,action,help) in enumerate(changes[i]):
            style='solo' if len(changes[i])==1 else ('first' if n==0 else 'second')
            output+=f'''        <button key="{action}Button" id="{action}" class="number {style}" data-action="{action}" data-help="{help}"
                  onmouseenter="explain" onmouseleave="clearHelp" onfocus="explain" onblur="clearHelp"
                  onmousedown="settingDown" onclick="adjust">{key}</button>
'''
        return output.rstrip()
    style=''
    body=''
    for i,(key,action) in enumerate(helpkeys):
        style+=f'    .control{i} {{ top:{17+i//3*5}vh; left:{i%3*34}%; }}\n'
        body+=f"""      <div key="slot{i}" class="control control{i}">
        <div key="control{i}" class="legend">{key}</div>
        <div key="action{i}" class="action">{action}</div>
      </div>
"""
    for i,(name,key,title) in enumerate(rows):
        style+=f'    .{name} {{ top:{35+i*5.45:.2f}vh; }}\n'
        body+=f"""      <div key="{name}" class="row {name}">
{keycaps(i)}
        <div key="{name}Title" class="name">{title}</div>
        <label key="{name}Value" bind="{name}Value" class="value">{{{name}}}</label>
      </div>
"""
    return """<kui version="1">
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
"""+style+"""    @media (max-height:640px) {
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
    <img key="shore" class="veil" src=":Seaward:"/>
    <div key="card" class="card">
      <div key="upper" class="edge top"></div>
      <div key="lower" class="edge bottom"></div>
      <div key="panel" class="panel">
        <img key="seal" class="seal" src=":Porcelain:"/>
        <div key="headline" class="heading">Watch paused</div>
        <div key="rubric" class="rubric">SETTINGS   /   CONTROLS</div>
        <div key="ruleA" class="rule ruleA"></div>
        <div key="ruleB" class="rule ruleB ruleLeft"></div>
        <div key="ruleD" class="rule ruleB ruleRight"></div>
        <label key="guide" bind="guide" class="guide">{guide}</label>
        <div key="ruleC" class="rule ruleC"></div>
"""+body+"""        <div key="restart" class="row restart">
          """+keycaps(6)+"""
          <label key="confirm" bind="confirm" class="name">{confirm}</label>
        </div>
        <img key="flourish" class="tide" src=":Tide:"/>
        <div key="resume" class="resume">{resume}</div>
      </div>
    </div>
  </body>
</kui>"""

def screens(ids):
    result={'Watch':watch(),'Letters':letters(),'Interval':interval()}
    for screen,markup in result.items():
        for key,value in ids.items():
            markup=markup.replace(':'+key+':',value)
        result[screen]=markup
    return result


