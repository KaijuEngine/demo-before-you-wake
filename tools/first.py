import threading,functools,http.server as http
from pathlib import Path
from playwright.sync_api import sync_playwright
r=Path(__file__).resolve().parents[1]
with http.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.SimpleHTTPRequestHandler,directory=str(r/'build/web'))) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 b=pw.chromium.launch(channel='msedge',headless=True)
 p=b.new_page(viewport={'width':960,'height':540});p.on('console',lambda m:print(m.text[:250]))
 p.goto(f'http://127.0.0.1:{server.server_port}/')
 p.wait_for_function("()=>document.querySelector('#status').textContent==''",timeout=90000)
 p.wait_for_timeout(800);p.mouse.click(480,270,delay=120);p.wait_for_timeout(2200)
 def shot(n):p.screenshot(path=r/'Evidence'/(n+'.png'))
 def hold(k,t):p.keyboard.down(k);p.wait_for_timeout(t);p.keyboard.up(k);p.wait_for_timeout(150)
 shot('fromwater');hold('w',1200);shot('fountain');hold('ArrowDown',390);shot('flower');p.keyboard.press('f');hold('ArrowUp',390);hold('d',620);hold('w',1410);shot('bench');b.close()
