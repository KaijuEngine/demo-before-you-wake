"""Letters in black slip. Capitals drawn as individual strokes, no font files.
Extract the seven short requests from the Stage recipe at publish time.
Each reverse is a named, UV-mapped child that follows its tablet in Play.
"""
from math import pi,cos,sin
import ast,random,json,textwrap,sys
from pathlib import Path
from craft import Mesh
ROOT=Path(__file__).resolve().parents[1]
W,H=720,512
names=['Morning order','Last contour','Eleni','Manos','Last shift','Spring watch','The last cold header']
scribes=['Nikos','Ione','Eleni','Manos','Night','Spring','East']
# Coordinates on a six by eight writing square, beginning at the top left.
glyph={
    'A':'083068 1555','B':'0800304152533404 345566573808','C':'61402011020617284867',
    'D':'080030516265574808','E':'50000858 0444','F':'080050 0444','G':'61402011020617284857666434',
    'H':'0008 0464 6068','I':'0040 2028 0848','J':'1060 5055564738281706','K':'0008 6006 2468',
    'L':'000858','M':'0800356068','N':'08006860','O':'20405162665748281706021120',
    'P':'0800405162534404','Q':'20405162665748281706021120 4568','R':'0800405162534404 3468',
    'S':'6140201102132444556657482807','T':'0060 3038','U':'0006172848576660',
    'V':'003860','W':'0018334860','X':'0068 0860','Y':'003460 3438','Z':'00600868',
    '.':'1718',',':'2719','-':'0444','/':'0860',' ':'',
}

def texts():
    found={}
    for script in ('sanctuary','route'):
        tree=ast.parse((ROOT/'tools'/(script+'.py')).read_text(encoding='utf-8-sig'))
        for node in ast.walk(tree):
            if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Name):continue
            if node.func.id=='request':name,text=node.args[0],node.args[4]
            elif node.func.id=='add' and node.args and getattr(node.args[0],'value',None)=='request':
                name=node.args[1];text=next(k.value for k in node.keywords if k.arg=='Text')
            else:continue
            if isinstance(name,ast.Constant):found[name.value]=text.value.split('     /     ')
    assert set(found)==set(names)
    return found


def paint(index,text,sign):
    import numpy as np,cv2 as cv
    from PIL import Image,ImageDraw
    rng=random.Random(302+index)
    S=3
    mask=Image.new('L',(W*S,H*S),0)
    brush=ImageDraw.Draw(mask)
    def line(pts,width=3,tone=255):
        brush.line([(round(x*S),round(y*S)) for x,y in pts],fill=tone,width=round(S*width),joint='curve')
    def write(msg,cy,h,weight,tilt):
        lengths=[max([int(s[i]) for s in glyph[z].split() for i in range(0,len(s),2)] or [2]) for z in msg]
        step=min(h/8,599/sum(x+2.75 for x in lengths))
        offset=W*.5-.5*sum(x+2.75 for x in lengths)*step
        for letter,width in zip(msg,lengths):
            x=offset
            y=cy-h*.5+rng.uniform(-.035,.035)*h
            l=tilt+rng.uniform(-.031,.031)
            def pen(u,v):
                return (x+(u+l*(8-v))*step+rng.uniform(-.010,.010)*h,y+v*h*.125+rng.uniform(-.014,.014)*h)
            for s in glyph[letter].split():
                points=[pen(int(s[i]),int(s[i+1])) for i in range(0,len(s),2)]
                line(points,max(2.6,min(weight,step*1.11))*rng.uniform(.93,1.05),rng.randint(218,254))
            offset+=step*(width+2.75)
    line([(23,32),(34,22),(W-31,22),(W-23,31),(W-23,H-36),(W-36,H-22),(35,H-22),(23,H-34),(23,32)],3,171)
    for i in (-1,1):
        for j in (-1,1):
            x,y=(W/2+i*302,H/2+j*198)
            line([(x-5*i,y),(x+5*i,y-10*j),(x+16*i,y),(x+5*i,y+10*j),(x-5*i,y)],4,208)
    # Four-petalled municipal stamp between ruled lines.
    for i in [-1,1]:
        line([(360+i*32,53),(360+i*225,53)],1.8,171)
    for i in range(4):
        t=i*pi/2
        def p(r,rot=0):return (360+cos(t+rot)*r,53+sin(t+rot)*r)
        line([p(1),p(13,-.42),p(18),p(13,.42),p(1)],3,231)
    rows=textwrap.wrap(text.upper(),width=18 if len(text)<74 else 21,break_long_words=False)
    dy=277/len(rows)
    for k,row in enumerate(rows):
        cy=80+dy*(k+.5)
        line([(62,cy+.36*dy),(W-62,cy+.36*dy)],1.8,42)
        write(row,cy,min(dy*.655,48),5.3,.075)
    for x in [280,440]:
        line([(x-3,379),(x,376),(x+3,379),(x,382),(x-3,379)],2.5,171)
    line([(280,379),(440,379)],2,177)
    write(sign.upper(),431,43,5.7,.27)
    field=np.asarray(mask.resize((W,H),Image.Resampling.LANCZOS),np.float32)/255
    gen=np.random.default_rng(83+index)
    def texture(n):return cv.resize(gen.standard_normal((n,n)).astype('f'),(W,H),interpolation=cv.INTER_CUBIC)
    m=texture(4);n=texture(67);f=texture(370)
    y,x=np.mgrid[:H,:W]
    d=np.minimum.reduce([x,y,H-y-1,W-x-1]).astype('f')
    edge=np.exp(-d*.055)
    stain=np.clip(.038*m+.026*n+.019*f+.024*texture(23)-.18*edge,-.27,.074)
    # Iron-oxide of the signature and black slip of the text.
    ground=np.array([245,216,168])*(1+stain[...,None])
    ink=np.where(((y>363)|(y<75))[...,None],[132,54,22],[23,43,46])
    mask=np.clip(field*(1+.1*f+.06*n),0,1)[...,None]
    col=ground*(1-mask)+ink*mask
    height=.21*m+.12*n+.042*f-.9*field-edge
    return col,cv.GaussianBlur(height,(5,5),.71)


def dye():
    import numpy as np
    from PIL import Image
    from smalt import sculpt
    labels=texts()
    img=np.full((4*H,2*W,3),225,np.uint8)
    normals=np.full_like(img,(128,128,255))
    for i,name in enumerate(names):
        x=i%2*W;y=i//2*H
        rgb,cut=paint(i,*labels[name])
        img[y:y+H,x:x+W]=np.clip(rgb,0,255).astype('uint8')
        normals[y:y+H,x:x+W]=np.round(255*sculpt(cut,.39)).astype('uint8')
    for key,data in [('Inlay',img),('Cut',normals)]:
        im=Image.fromarray(data).quantize(colors=160,dither=0)
        im.save(ROOT/'Imports'/('Ostraca'+key+'.png'),optimize=True)
        if key=='Inlay':im.save(ROOT/'Evidence/Ostraca.png')


def build():
    result={}
    for i,title in enumerate(scribes):
        m=Mesh()
        m.preserve_uv=True
        z=-.0233
        m.quad((.202,-.145,z),(-.202,-.145,z),(-.202,.145,z),(.202,.145,z),'#ffffff')
        m.uv=[(.5*(i%2+.005+.99*x),.25*(i//2+.005+.99*y)) for x,y in m.uv]
        result['slip'+title]=m
    return result


def plant(add,group):
    for key,parent in zip(scribes,names):
        add('slip'+key,'Carbon   /   '+key,parent=parent,m='ostraca')


if __name__=='__main__':
    dye()
    if len(sys.argv)>1:
        from smalt import install
        install(Path(sys.argv[1]).resolve(),ROOT,['Ostraca'],'Ostraca')


