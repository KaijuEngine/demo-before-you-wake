"""Exercise title and tile layouts using UI Studio's Vulkan preview."""
from pathlib import Path
import sys, subprocess, json

project = Path(__file__).resolve().parents[1]
editor = Path(sys.argv[1]).resolve()
screens = project / "Evidence" / "Interface"
screens.mkdir(parents=True, exist_ok=True)
note="Please give my husband ten minutes in the sun before you tell him what needs fixing."
prompt="E    Turn the collar   /   Q    Rotate back   /   F    Return the weight"
sound="Two quick taps and one long tap. From a very long way away, someone plays a reply."
report=[]
for width,height in [(1920,1080),(1280,720),(960,540),(800,600),(640,360)]:
    script=f"""
local u=kaiju.ui
local d=u.open{{path="Content/UI/Letters.kui"}}
d=u.patch{{revision=d.revision,edits={{
  {{op="text",key="note",value="{note}"}},
  {{op="text",key="rubric",value="IONE"}},
  {{op="text",key="prompt",value="{prompt}"}},
  {{op="text",key="caption",value="{sound}"}}
}}}}
kaiju.render.capture{{target="ui",width={width},height={height}}}
u.preview{{revision=d.revision}}
return true"""
    name=f"letters-{width}.png"
    args=[str(editor),"eval",script,"--project",str(project),"--out",str(screens/name)]
    r=json.loads(subprocess.check_output(args))
    assert not r["capture"]["diagnostics"]
    metrics=r["capture"]["metrics"]
    boxes={path.rsplit("/",1)[-1]:s["rect"] for path,s in metrics.items()}
    assert boxes["sound"]["y"] - boxes["instruction"]["y"] - boxes["instruction"]["height"] >= 6, boxes
    assert boxes["tile"]["y"] + boxes["tile"]["height"] < height/2 - 12, boxes
    report.append(dict(size=[width,height],text=note,boxes=boxes))
    print(name, [(key,round(x["y"]),round(x["height"])) for key,x in boxes.items() if key in ["sound","tile","instruction"]])
(screens/"legibility.json").write_text(json.dumps(report,indent=2))
