"""Vector masters for Before You Wake. Units inside each viewBox are design units."""
import math
from random import Random

ivory='#fff4cd'
gold='#eda95b'
brass='#d19c59'
red='#e44a25'
sea='#86bfbe'
ink='#062530'

def svg(w,h,s,body,defs=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(w*s)}" height="{int(h*s)}" viewBox="0 0 {w} {h}">\n<defs>{defs}</defs>\n{body}\n</svg>\n'

def path(d,c='none',line='none',width=1,a=1):
    return f'<path d="{d}" fill-rule="evenodd" fill="{c}" stroke="{line}" stroke-width="{width}" opacity="{a}"/>\n'

def dot(x,y,r,c,a=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{a}"/>\n'

def grad(name,stops,vertical=False):
    s=f'<linearGradient id="{name}" x1="0%" y1="0%" '+('x2="0%" y2="100%">' if vertical else 'x2="100%" y2="0%">')
    for p,c,a in stops:
        s+=f'<stop offset="{p}%" stop-color="{c}" stop-opacity="{a}"/>'
    return s+'</linearGradient>\n'

def seal():
    # 15:8 landscape. The red horizon stays flat through both halves of the joint.
    d=grad('terracotta',[(0,'#f9bf70',1),(60,'#eb6335',1),(100,'#c63c22',1)],True)
    d+=grad('glaze',[(0,'#fffae5',1),(64,'#ffeab5',1),(100,'#d79d51',1)],True)
    lines=''
    for i in range(-36,37):
        a=math.radians(i*2.5)
        s,c=math.sin(a),-math.cos(a)
        l=11 if i%6==0 else 6 if i%3==0 else 3.5
        lines+=f'M{150+74*s:.2f} {105+74*c:.2f}l{l*s:.2f} {l*c:.2f}'
    b=path(lines,'none',gold,1,.87)
    b+=path('M65 106A85 85 0 0 1 235 106 M80 106A70 70 0 0 1 220 106','none',gold,1,.8)
    b+=path('M83 105A67 67 0 0 1 217 105','none',ivory,2)
    b+=path('M90 105A60 60 0 0 1 210 105Z','url(#terracotta)')
    b+=path('M150 0L155 10L150 20L145 10Z M49 91L54 97L49 103L44 97Z M251 91L256 97L251 103L246 97Z',gold)
    b+=dot(150,10,1.9,ink)
    b+=path('M4 107H296M22 111H150M198 111H278','none',gold,1.2)
    b+=path('M83 112Q110 106 136 111T225 110Q194 117 173 115T83 112M116 120L174 118L193 120L134 122Z M110 130L154 127L167 130Z M144 137L165 135L183 137Z M136 143L156 145L173 143L155 142Z',red)
    b+=path('M29 119Q64 117 100 118L85 121Z M80 125L148 124L112 127Z M191 125L246 123L213 126Z M154 132L168 130H222Z M86 133L130 131L146 134Z M109 139L136 137L149 139Z M135 151L155 149L165 151Z M209 116L278 117L237 119Z',sea)
    b+=path('M53 115L110 114L87 116Z M149 116L194 115L176 117Z M145 124L184 123L175 125Z M158 127H207L173 129Z M173 141L199 139L184 141Z',ivory)
    # Lower wing behind, burnished edges.
    b+=path('M144 87C147 62 176 39 209 28C188 43 181 57 174 76L156 93Z',gold,ink,1.8)
    b+=path('M153 78Q172 53 191 41Q169 60 167 78Z',ink)
    # Scissor-tail, white breast and ink nape.
    swallow='M19 88Q66 105 125 86C120 81 111 79 106 71L114 71C107 67 101 62 97 56L105 57Q92 48 86 36L96 40Q81 23 58 10C118 25 142 49 158 74C168 72 176 62 186 63C195 64 197 68 201 71L216 75L201 78C184 102 155 106 123 100C96 105 68 126 43 148Q65 118 88 102Q54 104 19 88Z'
    b+=path(swallow,'url(#glaze)',ink,2.3)
    b+=path('M62 97Q104 98 134 86C127 79 119 78 114 74L122 75L105 61L115 62Q100 53 94 43L109 49Q92 31 75 18C114 30 141 52 157 78C168 76 175 65 187 65Q196 66 200 74L206 75L191 76L179 74Q172 84 159 88Q131 92 108 98Q95 102 78 116L94 100Z',ink)
    b+=path('M107 38Q137 55 152 82Q134 59 107 38M115 55L143 79Q134 67 115 55M123 71L137 80L129 77Z',sea)
    b+=path('M175 85C184 73 193 76 199 78Q188 88 175 85Z',red)
    b+=dot(191,71,1.8,ivory)
    b+=path('M182 91Q165 102 143 98Q164 98 182 91',brass)
    return svg(300,160,2,b,d)


# Original inscription. Outlines are on a 100-unit cap line. Compound paths
# use opposite winding so counters survive editors that drop fill-rule.
glyph = {
'B': (72, 'M0 0H32C55 0 64 10 64 23C64 35 54 43 45 46C62 48 72 58 72 72C72 89 59 100 35 100H0V98Q12 98 12 88V13Q12 2 0 2ZM25 5V45H32C43 45 51 37 51 24Q51 4 32 4ZM25 49V84Q25 96 36 96C52 96 58 86 58 72C58 56 44 49 32 49Z'),
'E': (66, 'M0 0H63L65 19H63Q59 5 46 5H25V45H45Q56 45 56 35H58V60H56Q56 50 45 50H25V85Q25 95 36 95H47Q61 95 66 79H68L65 100H0V98Q12 98 12 88V12Q12 2 0 2Z'),
'F': (64, 'M0 0H64L66 19H64Q60 5 47 5H25V46H44Q55 46 55 35H57V62H55Q55 51 44 51H25V87Q25 98 39 98V100H0V98Q12 98 12 88V12Q12 2 0 2Z'),
'O': (99, 'M50 -2C81 -2 99 20 99 48C99 80 78 102 49 102C19 102 0 80 0 52C0 21 21 -2 50 -2ZM46 2C28 2 15 17 15 45C15 76 30 98 53 98C72 98 84 81 84 55C84 24 69 2 46 2Z'),
'R': (78, 'M0 0H34C56 0 68 10 68 26Q68 45 46 53L67 84Q79 101 88 99V101C72 105 62 101 53 86L37 61Q34 56 25 56V87Q25 98 38 98V100H0V98Q12 98 12 87V12Q12 2 0 2ZM25 5V51L33 52Q54 52 54 27Q54 4 32 4Z'),
'Y': (87, 'M-3 0H34V2Q22 2 28 12L48 48L66 12Q71 2 59 2V0H89V2Q79 2 73 12L50 55V87Q50 98 63 98V100H24V98Q37 98 37 87V57L11 12Q5 2 -3 2Z'),
'U': (92, 'M-2 0H36V2Q23 2 23 12V65C23 87 34 96 52 96C69 96 79 84 79 65V12Q79 2 66 2V0H97V2Q85 2 85 12V65C85 89 72 102 49 102C22 102 10 91 10 65V12Q10 2 -2 2Z'),
'W': (131,'M-2 0H33V2Q22 2 26 13L49 79L65 35L57 13Q53 2 43 2V0H80V2Q67 2 71 13L94 79L116 13Q120 2 107 2V0H137V2Q126 2 122 13L91 102H88L68 43L46 102H43L12 13Q8 2 -2 2Z'),
'A': (92, 'M0 98Q10 98 15 86L49 -2H52L86 86Q91 98 101 98V100H62V98Q76 98 71 86L63 65H29L21 86Q16 98 30 98V100H0ZM31 60H61L46 18Z'),
'K': (82, 'M0 0H38V2Q25 2 25 12V50L66 10Q74 2 61 2V0H94V2Q83 2 73 11L37 46L75 86Q87 98 96 98V100H72Q66 99 59 91L25 53V87Q25 98 38 98V100H0V98Q12 98 12 87V12Q12 2 0 2Z'),
}
def lettering():
    def line(word,tracking,y,face):
        d={'YO':-7,'WA':-13,'AK':4,'KE':12}
        cursor=0
        output=''
        previous=''
        for c in word:
            if c==' ':
                cursor+=27
                previous=c
                continue
            cursor+=d.get(previous+c,0)
            w,shape=glyph[c]
            output+=f'<g transform="translate({cursor} 0)">'+path(shape,'url(#'+face+')')+'</g>'
            cursor+=tracking+w
            previous=c
        width=cursor-tracking
        return f'<g transform="translate({(760-width)/2} {y})">'+output+'</g>'
    d=grad('incised',[(0,'#fff8e7',1),(65,'#fff5d7',1),(100,'#e6c28e',1)],True)
    d+=grad('aureate',[(0,'#ffeece',1),(30,'#fde3ae',1),(100,'#edb067',1)],True)
    b=line('BEFORE',22,7,'incised')+line('YOU WAKE',12,137,'aureate')
    return svg(760,244,1.5,b,d)


def olive():
    # A cut branch, partly in deep shade. Each leaf has an ink midrib and a lit edge.
    rng=Random(27)
    b=path('M-10 -34Q74 16 127 43T254 66L372 43Q216 93 119 44Q101 36 88 31Q137 86 148 164Q135 105 100 57Q70 25 52 21Q79 68 60 131T59 239Q37 194 57 123Q81 43 34 16L-8 3Z','#27555a')
    b+=path('M-7 0Q67 19 113 42T245 67Q300 64 370 42M30 0Q107 35 134 110M43 13Q76 48 57 123T57 244M64 87Q42 119 -5 138M172 59Q226 43 249 -7M206 67Q240 104 290 116','none',brass,1.3,.95)
    for x,y,deg,scale in [
        (20,16,63,1.4),(17,19,101,.78),(58,32,7,1),(59,52,139,1),(66,62,58,.94),
        (62,97,103,.99),(29,121,133,1),(57,130,54,.86),(51,163,106,.99),(50,188,74,1.2),(57,219,105,.83),
        (96,38,49,.84),(118,70,86,.84),(124,84,26,.8),(141,120,68,.91),(151,54,31,.94),(153,54,-50,.7),
        (187,54,-18,.86),(211,35,-49,1),(225,25,-8,1.1),(214,75,11,1),
        (233,96,50,.65),(256,104,16,.85),(253,68,-29,1.3),(282,59,13,1.1),(303,56,-38,.83),(335,53,-5,.9)
    ]:
        color=rng.choice(['#357570','#498171','#3a6860','#27625c','#305b53'])
        b+=f'<g transform="translate({x} {y}) rotate({deg}) scale({scale})">'
        b+=path('M0 0C25 -13 47 -5 73 -10Q48 2 42 6Q25 17 0 0',color)
        b+=path('M0 0Q21 -12 51 -8Q24 -5 6 1Q29 5 62 -6C48 0 25 8 0 0',brass,'none',1,.61)
        b+=path('M4 1Q32 5 67 -8','none',ink,1.4,.8)+'</g>'
    for x,y in [(129,49),(143,53),(61,128),(65,146),(272,73),(289,78),(93,46),(237,15)]:
        b+=f'<g transform="translate({x} {y}) rotate({rng.randint(-34,42)})">'+path('M0 -10V2A7 10 0 1 0 1 2Z',ink,brass,1.2)+path('M4 6Q5 12 2 15Q8 13 4 6',gold)+'</g>'
    return b

def shore():
    rng=Random(163)
    b=path('M0 862Q160 851 288 840L406 792L465 794L510 742L536 732L540 721L580 712L590 719L602 704L668 698L717 729L748 729L790 808L680 859L0 931Z','url(#bluff)','none',1,.26)
    # dry bridge, the keystone juts past the coping
    arc='M0 703H478V710H486V719H478V828H462V775A41 41 0 0 0 380 775V841H364V775A41 41 0 0 0 282 775V847H266V775A41 41 0 0 0 184 775V853H168V775A41 41 0 0 0 86 775V855H70V775A41 41 0 0 0 -12 775Z'
    b+=path(arc,'#124047',brass,1.1,.65)+path('M0 707H478M0 713H486M0 717H478','none',sea,1.5,.46)
    marks=''
    for i in range(5):
        x=29+98*i
        marks+=f'M{x-44} 778A44 44 0 0 1 {x+44} 778m-88 0V846m91 -68V840m-6 -66h17v6h-17z'
        for j in range(-3,4):
            a=math.radians(j*22.5)
            s,c=math.sin(a),-math.cos(a)
            marks+=f'M{x+44*s:.1f} {778+44*c:.1f}l{7*s:.1f} {7*c:.1f}'
    b+=path(marks,'none',gold,1.1,.55)
    b+=path('M0 782L105 795L135 820L161 825L197 855L271 867L347 886L437 904H0Z M498 841L513 825L568 817L594 806L610 813L637 807L688 811L711 818L730 821L732 846Z','url(#headland)')
    b+=path('M442 840L450 808L472 803L485 794L520 797L544 809L576 811L578 822L647 846Z','#1e4444',brass,1.15,.68)
    for x,y,w,h in [(476,797,19,97),(455,805,14,78),(515,802,23,139),(553,811,12,60),(606,818,22,146),(624,819,20,113),(642,826,24,157),(572,819,29,90),(37,752,44,209),(17,776,36,252),(61,775,31,156)]:
        left=[]
        right=[]
        for i in range(14):
            width=math.sin(i/14*math.pi)**.59*w*.5*rng.uniform(.6,1.12)
            left.append(f'{x-width:.1f} {y-h*i/14:.1f}')
            right.append(f'{x+width:.1f} {y-h*i/14:.1f}')
        b+=path('M'+'L'.join(left+[f'{x+2} {y-h}']+right[::-1])+'Z','#092d30','#346763',1)
        b+=path('M'+'L'.join(right[::-1]),'none',gold,1,.6)
    # The coast is cut into contour lines; its eastern edge fades into the scene.
    b+=path('M78 780L112 781L119 791M210 818L253 813L319 815M337 807L398 799L411 791M290 829L341 819L354 820M413 829L446 821L477 816M463 830L504 827L527 829M486 809L548 786L576 782','none',sea,.85,.51)
    b+=path('M99 751L114 753L118 744L108 741L115 729L128 723L166 725L183 740L188 756L195 766L179 771L168 763L141 766L134 757L116 761Z','#173e43','none',1,.4)
    b+=path('M0 843L101 840L240 843L380 836L452 839L560 835L626 840L781 837V900H0Z','url(#water)')

    cuts=''
    for i in range(55):
        x=rng.uniform(80,595)
        y=rng.uniform(838,900)
        length=rng.uniform(18,145)
        cuts+=f'M{x:.1f} {y:.1f}l{length:.1f} 0l-{length*.5:.1f} {rng.uniform(.5,2):.1f}Z'
    b+=path(cuts,'#629894','none',1,.64)
    b+=path('M141 863H453M94 841H566M313 845H436M394 859H550M117 888H292M396 872H498M460 876H612','none',brass,1,.55)
    b+=path('M-12 639L3 621L23 712L80 764L117 780L139 805L214 831L278 888L348 910H-10Z','#08212a')
    # Shore grass and a cluster of windblown poppies
    for i in range(70):
        x=rng.uniform(-14,278)
        y=918+rng.uniform(0,24)
        dx=rng.uniform(-46,67)
        height=rng.uniform(54,200)-x*.27
        b+=path(f'M{x:.1f} {y:.1f}q-8 {-height*.57:.1f} {dx:.1f} {-height:.1f}q{-dx:.1f} {height*.78:.1f} {rng.uniform(3,16)-dx:.1f} {height:.1f}Z',rng.choice(['#3f7161','#3a6055','#234644','#31736e','#435d47','#0e3638']))
    for x,y,rot,size in [(92,760,-24,.71),(36,676,-28,1.11),(108,697,18,.98),(170,781,-17,.82),(74,827,36,1.35),(235,841,10,.58)]:
        b+=path(f'M{x} {y}q-40 57 -21 250','none',brass,1.8)
        b+=f'<g transform="translate({x} {y}) rotate({rot}) scale({size})">'
        b+=path('M0 2Q-20 -2 -23 -21Q-25 -34 -14 -28Q-15 -39 -3 -35C5 -42 15 -32 13 -22Q22 -26 24 -17Q16 2 0 2Z','#d84328')
        b+=path('M0 2Q2 -19 11 -23Q16 -10 23 -23L29 -24Q21 -1 0 2M-21 -25Q-8 -21 0 0Q-12 -4 -21 -25','#fd7645')
        b+=path('M-5 0L-9 -14L-2 -7L5 -13L2 -3L10 -8Q7 4 -5 0',ink)+'</g>'
    b+=path('M0 808Q110 841 121 909Q60 831 0 838Z M67 900Q127 769 194 798Q100 810 104 905Z M110 910Q175 852 219 878Q157 860 161 914Z M188 904Q251 830 285 872Q229 872 235 911Z','#397569')
    return b

def veil():
    d=grad('shade',[(0,'#061a21',1),(20,'#04212a',.99),(42,'#092e36',.97),(58,'#072838',.87),(75,'#052030',.39),(90,'#031c25',.09),(100,'#031c25',0)])
    d+=grad('fade',[(0,'#09232b',.03),(30,'#09232b',.06),(54,'#09232b',.32),(63,'#09232b',.43),(80,'#09232b',0)])
    d+=grad('water',[(0,'#092833',1),(50,'#092833',.78),(72,'#092833',.55),(95,'#092833',.06),(100,'#092833',0)])
    d+=grad('bluff',[(0,'#0e3c44',1),(66,'#214751',.61),(100,'#214751',0)])
    d+=grad('headland',[(0,'#082e34',1),(54,'#082e34',.77),(100,'#0a3843',0)])
    # Keep the ornament independent of the wash to simplify revision in SVG tools.
    b='<rect width="960" height="900" fill="url(#shade)"/>'
    b+='<g id="arcade" opacity=".66">'+shore()+'</g>'
    b+='<g id="olive" opacity=".69">'+olive()+'</g>'
    b+='<rect width="960" height="900" fill="url(#fade)"/>'
    return svg(960,900,1,b,d)

def mark():
    b=path('M8 12H138 M262 12H392M54 16H138M262 16H346','none',brass,1.6)
    b+=path('M135 14L146 9L153 14L146 19ZM265 14L254 9L247 14L254 19Z M161 14L179 9L190 14L179 19Z M239 14L221 9L210 14L221 19Z',gold)
    b+=path('M200 0L211 14L200 28L189 14Z',red,ivory,1.5)+dot(200,14,2.4,ivory)
    return svg(400,28,2,b)


def banners(prompt):
    # Taper both ends rather than giving a brief subtitle a heavy enclosure.
    base='#061b21' if prompt else '#021216'
    d=grad('ink',[(0,base,0),(8,base,.8),(17,base,.92),(50,base,.94),(83,base,.92),(92,base,.8),(100,base,0)])
    b='<rect width="800" height="64" fill="url(#ink)"/>'
    if prompt:
        b+=path('M51 2H157L103 3Z M51 62H157L103 61Z M749 2H643L698 3Z M749 62H643L698 61Z',gold)
        b+=path('M62 10L71 32L62 54L53 32Z M738 10L747 32L738 54L729 32Z','none',gold,1.7)
        b+=path('M62 23L66 32L62 41L58 32Z M738 23L742 32L738 41L734 32Z',ivory)
    return svg(800,64,1,b,d)

def border():
    # Fired slip pattern for the margins of an address tile.
    b=path('M7 0H65V220H7Z','#0e4550')
    b+=path('M13 0V220M59 0V220M17 0V220M55 0V220','none',gold,1.5)
    for y in (-11,37,85,133,181,229):
        b+=f'<g transform="translate(36 {y})">'
        b+=path('M-18 0L0 24L18 0L0 -24Z',ink,gold,1.5)
        b+=path('M0 15L-10 0L0 -15L10 0Z',red,ivory,1.5)
        b+=path('M0 7L-4 0L0 -7L4 0Z',ivory)+'</g>'
    return svg(72,220,1,b)

def reticle():
    b=dot(24,24,10,ink)+dot(24,24,6,ivory)
    for i in range(4):
        b+=f'<g transform="rotate({90*i} 24 24)">'+path('M24 3L28 12H20Z',ivory,ink,2.2)+'</g>'
    return svg(48,48,1,b)


def address():
    # The two complementary stamps are impressed in leather-hard clay. The
    # silhouette repeats the fork of Ione's bird and Nikos' scarlet flower.
    rng=Random(47)
    d=grad('edge',[(0,'#b87840',.36),(11,'#f2bc7d',.12),(43,'#fff9da',.1),(84,'#fff9da',.04),(100,'#bc8449',.24)])
    d+=grad('clay',[(0,'#cf8b47',.12),(27,'#fffbee',.3),(67,'#fff7da',.18),(100,'#d09e6a',.2)],True)
    b='<rect width="960" height="180" fill="url(#clay)"/><rect width="960" height="180" fill="url(#edge)"/>'
    marks=''
    for i in range(175):
        x,y=rng.uniform(4,957),rng.uniform(1,179)
        r=rng.uniform(.4,2)
        marks+=f'M{x:.1f} {y:.1f}l{r:.1f} 0l-{r*.65:.1f} {r:.1f}Z'
    b+=path(marks,'#754023','none',1,.19)
    for y in (15,165):
        b+=path(f'M58 {y}H260M700 {y}H902','none','#a47f40',1,.45)
    # Countermark of a swallow on the left overlaps the broken bronze joint.
    b+='<g transform="translate(-75 -12) rotate(-12 160 130)" opacity=".14">'
    b+=path('M82 180A84 84 0 1 1 242 178M86 178A80 80 0 1 1 238 176M96 173A70 70 0 1 1 228 171','none','#875122',3.5)
    b+=path('M114 217Q119 175 158 138Q122 84 68 36Q158 74 188 110L214 97Q228 91 237 98L249 97L237 107Q223 126 212 131Q264 143 306 177Q246 147 183 151Q146 169 150 227L140 190L113 215Z','#154757')
    b+=path('M96 60L165 122L150 94L186 130L169 105L186 119Q159 85 105 54M207 121L239 100L223 118Z','#fff1db')
    b+='</g>'
    # Two blooms rise out of the lower rule like a bookmark pressed in clay.
    b+='<g opacity=".19">'
    b+=path('M886 207Q878 129 857 110T820 33M934 202Q900 148 968 80M911 201Q870 161 821 145T727 164M895 181Q809 123 856 59','none','#6c573a',3)
    b+=path('M859 183Q829 130 771 121Q802 156 859 183M879 177Q867 119 879 85Q894 119 879 177M939 198Q979 152 974 126Q942 140 939 198','#2b4b44')
    for x,y,r,s in [(825,75,-26,1),(903,134,21,.72)]:
        b+=f'<g transform="translate({x} {y}) rotate({r}) scale({s})">'
        b+=path('M-4 4Q-25 2 -53 -27C-69 -48 -54 -62 -41 -59Q-35 -86 -8 -80C28 -91 42 -79 36 -55Q57 -64 62 -33C53 -11 29 -2 3 4Z','#dc542f')
        b+=path('M-4 4Q-28 -36 -16 -70Q-19 -28 -4 4M-4 4Q1 -44 47 -59Q8 -36 -4 4M-4 4Q28 -31 56 -24Q28 -26 -4 4M-48 -56Q-24 -45 -4 4Q-22 -37 -48 -56','#ffdfb0')
        b+=path('M-24 -16Q-9 -14 -6 0L-9 -22L0 -10L7 -28L11 -9L24 -16L4 5Z','#693223')+'</g>'
    b+='</g>'
    return svg(960,180,1.25,b,d)


def glint():
    # Flecks of light move over the water in the plate under the bird.
    b=path('M100 107L163 104L224 107L168 109Z M105 114L143 112L183 115L156 116Z M132 120L172 118L192 120L139 122Z M121 125L158 123L146 126Z M146 131L177 129L159 132Z M143 136L171 136L166 138Z M142 144L166 142L152 145Z','#fff5cd')
    b+=path('M176 101L178 106L187 107L178 108L176 115L174 108L166 107L174 106Z M114 115L116 123L125 124L116 125L114 128L112 125L103 124L112 123Z M167 129L169 134L178 135L169 136L167 141L165 136L156 135L165 134Z','#fffff3')
    b+=dot(150,10,2.1,ivory)
    return svg(300,160,2,b)


def threshold():
    # The missing V in the lip and the six short red strokes repeat Ione's
    # cup at the recovery-room threshold. The sun has completed its arc.
    blue='#053348'
    d=grad('china',[(0,'#f4cb86',1),(29,'#fff8e5',1),(58,'#fff4d5',1),(78,'#ecdcb3',1),(100,'#b9a16d',1)])
    d+=grad('sky',[(0,'#ffd78c',.44),(80,'#fb7c30',.2),(100,'#ec4633',0)],True)
    d+=grad('red',[(0,'#ff6e31',1),(53,'#ef3320',1),(100,'#af251a',1)],True)
    b=path('M72 134L72 95A78 78 0 0 1 228 95V134Z','url(#sky)',gold,1.6)
    b+=path('M67 134V95A83 83 0 0 1 233 95V134M79 134V95A71 71 0 0 1 221 95V134','none',brass,1.2)
    b+=path('M150 2L156 12L150 22L144 12Z M48 119L53 125L48 131L43 125Z M252 119L257 125L252 131L247 125Z',gold)+dot(150,12,2,ivory)
    for i in range(12):
        a=math.radians((i-6)*10)
        s,c=math.sin(a),-math.cos(a)
        b+=path(f'M{150+65*s:.1f} {95+65*c:.1f}L150 95','none',gold,1.2,.35)
    b+=path('M5 135H295M30 140H270M48 144H119M175 144H252','none',gold,1.3)
    b+=path('M85 148L220 146L167 150Z M112 153H168L149 155Z',sea)
    # Handle and foot
    b+=path('M163 86C222 49 231 130 165 126M169 92C211 64 215 120 170 118Z',blue,brass,1.2)
    b+=path('M119 124L116 134C117 141 169 141 169 134L166 124Z','url(#china)',blue,2)
    # Inside glaze, stem and leaves
    b+=path('M102 72C105 60 178 61 183 72Q172 91 102 72','#e8c080',blue,3)
    b+=path('M110 72C124 64 160 64 175 72L151 82Z','#cf9c58')
    b+=path('M160 80Q157 61 177 36','none','#83a980',4)
    b+=path('M159 80Q156 61 177 36','none',blue,1.5)
    b+=path('M161 64Q143 62 133 32Q158 46 161 64M162 63Q185 52 208 58Q190 67 162 63','#94b886',blue,1.4)
    b+=path('M144 45L161 63L194 58','none','#45624b',1.1)
    # Poppy, held clear of the rim
    b+='<g transform="translate(175 45) rotate(15)">'
    b+=path('M1 6C-23 6 -34 -5 -36 -17Q-38 -21 -29 -19Q-33 -31 -24 -33L-20 -37L-13 -34L-6 -41L1 -38L8 -44L16 -39Q29 -42 28 -29Q37 -27 32 -19Q39 -18 35 -8Q25 6 1 6Z','url(#red)',ink,1.6)
    b+=path('M-30 -26Q-4 -29 1 -1L-16 -18Q-21 -22 -30 -26M4 0Q6 -34 28 -35Q16 -28 4 0M-4 -1Q-25 -4 -34 -19Q-12 -21 -4 -1M8 1Q21 -15 35 -15Q33 -4 8 1','#ff7942')
    b+=path('M-3 6L-17 -9L-7 -6L-2 -14L3 -7L15 -12L9 0L18 -1Q9 7 -3 6',ink)+dot(1,-2,3,brass)+'</g>'
    # Chipped lip and a slip-painted swallow
    cup='M102 72L118 75L131 86L145 77Q167 77 183 72L171 124C169 135 119 135 115 124Z'
    b+=path(cup,'url(#china)',blue,2.4)
    b+=path('M102 72L118 75M145 77Q167 77 183 72M105 89Q146 96 179 89M115 124Q143 131 171 124','none',blue,3.5)
    b+=path('M118 76L131 86L145 77','none','#d58a3f',3)
    b+=path('M105 86Q146 93 178 86','none','#ab371d',2)
    b+=path('M118 96Q137 99 143 107Q152 99 168 96L154 109Q149 112 146 112L153 123L143 117L133 123L140 112Q130 110 118 96',blue)
    b+=dot(143,110,2.6,red)
    b+=path('M117 109L120 116M120 109L123 116M123 109L126 116M169 109L166 116M166 109L163 116M163 109L160 116','none',red,1.6)
    return svg(300,160,2,b,d)

def artwork():
    return {'Seaward':veil(),'Porcelain':seal(),'FirstLight':lettering(),'Tide':mark(),
            'FiredSlip':border(),'Sounding':banners(False),'Touch':banners(True),'Bearing':reticle(),'Intaglio':address(),'Glint':glint(),'Threshold':threshold()}

