"""Stage layout. Refer to atelier.md for each wing's elevations and services."""
def furnish(add,group,floor,block,dial,portal,tile,mist):
    from math import cos,sin,pi,atan2,degrees,hypot
    def column(x,y,z,s=1):
        add('column','Salt column',(x,y,z),0,(1,s,1))
        block('Capital footing',(x,y,z),.86,.86)
    def stool(name,x,y,z,rot=0):
        if name=='The kiln shelf':add('wall',name,(x,y+.44,z),rot,(.425,.176,1.06))
        else:add('wall',name,(x,y+.47,z),rot,(.43,.19,1.14))
        block(name+' edge',(x,y,z),2.15,.91)
    def voice(name,x,y,z,role):
        stool(name+' desk',x,y,z)
        add('pipe',name,(x,y+1.39,z),m='metal',act=role)
        add('bracket',name+' feet',(x,y+1.44,z),m='metal')
        glass=add('tumbler',name+' / water',(x+.66,y+.957,z+.2),0,1.5,'water')
        add('ripples',name+' / percussion',m='glow',parent=glass,co={'byw.ripples':dict(Duration=.39)})
    def request(name,x,y,z,text,role='letter',yaw=0):
        add('request',name,(x,y,z),yaw,1.25,'stone',role,Text=text)
    def lamp(name,p,intensity=4,color=(1,.57,.23),spot=False,rot=0,act=None):
        light=dict(Type=2 if spot else 1,Intensity=intensity,Diffuse=color,Range=10,CastsShadows=True,ShadowPriority=8 if spot else 1,Cutoff=.955,OuterCutoff=.91)
        if name=='Pool of gold':light.update(Range=5.8,Constant=.75,Linear=.082,Quadratic=.084)
        if name=='Scattered blue':light.update(Range=8,Constant=1,Linear=.05,Quadratic=.014,CastsShadows=False)
        add('light',name,p,rot,fields=light,act=act or ('spill' if light['CastsShadows'] else None),Reach=22 if spot else 18)
    def run(start,end,role):
        for j,((x,z),(X,Z)) in enumerate(zip(start,end)):
            size=hypot(X-x,Z-z)
            add('trough','Open course',(x,.01,z),degrees(atan2(X-x,Z-z)),(1,1,size))
            add('crest','Leading edge',(x,.15,z),0,1,'glow',role,Setting=j,End=(X,.15,Z))
    group('03   /   The Weigh House')
    for x in (-15,-10):
        for z in (0,-5,-10):
            if x==-15 or z==-10:floor(x,5,z,('well' if x==-15 else 'bore') if z==-10 else 'paving')
            add('arch','Under the arcade',(x,2.49,z+.5))
            for dx in [2.5]:
                add('pier','Flyover',(x+dx,-3,z+.5),0,(.78,.55,.78))
    for z in (0,-5,-10):
        add('pier','West pier',(-17.5,-3,z),0,(.78,.8,.78))
        column(-17.45,5,z)
        add('beamstone','West lintel',(-17.45,10.17,z),90)
    for i in range(12):
        add('parapet','Salt rail',(-7.57,5,1.5-i),90)
    for x in (-15,-10):
        add('repair','Backing',(x,7.45,2.75),180)
    voice('Nikos / closing shift',-14.5,5,-2.5,'archive')
    stool('Bakers',-16,5,.4)
    add('yeast','The sponge',(-16.36,5.95,.4),0,1.55)
    request('Eleni',-15.66,6.18,.4,'My yeast is in the blue crock. Feed it first, even if I am still asleep.     /     Eleni',yaw=180)
    add('cradle','Balance cup',(-10,5,-4.4),m='metal')
    add('weight','Sounding weight',(-10,5.46,-4.4),0,1,'metal','weight',Target='@Pitch',Mate='@Catch',Mass=12,Reach=3.15)
    for i,x in enumerate((-14.4,-10)):
        name=['Deep','Shallow'][i];h=[8,6.1][i]
        add('shaft',name+' shaft',(x,5,-8.45),0,(1,(h-1.4)/6,1),'stone','shaft'+str(i),Target='@'+name,Setting=i,Reach=3.5)
        block('Curb',(x,5,-8.45),1.7,1.7)
        portal(name,(x,6.4-h,-8.45),(-90,0,0),'Pitch' if i else None,False,'shaftend'+str(i))
        add('swift' if not i else 'aries',name+' register',(x,5.15,-7.56),(-45,0,0),.61,'metal')
    add('pedestal','Rebound table',(-12.2,5,-6.37),0,(.6,1,1))
    dial('Incline selector',(-12.19,6,-5.935),0,'select',1)
    tile('Two cisterns',(-12.2,6.69,-6.35),(-13,0,0),1)
    block('Rebound front',(-12.2,5,-6.37),1.94,.82)
    portal('Pitch',(-16,5.98,-10.88),(-90,50,90),'Shallow',False,'pitch')
    add('catch','Catch',(-7.56,9.26,-10.88),-90,1,'metal','catch',Energy=510)
    add('pier','Brass tower',(-7.01,-2.9,-10.88),0,(.76,1.32,.75))
    add('trough','Return course',(-8,5,-10.9),-90,(1.9,1,8))
    for j in range(7):
        add('stamp','Previous strikes',(-7.605,8.12+.084*j,-10.92+.13*cos(j)),(-32+j*9,-90,0),.56,'metal')
    add('bridge','Pivoting main',(-10,5,-12.5),m='stone',act='bridge',Speed=29)
    add('fret','Gilded rill',parent='Pivoting main')
    add('entity','Bridge deck',(-10,5,-17.5),co={'byw.path':dict(Width=3.15,Depth=10)},act='deck')
    for x in (-9,-11):add('grass','Salt reed',(x,5,-12.38),37,1.05,'foliage')
    mist('dust',(-10,5,-12.8))
    for z in (-15,-20):
        add('pier','Sill',(-10,-4,z),0,(1,.841,1))
    add('request','Spring watch',(-13.97,6.17,-2.14),0,1.02,'stone','letter',Text='Spring thaw. Common main severed. Nikos alone on duty. Start every occupied vault on the same pulse.     /     Water service')
    group('04   /   The night pump')
    for z in (-25,-30):
        floor(-10,5,z,'mosaic')
        add('wall','Stair foundation',(-10,2.2,z),0,(1,1.05,6.21))
    add('cypress','Beacon',(-11.54,5,-31.5),87,1.18,'foliage',co={'byw.path':dict(Width=.9,Depth=.9,Barrier=True)})
    for i in range(28):
        y=5*(27-i)/28;x=-7.5+(i+.5)*10/28
        add('tread','Stair',(x,y,-30),90,(1,1,1),co={'byw.path':dict(Width=.362,Depth=2.92)})
        if i%4==0:
            add('wall','Stringer',(x+.55,y-2.93,-30),0,(.287,1,3.59))
    for i in range(3):
        add('arch','Night stairs',(-6+3.54*i,6-1.73*i,-30),90,(.92,1,1))
        for dz in (-2.2,2.2):add('pier','Well post',(-6+3.54*i,-3,-30+dz),0,(.68,.91-.173*i,.68))
    for x in (5,10,15):
        for z in (-35,-30,-25):
            floor(x,0,z,'mosaic' if x==10 else 'paving')
            add('coffer','Night vault',(x,5.4,z))
            if x==5 or x==15:
                if x==5 and z==-30:continue
                add('repair','Roots and plaster',(2.52 if x==5 else 17.48,2.49,z),90 if x==5 else -90)
        add('wall','Limewash',(x,2.49,-36.94))
        if x!=10:add('repair','Façade',(x,2.49,-22.58))
    for x,z in ((3.1,-35),(16.94,-29),(3.08,-24)):
        add('fig','Pumping fig',(x,0,z),90 if x<10 else -90,1.12,'foliage',co={'byw.path':dict(Width=1.24,Depth=1.22,Barrier=True)})
    for x in (7.4,12.6):
        for z in (-35,-30,-25):column(x,0,z)
    lamp('Scattered blue',(5,3.9,-29),.84,(.19,.52,.95))
    lamp('Inspection lamp',(10,3.18,-30),7.5,(1,.54,.15),True,(90,0,0),'lamp')
    portal('Lamp glass',(5.28,2.5,-32.8),0,None,False,'lens')
    portal('Lantern',(10,3.18,-29.7),180,None,False,'projector')
    add('beam','Piercing light',(10,3.18,-30),m='beam',act='beam')
    add('bee','Light register',(5.28,3.41,-32.79),0,.8,'metal')
    add('manifold','Oil gallery',(5.28,1.34,-32.79),0,1.15,'metal')
    dial('Night circuit',(5.28,1.43,-32.22),0,'beamDial',0,Target='@Lamp glass',Mate='@Lantern')
    tile('Wing map',(5.3,2.3,-32.05),(12,0,0),2)
    for i,x in enumerate((8.93,11.07)):
        add('shutterL' if not i else 'shutterR','Quill '+str(i),(10,3.18,-32-i),0,.72+i*.36,'metal','wing'+str(i),Setting=2 if i==0 else 5,Speed=45)
        block('Iris wheel stand',(x,0,-31.05),.59,.55)
        add('handle','Iris '+str(i),(x,1.18,-30.9),0,1,'metal','iris'+str(i),Target='@Quill '+str(i))
        add('pier','Shutter column',(x,-8.61,-31.2),0,(.38,1,.38))
    add('entity','Outline',(10,3.18,-36.5),act='wall')
    add('handle','Reveal',(10,3.18,-36.44),0,.58,'metal','valve',Reach=4)
    add('sill','Suspension',(10,0,-29.37),m='metal')
    voice('Ione / early shift',14.9,0,-33,'archive')
    add('gate','Night lock',(10,1.51,-22.52),0,(1.94,1,1),'metal','nightgate',Speed=1.1)
    add('arch','Fig arch',(10,3.05,-22.55),0,(1,.84,1))
    mist('pollen',(10,2.7,-32))
    lamp('Pool of gold',(13.82,2.35,-27.17),1.84)
    stool('Inspection table',14,0,-26.54)
    add('rest','Inspection easel',(14,.952,-26.4),180,1,'metal')
    add('rest','Score easel',(11.5,.952,-6.6),0,1,'metal')
    add('rest','Kitchen easel',(-15.66,5.952,.4),0,1,'metal')
    request('Last contour',14,1.28,-26.4,'Please give my husband ten minutes in the sun before you tell him what needs fixing.     /     Ione','ione',180)

    group('05   /   Common Morning')
    for x in (5,10,15,20):
        for z in (-20,-15,-10,-5):
            if (x==5 and z==-5) or (x==5 and z==-10):continue
            floor(x,0,z,'mosaic' if x in (10,15) and z in (-15,-10) else 'paving')
            if z==-5 or x==20:add('wall','Plinth',(x,-2.6,z),0,(1,1,6.2))
    for i in range(3):
        for j in (-5,-4,-3,-2,2,3,4,5,6,7,8,9):
            add('seat','Tribune',(12.5,.42*i,-12.5),15*j,(1+i*.11,1,1+i*.11))
        # Two chords along the curved seats. All six vents open in row order.
        radius=7.86*(1+.11*i)
        for j,a in enumerate((53,92)):
            t=a*pi/180
            mist('seeds',(12.5+radius*sin(t),.54+.42*i,-12.5+radius*cos(t)),a,i*.45+j*.12)
    for x in (7,9,15.14,16):add('grass','Awakening',(x,0,-5.77 if x==15.14 else -5.94),32,1.5,'foliage')
    for i in range(6):
        add('cypress','Windbreak',(22.09+.12*cos(i),0,-6.5-i*2.72),42*i,.86+.44*abs(sin(i)),'foliage',co={'byw.path':dict(Width=.9,Depth=.9,Barrier=True)})
    for x in (8,17):
        add('bellbath','Resonator',(x,0,-8.5))
        add('bell','Western bell' if x==8 else 'Eastern bell',(x,1.7,-8.5),0,1,'metal','bellA' if x==8 else 'bellB')
        for dx in (-1,1):add('pier','Bell stile',(x+dx,0,-8.5),0,(.36,.27,.36))
        add('beamstone','Bell yoke',(x,2.82,-8.5),0,(.57,.5,.59))
        block('Rim',(x,0,-8.5),2,2)
    add('pedestal','Equalizer',(12.5,-.16,-15),180)
    block('Bench',(12.5,0,-15),3.7,.8)
    tile('Circulation',(12.5,1.52,-15.04),(25,180,0),3)
    add('handle','Prime',(12.5,.97,-15.46),180,.85,'metal','prime')
    add('cradle','Ballast',(14.84,.02,-15.4),0,1.25,'metal','ballast')
    dial('Eastern branch',(11.46,1,-15.45),180,'branch',1,Target='@Jump',Mate='@Return')
    dial('Far outlet',(13.56,1,-15.45),180,'return',2)
    add('manifold','Beam balance',(12.5,1.03,-14.28),0,1.12,'metal','split')
    short=[(12.35,-14.3),(8,-14.3),(8,-8.5)]
    long=[(12.65,-14.3),(15.4,-14.3),(19.3,-14.3),(19.3,-6.1),(15.4,-6.1),(15.4,-12),(17,-12),(17,-8.5)]
    run(short,short[1:],'near')
    run(long,long[1:],'far')
    portal('Jump',(15.4,.74,-14.3),-90,None,False,'inlet')
    portal('Return',(15.4,.74,-12),90,None,False,'outlet')
    add('request','The last cold header',(13.02,1.06,-15.49),180,.78,'stone','letter',Text='The last cold tank is warming. A single bell drains. Two together hold the main open.     /     East and West')
    stool('Scoreboard',11,0,-6.6)
    for i,k in enumerate(('domino','domino25','domino55')):
        add(k,'Double five',(10.39+i*.224,.949,-6.51),90 if i==2 else 0,1.1)
    request('Manos',11.5,1.19,-6.6,'Twenty-six to twenty-four. Leave the double five where it fell. Anna still has her turn.     /     Manos',yaw=180)
    for j in range(4):
        for i in range(6):
            x=2.5+5*i;y=-1.42+2.38*j
            add('portico','Southern gallery',(x,y,32),180)
            add('window','First light',(x,y,31.94),180,1,'glow','vault',Setting=i*4+j)
            if j==3:add('breakwater','Roof path',(x,y+1.31,32),180)
    for x in (6,22):add('cliff','Southern chalk',(x,-6,42),0,(.79,.93,.86))
    for i in range(10):
        for j in range(4):
            add('window','Vault '+str(i+1),(-12.5+5*i,-1.55+2.38*j,-49.94),m='glow',act='vault',Setting=i*4+j)
    group('06   /   The threshold')
    portal('Home',(-4.65,1.5,-1),0,None,True,'home')
    portal('Recovery',(-32,1.5,1.4),180,None,True,'recovery')
    dial('Released joint',(-3.28,1.2,-.67),0,'door',0,Target='@Home',Mate='@Recovery')
    add('threshold','Home steps',(-4.65,0,-1))
    for x in (-37,-32,-27):
        for z in (0,-5):
            floor(x,0,z,'mosaic')
            if z==0:add('coffer','Overdoor',(x,5.3,z))
            if x!=-32 and z==0:add('repair','Sanatorium',(x,2.5,-7.5))
    # The milk-glass portal surround is supplied by lacuna.plant.
    add('arch','Frosted arch',(-32,3.32,-7.25),0,(1,.81,1))
    for x in (-34.5,-29.5):column(x,0,-7)
    add('light','Quiet light',(-32,3.2,-4),fields=dict(Type=1,Intensity=1.15,Range=6,Diffuse=[.74,.87,1],CastsShadows=False))
    add('light','Glancing light',(-28.8,2.29,-4.76),(21,0,-71.958),fields=dict(Type=2,Intensity=23,Range=6,Diffuse=[1,.71,.29],Cutoff=.998,OuterCutoff=.994,Constant=1,Linear=.085,Quadratic=.032,CastsShadows=True,ShadowPriority=7),act='spill',Reach=18)
    stool('The kiln shelf',-32,0,-5.3)
    add('cup','Chipped lip',(-32.45,.951,-5.2),0,1.65,'stone','cup')
    add('bracket','Heat risers',(-31.56,1.47,-5.35),0,(.79,1,.79),'metal')
    add('pipe','Heating return',(-31.56,1.47,-5.35),0,.79,'metal','knock')
    add('tumbler','Night water',(-32,1,-5),0,1.28,'water')
    add('ripples','Last answer',(-32,1,-5),0,1.28,'glow',co={'byw.ripples':dict(Duration=.4)})
    add('olive','Morning olive',(-36,0,-3),13,1.13,'foliage',co={'byw.path':dict(Width=1.28,Depth=1.25,Barrier=True)})
    block('Leaning branch',(-35.14,0,-2.79),.62,.78)
    block('Kiln wall',(-32,0,-7.33),15,.84)
    block('Oil bath',(5.28,0,-32.77),1.95,1)
    block('Inclined mouth',(-16,5,-10.88),1.71,1.46)














