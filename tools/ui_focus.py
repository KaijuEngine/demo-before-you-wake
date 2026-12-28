"""Verify the watch's first click, pointer capture, Escape and viewport changes."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from functools import partial
from threading import Thread
import json
import sys

project = Path(__file__).resolve().parents[1]
output = project/"Evidence"/"UI-browser"
output.mkdir(parents=True,exist_ok=True)
errors=[]
facts=[]
handler=partial(SimpleHTTPRequestHandler,directory=str(project/"build"/"web"))
with ThreadingHTTPServer(("127.0.0.1",0),handler) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(channel=sys.argv[1] if len(sys.argv)>1 else "msedge",headless="--headed" not in sys.argv)
    context=browser.new_context(viewport={"width":1280,"height":720})
    page=context.new_page()
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" or any(s in msg.text for s in ["panic:",'"level":"ERROR"', "GPUValidationError", "Uncaptured GPU"]) else None)
    print(browser.version,flush=True)
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    page.wait_for_function("() => document.getElementById('status').textContent==''",timeout=90000)
    def snap(name):
        page.wait_for_timeout(550)
        locked=page.evaluate("Boolean(document.pointerLockElement)")
        facts.append(dict(name=name,locked=locked))
        print(name,locked,flush=True)
        page.screenshot(path=output/(name+".png"))
    snap("title")
    page.mouse.click(610,418,delay=160)
    snap("entered")
    page.keyboard.down("w")
    page.wait_for_timeout(2300)
    page.keyboard.up("w")
    page.keyboard.press("h",delay=150)
    snap("arrival")
    def measure():
        page.wait_for_timeout(1100)
        stats=page.evaluate("""() => new Promise(done=>{let t=[], initial=performance.now(),prev=initial;function frame(now){if(now>prev)t.push(now-prev);prev=now;
        if(now-initial<4000){requestAnimationFrame(frame);return}
        t.sort((a,b)=>a-b);done({frames:t.length,ms:now-initial,fps:t.length*1000/(now-initial),p95:t[Math.floor(t.length*.95)],max:t[t.length-1]})}requestAnimationFrame(frame)})""")
        facts[-1]["presentation"]=stats
        print(stats,flush=True)
    measure()
    page.keyboard.press("e",delay=60)
    page.keyboard.press("Escape",delay=90)
    snap("paused")
    page.keyboard.press("5",delay=60)
    page.set_viewport_size({"width":800,"height":600})
    snap("resized")
    page.wait_for_timeout(1400)
    page.mouse.click(510,331,delay=100)
    snap("resumed")
    measure()
    page.evaluate("window.dispatchEvent(new Event('blur'))")
    snap("blurred")
    page.evaluate("window.dispatchEvent(new Event('focus'))")
    page.wait_for_timeout(1400)
    page.mouse.click(430,244,delay=100)
    snap("returned")
    page.set_viewport_size({"width":1280,"height":720})
    page.wait_for_timeout(1000)
    measure()
    tab=page.context.new_page()
    tab.goto("about:blank")
    tab.bring_to_front()
    page.wait_for_timeout(1000)
    background=dict(visibility=page.evaluate("document.visibilityState"),focus=page.evaluate("document.hasFocus()"))
    print("Background",background,flush=True)
    page.bring_to_front()
    page.wait_for_timeout(850)
    snap("tabreturn")
    tab.close()
    browser.close()
    server.shutdown()
    print(errors[:4])
    (output/"checks.json").write_text(json.dumps(dict(errors=errors,facts=facts,version=browser.version,background=background),indent=2))
    assert not errors
    assert [x["locked"] for x in facts]==[False,True,True,False,False,True,False,True,False]



