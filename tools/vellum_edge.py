"""Exercise the shipped title, pause, live hints and resizing using Edge WebGPU."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import json
import sys
root = Path(__file__).resolve().parents[1]
out = root/'Evidence'/'VellumWeb'
out.mkdir(parents=True,exist_ok=True)
snapshots=[]
errors=[]
with ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root/'build'/'web'))) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser = pw.chromium.launch(channel='msedge')
    context=browser.new_context(viewport={"width":1920,"height":1080})
    page=context.new_page()
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" or any(s in msg.text for s in ["panic:",'"level":"ERROR"', "GPUValidationError", "Uncaptured GPU"]) else None)
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    page.wait_for_function("() => document.getElementById('status').textContent==''",timeout=90000)
    def shot(name,w,h,expect):
        page.set_viewport_size({'width':w,'height':h})
        page.wait_for_timeout(1200)
        lock=page.evaluate("Boolean(document.pointerLockElement)")
        file=f'{name}{w}.png'
        page.screenshot(path=out/file)
        print(file,lock,errors[:2],flush=True)
        snapshots.append(dict(file=file,locked=lock,expected=expect))
    sizes=[(1920,1080),(1280,720),(800,600),(640,360)]
    for w,h in sizes:
        shot('cover',w,h,False)
    if '--short' not in sys.argv:
        page.mouse.click(126,244,delay=140)
        page.wait_for_timeout(1300)
        page.keyboard.press('h',delay=190)
        for w,h in reversed(sizes):
            shot('hint',w,h,True)
        page.keyboard.press("Escape",delay=150)
        for w,h in sizes:
            shot('pause',w,h,False)
        page.keyboard.press("8",delay=150)
        shot("armed",640,360,False)
        page.keyboard.press("Backspace",delay=180)
        page.keyboard.press("2",delay=160)
        shot("adjusted",1280,720,False)
        page.mouse.click(238,605,delay=150)
        shot("resumed",1280,720,True)
    browser.close()
    server.shutdown()
    (out/"evidence.json").write_text(json.dumps(dict(version=browser.version,errors=errors,snapshots=snapshots),indent=2),encoding='utf8')
    assert all(row['locked']==row['expected'] for row in snapshots)
    assert not errors,errors

