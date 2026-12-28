"""The First Crossing. Wall painting in the cold bath, facing the court.

Lengths in the cartoon are thousandths of the height of the plaster.
Paint in absolute coordinates, increasing down the wall. The drawing is
reproducible at any resolution, and the lime shell stays in register.

  python tools/fresco.py EDITOR    # author maps and graph in the closed game
  python tools/imports.py EDITOR fresco
  python tools/convert_imports.py EDITOR GAME --group Fresco.glb

Call plant(add,group) once, after the other bath features.
"""
from pathlib import Path
from math import cos, sin, pi, tau
from random import Random
from functools import lru_cache
import argparse, json, re
import numpy as np
import cv2 as cv
from craft import Mesh

# 1,000 units of plaster is 3.35 m. Keep the plaster tucked under the
# lapis register and above the water line. Front of the wall is at 17.102 m.
WIDTH=4096
HEIGHT_M=3.35
BASE=.515
PLANE=17.076
ROOT=Path(__file__).resolve().parent.parent

# Lime, burnt umber and two recipes of ochre, then the cold colours.
LIME='f1ddb1'; MILK='ffecc2'; CLAY='b04727'; RED='bc3520'; FLAME='ed5128'
UMBER='6d3927'; SHADOW='412e2a'; BRASS='d58d31'; HONEY='fabd53'; SUN='ffe087'
BLUE='1a5362'; NAVY='152e47'; SLATE='275676'; AIR='438384'; REED='799570'
JADE='327a78'; SPRAY='93bfab'; CELADON='a7c0a0'; SAND='c59c68'; COAL='142334'


@lru_cache(None)
def pigment(s):
    return tuple(bytes.fromhex(s))


class Cartoon:
    """Stroke paths and resample the pen line before mineral aging.

    M, L, Q and C are move, line, quadratic and cubic Bezier sides. All
    coordinates are absolute in the current drawing frame. One path per fill.
    """
    def __init__(self,w=4000):
        self.w=w
        self.a=np.empty((w//4,w,3),'uint8')
        self.a[:]=pigment(LIME)
        self.frame()

    def frame(self,x=0,y=0,scale=1,angle=0,mirror=1):
        self.M=(self.w/4000)*np.array([[cos(angle)*mirror,-sin(angle)],
                                       [sin(angle)*mirror,cos(angle)]])*scale
        self.d=(self.w/4000)*np.array([x,y])
        self.scale=self.w*scale/4000

    def plot(self,pts,fill=None,line=None,n=5,close=None):
        poly=np.rint((np.asarray(pts) @ self.M.T + self.d)*8).astype('i')
        if fill:
            cv.fillPoly(self.a,[poly],pigment(fill),cv.LINE_AA,3)
        if line:
            closed=bool(fill) if close is None else close
            cv.polylines(self.a,[poly],closed,pigment(line),max(1,round(self.scale*n)),cv.LINE_AA,3)

    def path(self,s,fill=None,line=None,n=5,close=None):
        points=[]
        it=iter(re.findall(r'[MLQC]|[-+]?(?:[0-9]*\.[0-9]+|[0-9]+)',s))
        for cmd in it:
            if cmd in ('M','L'):
                points.append(np.array([float(next(it)),float(next(it))]))
            elif cmd in ('C','Q'):
                a=points[-1]
                b,c=[np.array([float(next(it)),float(next(it))]) for i in range(2)]
                d=np.array([float(next(it)),float(next(it))]) if cmd=='C' else c
                for t in np.linspace(0.,1.,25)[1:]:
                    u=1.-t
                    points.append(a*u**3+b*3*u*u*t+c*3*u*t*t+d*t**3 if cmd=='C' else
                                  a*u*u+b*2*t*u+c*t*t)
            else:
                raise ValueError('missing path command before '+cmd)
        self.plot(points,fill,line,n,close)

    def ring(self,x,y,r,col=None,line=None,n=4):
        loc=tuple(np.rint((self.M@[x,y]+self.d)*8).astype('i'))
        size=max(1,round(self.scale*r*8))
        if col: cv.circle(self.a,loc,size,pigment(col),-1,cv.LINE_AA,3)
        if line: cv.circle(self.a,loc,size,pigment(line),max(1,round(self.scale*n)),cv.LINE_AA,3)

    def bar(self,y,h,c):
        self.plot([(0,y),(4000,y),(4000,y+h),(0,y+h)],c)


def sun(c):
    """The gilded disk rises between two suspended wings. Fill red-ochre
    under the gold exactly as the preparatory coat would show through.
    """
    x,y=2000,481
    for i in range(36):
        q=(i+.15)*tau/36
        radius=(431,376,397,384)[i%4]
        c.frame(x,y,1,q)
        c.plot([(264,-22),(radius,0),(264,22)],BRASS,UMBER,2)
        c.plot([(284,-10),(radius-12,0),(284,10)],SUN)
        c.ring(338,29,6,HONEY)
    c.frame(x,y)
    for r,col in [(327,SHADOW),(323,LIME),(317,CLAY),(303,BRASS),(296,HONEY),
                  (290,SHADOW),(286,BLUE),(261,SHADOW),(258,LIME),(251,CLAY),
                  (237,BRASS),(232,HONEY),(211,'f7b044'),(201,'f8a741'),(144,'e89134')]:
        c.ring(0,0,r,col)
    for i in range(56):
        c.frame(x,y,1,i*tau/56)
        c.plot([(264,0),(274,-11),(284,0),(274,11)],SUN if i%2 else MILK)
        c.ring(274,0,4,RED)
        c.ring(311,0,4,SUN)
        if i%2==0:
            c.path('M 137 -17 Q 172 -7 223 0 Q 181 8 137 17',BRASS)
    c.frame()


def flight(c):
    """Barn swallow in profile, looking to the right with the right
    wing folded away. The two flights use the same impasto cartoon.
    """
    p=c.path
    # Distant wing, swept behind the bird. The dark leading edge and
    # gold-tipped primaries are separated by a pale incision.
    p('M 193 75 C 239 162 191 273 86 332 Q 193 238 111 193 '
      'Q 3 148 -101 82 L -183 7 L 95 -20',SLATE,COAL,10)
    p('M 118 306 C 226 187 13 153 -18 118 '
      'C 135 118 241 175 118 306',BRASS,SHADOW,5)
    p('M 152 232 Q 152 177 18 134 Q 132 151 177 184 L 153 173 '
      'Q 176 213 152 232',HONEY)
    p('M 190 130 Q 227 221 160 275',None,LIME,5)
    p('M 203 120 Q 244 219 160 290',None,HONEY,3)
    # Outermost tail streamers, and grouped shorter retrices.
    p('M -111 -6 Q -344 38 -601 -136 '
      'Q -520 -42 -384 22 C -529 31 -649 93 -738 193 '
      'Q -521 95 -335 133 Q -180 145 -83 64',BRASS,COAL,12)
    p('M -198 32 Q -415 27 -533 -77 Q -347 26 -181 6',HONEY,SHADOW,4)
    p('M -266 53 Q -497 26 -660 148 Q -472 68 -225 78',HONEY,COAL,4)
    p('M -263 84 Q -523 69 -624 140 Q -477 94 -268 119',RED,COAL,5)
    p('M -255 97 Q -508 76 -606 134',None,SUN,5)
    p('M -345 27 L -209 34 L -304 41 Q -276 49 -242 64 L -203 77 '
      'Q -221 52 -330 30',SHADOW)
    # The far shoulder, nape, throat and belly have one continuous silhouette.
    p('M -369 39 C -245 4 -166 -83 -19 -85 '
      'C 88 -83 142 -87 185 -111 C 259 -160 359 -120 398 -68 '
      'L 499 -59 L 393 -33 C 325 29 250 36 203 83 '
      'C 135 132 -41 222 -194 132 Q -276 98 -369 39',HONEY,COAL,12)
    p('M -245 81 C -95 101 108 87 288 -12 '
      'Q 244 43 153 106 Q -77 234 -245 81',MILK,SHADOW,6)
    p('M -240 96 C -153 135 -25 149 125 109 Q -64 213 -240 96',SAND)
    p('M -266 63 Q -126 17 24 -49 L -103 1 Q -181 45 -266 63',BRASS)
    # Ochre cap and fluted cheek stripes. A slack cord of raised paint
    # around the throat keeps the breast readable against the sun.
    p('M 73 -62 Q 182 -80 198 -95 Q 270 -144 368 -85 '
      'Q 288 -111 211 -49 Q 150 -27 69 -11 L 163 -56',SUN)
    p('M 208 -32 Q 317 -16 379 -43 Q 338 15 235 27 '
      'L 247 14 L 180 34 L 195 14 L 163 9',CLAY,COAL,6)
    p('M 196 27 Q 322 5 373 -41 Q 330 22 186 55 '
      'Q 215 44 196 27',FLAME)
    p('M 188 42 Q 249 13 293 23 Q 261 31 205 79 '
      'L 147 94 Q 189 69 188 42',BLUE,COAL,4)
    p('M 380 -71 L 499 -59 L 395 -34 L 368 -41',SUN,COAL,8)
    p('M 382 -50 L 479 -58 L 392 -34 L 380 -35',SHADOW)
    p('M 204 -42 C 247 -64 263 -85 303 -84 Q 352 -78 389 -59 '
      'L 349 -57 Q 285 -17 204 -42',COAL)
    c.ring(309,-62,23,LIME,SHADOW,5)
    c.ring(313,-64,15,COAL)
    c.ring(318,-69,5,MILK)
    p('M 213 -27 Q 256 -21 301 -31',None,LIME,4)
    # Sweep of the raised wing, feathered in three passes.
    p('M 168 -18 Q 51 -267 -261 -337 '
      'C -410 -372 -539 -332 -627 -294 '
      'C -479 -306 -292 -266 -284 -193 '
      'C -261 -109 -259 -19 -153 35 '
      'Q 11 102 168 -18',HONEY,COAL,12)
    p('M 127 -44 Q -92 -371 -548 -311 '
      'C -283 -400 33 -252 127 -44',BRASS,UMBER,4)
    # Primary feathers. The tapered terminals deliberately cross, like
    # the incompletely covered earlier strokes on a repaired ceiling.
    for i in range(8):
        u=i/7
        a=(-536+255*u,-308+147*u)
        b=(-341+75*u,-332+207*u)
        d=(-68-45*u,-179+177*u)
        e=(-311+42*u,-292+205*u)
        t=np.linspace(0,1,36)[:,None]
        line=(1-t)**2*a+2*(1-t)*t*b+t*t*d
        edge=(1-t)**2*a+2*(1-t)*t*e+t*t*d
        c.plot(np.vstack((line,edge[::-1])),(SUN,HONEY,'efae3d')[i%3],UMBER,4)
        ridge=(line+edge)*.5
        c.plot(ridge[3:-3],None,MILK,3)
    p('M -190 -41 Q -254 -110 -252 -185 Q -241 -85 -135 -55',CLAY)
    p('M -155 -225 C -38 -216 91 -84 121 -32 Q 64 27 -88 33 '
      'Q -51 -6 -152 -30 Q -87 -55 -168 -81 '
      'Q -103 -97 -181 -144 Q -110 -145 -155 -225',BLUE,COAL,7)
    for a,b,h in [(-124,-198,64),(-130,-131,41),(-127,-74,28),(-97,-28,23)]:
        c.plot([(a,b),(36,b+h),(70,-35),(5,b+h+31)],
               JADE if b<-100 else SKY_BLUE,None)
    p('M 113 -41 Q 32 -153 -97 -198 Q -32 -121 -78 -135 '
      'Q -18 -82 -67 -83 Q -27 -49 -72 -41 '
      'Q -35 -18 -49 5 Q 60 4 113 -41',BRASS,SHADOW,5)
    p('M 99 -44 Q -3 -147 -70 -166 Q -8 -111 -38 -106 '
      'Q 19 -59 -21 -72 Q 23 -38 -18 -27 Q 27 -16 99 -44',HONEY)
    # Narrow gilt bands and feather shafts on the near shoulder.
    p('M 84 -50 Q 11 -56 -23 -105 Q 14 -63 84 -50',BRASS)
    p('M 72 -50 Q 36 -28 -18 -45 Q 28 -28 72 -50',SUN)
    p('M 79 -52 Q 14 -101 -39 -133 Q -7 -116 79 -52',SUN)
    p('M 88 -68 Q 26 -130 -56 -164 Q 14 -151 88 -68',SUN)
    p('M -194 24 Q -48 77 113 -37 Q 39 23 -194 24',SUN)
    p('M -198 78 Q -48 87 124 0 Q 71 64 -198 78',BRASS,UMBER,4)
    for i in range(6):
        c.ring(70-i*34,19+i*8,4.6,LIME)

SKY_BLUE='5e9c9c'


def sky(c):
    """The upper border runs like a scalloped canopy. The cut lines
    continue under the wings, and terminate in sprigs at either side.
    """
    c.bar(0,1000,NAVY)
    c.bar(70,849,BLUE)
    c.bar(90,825,JADE)
    c.bar(121,754,AIR)
    c.bar(190,605,SKY_BLUE)
    c.bar(227,460,'70aaa6')
    c.bar(405,339,'87b6a8')
    c.bar(569,349,CELADON)
    for side in [1,-1]:
        c.frame(0 if side==1 else 4000,0,1,0,side)
        c.path('M 290 101 C 504 744 968 209 1232 269 '
               'C 1411 222 1362 107 1270 96 L 1849 96 '
               'Q 1507 327 1417 672 L 296 740',SPRAY)
        c.path('M 5 702 Q 799 619 1672 522 Q 1628 584 1503 666 '
               'Q 1084 769 1456 770 L 5 811',LIME)
        c.path('M 1416 348 Q 1608 222 1768 243 '
               'Q 1735 288 1638 312 L 1681 302 Q 1609 334 1416 348',CELADON)
        c.path('M 1440 532 Q 1662 458 1737 569 L 1597 712 L 1245 754',CELADON)
        # Ivory haze, drawn in long brush strokes.
        for x,y,a,k in [(477,255,.02,1),(1568,187,-.21,.63),(524,538,-.15,1.14),
                        (1032,97,.33,.61),(1252,201,-.018,.67),(1513,521,-.171,.56)]:
            c.frame(x if side==1 else 4000-x,y,k,a*side,side)
            c.path('M -244 0 Q -184 -22 -87 -7 C -51 -42 -3 -45 26 -33 '
                   'Q 49 -73 130 -39 Q 172 -13 163 4 Q 191 -11 235 8 '
                   'Q 164 4 141 22 Q 79 51 28 31 Q -26 14 -63 25 '
                   'Q -141 -15 -244 0',LIME)
            c.path('M -184 30 Q -67 24 63 59 Q -36 51 -184 30',LIME)
            c.path('M 76 60 Q 159 49 188 30 Q 167 53 76 60',MILK)
    c.frame()


def breakers(c):
    """A double row of dark water and closely spaced spiral whitecaps."""
    c.frame()
    k=np.linspace(0,4000,800)
    for i in range(4):
        q=730+47*i-45*np.sin(k*.0084+i*1.3)
        c.plot([(0,1000)]+list(zip(k,q))+[(4000,1000)],[JADE,BLUE,SLATE,NAVY][i],MILK,6)
    for j in range(14):
        i=j-1
        x=i*336+150
        y=781-33*cos(i*2.69)
        s=.97+.09*sin(i*3.1+.4)
        c.frame(x,y,s,-.016*sin(i*5.7))
        c.path('M -266 53 C -155 83 -139 -91 -17 -85 '
               'Q 79 -86 89 -17 C 109 82 -22 82 -12 5 '
               'C -9 -36 49 -34 46 -2 '
               'Q 41 -16 26 -9 C 11 8 44 24 51 1 '
               'Q 54 -46 8 -43 C -99 -46 -70 127 153 72 '
               'Q 84 116 -183 116 L -254 132',NAVY)
        c.path('M -259 59 C -104 63 -162 -98 -9 -87 '
               'C 119 -83 115 60 36 50 C -36 55 -23 -53 36 -23 '
               'C 64 -7 46 17 33 6 Q 41 2 32 -8 '
               'C 11 -18 -5 21 29 28 Q 74 34 63 -26 '
               'Q 4 -110 -78 -20 L -135 33 Q -127 24 -115 13 '
               'Q -156 65 -259 59',MILK)
        c.path('M -187 81 Q -142 104 -94 46 Q -48 10 -92 82 '
               'Q -146 115 -187 81',BLUE)
        c.path('M -107 30 Q -67 -47 -11 -52 Q -48 -23 -75 23 '
               'Q -108 74 -180 68 Q -135 61 -107 30',JADE)
        c.path('M -68 78 C -44 13 -75 -31 3 -38 '
               'C -86 -8 -13 61 29 68 Q -22 70 -68 78',AIR)
        c.path('M -60 92 Q 46 87 100 46 Q 66 82 -60 92',SPRAY)
        c.path('M -229 10 Q -171 32 -107 -66 Q -155 29 -229 10',LIME)
        for a,b,r in [(-142,-46,7),(-104,-77,10),(-81,-96,5),(62,-81,5),(88,-64,6),
                      (102,-42,3),(-88,111,5),(-62,110,6),(-36,110,4)]:
            c.ring(a,b,r,MILK if b<0 else HONEY)
    c.frame()
    c.bar(890,110,NAVY)


def bloom(c,x,y,s,phi,sign=1):
    """Garden poppy painted with three open petals and a ruffled calyx."""
    c.frame(x,y,s,phi,sign)
    p=c.path
    p('M 0 28 Q -50 9 -61 -66 Q -71 -144 -23 -161 Q 8 -147 35 -169 '
      'Q 107 -167 77 -72 Q 54 2 0 28',CLAY,UMBER,7)
    p('M 0 17 Q -27 -41 -70 -90 Q -43 -113 -63 -139 Q -118 -174 -149 -112 '
      'Q -180 -68 -144 -53 Q -105 34 0 17',RED,SHADOW,7)
    p('M -116 -136 Q -105 -85 -30 -20 Q -141 -87 -143 -62 Q -159 -122 -116 -136',FLAME)
    p('M 11 23 Q 14 -75 77 -121 C 120 -158 169 -114 151 -54 Q 106 34 11 23',
      FLAME,SHADOW,7)
    p('M 46 -8 Q 69 -58 122 -78 Q 102 -39 46 -8',RED)
    p('M -28 -151 Q -35 -127 -12 -91 Q -10 -119 22 -134 Q -5 -122 -28 -151',FLAME)
    p('M -119 -70 Q -60 -28 -19 -15 L 5 -34 Q 1 -18 28 -35 '
      'Q 60 -25 96 -64 C 66 2 53 38 13 55 Q -31 49 -119 -70',RED,SHADOW,5)
    p('M -62 -31 Q -13 0 17 9 Q 39 -4 77 -29 Q 36 13 20 42 Q -24 29 -62 -31',FLAME)
    p('M -16 -8 Q 35 3 37 -16 L 52 -47 Q 37 -18 -19 -27',CLAY)
    p('M -42 9 Q 6 48 16 53 Q 72 7 81 -3 Q 47 49 8 72 Q -21 42 -42 9',BLUE,NAVY,5)
    # White slip dragged through red edges and ochre along the veins.
    for k in range(5):
        c.plot([(-130+8*k,-103+2*k),(-114+6*k,-88+3*k),(-78+5*k,-49+k)],
               None,'ef6c34' if k%2 else 'e44927',2)
        c.plot([(69+6*k,-51-6*k),(98+4*k,-99+2*k),(108+7*k,-104+5*k)],
               None,'cc3f26' if k%2 else 'f3773b',2)
    c.path('M -55 -80 Q -21 -107 -10 -151 Q -5 -126 -19 -111',RED)
    c.path('M -120 -133 Q -86 -149 -70 -117 Q -100 -128 -120 -133',HONEY)
    c.path('M 81 -115 Q 129 -143 138 -80 Q 131 -111 81 -115',HONEY)
    c.path('M -1 16 Q 22 14 41 -6 Q 23 25 -1 16',BRASS)
    # Seed capsule and glossy floating stamens.
    c.ring(-2,-61,34,NAVY,SHADOW,4)
    c.ring(-2,-61,18,COAL)
    for i in range(14):
        a=i*tau/14
        def v(r):
            return (-2+r*sin(a),-61+r*cos(a)*.81)
        c.plot([v(7),v(18),v(45+(i%3)*5)],None,UMBER,4)
        c.ring(*v(48+(i%3)*5),5.37,BRASS,SHADOW,2)
        c.ring(*v(13),3,SUN)
    c.ring(-2,-61,8,MILK)


def pappus(c,x,y,s,a,j):
    c.frame(x,y,s,a,j)
    c.path('M -5 30 Q -116 -70 -69 -138 Q 17 -191 28 -94 Q 25 -25 -5 30',REED,NAVY,6)
    c.path('M -7 3 Q -18 -123 -58 -132 Q 30 -142 -7 3',JADE,BLUE,4)
    c.path('M -20 -14 Q -22 -67 -54 -111 Q -38 -63 -20 -14',LIME)
    c.path('M 26 -98 Q 22 -161 -54 -145 Q -15 -178 18 -138 Q 42 -126 26 -98',FLAME,UMBER,4)


def meadow(c):
    """Wild red poppies are kept away from the center button of the sun
    except for the single nodding stem shared by the two swallows.
    """
    for j in (1,-1):
        for x,y,s,a in [(151,742,.71,.19),(294,623,.91,1.07),(417,694,.82,1.63),
                        (153,893,.95,1.26),(216,453,.7,-.28),(188,681,.58,.61),
                        (392,774,1.07,.93),(539,817,.71,1.34),(290,841,.74,-.41)]:
            c.frame((x if j>0 else 4000-x),y,s,a*j,j)
            c.path('M 0 0 Q 10 -133 -13 -226 Q -25 -279 -10 -349 '
                   'Q 28 -219 74 -146 Q 91 -81 0 0',JADE,NAVY,6)
            c.path('M 8 -12 Q 29 -129 10 -197 Q -1 -268 -4 -321 '
                   'Q -4 -258 42 -145 Q 40 -73 8 -12',SPRAY)
            c.path('M 40 -89 Q 41 -162 34 -180 Q 87 -132 40 -89',BLUE)
        c.frame(0 if j>0 else 4000,0,1,0,j)
        p=c.path
        for stem in ('M 263 846 C 206 608 364 485 266 291',
                     'M 239 796 Q 148 597 242 424',
                     'M 357 816 C 444 714 510 684 530 602',
                     'M 302 785 Q 363 429 397 382'):
            p(stem,None,NAVY,15)
            p(stem,None,REED,6)
        def u(x):return 4000-x if j<0 else x
        bloom(c,u(242),268,.843,.11*j,j)
        bloom(c,u(541),587,.56,.41*j,j)
        pappus(c,u(404),372,.61,.42*j,j)
        pappus(c,u(231),422,.67,-.37*j,j)
    # Central stem arches towards the left flight.
    c.frame()
    c.path('M 2044 719 C 2092 656 2114 581 2013 514',None,SHADOW,18)
    c.path('M 2044 719 C 2092 656 2114 581 2013 514',None,JADE,8)
    c.path('M 2076 610 Q 2093 561 2140 520 Q 2181 492 2192 458 Q 2181 554 2076 610',JADE,SHADOW,5)
    c.path('M 2082 597 Q 2127 562 2171 498 Q 2132 563 2082 597',LIME)
    c.path('M 2074 663 Q 2036 596 1932 585 Q 1922 589 1868 540 '
           'Q 1915 626 2074 663',REED,SHADOW,5)
    c.path('M 2053 649 Q 1979 603 1920 597 Q 1982 621 2053 649',SUN)
    bloom(c,1990,468,1.03,-.33)


def register(c):
    """Guilloche courses across the head and foot. Offset the drops on
    the top course, then overturn each second flower in the lower band.
    """
    c.frame()
    rows=[(0,91,NAVY),(0,15,UMBER),(17,6,LIME),(81,12,BRASS),(88,7,SHADOW),
          (95,4,LIME),(885,20,NAVY),(891,5,HONEY),(903,40,RED),
          (901,5,LIME),(910,5,UMBER),(946,62,NAVY),(939,7,HONEY),(990,10,UMBER)]
    for y,h,col in rows:
        c.bar(y,h,col)
    for side in (-1,1):
        x=0 if side==1 else 4000
        c.frame(x,0,1,0,side)
        for a,b,col in [(0,94,NAVY),(8,17,BRASS),(34,5,RED),(69,6,RED),(84,6,HONEY)]:
            c.plot([(a,0),(a+b,0),(a+b,1000),(a,1000)],col)
        for i in range(21):
            c.plot([(53,44*i),(65,44*i+22),(53,44*i+44),(41,44*i+22)],SUN)
    for j in range(39):
        x=j*100+100
        c.frame(x,52)
        c.path('M -50 0 Q -24 -37 0 0 Q 22 31 50 0',None,LIME,7)
        c.path('M -50 0 Q -24 31 0 0 Q 22 -37 50 0',None,BRASS,6)
        c.ring(-25,0,8,'b6371e')
        c.ring(25,0,7,SPRAY)
        c.frame(x+14,926)
        c.plot([(-29,0),(0,-9),(31,0),(0,10)],SUN)
        c.ring(50,0,6,LIME)
        c.frame(x+14,969)
        c.path('M -50 0 Q -24 -30 0 0 Q 24 30 50 0',None,LIME,6)
    c.frame()


def draw(w):
    c=Cartoon(w)
    sky(c)
    sun(c)
    meadow(c)
    breakers(c)
    c.frame(1110,467,.991,-.117)
    flight(c)
    c.frame(2924,449,.989,.052,-1)
    flight(c)
    register(c)
    return c.a


def var(w,k,seed,ratio=1):
    h=w//4
    n=max(int(k),1)
    rng=np.random.default_rng(seed)
    a=rng.standard_normal((max(int(n/4*ratio),1),n),dtype='f')
    return cv.resize(a,(w,h),interpolation=cv.INTER_CUBIC)


def clip(x):
    return np.clip(x,0,1)


def dist(mask):
    return cv.distanceTransform(mask,cv.DIST_L2,5)-cv.distanceTransform(1-mask,cv.DIST_L2,5)


def plaster():
    """Signed profile of the surviving plaster. The intonaco follows
    the old cracks in the substrate, especially above the patched bricks.
    """
    w=1024
    a=np.zeros((w//4,w),'uint8')
    def cut(points,k=0):
        cv.fillPoly(a,[np.rint(np.array(points)*w/4000).astype('i')],k)
    cut([(29,11),(3973,11),(3973,978),(29,978)],1)
    cut([(0,46),(82,111),(113,190),(91,254),(145,293),(164,449),
         (152,461),(148,564),(163,641),(296,707),(334,845),(372,847),
         (411,893),(445,847),(546,857),(571,879),(660,904),(651,965),
         (709,1000),(0,1000)])
    cut([(0,0),(939,0),(896,53),(735,48),(664,105),(631,169),
         (595,171),(521,149),(464,182),(478,71),(395,28),(271,42),
         (129,21),(102,84),(0,96)])
    cut([(619,1000),(654,943),(868,931),(994,894),(1164,873),(1211,801),
         (1312,768),(1415,804),(1432,927),(1520,934),(1614,1000)])
    cut([(1275,0),(1299,94),(1358,93),(1411,153),(1494,153),
         (1512,125),(1621,98),(1698,73),(1752,0)])
    cut([(2050,1000),(2091,886),(2193,839),(2232,888),(2306,962),(2541,1000)])
    cut([(2472,0),(2480,65),(2611,105),(2728,110),(2944,78),(3113,82),
         (3167,118),(3238,119),(3311,37),(3498,29),(3549,0)])
    cut([(2784,1000),(2834,890),(2897,837),(2934,795),(3021,816),(3064,732),
         (3167,721),(3204,682),(3282,689),(3395,745),(3462,825),(3470,930),
         (3512,1000)])
    cut([(4000,1000),(3731,1000),(3776,924),(3870,879),(3867,702),
         (3811,604),(3744,548),(3741,419),(3881,278),(3908,176),(3831,89),
         (3674,26),(3585,0),(4000,0)])
    # Local separation around a few stones in the old repair.
    cut([(1377,194),(1512,176),(1541,255),(1501,274),(1431,236)])
    cut([(361,706),(370,756),(492,785),(456,743)])
    cut([(996,601),(1050,655),(1030,679),(972,682),(982,635)])
    cut([(2261,70),(2341,97),(2320,143),(2266,124)])
    cut([(2555,546),(2611,523),(2661,542),(2564,596)])
    cut([(3673,399),(3751,382),(3738,443),(3678,457)])
    # Broken edges combine broad losses and fine grains. Erode extra
    # severely across the lower wall, where the receding waters left salt.
    wet=np.linspace(0,1,w//4,dtype='f')[:,None]**3
    profile=dist(a)+var(w,20,516)*4.3+var(w,94,402)*2.45+var(w,263,19)*1.2
    profile+=var(w,683,20)*.94+wet*(var(w,43,71)*4.7-8.5)
    profile[:2]=profile[-2:]=profile[:,:2]=profile[:,-2:]=-3
    # Ignore islands which are smaller than a stone chip.
    n,labels,st,_=cv.connectedComponentsWithStats((profile>0).astype('uint8'))
    profile[st[:,cv.CC_STAT_AREA][labels]<55]=-1
    return profile


def fissures(w):
    """A branching lime fracture changes direction when it hits another
    layer, losing width at every fork. Dark occlusion and a bright lip
    are generated in the relief pass rather than on top of this stroke.
    """
    rng=Random(80993)
    img=np.zeros((w//4,w),'uint8')
    def cleave(a,b,t):
        if np.linalg.norm(b-a)<6:
            return [a,b]
        d=b-a
        m=a+.5*d+rng.uniform(-.23,.23)*np.array([-d[1],d[0]])
        return cleave(a,m,t)[:-1]+cleave(m,b,t)
    def vein(p,q,size,depth=0):
        p=np.asarray(p)
        q=np.asarray(q)
        pts=cleave(p,q,size)
        data=np.rint(np.asarray(pts)*w/4000*8).astype('i')
        for i in range(1,len(pts)):
            rr=size*(1-.9*i/len(pts))*rng.uniform(.87,1.09)
            cv.line(img,data[i-1],data[i],round(min(1,rr+.19)*255),
                    max(1,round(w/4000*rr)),cv.LINE_AA,3)
        if depth<2 and len(pts)>8:
            d=q-p
            for j in range(2 if depth else 3):
                a=rng.choice(pts[len(pts)//7:len(pts)*4//5])
                b=a+d*.19 + rng.choice([-1,1])*np.array([-d[1],d[0]])*rng.uniform(.11,.24)
                vein(a,b,size*.58,depth+1)
    for a,b,t in [((79,150),(483,357),4),((408,923),(829,323),4),
                  ((642,92),(875,511),3),((1000,679),(1461,577),2),
                  ((1102,945),(993,531),3),((1345,47),(1659,676),5),
                  ((2147,980),(2360,480),4),((1985,11),(1803,314),3),
                  ((2756,52),(2505,554),3),((3181,139),(2916,554),2),
                  ((3170,833),(3074,369),4),((3787,569),(3491,649),3),
                  ((3914,228),(3471,271),4),((3847,918),(3584,752),2)]:
        vein(a,b,t)
    return img.astype('f')/255


def workshop(w=WIDTH):
    """Finish the pigment. Bury isolated grains and irregular contiguous
    flakes in the rough coat. Leave fugitive lines of rain and lime.
    """
    h=w//4
    y,x=np.indices((h,w),dtype='f')
    cartoon=draw(w)
    for q,seed in [(x,510),(y,527)]:
        q+=(var(w,31,seed)*4.2+var(w,139,seed+1)*1.8+
            var(w,431,seed+2)*.92+var(w,1539,seed+3)*.58)*w/4000
    a=cv.remap(cartoon,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT).astype('f')
    del x,y,cartoon
    def field(n,seed,r=1):return var(w,n,seed,r)
    def mix(c,t):
        a[:]+= (np.asarray(pigment(c),'f')-a)*clip(t)[:,:,None]
    def tone(t):
        a[:]*=t[:,:,None]
    outline=cv.resize(plaster(),(w,h),interpolation=cv.INTER_LINEAR)*4
    edge=clip(1-outline/136)
    y=np.linspace(0,1,h,dtype='f')[:,None]
    wet=y**4
    edge2=clip(1-outline/36)
    tide=clip(1.4*wet+.27*field(18,341)-.37)
    coarse=field(31,211)*.68+field(86,71)*.46+field(13,221)*.54
    grain=field(2031,241)*.71+field(w,509)*.54
    lime=field(26,88)*.72+field(117,53)*.56+field(359,209)*.41
    brush=field(176,183,9)*.43+field(91,79,5)*.32+field(812,519)*.44
    drip=field(672,42,.082)*.54+field(129,13,.3)*.65
    fleck=field(490,353)*.38+field(1198,72)*.28+grain*.27
    scratch=fissures(w)
    fracture=cv.GaussianBlur(scratch,(0,0),max(.53,w*.00041))
    under=clip(cv.GaussianBlur(scratch,(0,0),max(.9,w*.0027))*4)
    # The first coat almost covers the painted ground in a few places.
    abrasion=edge*.94+wet*.49+lime*.61+coarse*.32+brush*.17+under*.52+fleck*.74
    loss=clip((abrasion-1.13)*1.28)
    chip=clip((abrasion-1.82)*4.7)
    weak=clip((lime+.48*coarse+grain*.24+.44*drip-.61)*.77)
    mix('d6c59d',.051+weak*.28+loss*.71)
    mix('dbc8a6',clip((fleck+weak*.36-.68)*2.81)*.67)
    mix('8e6b46',clip((loss+.66*fleck-.97)*1.99)*.42)
    mix('d9c4a3',chip)
    mix('8b7961',clip((chip+grain*.24-1.16)*1.54))
    mix('d1b992',clip((edge2+grain*.11-.61)*2.24))
    mix('75624f',clip((edge2+grain*.09-.815)*4.1))
    mix('7f967c',tide*.41)
    # Absorption at the edge of the aggregate. Salt crystals collect
    # on the downward side of the weather gap.
    specks=clip((grain+fleck+.49*edge2+.24*wet-1.98)*1.49)
    tone(.986+.041*coarse+.024*brush+.027*grain+.014*drip-.091*tide-.36*specks)
    mix('fcecca',np.roll(scratch,2,axis=0)*.49+clip((fleck+.51*drip-.93)*2.75)*.35)
    mix('4c3930',.78*scratch+.15*fracture+.10*under)
    # Generate a tangent map from the impasto and broken finishing coat.
    g=np.mean(a,axis=2)/255
    relief=1.23*coarse+.63*lime+.28*brush+.08*grain+.31*fleck
    relief+=.43*g-.62*specks-1.61*scratch-under*.65-1.23*chip-.51*loss-2.3*edge2
    half=cv.resize(relief,(w//2,h//2),interpolation=cv.INTER_AREA)
    dy,dx=np.gradient(cv.GaussianBlur(half,(3,3),.72))
    raw=np.stack((-.75*dx,-.75*dy,np.ones_like(dx)),axis=2)
    normal=.5+.5*raw/np.linalg.norm(raw,axis=2,keepdims=True)
    # Avoid noise outside the chipped plaster where it cannot affect the drawing.
    hidden=outline < -10
    a[hidden]=pigment('9c856c')
    normal[hidden[::2,::2]]=(.5,.5,1)
    return (np.clip(a+.5,0,255).astype('uint8'),np.clip(normal*255+.5,0,255).astype('uint8'))


def shell(nx=512):
    """March the signed profile. Compress unbroken vertical strips into
    long faces and split each strip only at vertices shared by neighbours.
    The thickness continues into the mortar, with no exposed cut-out cards.
    """
    ny=nx//4
    field=cv.resize(plaster(),(nx+1,ny+1),interpolation=cv.INTER_AREA)
    field[:1]=field[-1:]=field[:,:1]=field[:,-1:]=-2
    field=np.where(np.abs(field)<.14,np.where(field<=0,-.14,.14),field)
    inside=(field>0).astype(int)
    count=inside[:-1,:-1]+inside[1:,:-1]+inside[:-1,1:]+inside[1:,1:]
    m=Mesh()
    m.preserve_uv=True
    light=(1,1,1)
    rng=Random(663)
    def pos(pair):
        i,j=pair
        return ((i/nx-.5)*4*HEIGHT_M,(1-j/ny)*HEIGHT_M)
    def face(*v):
        # The leading lip cuts back several mm into the lime.
        m.triv(*(q[0] for q in v),*(q[1] for q in v))
        m.uv[-3:]=[q[2] for q in v]
    def front(i,j):
        return ((*pos((i,j)),0.),light,(i/nx,j/ny))
    cuts=[set() for i in range(nx+1)]
    edge_cache={}
    def edge(a,b):
        if b<a:a,b=b,a
        key=a,b
        if key not in edge_cache:
            x,y=a
            u,v=b
            f=field[y,x]
            t=np.clip(float(f/(f-field[v,u])),.045,.955)
            i=x+(u-x)*t
            j=y+(v-y)*t
            a,b=pos((i,j))
            h=-.003-.004*(.5+.5*sin(i*72.07+j*13.43))
            edge_cache[key]=((a,b,h),(.95,.904,.88),(i/nx,j/ny))
        return edge_cache[key]
    def skirt(a,b):
        q=rng.uniform(.69,.992)
        p=rng.uniform(.51,.715)
        aa=(a[0],(q,.93*q,.86*q),(.00012,.00031))
        bb=(b[0],(q,.95*q,.89*q),(.00051,.00031))
        cc=((*b[0][:2],-.074),(p,p,p),(.00051,.0012))
        dd=((*a[0][:2],-.074),(p,p,p),(.00012,.0012))
        face(bb,aa,dd)
        face(bb,dd,cc)
    def patch(corners):
        v=[]
        split=[]
        for a,b in zip(corners,corners[1:]+corners[:1]):
            f=inside[a[1],a[0]]
            if f:
                v.append(front(*a))
                split.append(False)
            if f!=inside[b[1],b[0]]:
                v.append(edge(a,b))
                split.append(True)
        for i in range(1,len(v)-1):
            face(v[0],v[i],v[i+1])
        for i in range(len(v)):
            if split[i-1] and split[i]:
                skirt(v[i-1],v[i])
    partial=(count>0)&(count<4)
    for y,x in zip(*np.where(partial)):
        for i in (x,x+1):
            cuts[i].update((y,y+1))
        corners=[(x,y+1),(x+1,y+1),(x+1,y),(x,y)]
        if count[y,x]==2 and inside[y,x]==inside[y+1,x+1]:
            if not inside[y+1,x]:
                corners=corners[1:]+corners[:1]
            patch(corners[:3])
            patch([corners[0],*corners[2:]])
        else:
            patch(corners)
    for x in range(nx):
        starts,=np.where(np.diff((count[:,x]==4).astype(int))!=0)
        for y0,y1 in zip(starts[::2]+1,starts[1::2]+1):
            l,r=[sorted({y0,y1}|{k for k in cuts[t] if y0<k<y1}) for t in (x,x+1)]
            i=j=0
            while i+1<len(l) or j+1<len(r):
                a,b=front(x,l[i]),front(x+1,r[j])
                if j+1==len(r) or (i+1<len(l) and l[i+1]<=r[j+1]):
                    i+=1
                    face(a,front(x,l[i]),b)
                else:
                    j+=1
                    face(a,front(x+1,r[j]),b)
    return m


def build():
    return {'diptych':shell()}


def plant(add,group):
    group('01   /   The painted wall')
    add('diptych','The first crossing',(0,BASE,PLANE),180,m='intonaco')


# A normal map cut from the painting is reused on all renderer profiles.
# Keep simple texture and vertex multipliers in the ray-surface path.
STUDIO=r"""
local p,m=kaiju.params(),kaiju.material
local source=m.create{}
local edits={}
local function push(e)
    edits[#edits+1]=e
end
local function parameter(id,label,value,kind,group,limit)
    local param={id=id,label=label,group=group,type=kind}
    if kind=='texture2d' or kind=='sampler' then
        param.asset=value
    elseif kind=='color' then
        param.default=value
    else
        param.default={value}
        param.range={0,limit or 1}
    end
    push{op='parameter.add',parameter=param}
    push{op='node.add',node={id=id,op='param',ref=id}}
end
local function node(id,name,...)
    local n={id=id,op=name}
    if select('#',...)>0 then n.args={...} end
    push{op='node.add',node=n}
    return id
end
local function out(name,id)
    push{op='connect',source=id,target='@output',pin=name}
end
push{op='settings',settings={name='Intonaco - The First Crossing',domain='surface',
                            pbr=true,shadows=true,twoSided=false,blend='opaque'}}
parameter('tint','Mineral tint',{1,1,1},'color','Wall painting')
parameter('absorption','Diffuse return',.041,'float','Wall painting',.4)
parameter('tooth','Lime roughness',.82,'float','Surface')
parameter('gilt','Burnished ochre',.013,'float','Surface')
parameter('image','Pigment',p.maps.Parietal,'texture2d','Source maps')
parameter('relief','Plaster',p.maps.Intaglio,'texture2d','Source maps')
parameter('filter','Sampling','Linear','sampler','Source maps')
local uv=node('uvs','uv')
local colour=node('colorMap','sample','image','filter',uv)
local paint=node('dye','srgb_to_linear',node('palette','rgb',colour))
local bevel=node('lip','rgb',node('raw','vertex_color'))
local base=node('painted','mul',node('substrate','mul',bevel,'tint'),paint)
out('color',base)
out('emission',node('irradiance','mul','absorption',base))
out('normal_map',node('normal','sample','relief','filter',uv))
out('roughness','tooth')
out('metallic','gilt')
push{op='node.remove',id='base'}
local function change(id,a,b)
    return {parameter=id,keys={{position=0,value={a},mode='smooth'},
                               {position=1,value={b},mode='smooth'}}}
end
push{op='response.set',response={id='dampness',description='Condensation after the thaw',tracks={
    change('tooth',.82,.37),change('gilt',.013,.045),change('absorption',.041,.028)
}}}
push{op='arrange'}
local result=m.patch{revision=source.revision,edits=edits}
assert(m.validate{}.valid)
m.save{revision=result.revision,path=p.path}
return true
"""


def maps(root,full=False):
    """Yield the editable, full-colour study. The build uses the indexed
    rendition by default. Both versions expand to RGBA at import.
    """
    from PIL import Image
    for name,array in zip(('Parietal','Intaglio'),workshop()):
        im=Image.fromarray(array)
        if not full:
            im=im.quantize(256,dither=Image.Dither.NONE,method=Image.Quantize.MEDIANCUT)
        yield name,im


def install(editor,root=ROOT,full=False):
    from audit_palette import CHECK
    from minerals import run
    import io,hashlib
    proof={'textures':{}}
    source={}
    for name,im in maps(root,full):
        file=name+'.png'
        def ident():
            docs=json.loads((root/'Content/.kaiju.json').read_bytes())['files']
            return docs.get(file,{}).get('id')
        old=ident()
        src=root/'Imports'/file
        content=root/'Content'/file
        before=content.read_bytes() if content.exists() else None
        original=src.read_bytes() if src.exists() else None
        if before is not None and (not old or original!=before):
            raise RuntimeError('Review edited texture before rebaking '+file)
        raw=io.BytesIO()
        im.save(raw,format='PNG',compress_level=8)
        buf=raw.getvalue()
        if before!=buf:
            try:
                src.write_bytes(buf)
                if before is not None:
                    content.write_bytes(buf)
                args={'source':('Content/' if before else 'Imports/')+file}
                plan=run(editor,root,'return kaiju.assets.plan_import(kaiju.params())',args)['value']
                if plan['kind']!='Texture' or plan.get('dependencies') or plan['path']!='Content/'+file:
                    raise ValueError(plan)
                action=run(editor,root,'return kaiju.assets.import(kaiju.params())',
                           dict(args,revision=plan['revision']),True)['action']
                assert ident()==action['id'] and (not old or old==ident())
            except Exception:
                if before is not None:content.write_bytes(before)
                if original is not None:src.write_bytes(original)
                raise
        assert content.read_bytes()==buf
        source[name]=ident()
        read=run(editor,root,'return kaiju.assets.get(kaiju.params().id)',{'id':source[name]})['value']
        assert read['kind']=='Texture' and read['id']==source[name]
        proof['textures'][name]={'id':source[name],'sha256':hashlib.sha256(buf).hexdigest(),
                                 'bytes':len(buf),'pixels':im.size}
        print(file,im.size,len(buf),source[name],flush=True)
    path='Content/Intonaco.material'
    if not (root/path).exists():
        run(editor,root,STUDIO,{'maps':source,'path':path},True)
    saved=run(editor,root,CHECK,{'path':path})['value']
    assert saved['states'][0]['parameters']!=saved['states'][2]['parameters']
    ray=json.loads((root/path).read_bytes())['Program']['RaySurface']
    assert ray['Base']['Texture'] and ray['Base']['Vertex'] and ray['NormalMap']
    palette=root/'tools/materials.json'
    ids=json.loads(palette.read_bytes())
    if ids.get('intonaco',saved['id'])!=saved['id']:
        raise RuntimeError('Unrecognised Intonaco material ID')
    ids['intonaco']=saved['id']
    palette.write_text(json.dumps(ids,indent=2)+'\n',encoding='utf8')
    proof['material']=saved
    (root/'Evidence'/'Fresco.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf8')
    print('Intonaco',saved['id'],saved['samples'],'texture samples',saved['instructions'],'operations',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('editor',type=Path)
    parser.add_argument('--full',action='store_true',help='Keep 24-bit sources')
    args=parser.parse_args()
    install(args.editor.resolve(),ROOT,args.full)

