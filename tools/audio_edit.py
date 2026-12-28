"""Edit the three original 48 kHz Sound masters into a mono, spatial reel."""
from pathlib import Path
import wave
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root / "Imports/Audio"
out.mkdir(exist_ok=True)
rate = 24000
def samples(t): return round(t * rate)
def read(master):
    with wave.open(str(root / "Imports/AudioMasters" / (master + ".wav"))) as r:
        assert r.getframerate()==rate*2 and r.getsampwidth()==2 and r.getnchannels()==2
        raw = np.frombuffer(r.readframes(r.getnframes()), "<i2").reshape(-1, 2).mean(axis=1)
    # Linear phase LPF before decimation.
    kernel = np.sinc(.46*np.arange(-40,41))*np.blackman(81)
    return np.convolve(raw, kernel/kernel.sum(), mode="same")[::2]

def cut(x, start, end, speed=1, attack=.004, tail=.064):
    x=x[samples(start):samples(end)].copy()
    if speed!=1:
        x=np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x)
    for y,t in [(x,attack),(x[::-1],tail)]:
        n=min(len(y)//2,samples(t))
        y[:n]*=np.linspace(0,1,n)**2
    return x/np.max(abs(x))

def loop(x,start,end,overlap=1.0):
    x=x[samples(start):samples(end)].copy()
    n=samples(overlap)
    u=np.linspace(0,np.pi/2,n)
    x[-n:]=x[-n:]*np.cos(u)+x[:n]*np.sin(u)
    return x[n:]/np.max(abs(x[n:]))

def layer(*parts):
    y=np.zeros(max(samples(start)+len(x) for start,x,g in parts))
    for start,x,g in parts: y[samples(start):samples(start)+len(x)]+=g*x
    return y

def stoneRoom(x, wet=.17):
    # Image-source early reflections for a pool with a broken gallery to one side.
    return layer((0,x,1),*((d,x,wet*a) for d,a in (
        (.029,.76),(.049,-.97),(.068,.63),(.074,.72),(.092,.36),(.111,-.34),
        (.124,.21),(.166,.14),(.222,.10),(.253,-.087),(.295,.063))))

def save(name,x,peak=.82):
    peak=min(peak/np.max(abs(x)), .19/(np.mean(x*x)**.5))
    with wave.open(str(out / (name + ".wav")), "wb") as w:
        w.setparams((1,2,rate,0,'NONE','none'))
        w.writeframes(np.round(x*peak*32766).astype('<i2').tobytes())

song, sea, effects = map(read, ("Dawn","Island","Stone"))
save("nikos",cut(song,0,20.3,tail=.75))
save("ione",cut(song,23.79,45.5,tail=.75))
save("together",cut(song,48.14,62.25,tail=1.0))
save("falling",loop(sea,.39,11.5))
save("tide",loop(sea,12.3,23.4))
save("cicadas",loop(sea,24.41,33.1))
heel=cut(effects,2.43,2.99)
toe=cut(effects,11.265,11.78)
clank=cut(effects,23.665,24.37)
splash=cut(effects,6.27,7.23,1.04)
drop=cut(effects,28.29,29.63)
tap=cut(effects,30.55,30.93)
answer=cut(effects,33.22,33.916)
bell=cut(effects,35.92,39.36)
save("stepStone",stoneRoom(layer((0,heel,.88),(.058,toe,.43))))
save("stepWet",stoneRoom(layer((0,splash,.74),(.021,toe,1),(.07,cut(sea,.7,1.12,tail=.32),.39))))
save("stepMetal",stoneRoom(layer((0,toe,1),(.05,cut(effects,23.67,24.2,.78),.22))))
save("stepWood",stoneRoom(cut(effects,16.21,17.24)))
save("knock",stoneRoom(layer((0,tap,1),(.01,cut(effects,35.94,36.6,1.55,tail=.31),.086))))
save("reply",stoneRoom(cut(effects,32.18,32.542),.29))
save("slow",stoneRoom(answer,.36))
save("distant",stoneRoom(layer((0,tap,1),(.13,tap,.83),(.56,answer,.6),(.938,tap,.7),(1.19,answer,.9)),.71))
save("bellA",stoneRoom(bell))
save("bellB",stoneRoom(cut(effects,35.92,39.32,1.498)))
save("valve",stoneRoom(layer((0,cut(effects,22.32,23.15,1.17,attack=.055),.58),(.58,clank,1))))
save("shutter",stoneRoom(layer((0,cut(effects,20.02,20.8,1.45,tail=.29),.33),(.318,clank,.68))))
save("bridge",stoneRoom(cut(effects,24.97,29.67)))
save("gate",stoneRoom(layer((0,cut(effects,20,22.248,1.21,tail=.35),.4),(1.48,drop,1))))
save("hit",stoneRoom(layer((0,drop,1),(.08,clank,.85),(.183,bell,.21))))
save("miss",stoneRoom(layer((0,cut(effects,17.39,18.32,.89),1),(.4,tap,.46),(.61,answer,.28),(.72,splash,.16))))
save("pulse",stoneRoom(layer((0,cut(sea,13.12,17.62,1.92,.22,.55),.65),(0,clank,.6))))
save("cross",stoneRoom(layer((0,cut(sea,13.22,15.68,2.58,.086,.32),.58),(.11,cut(effects,25.076,25.81,1.23,.18,.28),.3))))
save("splash",stoneRoom(splash))
save("flower",stoneRoom(layer((0,cut(effects,32.195,32.51,1.37),.38),(.04,cut(effects,3.12,3.54,.91),.22))))
