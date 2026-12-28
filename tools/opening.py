"""Record one uninterrupted visit to the bath in the exported web game.

Only the game canvas and the local page's WebAudio output are recorded.
No desktop or microphone access. This is separate from the performance runs.
"""
import argparse, json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from voyage import Voyage,ROOT

TAP="""(() => {
    const original = AudioNode.prototype.connect;
    AudioNode.prototype.connect = function (target, ...args) {
        if (target instanceof AudioDestinationNode && !window.springOutput) {
            const tap = this.context.createMediaStreamDestination();
            original.call(this,tap);
            window.springOutput = tap;
            AudioNode.prototype.connect = original;
        }
        return original.call(this,target,...args);
    };
})();"""

START="""fps=>{
    const tracks=document.getElementById('kaiju').captureStream(fps);
    tracks.addTrack(window.springOutput.stream.getAudioTracks()[0]);
    const mimeType = 'video/webm;codecs=vp9,opus';
    const camera=new MediaRecorder(tracks,{mimeType,videoBitsPerSecond:21000000,audioBitsPerSecond:192000});
    const parts=[];
    camera.ondataavailable=e=>{if(e.data.size>0)parts.push(e.data)};
    camera.onstop=()=>{
        const link=document.createElement('a');
        link.href=URL.createObjectURL(new Blob(parts,{type:mimeType}));
        link.download='Opening.webm';
        link.click();
    };
    window.finishCapture=()=>camera.stop();
    camera.start(800);
    return tracks.getTracks().map(t=>t.getSettings());
}"""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--height',type=int,default=1080)
    p.add_argument('--fps',type=int,default=30)
    p.add_argument('--web',type=Path,default=ROOT/'build/web')
    p.add_argument('--out',type=Path,default=ROOT/'Evidence/Opening')
    opt=p.parse_args()
    out=opt.out
    out.mkdir(parents=True,exist_ok=True)
    handler=partial(SimpleHTTPRequestHandler,directory=str(opt.web))
    data={'route':[],'errors':[]}
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='msedge')
        data['browser']=browser.version
        page=browser.new_page(viewport=dict(width=round(opt.height*16/9),height=opt.height))
        page.on('pageerror',lambda e:data['errors'].append(str(e)))
        page.add_init_script(TAP)
        v=Voyage(page,opt,out,data)
        page.goto(f'http://127.0.0.1:{server.server_port}/?watch=1')
        page.wait_for_function('window.krene?.eye?.length===3 && !!window.springOutput',timeout=35000)
        v.wait(1500)
        data['tracks']=page.evaluate(START,opt.fps)
        try:
            v.wait(2100)
            v.click()
            v.keys(['w'])
            v.until(lambda s:s['eye'][2]<9.62,label='door')
            v.keys([])
            v.log('entered',game=v.state())
            v.until(lambda s:s['time']>=2.63)
            v.keys(['ArrowDown'])
            v.until(lambda s:s['look'][1]<-.76)
            v.keys([])
            v.wait(1300)
            v.log('water',game=v.state())
            v.press('f')
            v.until(lambda s:s['flower'],label='poppy')
            v.wait(750)
            v.steer(0,3)
            v.wait(1400)
            v.steer(178,2)
            v.log('mural',game=v.state())
            v.wait(2600)
            v.steer(-128,-13)
            v.wait(1750)
            v.steer(-5,4)
            v.log('return',game=v.state())
            v.wait(2300)
        finally:
            v.keys([])
            with page.expect_download(timeout=20000) as stream:page.evaluate('window.finishCapture()')
            stream.value.save_as(out/'Opening.webm')
            for row in data['tracks']:row.pop('deviceId',None)
            (out/'capture.json').write_text(json.dumps(data,indent=2),encoding='utf8')
            browser.close()
            server.shutdown()
        assert not data['errors'],data['errors']
if __name__=='__main__':main()
