"""Exercise one UI Studio edit with a disposable copy of the project."""
from pathlib import Path
import sys, subprocess, json
from xml.etree.ElementTree import fromstring

project = Path(__file__).resolve().parents[1]
editor = Path(sys.argv[1]).resolve()
screens = project / "Evidence" / "Interface"
screens.mkdir(parents=True, exist_ok=True)
asset = project / "Content" / "UI" / "Watch.kui"

def run(*args):
    return json.loads(subprocess.check_output([str(editor), *args, "--project", str(project)]))

def edit(s):
    result = run("run", str(project/"tools"/"ui_watch.lua"), "--params",
                 json.dumps(dict(open=True, edit="watch", value=s, save=True)), "--allow-save")
    return result["action"]["revision"]

def current():
    return fromstring(asset.read_text(encoding="utf-8")).find(".//div[@key='watch']").text

def verify(version, caption, revision):
    result = run("run", str(project/"tools"/"ui_watch.lua"), "--params",
                 json.dumps(dict(open=True)), "--out", str(screens/(version+".png")))
    assert result["value"]["valid"] and result["value"]["revision"] == revision
    assert current() == caption
    return dict(revision=revision, content=caption, renderer=result["capture"]["renderer"],
                diagnostics=result["capture"]["diagnostics"])

original = current()
variant = "THE EARLY WATCH"
assert original == "THE SPRING WATCH", "Only use this test with a disposable copy of the original Watch asset"
report = {}
try:
    report["variant"] = verify("variant", variant, edit(variant))
finally:
    if current() == variant:
        report["restored"] = verify("restored", original, edit(original))
assert report["variant"]["revision"] != report["restored"]["revision"]
(screens/"edits.json").write_text(json.dumps(report, indent=2))
print(report)
