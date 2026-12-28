"""Cold-start the local WebGPU release and play it with keyboard and mouse.

Read-only ?watch telemetry steers the keyboard. No game state injection,
teleports, patched timers or camera setters. Browser flags are opt-in.
"""
import argparse
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from math import atan2, degrees, hypot, radians, sin, cos
from pathlib import Path
from threading import Thread
from time import perf_counter
import traceback
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def report(*values):
    print(*values, flush=True)


def angle_difference(a, b):
    return (a - b + 180) % 360 - 180


def angles(look):
    x,y,z = look
    return degrees(atan2(x,-z)), degrees(atan2(y,hypot(x,z)))


class Voyage:
    def __init__(self, page, options, out, records):
        self.page, self.opt, self.out, self.data = page, options, out, records
        self.heap=page.context.new_cdp_session(page)
        self.start = perf_counter()
        self.held = set()

    def log(self, event, **details):
        self.data['route'].append(dict(at_s=round(perf_counter()-self.start,3), event=event, **details))

    def state(self):
        return self.page.evaluate('window.krene')

    def wait(self, ms):
        self.page.wait_for_timeout(ms)

    def until(self, test, timeout=5, label='condition'):
        end = perf_counter()+timeout
        while True:
            s=self.state()
            if test(s): return s
            if perf_counter()>end: raise AssertionError((label, s))
            self.wait(46)

    def elapsed(self, seconds):
        t=self.state()['time']+seconds
        return self.until(lambda s:s['time']>=t,seconds*15+10,'simulation time')

    def keys(self, keys):
        goal=set(keys)
        for key in sorted(self.held-goal):
            self.page.keyboard.up(key)
            self.held.remove(key)
        for key in sorted(goal-self.held):
            self.page.keyboard.down(key)
            self.held.add(key)

    def press(self, key, pause=140):
        self.log('press', key=key)
        self.page.keyboard.press(key,delay=95)
        self.wait(pause)
        return self.state()

    def click(self):
        v = self.page.viewport_size
        self.page.mouse.click(v['width']//2,v['height']//2,delay=150)
        self.until(lambda s:s['mode']==1,label='click to start')
        self.wait(260)
        assert self.page.evaluate('!!document.pointerLockElement'), 'Pointer capture failed'
        self.log('click',locked=True)

    def steer(self, yaw, pitch=0, tolerance=3.7):
        self.log('face',yaw=round(yaw,2),pitch=round(pitch,2))
        try:
            for n in range(48):
                s=self.state()
                ay,ap=angles(s['look'])
                x,y=angle_difference(yaw,ay),pitch-ap
                limit=tolerance if n<8 else max(5.6,tolerance)
                keys=[]
                if abs(x)>limit: keys.append("ArrowRight" if x>0 else "ArrowLeft")
                if abs(y)>limit: keys.append("ArrowUp" if y>0 else "ArrowDown")
                if keys and max(abs(x),abs(y))<30:
                    self.keys([])
                    motion=max(abs(x),abs(y))
                    self.page.keyboard.press(keys[0] if abs(x)>=abs(y) else keys[-1],delay=max(23,motion*10-38))
                    self.wait(36)
                    continue
                self.keys(keys)
                if not keys:
                    self.wait(72)
                    ay,ap=angles(self.state()['look'])
                    if max(abs(angle_difference(yaw,ay)),abs(pitch-ap))<=limit+1.5: return
                    continue
                nearest=min(v for v in (abs(x),abs(y)) if v>limit)
                self.wait(max(12,min(200,nearest*9-52)))
        finally:
            self.keys([])
        raise AssertionError(('turn stalled', yaw,pitch,self.state()))

    def aim(self,x,y,z):
        a,b,c=self.state()['eye']
        self.steer(*angles([x-a,y-b,z-c]))

    def walk(self,x,z,r=.24):
        """WASD feedback in the camera basis. No reliance on wall clock FPS."""
        self.log('walk',x=x,z=z)
        best=float('inf')
        deadline=perf_counter()+2
        try:
            for _ in range(260):
                s=self.state()
                px,_,pz=s['eye']
                dx,dz=x-px,z-pz
                dist=hypot(dx,dz)
                if dist<r or dist<min(.34,r+.14) and perf_counter()>deadline-.95:
                    self.keys([])
                    self.wait(65)
                    q=self.state()['eye']
                    if hypot(x-q[0],z-q[2])<r+.15: return
                    continue
                if dist<best-.04:
                    deadline=perf_counter()+2.7
                    best=dist
                if perf_counter()>deadline: break
                yaw=radians(angles(s['look'])[0])
                right=dx*cos(yaw)+dz*sin(yaw)
                forward=dx*sin(yaw)-dz*cos(yaw)
                if dist<1.2:
                    self.keys([])
                    if abs(right)>abs(forward):
                        key='d' if right>0 else 'a'
                    else:
                        key='w' if forward>0 else 's'
                    self.page.keyboard.press(key,delay=max(32,max(abs(right),abs(forward))*292-48))
                    self.wait(31)
                    continue
                keys=[]
                if abs(right)>.38*dist: keys.append("d" if right>0 else "a")
                if abs(forward)>.38*dist: keys.append("w" if forward>0 else "s")
                self.keys(keys)
                self.wait(max(16,min(240,dist*106-42)))
        finally:
            self.keys([])
        raise AssertionError(('walk blocked',x,z,self.state()))

    def cross(self,yaw,arrived):
        self.steer(yaw)
        start=self.state()
        try:
            self.keys('w')
            self.until(arrived,15,'cross joint')
        finally:
            self.keys([])
        self.wait(115)
        self.log('cross',source=start['eye'],destination=self.state()['eye'])

    def use(self, point, expected='', key='e', pause=180):
        self.aim(*point)
        s=self.state()
        prompt=s['prompt']
        if expected.lower() not in prompt.lower() or not prompt:
            raise AssertionError(('wrong prompt',expected,s))
        self.log("operate",prompt=prompt,eye=s['eye'],look=s['look'])
        return self.press(key,pause)

    def measure(self, name):
        if not self.opt.seconds: return
        self.wait(600)
        intervals=self.page.evaluate("""ms=>new Promise(resolve=>{
            let ts=[], start;
            function frame(t) {
                if (!ts.length) start=t;
                if(!ts.length || ts.at(-1)!==submissions.at(-1)?.[0]) ts.push(submissions.at(-1)?.[0] ?? t);
                if(t-start<ms) requestAnimationFrame(frame);
                else resolve(ts.slice(1).map((n,i)=>n-ts[i]));
            }
            requestAnimationFrame(frame)
        })""",self.opt.seconds*1000)
        self.presentation(name,intervals)

    def start_meter(self):
        # Measure GPU submission intervals, skipping callbacks with no new frame. Every operation uses ordinary input.
        self.page.evaluate("""()=>{
            const series=[];
            window.__viewIntervals=series;
            function stamp(t) {
                if(window.__viewIntervals===series) {
                    if(submissions.length && series.at(-1)!==submissions.at(-1)[0])series.push(submissions.at(-1)[0]);
                    requestAnimationFrame(stamp);
                }
            }
            requestAnimationFrame(stamp);
        }""")

    def finish_meter(self,name):
        ts=self.page.evaluate("""()=>{
            const t=window.__viewIntervals;
            delete window.__viewIntervals;
            return t;
        }""")
        assert len(ts)>=3
        self.presentation(name,[b-a for a,b in zip(ts,ts[1:])])

    def strafe(self):
        self.steer(0,0)
        self.wait(310)
        start=self.state()['eye']
        xs=[]
        self.start_meter()
        try:
            for key in 'daad'*4:
                self.keys([key])
                self.wait(182)
                self.keys([])
                self.wait(35)
                xs.append(self.state()['eye'][0])
        finally:
            self.keys([])
        self.finish_meter('07-strafe')
        self.log('sideways',start=start,end=self.state()['eye'],x=xs)
        assert max(xs)-min(xs)>.47
        self.walk(0,-3.58,.13)

    def presentation(self,name,intervals):
        ordered=sorted(intervals)
        n=len(intervals)
        perf=dict(view=name,frames=n,seconds=sum(ordered)/1000,fps=n*1000/sum(ordered),
                  mean_ms=sum(ordered)/n,p50_ms=ordered[(n-1)//2],p95_ms=ordered[(95*n-1)//100],max_ms=max(ordered))
        report('presentation',perf)
        perf['intervals_ms']=[round(t,3) for t in intervals]
        perf['memory']=self.page.evaluate("""()=> {
            const m=performance.memory;
            return m ? {usedJSHeapSize:m.usedJSHeapSize,totalJSHeapSize:m.totalJSHeapSize,jsHeapSizeLimit:m.jsHeapSizeLimit} : null
        }""")
        perf['runtimeHeapBytes']=self.heap.send('Runtime.getHeapUsage')
        self.data['presentation'].append(perf)

    def snap(self,name,measure=False):
        self.wait(190)
        s=self.state()
        status=self.page.evaluate('window.__kaijuSoloudStatus')
        self.log('capture',name=name,game=s,audio=status)
        report(name,[round(x,2) for x in s['eye']],s['prompt'],s['caption'])
        if not self.opt.pacing:
            self.page.screenshot(path=self.out/(name+'.png'))
        self.save()
        if measure: self.measure(name)

    def save_pacing(self, name='timing'):
        data=self.page.evaluate('''()=>({submissions,frames:framesSeen,tasks:tasksSeen,blocks:blocks,audio:window.__kaijuSoloudStatus})''')
        (self.out/(name+'.json')).write_text(json.dumps(data))
        frames=data['submissions']
        # Include stalls beginning in active play, even if the next frame is a menu.
        dt=sorted(b[0]-a[0] for a,b in zip(frames,frames[1:]) if a[1]==1)
        blocks=data['blocks']
        gaps=[round(1000*(b[1]-a[1]-a[2]),3) for a,b in zip(blocks,blocks[1:])
              if a[5]==b[5]==1 and abs(b[1]-a[1]-a[2])>.00001]
        if dt:
            result=dict(frames=len(dt),fps=1000*len(dt)/sum(dt),mean_ms=sum(dt)/len(dt),p95_ms=dt[int(.95*len(dt))],
                        p99_ms=dt[int(.99*len(dt))],maximum_ms=max(dt),
                        over100=sum(x>100 for x in dt),over200=sum(x>200 for x in dt),
                        audio_gaps_ms=gaps,looping_sources=sum(bool(b[4]) for b in blocks))
            self.data[name]=result
            report(name,result)

    def save(self):
        self.data['wall_seconds']=perf_counter()-self.start
        (self.out/'report.json').write_text(json.dumps(self.data,indent=2),encoding='utf8')

    def settings(self):
        self.press('Escape',350)
        self.until(lambda s:s['mode']==2,label='pause')
        initial=self.state()['quality']
        for _ in range(3):
            if self.state()['quality']==self.opt.quality: break
            self.press('5')
        assert self.state()['quality']==self.opt.quality
        self.log('quality',initial=initial,selected=self.opt.quality)
        if self.opt.settings:
            for key in ['1','2','3','4','-','=','6','6','7','7']: self.press(key,85)
            old=self.page.viewport_size
            self.page.set_viewport_size({'width':800,'height':600})
            self.snap('00-settings')
            self.page.set_viewport_size(old)
            self.wait(450)
        self.wait(850)
        self.click()

    def bath(self):
        self.snap('00-title')
        self.click()
        if self.opt.settings or self.state()['quality']!=self.opt.quality: self.settings()
        self.snap('00-bath')
        self.elapsed(2.9)
        self.walk(0,9.45)
        self.steer(-4,3)
        self.snap('01-waterfall',True)
        self.steer(5,-49)
        self.snap('02-poppy')
        if not self.opt.late_flower:
            self.press('f')
            self.until(lambda s:s['flower'],label='flower in pocket')
        if self.opt.portraits:
            self.steer(179,5)
            self.snap('02-fresco')
            self.steer(-117,-8)
            self.snap('02-iris')
        self.steer(0,-7)
        self.walk(1.33,9.38,.15)
        self.walk(1.33,4.93,.18)
        self.walk(2.63,4.93)
        if self.opt.mistakes:
            for _ in range(3):
                state=self.press('h')
                self.log('hint',text=state['note'] or state['caption'])
            self.press('r')
            self.snap('03-reset')
            assert self.state()['flower'] != self.opt.late_flower
            self.steer(0,-7)
            self.walk(1.33,10)
            self.walk(1.33,4.93,.17)
            self.walk(2.63,4.93)
        self.use((2.63,.9,3.24),'tile')
        self.snap('04-request')
        assert 'Nikos' in self.state()['note']
        self.press('e')
        self.walk(1.7,4.9,.20)
        self.use((1.7,1,3.23),'Spring')
        assert not self.state()['wheel']
        self.snap('05-unmatched')
        if self.opt.mistakes:
            self.use((1.7,1,3.23),'Spring','q')
            self.log('busy',reason=self.state()['caption'])
            assert not self.state()['wheel']
            self.use((1.7,1,3.23),'Spring')
        self.walk(3.58,4.90,.20)
        self.use((3.58,1,3.23),'Wheel','q')
        self.until(lambda s:s['wheel'],label='water diverted')
        self.aim(6,2,1)
        self.snap('06-wheel')
        self.steer(0,0)
        self.walk(0,4.91)
        self.walk(0,-3.6)
        self.snap('07-portal',True)
        if self.opt.stride:self.strafe()
        if self.opt.portraits:
            self.steer(0,49)
            self.snap('07-head')
            self.steer(179,2)
            self.snap('07-turn')
        if self.opt.stride:
            self.steer(0,0)
            self.wait(320)
            self.start_meter()
        self.cross(0,lambda s:s['room']==1)
        if self.opt.stride:self.finish_meter('07-through')
        self.snap('08-arcade')
        assert self.state()['wheel'] and self.state()['flower'] != self.opt.late_flower
        if self.opt.checkpoint:
            before=self.state()
            if self.opt.pacing: self.save_pacing('before-reload')
            self.page.reload()
            self.page.wait_for_function("window.krene?.eye?.length===3",timeout=65000)
            self.wait(650)
            self.click()
            after=self.state()
            self.log('reload',before=before,after=after)
            self.snap('08-continued')
            assert after['room']==before['room'] and after['flower']==before['flower'] and after['wheel']
            assert after['quality']==before['quality']

    def weigh(self):
        # Test the archived rhythm and an optional request on the return desk.
        if self.opt.mistakes:
            self.walk(-13.92,-.7)
            self.use((-14.5,6.39,-2.5))
            self.elapsed(.7)
            self.snap('09-pipe')
            self.elapsed(3.8)
            self.walk(-15.86,-1.12)
            self.use((-15.66,6.18,.4))
            self.snap('10-yeast')
            assert 'yeast' in self.state()['note']
            self.press('e')
            self.walk(-10,-1.1)
        def take():
            self.walk(-10,-2.54)
            self.use((-10,5.46,-4.4),key='f')
            assert self.state()['winding'], 'weight was not picked up'
        take()
        if self.opt.mistakes:
            self.steer(0,-12)
            self.walk(-10,-6.54)
            self.use((-10,5,-8.45),key='f')
            self.aim(-8.3,8.9,-10.88)
            self.elapsed(.75)
            self.snap('11-shallow')
            self.elapsed(3.85)
            assert not self.state()['bridge']
            self.walk(-10,-3.6)
            take()
        self.walk(-12.19,-4.16)
        self.use((-12.19,6,-5.935),key='q')
        self.walk(-14.4,-4.24)
        self.walk(-14.4,-6.45)
        self.use((-14.4,5,-8.45),key='f')
        self.aim(-9.4,8.8,-10.88)
        self.elapsed(.8)
        self.snap('12-impact')
        self.until(lambda s:s['bridge'],10,'catch')
        self.aim(-10,5.5,-14)
        self.snap('13-bridge',True)
        self.elapsed(4)
        self.steer(0,-9)
        self.walk(-14.4,-4.28)
        self.walk(-10,-4.15)
        take()
        self.steer(0,-10,tolerance=2.4)
        self.walk(-8.32,-3.2,.20)
        self.walk(-8.32,-10.42,.20)
        self.walk(-10,-10.42)
        self.aim(-10,5.75,-24)
        self.snap('14-crossing')
        if self.opt.portraits:
            self.walk(-10,-18.82)
            self.aim(-24,8,-23)
            self.snap('14-crag')
            self.aim(-10,6.85,-28)
            self.snap('14-lavender')
        self.walk(-10,-29.96,.16)
        self.steer(90,-23)
        self.snap('15-descent')
        self.walk(5.19,-30)

    def night(self):
        self.use((5.28,1.43,-32.22),key='q')
        self.until(lambda s:s['lit'],label='lamp lit')
        self.steer(87,6)
        self.walk(5.22,-28.52,.15)
        self.walk(8.93,-28.52)
        self.walk(8.93,-29.26,.15)
        self.aim(10,3.18,-36.5)
        self.snap('16-shadow-wrong')
        assert not self.state()['revealed']
        if self.opt.mistakes:
            self.use((8.93,1.18,-30.9),'shutter')
            self.elapsed(.46)
            assert not self.state()['revealed']
            self.use((8.93,1.18,-30.9),'shutter','q')
            self.elapsed(.46)
        for x,key,count in [(8.93,'q',2),(11.07,'e',3)]:
            self.walk(x,-29.26,.17)
            self.aim(x,1.18,-30.9)
            for _ in range(count):
                assert self.state()['prompt'], 'shutter control not targeted'
                self.press(key,350)
        self.walk(10,-29.36)
        self.aim(10,3.18,-36.5)
        self.elapsed(.49)
        self.snap('17-shutters')
        self.steer(0,6)
        self.walk(10,-33.60,.19)
        self.aim(10,3.18,-36.44)
        self.snap('17-shadow',True)
        assert self.state()['revealed'], 'detents failed to reveal valve'
        self.steer(90,0)
        self.walk(10,-28.4)
        self.walk(14.12,-28.4)
        self.use((14,1.28,-26.4))
        self.snap('18-ione')
        assert 'husband' in self.state()['note']
        self.press('e')
        if self.opt.mistakes:
            self.steer(0,0)
            self.walk(14.92,-31.27)
            self.use((14.9,1.39,-33))
            self.elapsed(.44)
            self.snap('19-reply')
            self.elapsed(3.6)
            self.walk(14,-28.4)
        self.walk(10,-28.4)
        self.steer(0,3)
        self.walk(10,-34.12)
        self.use((10,3.18,-36.44))
        self.until(lambda s:s['night'],label='wall release')
        self.steer(180,1)
        self.walk(10,-24)
        self.snap('20-theatre-door')
        self.walk(10,-22.45)

    def theatre(self):
        self.walk(10,-20)
        self.walk(12.5,-17.32)
        self.aim(12.5,.97,-15.46)
        self.snap('21-splitter')
        prime=(12.5,.97,-15.46)
        if self.opt.east:
            self.use(prime, 'east bell', 'q')
            self.aim(16.4,1.78,-8.5)
            self.until(lambda s:'East bell' in s['caption'],timeout=38,label='east test')
            self.snap('22-east')
            self.until(lambda s:s['pulse']==0,timeout=20,label='east drain')
            assert not self.state()['sync']
            self.log('east',result=self.state()['caption'])
        if self.opt.mistakes:
            self.use(prime)
            self.aim(12.5,1.78,-8.5)
            self.elapsed(2.9)
            self.snap('22-unbalanced')
            self.elapsed(3.75)
            assert not self.state()['sync']
        self.walk(14.84,-17.1,.15)
        self.use((14.84,.18,-15.4),key='f')
        self.until(lambda s:s['cradled'],label='ballast seated')
        if self.opt.mistakes:
            self.walk(12.5,-17.25,.17)
            self.use(prime)
            self.aim(12.5,1.78,-8.5)
            self.elapsed(3.07)
            self.snap('23-gap')
            self.elapsed(3.7)
            assert not self.state()['sync']
        self.walk(11.46,-17.23,.15)
        self.use((11.46,1,-15.45))
        self.walk(12.5,-17.15,.15)
        self.use(prime)
        self.aim(12.5,1.82,-8.5)
        self.until(lambda s:s['sync'],timeout=40,label='synchronous pressure')
        self.snap('24-vent',not self.opt.portraits)
        if self.opt.portraits:
            self.aim(18,2.92,-10.4)
            self.elapsed(.94)
            self.snap('24-seeds',True)
        self.elapsed(3.6)
        self.steer(178,1)
        self.walk(15.75,-17.16)
        self.aim(15.75,3.5,31.94)
        self.snap('24-south')
        self.walk(15.75,-11.3,.17)
        self.aim(15.75,3.5,31.94)
        self.snap('24-windows')
        self.walk(12.97,-11.3)
        self.walk(12.97,-3.82,.15)
        self.aim(15,3.5,31.94)
        self.snap("24-vaults")
        if self.opt.mistakes:
            self.walk(11.5,-4.76)
            self.use((11.5,1.19,-6.6))
            self.snap('25-dominoes')
            assert 'five' in self.state()['note']
            self.press('e')
        self.walk(self.state()["eye"][0],-3.82,.18)
        self.steer(-90,2,tolerance=2.4)
        self.walk(8,-3.71,.14)
        self.walk(0,-3.82,.20)
        self.steer(180,0)
        self.walk(0,1.34,.18)
        if self.opt.late_flower:
            assert not self.state()['flower']
            self.walk(1.33,4.93,.16)
            self.walk(1.33,9.45,.16)
            self.walk(0,9.45,.18)
            self.steer(5,-49)
            self.snap("25-late")
            self.press('f')
            self.until(lambda s:s['flower'],label='flower after the pulse')
            self.walk(1.33,9.45,.16)
            self.walk(1.33,4.93,.16)
            self.walk(0,1.34,.18)
        self.walk(-3.2,1.34,.17)
        self.use((-3.28,1.2,-.67),key='q')
        self.walk(-4.65,1.34)
        self.steer(0)
        self.snap('26-open')
        assert self.state()['door'], 'joint unavailable'
        self.cross(0,lambda s:s['eye'][0]<-24)

    def recovery(self):
        self.walk(-32.56,-3.42)
        self.use((-32.45,.96,-5.2))
        self.snap('27-cup')
        assert self.state()['placed'], 'poppy not in cup'
        self.walk(-31.44,-3.46,.16)
        self.use((-31.56,1.47,-5.35),'pipe')
        self.press('e')
        self.elapsed(4.75)
        self.snap('28-answer')
        assert 'glass' in self.state()['caption']
        self.until(lambda s:s['answered'],timeout=42,label='reply')
        self.snap('28-distant')
        self.elapsed(3.25)
        self.walk(-32,-2.88)
        self.cross(180,lambda s:s['eye'][0]>-15)
        self.walk(-4.63,1.4,.26)
        self.walk(-1.55,1.4,.3)
        self.aim(2,2.85,-8)
        self.snap('29-morning')
        self.until(lambda s:s['mode']==3,timeout=95,label='credits')
        self.snap('30-credits')
        if self.opt.replay:
            self.click()
            s=self.state()
            assert s['room']==0 and not any(s[k] for k in ('wheel','bridge','night','sync','flower','answered'))
            self.snap('31-replay')

    def run(self):
        self.bath()
        if self.opt.stop=='bath': return
        self.weigh()
        if self.opt.stop=='weigh': return
        self.night()
        if self.opt.stop=='night': return
        self.theatre()
        if self.opt.stop=='theatre': return
        self.recovery()


def launch():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--high-performance-gpu',action='store_true',help='Opt in to Chromium high-performance GPU selection for a separate comparison')
    parser.add_argument('--pacing', action='store_true', help='Record animation frames and scheduled audio instead of pausing for screenshots')
    parser.add_argument('--url', help='Test a hosted release against the --web folder')
    parser.add_argument('--channel',default='msedge')
    parser.add_argument('--quality',type=int,choices=[0,1,2],default=2)
    parser.add_argument('--height',type=int,default=1080)
    parser.add_argument('--seconds',type=float,default=5,help='sample length per busy view, 0 skips')
    parser.add_argument('--stride',action='store_true',help='Measure four lateral circuits and the first crossing')
    parser.add_argument('--portraits',action='store_true',help='Turn to inspect the murals, coast, gate and seed release')
    parser.add_argument('--settings',action='store_true')
    parser.add_argument('--stop',choices=['bath','weigh','night','theatre','credits'],default='credits')
    parser.add_argument('--late-flower',action='store_true',help='collect the flower after the pulse')
    parser.add_argument('--replay',action='store_true')
    parser.add_argument('--checkpoint',action='store_true')
    parser.add_argument('--mistakes',action='store_true')
    parser.add_argument('--east',action='store_true',help='test and drain the east pressure bell separately')
    parser.add_argument('--output',type=Path,default=ROOT/'Evidence/Voyage')
    parser.add_argument('--web',type=Path,default=ROOT/'build/web')
    opt=parser.parse_args()
    out=opt.output
    out.mkdir(parents=True,exist_ok=True)
    size=dict(width=round(opt.height*16/9),height=opt.height)
    results=dict(viewport=size,quality=opt.quality,channel=opt.channel,errors=[],route=[],presentation=[],passed=False)
    results['bytes']={f.name:f.stat().st_size for f in opt.web.iterdir() if f.is_file()}
    results['sha256']={name:sha256((opt.web/name).read_bytes()).hexdigest() for name in results['bytes']}
    # Published games share the parent site's Go runtime.
    shared = 'src="../wasm_exec.js"' in (opt.web/'index.html').read_text(encoding='utf8')
    root = opt.web.parent if shared else opt.web
    handler=partial(SimpleHTTPRequestHandler,directory=str(root))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        results['browser_args']=['--force-high-performance-gpu'] if opt.high_performance_gpu else []
        browser=pw.chromium.launch(channel=opt.channel,headless=True,args=results['browser_args'])
        results['version']=browser.version
        session=browser.new_browser_cdp_session()
        gpu=session.send('SystemInfo.getInfo')['gpu']
        results['adapters']=gpu['devices']
        results['webgpu']=gpu.get('featureStatus',{}).get('webgpu')
        page=browser.new_page(viewport=size)
        page.add_init_script('''window.submissions=[];
        const submit=GPUQueue.prototype.submit;
        GPUQueue.prototype.submit=function(commands){
            const g=window.krene;
            submissions.push([performance.now(),g?.mode,g?.time,g?.room,g?.eye]);
            return submit.call(this,commands);
        };
        const requestDevice=GPUAdapter.prototype.requestDevice;
        GPUAdapter.prototype.requestDevice=function(options){
            window.renderAdapter={vendor:this.info.vendor,architecture:this.info.architecture};
            return requestDevice.call(this,options).then(device=>{
                device.lost.then(info=>{if(info.reason!=='destroyed') console.error('WebGPU lost',info.message)});
                return device;
            });
        };''')
        if opt.pacing:
            page.add_init_script('''window.framesSeen=[];window.blocks=[];window.tasksSeen=[];
            new PerformanceObserver(l=>l.getEntries().forEach(e=>tasksSeen.push([e.startTime,e.duration]))).observe({type:'longtask',buffered:true});
            const mixStart=AudioBufferSourceNode.prototype.start;
            AudioBufferSourceNode.prototype.start=function(when,...args){
                if(this.buffer) blocks.push([performance.now(),when,this.buffer.duration,this.context.currentTime,this.loop,window.krene?.mode]);
                return mixStart.call(this,when,...args);
            };
            function tick(t){
                const a=window.__kaijuSoloudStatus, s=window.krene;
                if(s) framesSeen.push([performance.now(),t,s.room,s.mode,s.time,a?.mixes,a?.underruns,s.eye]);
                requestAnimationFrame(tick);
            }
            requestAnimationFrame(tick);''')
        def console(msg):
            if msg.type=='error' or any(tag in msg.text for tag in ('panic:','GPUValidationError','Uncaptured GPU','"level":"ERROR"','fatal error:')):
                results['errors'].append(msg.text[:1800])
        page.on('console',console)
        page.on('pageerror',lambda exc:results['errors'].append(str(exc)))
        v=Voyage(page,opt,out,results)
        try:
            base = opt.url or f'http://127.0.0.1:{server.server_port}/' + (opt.web.name+'/' if shared else '')
            page.goto(base.rstrip('/')+'/?watch=1', wait_until='domcontentloaded')
            if opt.url:
                assert page.locator('#loader').get_attribute('data-wasm-bytes') in (opt.web/'index.html').read_text(encoding='utf8'), 'hosted build differs'
            page.wait_for_function("document.getElementById('status').textContent==''",timeout=180000)
            results['cold_to_kaiju_ready_s']=perf_counter()-v.start
            page.wait_for_function("window.krene?.eye?.length === 3",timeout=60000)
            page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))")
            results['cold_to_first_frame_s']=perf_counter()-v.start
            results['render_adapter']=page.evaluate('window.renderAdapter')
            results['default_adapter']=page.evaluate('''async ()=>{
                const gpu=await navigator.gpu.requestAdapter()
                if(!gpu?.info) return null
                const {vendor,architecture,device,description,isFallbackAdapter}=gpu.info
                return {vendor,architecture,device,description,isFallbackAdapter}
            }''')
            results['archive_bytes']=page.evaluate('''()=>JSON.parse(document.querySelector('#parts').textContent).reduce((sum,item)=>sum+item.Bytes,0)''')
            results['resources']=page.evaluate("""()=>performance.getEntriesByType('resource').map(e=>({
                name:e.name.split('/').pop(),transferBytes:e.transferSize,bodyBytes:e.encodedBodySize,durationMs:e.duration
            }))""")
            results['compressed_payload_bytes']=sum(r['bodyBytes'] for r in results['resources'] if r['name'].split('?')[0].endswith('.gz'))
            report('cold start', results['cold_to_first_frame_s'],results['version'],v.state())
            v.run()
            active=[r['audio'] for r in results['route'] if r['event']=='capture' and r['game']['mode']==1]
            assert active and any(s and s['channels']==2 and s['peak']>0 for s in active), 'silent WebAudio output'
            if results['errors']: raise AssertionError(results['errors'][:3])
            results['passed']=True
        except Exception:
            results['failure']=traceback.format_exc()
            try: v.snap('failure')
            except Exception: pass
            raise
        finally:
            if opt.pacing and not page.is_closed():
                try: v.save_pacing()
                except Exception: results['timing_error']=traceback.format_exc()
            v.save()
            browser.close()
            server.shutdown()


if __name__=='__main__':
    launch()







