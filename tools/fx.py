"""Publish the six particle systems through Kaiju authoring.
Usage: python tools/fx.py KAIJU PROJECT [--verify] [--rebuild]
The existing pressure drawings belong to relief_maps.py and are read-only
here. --rebuild replaces the six VFX recipes, including the hydraulic pass.
Use --verify on an isolated project to check the pollen edit and restoration.
"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

TILE = "Content/Maps/CommonMain.kmotion"
HYDRAULIC = {'intake', 'spout', 'spray'}

EFFECTS = r"""
local f=kaiju.vfx
local layers={}
local function layer(name,rate,life,velocity,spread,shape,size,opacity,color,aspect,brightness)
 local l={name=name,space='local',capacity=math.ceil(rate*life[2])+4,lifetime=life,rate=rate,
  velocity=velocity,spread=spread,bindings={{parameter='Density',target='rate'}},
  appearance={shape=shape,size=size,color=color,opacity=opacity,aspect=aspect,emission=brightness,
    softDistance=.035,sizeRange={.66,1}}}
 layers[#layers+1]=l
 return l
end
local cool={'#90D2D1','#E7FEFF','#B2E4E5'}
local chalk={'#FFEEC9','#FFFEE2','#C5D8DE'}
local function along(l,x)
 l.emission={shape='path',path={{-x,0,0},{x,0,0}}}
end
local function curl(l,s,f)
 l.motion={{type='curl',strength=s,frequency=f,speed=.35,seed=71}}
end
if key=='pollen' then
 local l=layer('Pine pollen',6,{3,5},{.24,.017,.05},{.075,.04,.08},'glow',{.02,.045,.03},{0,.58,.74,.52,0},
  {'#FFF0B7','#FFD887','#FFEBC3'},1,1.6)
 l.appearance.blend='additive' l.radius=3.2 l.emission={shape='ball'} curl(l,.07,.42)
 l.qualityPriority='background'
elseif key=='intake' then
 local l=layer('Silver threads',104,{.35,.38},{0,-3.7,0},{.12,.10,.12},'spark',{.012,.023,.013},{0,.93,.89,.38,0},cool,16,1.9)
 l.radius=.48 l.offset={0,1.95,0} l.acceleration={0,-8.1,0}
 local h=layer('Refraction',28,{.18,.27},{0,.50,0},{.56,.29,.55},'glow',{.035,.096,.021},{0,.78,0},chalk,1,1.6)
 h.emission={shape='ring'} h.radius=.50 h.appearance.blend='additive'
elseif key=='spout' then
 local l=layer('Re-entry',88,{.42,.64},{0,.08,4.75},{.43,.42,.6},'spark',{.022,.044,.017},{0,.97,.81,.56,0},cool,5.1,1.6)
 along(l,.28) l.acceleration={0,-9.81,0}
 local d=layer('Heavy beads',54,{.49,.65},{0,-.14,4.8},{.81,.96,.64},'orb',{.024,.048,.029},{0,.91,.86,.87,0},chalk,1.2,1.2)
 along(d,.27) d.acceleration={0,-9.81,0}
elseif key=='spray' then
 local l=layer('Splash',78,{.24,.6},{0,2.7,0},{1.55,.91,1.52},'spark',{.021,.04,.031},{0,.8,.79,0},cool,2.7,1.35)
 l.radius=.26 l.acceleration={0,-9.81,0}
 local m=layer('Veil',20,{.47,.92},{.19,.48,.15},{.45,.39,.45},'smoke',{.18,.54,.86},{0,.19,.13,0},cool,1,1)
 m.radius=.33 curl(m,.34,.76)
elseif key=='dust' then
 local l=layer('Quarry meal',46,{.56,1.03},{0,-.46,.1},{.21,.25,.16},'smoke',{.073,.41,.63},{0,.39,.19,0},
  {'#D5B38A','#FCE7C1','#E7D4AA'},1,1)
 along(l,1.93) l.emission.duration=.52 l.acceleration={0,-2.37,0}
 local b=layer('Grit',73,{.39,.79},{0,-.8,.02},{.39,.19,.39},'shard',{.021,.048,.025},{.24,.82,.67,0},chalk,1.2,1)
 along(b,1.88) b.emission.duration=.37 b.acceleration={0,-9.81,0}
elseif key=='seeds' then
 local b=layer('White sycamore down',31,{2.4,3.74},{.21,2.06,-.54},{.24,.32,.23},'orb',{.024,.092,.07,.046},{0,.98,.94,.86,0},chalk,1.37,1.32)
 along(b,2.62) b.emission.duration=.91 b.acceleration={.08,-.53,-.114} curl(b,.51,.38)
 b.capacity=32
 local l=layer('Backlight',19,{1.74,2.95},{.24,1.94,-.52},{.26,.29,.17},'glow',{.059,.162,.081},{0,.67,.4,0},chalk,1,1.4)
 along(l,2.55) l.emission.duration=.84 l.acceleration={.09,-.46,-.118} curl(l,.48,.41)
 l.capacity=20 l.appearance.blend='additive'
else error('Unrecognized effect') end
local source={version=1,name=title,seed=4832,layers=layers,
 parameters={{name='Density',type='float',min=0,max=1,default=1}}}
if existing then f.open{path=path} f.replace{source=source} else f.create{source=source} end
assert(f.validate().valid)
return f.save{path=path}
"""
ASSETS = dict(pollen='PineLight',intake='SilverFall',spout='SwallowJet',
              spray='CisternSpray',dust='Keystone',seeds='MorningDown')


def publish(editor, root, verify=False, rebuild=False, down=False):
    root = Path(root).resolve()
    (root / "tools").mkdir(exist_ok=True)
    (root / "Evidence").mkdir(exist_ok=True)
    def run(src, save=False, capture=''):
        with TemporaryDirectory() as d:
            file = Path(d) / 'author.lua'
            file.write_text(src,encoding='utf-8')
            args = [editor,'run',file,'--project',root]
            if save:
                args.append('--allow-save')
            if capture:
                args += ['--target','motion','--time','1','--out',root / 'Evidence' / capture]
            job = subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
            if job.returncode:
                raise RuntimeError(job.stderr + job.stdout)
            return json.loads(job.stdout)

    def openasset(key,path):
        api = 'motion' if key=='tile' else 'vfx'
        return f"local f=kaiju.{api}; local d=f.open{{path='{path}'}}; "

    paths = {'tile':TILE, **{k:f'Content/Particles/{v}.vfx' for k,v in ASSETS.items()}}
    ids = {}
    for key,path in paths.items():
        existing = (root/path).exists()
        if key=='tile':
            # Retain the legacy tile ID for older scene compilers. Never
            # overwrite a Motion artist's revision during a particle rebuild.
            if existing:
                ids[key]=run(openasset(key,path)+'return d.id')['value']
            else:
                import maps
                from relief_maps import Workshop
                opts=dict(path=path,paths=maps.paths[3],channel=3,exists=False,publish=True)
                ids[key]=Workshop(editor,root).call(save=True,params=opts)['action']['id']
        elif not existing or rebuild or (down and key=='seeds'):
            # The hydraulic drafts in tide_spray.lua have additional layers.
            # Seed a missing VFX asset first so the current recipe can open it.
            if not existing or key not in HYDRAULIC:
                script=f"local key,title,path,existing='{key}','{ASSETS[key]}','{path}',{str(existing).lower()}\n"+EFFECTS
                ids[key]=run(script,save=True)['action']['id']
            if key in HYDRAULIC:
                recipe=Path(__file__).with_name('tide_spray.lua')
                params=json.dumps(dict(name=ASSETS[key],path=path))
                result=subprocess.run([editor,'run',recipe,'--project',root,'--params',params,'--allow-save'],
                    capture_output=True,encoding='utf8',errors='replace')
                if result.returncode:
                    raise RuntimeError(result.stdout+result.stderr)
                ids[key]=json.loads(result.stdout.strip().splitlines()[-1])['action']['id']
        else:
            ids[key] = run(openasset(key,path)+'return d.id')['value']
        print(key,ids[key],flush=True)
    (root / "tools/fx.json").write_text(json.dumps(ids,indent=2)+'\n')
    if not verify:
        return
    report = {}
    for key,path in paths.items():
        if key=='tile':
            report[key] = run(openasset(key,path)+'return f.validate{times={0,.2,.7,1}}',capture='Tile.png')['value']
        else:
            report[key] = run(openasset(key,path)+'return f.profile{time=1.5}')['value']

    start=openasset('pollen',paths['pollen'])
    def rate():
        return run(start+"return f.inspect{layer='Pine pollen'}.layer.rate")['value']
    def set_rate(value):
        run(start+"f.patch{layer='Pine pollen',set={rate="+str(value)+"}} return f.save{}",save=True)
    initial=rate()
    test=4 if initial!=4 else 6
    try:
        set_rate(test)
        changed=rate()
        assert changed==test
    finally:
        set_rate(initial)
    restored=rate()
    assert restored==initial
    report['roundTrips']={'pollen':[initial,changed,restored]}
    (root/'Evidence/FX.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    publish(*sys.argv[1:3],verify='--verify' in sys.argv,rebuild='--rebuild' in sys.argv,down='--down' in sys.argv)



