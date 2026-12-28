"""Make the offline comparison book from actual Kaiju renders and WebGPU screenshots."""
from pathlib import Path
import argparse, json, shutil

def make(dest,partial=False):
    folder=Path(dest)
    root=Path(__file__).resolve().parents[1]
    folder.mkdir(exist_ok=True,parents=True)
    shutil.copy2(root/'Content/UI/Porcelain.svg',folder)
    pairs=[
        ('Waterfall','arch','A limestone swallow','Follow the vertical fall beside the pine to the bronze ring, then back to the carved mouth in the foreground.'),
        ('Bath','bath','Cool stone, warm air','Reflected light moves across the floor of the pool. Yellow flags and climbing stems catch the sun.'),
        ('Fresco','turn','The return view','The bird and the poppy meet again in the failing plaster. A pair of copper returns feeds the workbench.'),
        ('Weigh House','pine','Above the waterworks','The pine marks the breach from the high terrace. The lavender grows where the parapet meets the drainage course.'),
        ('Night Court','lamp','Under the inspection lamp','Fig roots break through plaster into an old repair. A scalloped brass shade lights the ceramicist’s tools.'),
        ('Threshold','glass','Light through glass','The worn shelf, cut stone and opal transom at the end of the watch.'),
        ('Cliffs','ward','Homes in the cliff','The outer scarp is carved by the sea. Light reaches the galleries in rows.'),
        ('Title','00-title','Two birds, one sun','An illustrated civic seal and olive branches frame the live title view.'),
        ('Ceramics','04-request','The morning request','The dedication is lettered on the ceramic back. The caption follows the same words.'),
        ('Walkable joint','07-portal','The next level','The view beyond the gate follows the player. These two walks arrive at slightly different positions.'),
        ('After the pulse','24-vaults','The new shoreline','The western stacks part around a natural arch. Blue water deepens in the shadow of the sanctuary.'),
        ('Reply','28-answer','Two quick taps, one slow','Window light and a ripple in the glass answer the taps.')]
    pairs=[dict(name=k,title=t,detail=d,before=('Earlier' if n[0].isdigit() else 'Before')+'/'+n+'.png',
             after=('High' if n[0].isdigit() else 'Fine')+'/'+n+'.png',
             scope='WebGPU   /   Play' if n[0].isdigit() else 'Stage   /   Paired camera') for k,n,t,d in pairs]
    anchors=[('Waterfall','cascade','sanctuary','cascade','01-waterfall'),
             ('Night Court','valve','night','valve','17-shadow'),
             ('Pressure theatre','morning','theatre','morning','24-vent')]
    rows=[]
    for label,cam,scene,view,browser in anchors:
        items=[('Stage',f'Stage/{cam}.png'),('Windows · rays',f'Native/{scene}/frames/'+('cascade-rays' if scene=='sanctuary' else view)+'.png'),
               ('Windows · raster',f'Native/{scene}/frames/'+('raster' if scene=='night' else view+'-raster')+'.png'),
               ('WebGPU',f'High/{browser}.png')]
        if not partial:
            note={'Waterfall':'Compare the veining and bronze around the outlet, then check the contact shadows on the wet stone.',
                  'Night Court':'Watch the lit wall between the two wings. The inspection lamp casts the same clue on both settings.',
                  'Pressure theatre':'Compare the shadow behind the pressure bell and the reflection on the bronze face of the splitter.'}
            pairs.append(dict(name=['Fall','Valve','Bells'][len(rows)]+' · RT',title=label,detail=note[label],
                              before=items[2][1],after=items[1][1],scope='Windows   /   Same camera',light=True))
        photos=''.join(f'<a href="{p}"><img loading="lazy" alt="{label}, {n}" src="{p}"><span>{n}</span></a>' for n,p in items)
        rows.append(f'<h3>{label}</h3><div class="strip">{photos}</div>')
    details=[('02-fresco','Paint on lime'),('02-iris','A corner of the spring'),('07-head','Telescoping rails'),('14-crag','Outer stacks'),
             ('14-lavender','The bridge landing'),('17-shutters','Two shutters'),('18-ione','The last contour'),('24-seeds','The vents open'),
             ('27-cup','A place for the flower'),('29-morning','The same court')]
    plates=''.join(f'<a href="High/{id}.png"><img loading="lazy" alt="{label}" src="High/{id}.png"><span>{label}</span></a>' for id,label in details)
    # The inset uses the original capture, magnified in CSS. Each coordinate
    # gives the subject centre in a 1280 by 720 source frame.
    steps=[
        ('01-lip',666,239,8,'Over the lip'),
        ('02-drop',653,291,8,'Free fall'),
        ('03-ring',656,322,8,'The ring'),
        ('04-beak',282,307,4,'The beak'),
        ('05-spray',380,345,3,'Into the air'),
        ('06-landing',675,477,2,'First ripple'),
        ('07-water',632,574,2,'Afloat'),
        ('08-pocket',632,574,2,'In hand')]
    log=folder/'Petal'/'diagnostics.json'
    clock=json.loads(log.read_text(encoding='utf-8-sig')) if log.exists() else {}
    reel=[]
    for key,x,y,zoom,label in steps:
        timing=clock.get(key,{})
        seconds=timing.get("time",0)
        frame=f'Petal/frames/{key}.png'
        if not partial:assert (folder/frame).exists() and seconds
        reel.append(f'<button data-photo="{frame}" data-x="{x/12.8:.2f}" data-y="{y/7.2:.2f}" data-zoom="{zoom}"><b>{seconds:.2f} s</b><span>{label}</span></button>')
    study="""<details id="flight"><summary>The journey of a poppy</summary>
<p>Select a moment to follow the same flower through the joint. The detail enlarges the original frame. Times come from a 60 Hz native Play session.</p>
<div id="folio"><a id="full" href="Petal/frames/01-lip.png"><img loading="lazy" src="Petal/frames/01-lip.png" id="scene" alt="Flower at the inlet"></a>
<div id="lens"><img loading="lazy" src="Petal/frames/01-lip.png" alt="" id="bud"><small id="mag"></small></div></div>
<div id="reel">"""+''.join(reel)+"""</div></details>"""
    specimens=[
        ('roses','Yellow flag','The yellow standards fold upwards. Keep the roots below the waterline and the outer leaves clear of the column.','wilding.py'),
        ('lime','The first crossing','The torn silhouette belongs to the plaster mesh. Move it with the wall, keeping a narrow gap above the brick.','fresco.py'),
        ('flowering','Caper blossom','These low flowers share the edge of the workbench with a bronze collar. Preserve the space for a hand on its rim.','capparis.py'),
        ('capers','Salt caper','The stem falls over the seaward edge. Rotate about the seam in the coping.','capparis.py'),
        ('service','Hanging roots','The fig follows the joints in the masonry. Keep its lowest roots behind the working face of the lamp.','figarium.py'),
        ('paired','Double chime','The bell emblems sit below the test wheel. The pointer and ceramic firing lines stay separate.','capstan.py'),
        ('glass','Drawn milk glass','The luminous disk and bronze surround move independently. Check the light from the opposite end of the room.','ward.py'),
        ('arch','Flying water','Match the stream to the direction of the outlet. Move the spray and impact ripples with it.','tides.py')]
    notes=''.join(f'<article><a href="Fine/{n}.png"><img alt="{name}" src="Fine/{n}.png" loading="lazy"></a><h3>{name}</h3><p>{note}</p><small>{n} &nbsp; / &nbsp; {src}</small></article>' for n,name,note,src in specimens)
    fieldbook=f"""<details><summary>Field notes for the artist</summary>
    <p>Search Stage for the heading on each card. The small print gives the camera key for <code>tools/study.py</code> and the art source under <code>tools</code>. <a href="../../GARDEN.md">Read the editing guide</a></p><div class="samples">{notes}</div></details>"""
    header="""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Before You Wake · An afternoon on the coast</title><style>
*{box-sizing:border-box}html{color-scheme:dark}body{margin:0;background:radial-gradient(ellipse at 40% 0,#153b40 0,#081e24 62%);color:#e4e3cf;font:16px/1.55 "Segoe UI",sans-serif;min-height:100vh}
main{max-width:1580px;margin:auto;padding:2.1vw 4vw 6vw}header,footer,.line{display:flex;align-items:center;justify-content:space-between;gap:1rem}
header{border-bottom:1px solid #416160;padding-bottom:1.15rem}header img{width:clamp(100px,11vw,160px)}
h1,h2,h3{margin:0;font:normal clamp(2.2rem,4vw,4rem)/1.1 Georgia,serif;color:#ffedc9;letter-spacing:-.034em}
h2{font-size:clamp(1.9rem,2.4vw,2.8rem)}h3{font-size:1.57rem;margin:1.4rem 0 .8rem}
small,b{font-size:.71rem;letter-spacing:.2em;text-transform:uppercase;color:#edc182;font-weight:560}a{text-decoration:none;color:#f4d69c}
nav{display:flex;gap:.16rem .18rem;flex-wrap:wrap;margin:1rem 0}
button,summary{color:#c6dbd5;background:transparent;cursor:pointer;border:1px solid transparent;font:inherit}
button{padding:.4rem .67rem;border-radius:4px;font-size:.92rem}
button:hover,button:focus-visible{background:#21484d;color:white}button[aria-pressed=true]{color:#ffebc4;background:#183e42;border-color:#b79259}
.line{flex-wrap:wrap;align-items:baseline;margin-top:.94rem}p{margin:.4rem 0 1.55rem;color:#b5ceca}
figure{margin:0 auto;position:relative;aspect-ratio:16/9;max-width:min(100%,119vh);background:#10282b;overflow:hidden;--split:37%;box-shadow:0 15px 42px #0004}
figure img{position:absolute;width:100%;height:100%;object-fit:cover;inset:0;pointer-events:none}
#orig{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
figure b{background:#06161bdc;color:white;position:absolute;bottom:1rem;left:1rem;padding:.36rem .74rem;border-radius:2px;letter-spacing:.12em}
figure b.right{left:auto;right:1rem}
#rule{position:absolute;background:#ffe3ab;width:2px;top:0;height:100%;left:var(--split);transform:translateX(-50%);box-shadow:0 0 8px #0a161ad0}
#rule:after{content:"‹ ›";position:absolute;left:1px;top:50%;transform:translate(-50%,-50%);padding-bottom:4px;line-height:1.45;text-align:center;background:#0e292b;color:#ffdea4;border:1px solid #ddb471;border-radius:100%;font:24px Georgia;width:34px}
input{position:absolute;inset:0;width:100%;height:100%;opacity:0;margin:0;cursor:ew-resize}figure:focus-within{outline:2px solid #ffcf7e;outline-offset:4px}
footer{color:#9bb7b6;border-block:1px solid #36585c;padding:.7rem 0;margin:1.35rem 0;font-size:.9rem;flex-wrap:wrap}
.strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.8rem}
.strip img{width:100%;display:block;aspect-ratio:16/9;object-fit:cover}
.strip a:hover img{outline:2px solid #ddae68}span{display:block;padding:.34rem 0}
details{margin:1.9rem 0;border-bottom:1px solid #416160;padding-bottom:1rem}summary{color:#f4d69c;font:1.47rem Georgia,serif;margin-bottom:.65rem}
.samples{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.4rem 1.65rem}
article{padding:1rem 0;border-top:1px solid #35565b;display:flex;flex-direction:column}
article p{margin:0 0 .84rem;max-width:63ch}
article img{display:block;width:100%;aspect-ratio:16/9}
article small{margin-top:auto;letter-spacing:.11em;font-variant-numeric:tabular-nums}
article a:hover img{outline:2px solid #ddae68}
@media(max-width:750px){.samples{grid-template-columns:1fr;gap:.8rem}}
#folio{display:grid;grid-template-columns:2fr 1fr;gap:1rem;margin:1rem 0}
#scene{display:block;width:100%;aspect-ratio:16/9}
#lens{position:relative;overflow:hidden;background:#031418}
#bud{position:absolute;transform:translate(var(--x),var(--y));left:50%;top:50%}
#mag{position:absolute;right:.8rem;bottom:.8rem;color:#f8e5bc;background:#041920dc;padding:.3rem .55rem}
#reel{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:4px}
#reel button{text-align:left;padding:.68rem;font-size:.91rem;border-top:1px solid #52716d;white-space:normal}
#reel button[aria-pressed=true]{border-color:#bc965c}
@media(max-width:1100px){#reel{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:600px){#folio{grid-template-columns:1fr;gap:6px}#lens{aspect-ratio:2/1}#reel button{font-size:.8rem;padding:.43rem .22rem}#reel b{letter-spacing:.03em}}
@media(max-width:860px){.strip{grid-template-columns:repeat(2,minmax(0,1fr))}nav{flex-wrap:nowrap;overflow:auto;padding-bottom:6px}button{white-space:nowrap}header{margin-top:1rem}figure b{font-size:.58rem;left:.55rem;bottom:.55rem}figure b.right{right:.55rem}}
</style><main><header><div><small>Municipal water service &nbsp; · &nbsp; Art study</small><h1>Before You&nbsp;Wake</h1></div><img alt="" src="Porcelain.svg"></header>
<nav aria-label="Choose a view" id="tabs"></nav><figure id="split">
<img id="now" alt="Revised scene"><img id="orig" alt="Earlier scene"><b id="was">Earlier</b><b id="is">Revised</b><div id="rule"></div>
<input type="range" id="reveal" aria-label="Reveal earlier view" min="0" max="100" value="37"></figure>
<div class="line"><h2 id="title"></h2><small id="source"></small></div><p id="note" aria-live="polite"></p>
<footer><a id="old" href="">Open original</a>Drag the divider or use the arrow keys. Later views reveal puzzle solutions.<a id="new" href="">Open revision</a></footer>
<details><summary>Walking the sanctuary</summary><div class="strip">"""
    js="""</details><a href="../../README.md">Return to the project guide</a></main>
<script>
const views=PAIRS;
const el=id=>document.getElementById(id);
const select=i=>{
 const p=views[i];
 el('was').textContent=p.light?'Raster':'Earlier';
 el('is').textContent=p.light?'Ray tracing':'Revised';
 el('old').textContent=p.light?'Open raster':'Open original';
 el('new').textContent=p.light?'Open ray tracing':'Open revision';
 el('reveal').setAttribute('aria-label',p.light?'Reveal raster reference':'Reveal earlier view');
 el('now').alt=p.title+(p.light?' with ray tracing':', revised');
 el('orig').alt=p.title+(p.light?' in raster':', earlier');
 el("orig").src=el("old").href=p.before;
 el("now").src=el("new").href=p.after;
 el("title").textContent=p.title;
 el("source").textContent=p.scope;
 el("note").textContent=p.detail;
 Array.from(el("tabs").children).forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
};
views.forEach((p,i)=>{const b=document.createElement("button");b.textContent=p.name;b.onclick=()=>select(i);el("tabs").append(b)});
el("reveal").oninput=e=>el("split").style.setProperty("--split",e.target.value+"%");
select(0);
const steps=Array.from(el('reel').children);
function frame(b){
 const data=b.dataset;
 steps.forEach(step=>step.setAttribute('aria-pressed',step===b));
 el('scene').src=el('full').href=data.photo;
 el('scene').alt=b.querySelector('span').textContent;
 const im=el('bud');
 im.style.setProperty('--x','-'+data.x+'%');
 im.style.setProperty('--y','-'+data.y+'%');
 im.style.width=(100*data.zoom)+'%';
 im.src=data.photo;
 el('mag').textContent=data.zoom+'×';
}
steps.forEach(b=>b.onclick=()=>frame(b));
frame(steps[0]);
</script></html>"""
    text=header+plates+'</div></details><details><summary>Stage, native and browser</summary><p>Stage uses the saved starting state and the desktop camera pose. Portals, moving shadows, tile signals and lights change in Play. Browser frames come from a separate keyboard walk.</p>'+''.join(rows)+js.replace('PAIRS',json.dumps(pairs))
    text=text.replace('<details><summary>Walking',study+fieldbook+'<details><summary>Walking')
    if not partial:
        video="""<details><summary>The spring watch in motion</summary>
        <p>A single WebGPU take with sound. The walk begins at the title and turns back to the painted wall.</p>
        <video controls playsinline preload="none" width="1920" height="1080" style="display:block;width:100%;height:auto;max-width:119vh;margin:auto" poster="High/00-title.png" src="Opening/Opening.mp4"></video>
        </details>"""
        text=text.replace('<details id="flight">',video+'<details id="flight">')
        import re
        files=set(re.findall(r'src="([^"]+)"',text))
        for row in pairs:files.update([row['before'],row['after']])
        missing=sorted(path for path in files if not (folder/path).exists())
        if missing:raise ValueError(missing)
        print(len(files),'linked captures and graphics')
    (folder/'index.html').write_text(text,encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--partial',action='store_true')
    make(**vars(p.parse_args()))
