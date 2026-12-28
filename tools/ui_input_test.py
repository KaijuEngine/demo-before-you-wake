"""Round-trip the H key via Input Settings on an isolated copy."""
import json,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
editor=Path(sys.argv[1]).resolve()
def run(body):
    args=[str(editor),"eval",body,"--allow-save","--project",str(root)]
    return json.loads(subprocess.check_output(args))
def read():
    return run("return kaiju.input.current()")["value"]
def save(key):
    return run("""
        local i = kaiju.input
        local m = i.current()
        for _,a in ipairs(m.actions) do
           if a.name=="hint" then a.bindings[1].key="%s" end
        end
        assert(i.validate{actions=m.actions}.valid)
        i.save{revision=m.revision,actions=m.actions}
        return true
        """ % key)["action"]["revision"]
def hint(cfg):
    return next(a for a in cfg["actions"] if a["name"]=="hint")["bindings"][0]["key"]
original=read()
assert hint(original)=="H"
try:
    revision=save("K")
    edited=read()
    assert edited["revision"]==revision and hint(edited)=="K"
finally:
    save("H")
restored=read()
assert restored==original
report=[dict(revision=v["revision"],hint=hint(v)) for v in (original,edited,restored)]
print(report)
(root/"Evidence"/"Interface").mkdir(parents=True,exist_ok=True)
(root/"Evidence"/"Interface"/"input.json").write_text(json.dumps(report,indent=2))
