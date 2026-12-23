from tubuh import *
# ---- Ayam ----
def beak(a,h,r=GOLD,s=1): x,y=h[0]+1,h[1]+4; a.poly([(x-4*s,y-2),(x+4*s,y-2.4),(x+1,y+4.5*s)],r,.1)
def comb(a,h,r=RED,k=1): x,y=h[0]-1,h[1]-h[3]; [a.E(x+d*k,y-e*k,3.2*k,(4+e*.5)*k,r) for d,e in ((-5,0),(5,0),(0,2))]
def wattle(a,h): a.E(h[0]+.5,h[1]+10,2,3,RED)
def tailf(r,n=4,L=24): return lambda a,h,t: fan(a,24,48,2,L,[178+i*22 for i in range(n)],4.6,r)
def fowl(geo,R,**k):
    k.setdefault('feet',GOLD); k.setdefault('arms','wing'); k.setdefault('mouth','none')
    f=k.pop('face',None); bk=k.pop('bk',GOLD)
    return mon(geo,R,face=lambda a,h:(f and f(a,h),beak(a,h,bk)),**k)
CHICK=mk('ffd848')
ayam=[
 ('Pipkin',lambda: fowl('baby',CHICK,B=CREAM,ears=lambda a,h: spikes(a,CHICK,(31,30,24,20),(32,30,33,17),(33,30,42,21)),back=lambda a,h,t:(a.leaf(20,42,6,36,5,CHICK),a.leaf(45,42,59,36,5,CHICK)),eye=('cute','brown'))),
 ('Gallito',lambda: fowl('teen',WHITE,B=CREAM,back=tailf(ORANGE,3,20),ears=lambda a,h: comb(a,h),front=lambda a,h,t:wattle(a,h),eye=('cute','brown'))),
 ('Pavonis',lambda: fowl('slim',TEAL,B=SKY,back=lambda a,h,t:[ (fan(a,32,44,8,40,[-172+i*20.5 for i in range(9)],6,GREEN,False,.72)),[ (a.E(32+math.cos(math.radians(-172+i*20.5))*30,44+math.sin(math.radians(-172+i*20.5))*30,3.4,3.4,GOLD),a.E(32+math.cos(math.radians(-172+i*20.5))*30,44+math.sin(math.radians(-172+i*20.5))*30,1.7,1.7,DEEP)) for i in range(9)]],front=lambda a,h,t:[a.leaf(33,14,33+d,5,1.5,GOLD,0,.7,False) for d in (-5,0,5)],eye=('joy','blue'))),
 ('Casquor',lambda: fowl('big',BLACK,B=GREY,feet=STONE,back=lambda a,h,t:fan(a,22,40,4,24,[150,172,194,216],6,BLACK),mid=lambda a,h,t:(a.E(34,35,11,6,DEEP),a.E(34,38,7,4,RED)),face=lambda a,h:a.E(34,28,12,7.5,SKY,0,0,False),front=lambda a,h,t:a.poly([(26,15),(28,5),(36,0),(42,6),(43,15)],SAND),eye=('fierce','gold'),cheek=False)),
 ('Corvane',lambda: fowl('adult',BLACK,B=VIOLET,feet=BLACK,bk=GREY,back=lambda a,h,t:fan(a,25,46,2,30,[165,185,205,225,245],5,INDIGO),ears=lambda a,h:comb(a,h,VIOLET,1.15),mid=lambda a,h,t:spikes(a,BLACK,(24,36,18,46),(30,37,28,48),(37,37,39,48),(43,36,49,46),w=3.4),eye=('slit','red'),cheek=False)),
 ('Aquanas',lambda: fowl('adult',WHITE,B=ICE,A=DEEP,back=lambda a,h,t:(a.leaf(24,50,2,42,6,TEAL),a.leaf(24,52,5,54,5,DEEP)),face=lambda a,h:a.E(33,21,14.5,8.5,GREEN,0,0,True,lambda x,y:y<23),mid=lambda a,h,t:a.E(32,37,10,3.4,DEEP),front=lambda a,h,t:(a.leaf(27,14,10,11,3.6,GREEN,-3),drops(a,(56,20),(5,28),(57,50))),eye=('cute','blue'))),
 ('Fenixo',lambda: fowl('adult',FIRE,B=GOLD,A=ORANGE,back=lambda a,h,t:(fan(a,25,46,2,30,[170,192,214],6,FIRE,False),fan(a,25,46,2,20,[178,204],4,GOLD,False)),front=lambda a,h,t:flame(a,33,15,7.5),mid=lambda a,h,t:spikes(a,GOLD,(26,36,22,44),(33,37,33,46),(40,36,44,44)),eye=('fierce','red'),cheek=False)),
 ('Paradisa',lambda: fowl('slim',CRIM,B=GOLD,A=ORANGE,bk=ICE,back=lambda a,h,t:(fan(a,24,46,2,34,[160,176,192,208,224],4.6,GOLD),fan(a,42,46,2,26,[-44,-24,-4],4.6,GOLD),fan(a,24,48,2,27,[168,190,212],3,PEARL,False)),face=lambda a,h:a.E(33,19,13,6.5,GOLD,0,0,False),front=lambda a,h,t:(a.leaf(29,14,20,1,1.8,GOLD,-5,.6,False),a.leaf(37,14,48,1,1.8,GOLD,5,.6,False),star(a,7,14,(255,240,150)),star(a,57,16,(255,240,150))),eye=('cute','violet'))),
 ('Aquilor',lambda: fowl('adult',GOLD,B=CREAM,feet=ORANGE,arms='arm',bk=ORANGE,back=lambda a,h,t:pair(lambda s:[a.leaf(s(24),42,s(x),y,5.6,r,0,.6) for x,y,r in ((10,60,CRIM),(3,50,GOLD),(0,38,CRIM),(1,25,GOLD),(5,12,CRIM))]),mid=lambda a,h,t:(a.E(33,38,11,3.6,CRIM),gem(a,34,41,TEAL,3)),front=lambda a,h,t:(crown(a,33,12,10),a.leaf(22,28,14,20,2.4,CRIM),a.leaf(44,28,52,20,2.4,CRIM)),eye=('fierce','red'),cheek=False)),
]
# ---- Kadal ----
def ltail(r,k=1,sp=None):
    def f(a,h,t):
        P=[(22,54,5),(16,55,4.6),(11,53,4),(7,49,3.4),(5,44,2.8),(6,39,2.2)]
        if sp: spikes(a,sp,(17,53,13,45),(11,51,6,45),(6,45,0,41))
        tube(a,[(x,y,w*k) for x,y,w in P],r)
    return f
def snout(r): return lambda a,h: (a.E(h[0]+2,h[1]+5,h[2]*.72,h[3]*.52,r,0,.1,False),a.dots([(round(h[0])-1,round(h[1]+2)),(round(h[0])+4,round(h[1]+2))],K))
def crest(r,n=5,L=9,w=3): return lambda a,h: fan(a,h[0],h[1],h[3]-3,h[3]+L,[-150+i*(120/(n-1)) for i in range(n)],w,r,False,.35)
def liz(geo,R,B=mk('ecf0a0'),**k):
    k.setdefault('back',ltail(R)); k.setdefault('my',2); f=k.pop('face',snout(B)); return mon(geo,R,B,face=f,**k)
kadal=[
 ('Lagarti',lambda: liz('baby',LIME,back=lambda a,h,t:tube(a,((18,54,4.6),(10,53,3.6),(6,48,3),(5,42,2)),LIME),ears=crest(GOLD,3,5,2.6),my=1,eye=('cute','gold'))),
 ('Geckar',lambda: liz('teen',LIME,ears=crest(GOLD,5,7),face=lambda a,h:(snout(mk('ecf0a0'))(a,h),[a.E(x,y,1.8,1.4,GREEN,edge=False) for x,y in ((25,20),(31,18),(41,20))]),eye=('cute','gold'),mouth='open')),
 ('Iridon',lambda: liz('adult',TEAL,B=GOLD,back=lambda a,h,t:tube(a,((22,54,5),(12,55,4.6),(5,49,4),(6,41,3.4),(13,40,2.8),(13,46,2)),TEAL,bands=GOLD),ears=lambda a,h:[a.leaf(33+math.cos(t)*8,25+math.sin(t)*7,33+math.cos(t)*24,25+math.sin(t)*23,4.4,r,0,.5) for t,r in ((-2.6,ROSE),(-2.1,ORANGE),(-1.57,GOLD),(-1.04,LIME),(-.54,SKY))],mid=lambda a,h,t:(a.E(22,42,2.4,3,ROSE,edge=False),a.E(42,50,2.4,3,ORANGE,edge=False)),eye=('joy','pink'),mouth='open')),
 ('Terradon',lambda: liz('big',mk('7a8850'),B=SAND,feet=STONE,back=ltail(mk('7a8850'),1.45,STONE),mid=lambda a,h,t:pair(lambda s:(a.E(s(16),33,8.5,6,STONE,0),spikes(a,CREAM,(s(14),30,s(9),22))),34),ears=crest(STONE,5,5,3.4),mouth='grin',eye=('fierce','gold'),cheek=False)),
 ('Umbrax',lambda: liz('adult',DUSK,B=VIOLET,back=ltail(DUSK,1.1,VIOLET),ears=lambda a,h:(pair(lambda s:fan(a,s(26),26,6,25,[200,222] if s(1)==1 else [-20,-42],5,VIOLET)),crest(DARKL,3,12,3.4)(a,h)),mouth='fang',my=3,eye=('slit','red'),cheek=False)),
 ('Rivadon',lambda: liz('adult',DEEP,B=ICE,back=lambda a,h,t:(ltail(DEEP,1.25)(a,h,t),a.leaf(9,50,1,32,5,SKY,-2)),ears=lambda a,h:(crest(SKY,3,9,5)(a,h),pair(lambda s:a.leaf(s(22),27,s(6),20,5,SKY))),front=lambda a,h,t:drops(a,(56,10),(4,20),(57,52)),eye=('cute','blue'),mouth='grin',my=3)),
 ('Dunazar',lambda: liz('adult',ORANGE,B=SAND,back=ltail(ORANGE,1.15,BROWN),ears=lambda a,h:(a.E(33,24,24,14,RED),pair(lambda s:spikes(a,GOLD,(s(20),16,s(9),6),(s(15),22,s(3),17),(s(14),29,s(3),31)))),front=lambda a,h,t:(gem(a,33,17,GOLD,3),spikes(a,BROWN,(29,14,25,3),(38,14,42,3))),eye=('fierce','red'),mouth='grin',my=3,cheek=False)),
 ('Prismar',lambda: liz('slim',PEARL,B=ICE,back=lambda a,h,t:(ltail(PEARL)(a,h,t),[gem(a,x,y,r,s) for x,y,r,s in ((8,38,ROSE,4),(17,46,ICE,3.4),(50,40,ICE,4),(56,48,VIOLET,3.6))]),ears=lambda a,h:[a.poly([(33+math.cos(t)*7-2,24+math.sin(t)*7),(33+math.cos(t-.12)*21,25+math.sin(t-.12)*21),(33+math.cos(t)*25,25+math.sin(t)*25),(33+math.cos(t+.14)*20,25+math.sin(t+.14)*20),(33+math.cos(t)*7+3,24+math.sin(t)*7)],r) for t,r in ((-2.6,VIOLET),(-.54,VIOLET),(-2.1,ROSE),(-1.04,ROSE),(-1.57,ICE))],front=lambda a,h,t:(star(a,6,14),star(a,58,24)),eye=('cute','violet'))),
 ('Regalisk',lambda: liz('adult',GREEN,B=GOLD,arms='arm',back=lambda a,h,t:tube(a,[(32+math.cos(g)*25,40+math.sin(g)*19,6-j*.12) for j,g in enumerate([.6+j*.36 for j in range(11)])],GREEN,bands=TEAL),ears=lambda a,h:(pair(lambda s:(a.leaf(s(22),26,s(8),12,5,GOLD),a.leaf(s(21),30,s(6),26,4.4,CRIM)))),mid=lambda a,h,t:(a.E(33,38,11,3.4,GOLD),gem(a,34,41,CRIM,3)),front=lambda a,h,t:crown(a,33,12,11),eye=('fierce','gold'),mouth='grin',my=3,cheek=False)),
]
# ---- Kucing ----
def cears(r,inn=ROSE,k=1):
    def f(a,h):
        x,y,rx,ry=h
        for d in (-1,1):
            a.poly([(x+d*rx*.98,y-2),(x+d*rx*.95,y-ry-9*k),(x+d*rx*.12,y-ry+2)],r); a.poly([(x+d*rx*.8,y-ry*.6),(x+d*rx*.8,y-ry-4*k),(x+d*rx*.36,y-ry+2)],inn,.2)
    return f
def muzzle(r=CREAM): return lambda a,h:(a.E(h[0]+1,h[1]+6,7.5,4.6,r,0,.12,False),a.stamp(round(h[0])-1,round(h[1]+3),"mmm .m.",EP))
def ctail(r,tip=None,k=1): return lambda a,h,t:tube(a,[(x,y,w*k) for x,y,w in ((22,54,3.4),(14,54,3.4),(8,49,3.4),(7,42,3.4),(9,36,3.4),(14,34,3))],r,tip)
def stripes(a,h,c):
    x,y,ry=round(h[0]),round(h[1]),round(h[3]); P=[]
    for d in (-5,0,5): P+=[(x+d+i,y-ry+j) for i in (0,1) for j in range(1,6 if d==0 else 5)]
    for j in (0,4): P+=[(x-14+i,y+j) for i in range(4)]+[(x+11+i,y+j) for i in range(4)]
    a.dots([p for p in P if p in a.p],c)
def cat(geo,R,B=CREAM,st=None,**k):
    f=k.pop('face',None); k.setdefault('back',ctail(R)); k.setdefault('ears',cears(R)); k.setdefault('mouth','cat'); k.setdefault('my',1.5)
    return mon(geo,R,B,face=lambda a,h:(st and stripes(a,h,st),f and f(a,h),muzzle(k2)(a,h)),**k) if (k2:=k.pop('muz',CREAM)) else None
OYEN=mk('f0a050'); OD=(190,100,40)
kucing=[
 ('Miu',lambda: cat('baby',OYEN,st=OD,back=lambda a,h,t:tube(a,((18,54,3),(9,52,3),(6,46,3),(9,40,2.6)),OYEN),eye=('cute','brown'))),
 ('Gatito',lambda: cat('teen',OYEN,st=OD,eye=('cute','brown'))),
 ('Suerte',lambda: cat('adult',WHITE,B=WHITE,back=ctail(WHITE,OYEN),ears=cears(WHITE),face=lambda a,h:(a.E(25,18,7,6,OYEN,0,0,False,lambda x,y:(x-33)**2/225+(y-25)**2/144<.92),a.E(42,17,6,5,BLACK,0,0,False,lambda x,y:(x-33)**2/225+(y-25)**2/144<.92)),mid=lambda a,h,t:(a.E(32,37,11,3.2,CRIM),a.E(33,41,4,4,GOLD),a.dots([(32,42),(33,42),(33,43)],K),a.E(52,33,4,7,WHITE,-10)),front=lambda a,h,t:flower(a,46,12,5,ROSE),eye=('joy','pink'))),
 ('Tigrano',lambda: cat('big',ORANGE,st=(60,30,40),back=ctail(ORANGE,BLACK,1.35),mid=lambda a,h,t:[a.leaf(x0,y0,x1,y1,1.8,BLACK,0,.4,False) for x0,y0,x1,y1 in ((15,34,24,37),(14,41,22,43),(15,48,22,49),(52,34,43,37),(53,41,46,43),(52,48,46,49))],front=lambda a,h,t:pair(lambda s:(a.leaf(s(21),30,s(11),35,3.4,CREAM,rib=False),a.leaf(s(22),26,s(11),27,3,ORANGE,rib=False)),34),eye=('fierce','gold'),mouth='grin',my=3,cheek=False)),
 ('Nocturra',lambda: cat('slim',BLACK,B=INDIGO,muz=GREY,ears=cears(BLACK,VIOLET,1.3),back=lambda a,h,t:(ctail(BLACK,VIOLET)(a,h,t),fan(a,42,42,2,24,[-50,-28,-6],4.6,INDIGO,False)),mid=lambda a,h,t:spikes(a,VIOLET,(26,36,22,45),(33,37,33,47),(40,36,44,45)),front=lambda a,h,t:gem(a,33,17,CRIM,2.6),eye=('slit','gold'),mouth='fang',my=3,cheek=False)),
 ('Pescari',lambda: cat('adult',mk('7a98a8'),B=ICE,st=(50,70,96),ears=cears(mk('7a98a8'),TEAL,.8),back=lambda a,h,t:(ctail(mk('7a98a8'),TEAL)(a,h,t),a.leaf(12,38,3,24,5,TEAL),a.leaf(13,37,17,23,5,TEAL)),mid=lambda a,h,t:pair(lambda s:a.leaf(s(23),36,s(16),46,3.4,TEAL)),front=lambda a,h,t:(a.leaf(33,16,33,2,5,SKY),pair(lambda s:a.leaf(s(20),28,s(5),25,4.4,TEAL)),drops(a,(57,12),(57,48))),eye=('cute','blue'))),
 ('Leonis',lambda: cat('adult',SAND,B=CREAM,back=ctail(SAND,FIRE),ears=lambda a,h:(fan(a,33,26,8,27,[i*360/15 for i in range(15)],5.6,FIRE,False),fan(a,33,26,8,21,[12+i*360/15 for i in range(15)],4,ORANGE,False),cears(SAND,ORANGE,.35)(a,h)),front=lambda a,h,t:(a.E(33,15,3,3,GOLD),),eye=('fierce','red'),mouth='grin',my=3,cheek=False)),
 ('Gemelis',lambda: cat('slim',MOON,B=WHITE,ears=lambda a,h:cears(NIGHT,GOLD,1.2)(a,h),back=lambda a,h,t:(ctail(NIGHT,MOON)(a,h,t),tube(a,((43,54,3.4),(51,54,3.4),(57,49,3.4),(58,42,3.4),(56,36,3.4),(51,34,3)),NIGHT,MOON)),face=lambda a,h:a.E(33,25,14,11.5,NIGHT,0,0,False,lambda x,y:x<33),front=lambda a,h,t:(a.E(33,8,6.5,6.5,GOLD,0,0,True,lambda x,y:(x-33)**2+(y-4.6)**2>30),star(a,5,18,(255,240,150)),star(a,58,20,(255,240,150))),eye=('cute','violet'))),
 ('Leorex',lambda: cat('big',CRIM,B=GOLD,muz=CREAM,feet=GOLD,back=lambda a,h,t:(fan(a,33,38,10,34,[150+i*20 for i in range(13)],6,WHITE,False),ctail(GOLD,CRIM,1.2)(a,h,t)),ears=lambda a,h:(fan(a,34,25,8,26,[170+i*22 for i in range(10)],5,GOLD),cears(CRIM,GOLD,.4)(a,h)),mid=lambda a,h,t:(a.E(34,38,14,4.4,GOLD),[gem(a,x,42,TEAL,2.6) for x in (25,34,43)]),front=lambda a,h,t:(crown(a,34,11,11,GOLD,TEAL),spikes(a,CREAM,(28,33,27,27),(41,33,42,27),w=1.6)),eye=('cute','red'),mouth='grin',my=4,cheek=False)),
]
