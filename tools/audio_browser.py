"""Measure WebAudio output peaks after real title, movement, pause and resume gestures."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import threading
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
handler = partial(SimpleHTTPRequestHandler, directory=str(root / 'build/web'))
with ThreadingHTTPServer(('127.0.0.1',0),handler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(channel=sys.argv[1] if len(sys.argv)>1 else "msedge",headless=True)
    page=browser.new_page(viewport={"width":960,"height":540})
    observations={"browser":browser.version,"errors":[]}
    page.on("pageerror",lambda e: observations["errors"].append(str(e)))
    page.on("console",lambda msg: observations["errors"].append(msg.text) if msg.type=="error" else None)
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    page.wait_for_function("document.getElementById('status').textContent==''",timeout=90000)
    page.wait_for_timeout(1100)
    def sample(name):
        observations[name]=page.evaluate("window.__kaijuSoloudStatus")
        print(name,observations[name],flush=True)
    sample("title")
    page.mouse.click(460,340,delay=260)
    page.wait_for_timeout(2100)
    sample("start")
    page.keyboard.down("w")
    page.wait_for_timeout(1900)
    page.keyboard.up("w")
    sample("walk")
    page.keyboard.press("Escape",delay=170)
    page.wait_for_timeout(1400)
    sample("pause")
    page.mouse.click(425,309,delay=240)
    page.wait_for_timeout(2300)
    sample("resume")
    browser.close()
    server.shutdown()
    (root/"Evidence/audio_browser.json").write_text(json.dumps(observations,indent=2))
    assert not observations["errors"],observations["errors"]
    assert observations["pause"]["peak"]==0
    for name in ("start","walk","resume"):
        trace=observations[name]
        assert trace["mixes"]>0 and trace["channels"]==2 and 0<trace["peak"]<1
