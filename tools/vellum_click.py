"""Exercise every adjustable keycap and its keyboard equivalent using Edge WebGPU."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import json
import sys
root = Path(__file__).resolve().parents[1]
out = root/'Evidence'/'VellumKeycaps'
out.mkdir(parents=True,exist_ok=True)
snapshots=[]
errors=[]
with ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(root/'build'/'web'))) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser = pw.chromium.launch(channel='msedge')
    context=browser.new_context(viewport={"width":1280,"height":720})
    page=context.new_page()
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" or any(s in msg.text for s in ["panic:",'"level":"ERROR"', "GPUValidationError", "Uncaptured GPU"]) else None)
    page.goto(f"http://127.0.0.1:{server.server_port}/?watch=1")
    page.wait_for_function("() => document.getElementById('status').textContent==''",timeout=90000)
    def shot(name,save=True):
        page.wait_for_timeout(315)
        s=page.evaluate("""() => ({mode:window.krene.mode,locked:Boolean(document.pointerLockElement),
            active:window.krene.quality,prefs:JSON.parse(atob(localStorage.getItem("byw.preferences.v1") || 'e30='))})""")
        if save:
            page.screenshot(path=out/(name+'.png'))
        snapshots.append(dict(name=name,**s))
        print(name,s,errors[:2],flush=True)
        return s
    page.wait_for_timeout(1500)
    # Analyze only the small patch of water beneath the bird; no images are edited.
    from io import BytesIO
    from time import perf_counter
    def pulse(t,name):
        from PIL import Image
        records=[]
        begin=perf_counter()
        while perf_counter()-begin < t:
            data=page.screenshot(clip=dict(x=246,y=183,width=59,height=38))
            with Image.open(BytesIO(data)) as im:
                # Count white reflected flecks, ignoring warm tones and the moving scene.
                total=sum(1 for r,g,b in im.convert("RGB").get_flattened_data() if min(r,g,b)>180)
            records.append(dict(s=round(perf_counter()-begin,3),count=total))
            page.wait_for_timeout(175)
        counts=[r['count'] for r in records]
        print('Flecks',name,min(counts),max(counts),flush=True)
        (out/(name+'.json')).write_text(json.dumps(records,indent=2))
    if '--reflections' in sys.argv:
        pulse(8.6,'glint')
    page.mouse.click(640,360,delay=220)
    page.wait_for_timeout(2000)
    page.keyboard.press('Escape',delay=150)
    shot('pause')
    page.mouse.move(141,295)
    shot('hover')
    checks = [
        ('sensitivityUp',141,295,'Sensitivity',1.1),
        ('wide',141,334,'FOV',70),
        ('quieter',108,375,'Volume',.8),
        ('quality',126,412,'Quality',0),
        ('motion',126,452,'ReducedMotion',True),
        ('captions',126,492,'Captions',False),
        ('sensitivityDown',108,295,'Sensitivity',1.0),
        ('narrow',108,334,'FOV',68),
        ('louder',141,375,'Volume',.9),
    ]
    for name,x,y,key,goal in checks:
        page.mouse.move(x,y)
        page.wait_for_timeout(120)
        page.mouse.click(x,y,delay=125)
        s=shot(name, name in ['sensitivityUp','captions','louder'])
        if s['locked'] or s['mode']!=2 or abs(s['prefs'].get(key,-99)-goal)>.002:
            page.screenshot(path=out/'failure.png')
            raise AssertionError((key,s,errors[:3]))
    page.mouse.click(126,547,delay=145)
    assert shot('armed')['mode']==2
    page.keyboard.press('Backspace',delay=160)
    assert shot('cancel')['mode']==2
    page.mouse.move(430,192)
    page.keyboard.press('2',delay=160)
    s=shot('keyboard')
    assert s['mode']==2 and abs(s['prefs']['Sensitivity']-1.1)<.002
    page.wait_for_timeout(1300)
    page.mouse.click(640,360,delay=150)
    assert shot('resumed')['locked']
    page.wait_for_timeout(900)
    page.keyboard.press('Escape',delay=170)
    page.wait_for_timeout(1450)
    page.mouse.click(126,547,delay=160)
    assert shot('ready')['mode']==2
    page.wait_for_timeout(400)
    page.mouse.click(126,547,delay=170)
    assert shot('replay')['locked']
    if '--reflections' in sys.argv:
        page.reload()
        page.wait_for_function("() => document.getElementById('status').textContent==''",timeout=90000)
        page.wait_for_timeout(900)
        pulse(4.8,'reduced')
    browser.close()
    server.shutdown()
    (out/"evidence.json").write_text(json.dumps(dict(version=browser.version,errors=errors,snapshots=snapshots),indent=2),encoding='utf8')
    assert not errors,errors

