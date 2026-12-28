"""Read the actual launch screen at three sizes and test the error fallback."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from functools import partial
import argparse,json
from playwright.sync_api import sync_playwright
from spring import root

def test(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    handler=partial(SimpleHTTPRequestHandler,directory=str(folder))
    data={}
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='msedge')
        data['version']=browser.version
        url=f'http://127.0.0.1:{server.server_port}/'
        page=browser.new_page(reduced_motion='reduce')
        page.route('**/main.js',lambda route:route.fulfill(status=200,body=''))
        page.goto(url)
        assert page.locator("#status").inner_text().startswith("Loading ")
        for label,w,h in [('wide',1680,945),('tall',390,844),('compact',640,320)]:
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(180)
            page.screenshot(path=out/(label+'.png'))
            for sel in ('#lettering','#watch','#notice','#status','#percent','progress'):
                b=page.locator(sel).bounding_box()
                assert b['x']>=0 and b['y']>=0 and b['x']+b['width']<=w and b['y']+b['height']<=h,(label,sel,b)
            data[label]=[w,h]
        page.close()
        page=browser.new_page(viewport={'width':1280,'height':720})
        page.route('**/*.gz',lambda route:route.fulfill(status=404,body=''))
        page.goto(url)
        page.wait_for_function("!document.querySelector('progress')")
        data['missing']=page.locator('#status').inner_text()
        assert '404' in data['missing'] and page.locator('#status').is_visible()
        page.screenshot(path=out/'error.png')
        page.close()
        browser.close()
        server.shutdown()
    print(data)
    (out/'check.json').write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,nargs='?',default=root/'build/web')
    p.add_argument('--out',type=Path,default=root/'Evidence/Cover')
    test(**vars(p.parse_args()))
