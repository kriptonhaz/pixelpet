from tubuh import *
# ---- Pinguin ----
NAVY=mk('4860a0')
def pbeak(a,h,r=ORANGE): x,y=h[0]+1,h[1]+4; a.poly([(x-5,y-1),(x+5,y-1.5),(x+1,y+3.6)],r,.1)
def pface(w=WHITE): return lambda a,h:(a.E(h[0]-5,h[1]+1,h[2]*.52,h[3]*.72,w,0,.12,False),a.E(h[0]+6,h[1]+1,h[2]*.52,h[3]*.72,w,0,.12,False),a.E(h[0]+1,h[1]+6,h[2]*.62,h[3]*.42,w,0,.12,False))
def pen(geo,R,B=WHITE,w=WHITE,bk=ORANGE,**k):
    k.setdefault('feet',ORANGE); k.setdefault('arms','flip'); k.setdefault('mouth','none'); f=k.pop('face',None)
    return mon(geo,R,B,face=lambda a,h:(pface(w)(a,h),f and f(a,h),pbeak(a,h,bk)),**k)
pinguin=[
 ('Pebblin',lambda: pen('baby',GREY,back=lambda a,h,t:(a.leaf(20,40,7,50,4.4,GREY,2,rib=False),a.leaf(45,40,59,50,4.4,GREY,-2,rib=False)),ears=lambda a,h:spikes(a,GREY,(32,29,28,20),(34,29,37,20)),eye=('cute','blue'))),
 ('Polaro',lambda: pen('teen',NAVY,eye=('cute','blue'))),
 ('Fiesto',lambda: pen('adult',NAVY,ears=lambda a,h:pair(lambda s:fan(a,s(27),20,3,22,[190,208,226] if s(1)==1 else [-10,-28,-46],3.6,GOLD,False)),mid=lambda a,h,t:(a.poly([(24,37),(32,40),(24,44)],CRIM),a.poly([(42,37),(34,40),(42,44)],CRIM),a.E(33,40,2.4,2.4,GOLD)),eye=('joy','pink'))),
 ('Imperon',lambda: pen('big',BLACK,B=WHITE,back=lambda a,h,t:a.leaf(20,34,3,60,7,CRIM,4),ears=lambda a,h:pair(lambda s:a.E(s(22),30,6,6,GOLD),34),mid=lambda a,h,t:(a.E(34,34,12,4,GOLD),a.E(34,39,3,3,CRIM)),front=lambda a,h,t:crown(a,34,11,8),eye=('fierce','gold'),cheek=False)),
 ('Orcanis',lambda: pen('adult',BLACK,B=GREY,bk=GREY,feet=BLACK,back=lambda a,h,t:(tube(a,((24,54,5),(14,55,4),(7,50,3)),BLACK),a.leaf(8,51,0,40,4,BLACK),a.leaf(8,51,13,39,4,BLACK)),ears=lambda a,h:a.leaf(33,17,24,0,6,BLACK,-4,.3,False),front=lambda a,h,t:pair(lambda s:a.E(s(24),17,4,2.2,WHITE,-20 if s(1)==1 else 20)),mid=lambda a,h,t:spikes(a,WHITE,(28,37,28,43),(33,38,33,45),(38,37,38,43),w=2.4),eye=('slit','red'),cheek=False)),
 ('Marejo',lambda: pen('adult',SKY,B=WHITE,A=DEEP,back=lambda a,h,t:tube(a,((24,56,6),(12,57,5.6),(5,49,5),(8,41,3.6),(14,43,2.4)),DEEP,WHITE,.8),ears=lambda a,h:tube(a,((30,16,6),(38,9,5.4),(47,8,4.2),(51,14,3),(47,17,2)),DEEP,WHITE,.72),front=lambda a,h,t:drops(a,(56,24),(8,22),(57,54)),eye=('cute','blue'))),
 ('Tropico',lambda: pen('adult',TEAL,B=CREAM,ears=None,mid=lambda a,h,t:[flower(a,x,y,3,r,GOLD) for x,y,r in ((23,38,ROSE),(33,41,ORANGE),(43,38,ROSE))],front=lambda a,h,t:(a.E(33,15,22,4.4,SAND),a.E(33,10,11,7.5,SAND,0,0,True,lambda x,y:y<14),a.E(33,14,11,1.8,CRIM,0,0,False),flower(a,46,12,4,RED)),eye=('joy','gold'))),
 ('Borealis',lambda: pen('slim',INDIGO,B=PEARL,A=VIOLET,bk=GOLD,back=lambda a,h,t:(a.leaf(26,38,1,16,7,TEAL,-5),a.leaf(26,42,0,34,6,LIME,-4),a.leaf(26,47,3,52,6,VIOLET,-3),a.leaf(40,38,63,16,7,TEAL,5),a.leaf(40,42,64,34,6,LIME,4),a.leaf(40,47,61,52,6,VIOLET,3)),front=lambda a,h,t:(star(a,33,12,(255,250,200),4),a.dots([(32,11),(34,11),(32,13),(34,13)],(255,255,255)),star(a,12,8),star(a,55,8)),eye=('cute','violet'))),
 ('Tridentus',lambda: pen('big',DEEP,B=ICE,A=TEAL,feet=GOLD,bk=GOLD,back=lambda a,h,t:(tube(a,((57,62,1.6),(57,30,1.6),(57,14,1.6)),GOLD),spikes(a,GOLD,(57,16,57,0),(57,18,51,4),(57,18,63,4),w=2),fan(a,24,42,6,28,[160,182,204],7,SKY)),mid=lambda a,h,t:(a.E(34,35,13,4,GOLD),gem(a,34,39,TEAL,3.4)),front=lambda a,h,t:(crown(a,34,11,11,GOLD,SKY),pair(lambda s:a.leaf(s(21),26,s(9),17,4,TEAL),34)),eye=('fierce','blue'),cheek=False)),
]
# ---- Axolotl ----
def gill(r,L=18,w=3.6,n=3,tip=None):
    def f(a,h):
        for d in (0,1):
            for i in range(n):
                g=math.radians((172+i*26) if d==0 else (8-i*26)); x,y=h[0]+math.cos(g)*h[2]*.8,h[1]+math.sin(g)*h[3]*.75
                a.leaf(x,y,x+math.cos(g)*L,y+math.sin(g)*L,w,r,0,.55)
                if tip: a.E(x+math.cos(g)*L,y+math.sin(g)*L,2.2,2.2,tip)
    return f
def fin(r,f2): return lambda a,h,t:(a.leaf(24,52,2,40,7.5,f2,-4,.6),tube(a,((24,54,4.6),(14,52,3.8),(6,44,2.2)),r))
def axo(geo,R,B=mk('ffe4ec'),g=None,**k):
    g=g or CRIM; k.setdefault('ears',gill(g)); k.setdefault('back',fin(R,g)); return mon(geo,R,B,**k)
AXP=mk('f8a8c4')
axolotl=[
 ('Lotlet',lambda: axo('baby',AXP,ears=gill(ROSE,12,3),back=lambda a,h,t:tube(a,((18,54,4),(9,52,3.2),(5,46,2)),AXP),eye=('cute','pink'))),
 ('Axolin',lambda: axo('teen',AXP,ears=gill(CRIM,15,3.4),eye=('cute','pink'),mouth='open')),
 ('Coralia',lambda: axo('adult',ROSE,B=CREAM,g=ORANGE,ears=lambda a,h:pair(lambda s:[(tube(a,((s(22),24,2.4),(s(14),18,2.2),(s(x),y,1.8)),r),a.E(s(x),y,3,3,r)) for x,y,r in ((4,26,ORANGE),(5,14,GOLD),(13,5,ORANGE))]),mid=lambda a,h,t:flower(a,33,39,3.6,GOLD,CRIM),front=lambda a,h,t:(flower(a,45,13,5,TEAL),a.poly([(20,13),(23,16),(27,16),(24,19),(25,23),(21,20),(17,22),(18,18),(15,15),(19,16)],ORANGE)),eye=('joy','pink'),mouth='open')),
 ('Pantanor',lambda: axo('big',BROWN,B=SAND,g=GREEN,feet=STONE,ears=gill(GREEN,17,5),mid=lambda a,h,t:(pair(lambda s:(a.E(s(15),33,8,6,STONE),a.E(s(13),50,5.5,4.6,STONE)),34)),front=lambda a,h,t:(a.E(34,14,11,5,STONE),a.leaf(31,11,26,3,3,LIME),a.leaf(36,11,41,2,3,LIME)),eye=('fierce','green'),mouth='grin',cheek=False)),
 ('Abyssum',lambda: axo('adult',INDIGO,B=BLACK,g=VIOLET,ears=gill(VIOLET,17,3.6),front=lambda a,h,t:(tube(a,((33,14,1.6),(35,5,1.4),(45,3,1.3),(49,8,1.3)),INDIGO),a.E(50,12,4.4,4.4,GOLD),star(a,50,12,(255,255,230),1)),eye=('slit','blue'),mouth='fang',cheek=False)),
 ('Pluvia',lambda: axo('adult',SKY,B=WHITE,g=DEEP,ears=lambda a,h:(gill(DEEP,16,4)(a,h),a.E(33,15,25,13,TEAL,0,0,True,lambda x,y:y<14+2*abs(math.sin((x-8)/8.3*math.pi/2)))),front=lambda a,h,t:(a.leaf(20,14,30,2,1.2,DEEP,0,.5,False),a.leaf(46,14,36,2,1.2,DEEP,0,.5,False),a.E(33,2.5,1.8,2,GOLD),drops(a,(3,38),(58,38),(57,54))),eye=('cute','blue'))),
 ('Magmaro',lambda: axo('adult',mk('6c4850'),B=ORANGE,g=FIRE,ears=lambda a,h:pair(lambda s:[a.leaf(s(22),y0,s(x),y,4.6,r,0,.35,False) for y0,x,y,r in ((30,3,30,FIRE),(26,4,18,ORANGE),(20,11,6,FIRE),(27,9,24,GOLD))]),back=lambda a,h,t:(tube(a,((24,54,5),(14,54,4),(8,48,3)),mk('6c4850')),flame(a,7,46,6)),mid=lambda a,h,t:a.dots([(22,44),(23,45),(23,46),(24,47),(24,48),(43,43),(42,44),(42,45),(41,46),(42,47)],(255,190,60)),front=lambda a,h,t:(a.dots([(28,15),(29,16),(29,17),(30,18),(38,15),(37,16),(38,17),(37,18)],(255,190,60)),flame(a,33,12,4)),eye=('fierce','red'),mouth='grin',cheek=False)),
 ('Perla',lambda: axo('slim',PEARL,B=WHITE,g=ICE,back=lambda a,h,t:(pair(lambda s:(a.E(s(14),46,13.5,13.5,ROSE),[a.leaf(s(22),56,s(x),y,1.2,ROSE,0,.5,False) for x,y in ((3,42),(9,35),(17,33))])),fin(PEARL,ICE)(a,h,t)),ears=gill(ICE,16,3.4,3,WHITE),front=lambda a,h,t:(a.E(33,13,5,5,WHITE),a.dots([(31,11),(32,11),(31,12)],(255,255,255)),star(a,8,8),star(a,58,8)),eye=('cute','violet'))),
 ('Oceanus',lambda: axo('big',TEAL,B=GOLD,g=DEEP,feet=DEEP,ears=lambda a,h:(gill(DEEP,19,5,4)(a,h),gill(SKY,12,3,4)(a,h)),back=lambda a,h,t:(tube(a,((22,54,7),(9,53,6),(4,42,4.4),(9,36,3)),TEAL,bands=DEEP),a.leaf(48,54,63,40,7,SKY)),mid=lambda a,h,t:(a.E(34,34,13,3.8,GOLD),gem(a,34,38,CRIM,3.4)),front=lambda a,h,t:crown(a,34,11,11,GOLD,DEEP),eye=('fierce','blue'),mouth='grin',cheek=False)),
]
# ---- Rubah ----
FOX=mk('f07030')
def fears(r,inn=BLACK,k=1):
    def f(a,h):
        x,y,rx,ry=h
        for d in (-1,1): a.poly([(x+d*rx,y-1),(x+d*rx*1.05,y-ry-12*k),(x+d*rx*.1,y-ry+3)],r); a.poly([(x+d*rx*.82,y-ry*.7),(x+d*rx*.9,y-ry-7*k),(x+d*rx*.4,y-ry+2)],inn,.1)
    return f
def fmuz(r=CREAM): return lambda a,h:(a.E(h[0]-7,h[1]+6,8,5,r,-18,.1,False,),a.E(h[0]+9,h[1]+6,7,5,r,18,.1,False),a.E(h[0]+1,h[1]+7,6,4.4,r,0,.12,False),a.stamp(round(h[0]),round(h[1]+3),"kkk .k.",EP))
def brush(r,tip,s=1): return lambda a,h,t:tube(a,((24,55,3*s),(13,55,6*s),(7,46,7*s),(9,35,5.4*s),(14,28,1.6)),r,tip,.62)
def fox(geo,R,B=CREAM,tip=CREAM,muz=CREAM,**k):
    f=k.pop('face',None); k.setdefault('back',brush(R,tip)); k.setdefault('ears',fears(R)); k.setdefault('mouth','cat'); k.setdefault('my',2)
    return mon(geo,R,B,face=lambda a,h:(fmuz(muz)(a,h),f and f(a,h)),**k)
def tails(r,tip,n,L=33,w=5.6): 
    def f(a,h,t):
        for i in range(n):
            g=math.radians(-172+i*164/(n-1)); x,y=32+math.cos(g)*L*.93,46+math.sin(g)*L*1.18; tube(a,((32,50,2),(32+(x-32)*.5,46+(y-46)*.42+3,w*.8),(32+(x-32)*.85,46+(y-46)*.8,w),(x,max(2,y),1.4)),r,tip,.66)
    return f
rubah=[
 ('Foxlet',lambda: fox('baby',FOX,ears=fears(FOX,k=.6),back=lambda a,h,t:tube(a,((18,55,3),(9,53,5),(6,46,4),(8,40,1.4)),FOX,CREAM,.62),eye=('cute','brown'))),
 ('Rojizo',lambda: fox('teen',FOX,A=BROWN,feet=BROWN,ears=fears(FOX,k=.85),eye=('cute','brown'))),
 ('Carmina',lambda: fox('slim',ROSE,tip=GOLD,ears=fears(ROSE,CREAM),mid=lambda a,h,t:(a.poly([(20,37),(46,37),(43,42),(33,40),(23,42)],CRIM),a.leaf(38,40,47,54,3.4,CRIM)),front=lambda a,h,t:(flower(a,20,14,5,WHITE),flower(a,46,13,3.6,GOLD,CRIM)),eye=('joy','pink'),mouth='open')),
 ('Lupanor',lambda: fox('big',GREY,tip=BLACK,back=brush(GREY,BLACK,1.1),ears=fears(GREY,ROSE,.8),mid=lambda a,h,t:fan(a,34,34,3,17,[20,45,70,95,120,145,165],4.6,WHITE,False),front=lambda a,h,t:(spikes(a,BLACK,(29,15,26,5),(34,14,34,2),(39,15,42,5)),a.leaf(43,18,40,28,1,CRIM,0,.5,False)),eye=('fierce','gold'),mouth='grin',my=4,cheek=False)),
 ('Sombrel',lambda: fox('adult',BLACK,B=VIOLET,tip=VIOLET,muz=GREY,ears=fears(BLACK,CRIM,1.05),back=lambda a,h,t:(brush(BLACK,VIOLET)(a,h,t),tube(a,((42,55,3),(53,54,5.4),(58,45,6),(56,35,4.6),(51,29,1.4)),BLACK,VIOLET,.62)),front=lambda a,h,t:(flame(a,33,14,4,VIOLET),a.leaf(27,33,22,40,2,VIOLET,0,.4,False)),eye=('slit','red'),mouth='fang',my=4,cheek=False)),
 ('Rociel',lambda: fox('adult',SKY,B=WHITE,tip=WHITE,muz=WHITE,ears=fears(SKY,DEEP),A=DEEP,feet=DEEP,back=lambda a,h,t:tube(a,((24,55,3),(12,56,6),(5,46,7),(8,34,6),(17,31,3.6),(17,38,1.6)),SKY,WHITE,.62),mid=lambda a,h,t:(a.leaf(26,37,18,46,3.4,LEAF),a.leaf(40,37,48,46,3.4,LEAF)),front=lambda a,h,t:(a.poly([(33,8),(37,15),(33,19),(29,15)],DEEP,.15),drops(a,(57,20),(58,50),(3,20))),eye=('cute','blue'))),
 ('Brasel',lambda: fox('adult',FIRE,B=GOLD,A=BROWN,feet=BROWN,ears=fears(FIRE,GOLD,1.05),back=lambda a,h,t:(tube(a,((24,55,3),(13,55,5),(9,47,5)),FIRE),flame(a,9,44,9.5)),mid=lambda a,h,t:fan(a,33,36,2,13,[30,60,90,120,150],3.6,GOLD,False),front=lambda a,h,t:flame(a,33,15,5.4),eye=('fierce','red'),mouth='grin',my=4,cheek=False)),
 ('Argenta',lambda: fox('slim',MOON,B=WHITE,tip=NIGHT,muz=WHITE,ears=fears(MOON,NIGHT,1.05),back=tails(MOON,NIGHT,4,32,6.2),mid=lambda a,h,t:(a.E(33,37,9,2.6,NIGHT),a.E(33,41,3,3,GOLD)),front=lambda a,h,t:(gem(a,33,17,VIOLET,2.6),star(a,6,52,(255,240,150)),star(a,58,52,(255,240,150))),eye=('calm','violet'))),
 ('Septima',lambda: fox('adult',WHITE,B=CREAM,tip=GOLD,ears=fears(WHITE,CRIM),A=WHITE,feet=GOLD,back=tails(WHITE,GOLD,7,34,5.4),mid=lambda a,h,t:(a.E(33,37,11,3.4,CRIM),[a.E(x,40,2,2,GOLD) for x in (26,33,40)]),face=lambda a,h:(a.leaf(22,30,29,32,1.2,CRIM,0,.5,False),a.leaf(45,30,38,32,1.2,CRIM,0,.5,False)),front=lambda a,h,t:(crown(a,33,14,7),),eye=('slit','gold'),mouth='cat',my=4,cheek=False)),
]
# ---- Naga ----
def horns(r=GOLD,k=1): return lambda a,h:pair(lambda s:a.leaf(s(h[0]-8),h[1]-h[3]*.7,s(h[0]-8-7*k),h[1]-h[3]-11*k,3.2*k,r,(4 if s(1)==1 else -4),.3,False),h[0])
def plates(r=(214,150,60)):
    def f(a,h,t):
        if t: x,y,sx,sy=t; a.dots([(int(x+3)+i,int(y-3)+j*4) for j in range(4) for i in range(-int(sx*.5),int(sx*.5)+1) if (i/(sx*.6))**2+((j*4-5)/(sy*.74))**2<.9],r)
    return f
def dsnout(r): return lambda a,h:(a.E(h[0]+2,h[1]+5,h[2]*.66,h[3]*.5,r,0,.08,True),a.dots([(round(h[0])-1,round(h[1]+2)),(round(h[0])+5,round(h[1]+2))],K))
def dtail(r,sp): return lambda a,h,t:(tube(a,((23,54,5),(13,55,4),(6,50,3),(5,43,1.8)),r),gem(a,5,40,sp,3.6))
def nag(geo,R,B=mk('ffd870'),w=None,wk=1.0,sp=GOLD,pl=(214,150,60),**k):
    m=w or VIOLET; bk=k.pop('back',None); md=k.pop('mid',None); k.setdefault('ears',horns(GOLD))
    return mon(geo,R,B,back=lambda a,h,t:(pair(lambda s:batwing(a,s,24,38,wk*.92,R,m)) if wk else None,bk(a,h,t) if bk else dtail(R,sp)(a,h,t)),mid=lambda a,h,t:(plates(pl)(a,h,t),md and md(a,h,t)),face=k.pop('face',dsnout(R)),my=k.pop('my',2.5),**k)
DRG=mk('d83c4c')
naga=[
 ('Draclet',lambda: nag('baby',DRG,wk=.5,ears=horns(GOLD,.7),back=lambda a,h,t:(pair(lambda s:batwing(a,s,20,42,.55,DRG,VIOLET)),tube(a,((18,55,3.6),(9,53,2.8),(5,47,1.6)),DRG)),eye=('cute','gold'))),
 ('Dracano',lambda: nag('teen',DRG,wk=.8,ears=horns(GOLD,.85),eye=('cute','gold'),mouth='open')),
 ('Arcoiris',lambda: nag('adult',ROSE,B=CREAM,w=SKY,sp=GOLD,pl=(240,170,190),ears=lambda a,h:(horns(GOLD)(a,h),[a.leaf(33+d*.4,15,33+d,3,3,r) for d,r in ((-8,ORANGE),(0,LIME),(8,SKY))]),back=lambda a,h,t:(tube(a,((23,54,5),(13,55,4.4),(6,49,3.4),(6,42,2.4)),ROSE,bands=GOLD),gem(a,6,38,SKY,4)),front=lambda a,h,t:flower(a,46,14,3.6,GOLD,CRIM),eye=('joy','pink'),mouth='open',my=4)),
 ('Montaro',lambda: nag('big',STONE,B=SAND,w=BROWN,wk=.95,sp=STONE,pl=(160,120,80),feet=BROWN,ears=horns(BROWN,1.15),mid=lambda a,h,t:pair(lambda s:(a.E(s(14),32,8.5,6.4,BROWN),a.leaf(s(12),28,s(8),19,3,LEAF)),34),front=lambda a,h,t:(a.E(34,14,9,4,BROWN),a.leaf(33,12,30,4,3,LEAF),a.leaf(36,12,41,5,3,LEAF)),eye=('fierce','gold'),mouth='grin',my=4,cheek=False)),
 ('Tenebrax',lambda: nag('adult',BLACK,B=VIOLET,w=CRIM,wk=1.05,sp=CRIM,pl=(70,30,110),ears=lambda a,h:(horns(GREY,1.25)(a,h),spikes(a,GREY,(33,15,33,3))),mid=lambda a,h,t:pair(lambda s:spikes(a,GREY,(s(22),38,s(13),29))),eye=('slit','red'),mouth='fang',my=4,cheek=False)),
 ('Tempesta',lambda: nag('slim',SKY,B=WHITE,w=TEAL,sp=DEEP,pl=(140,200,230),ears=lambda a,h:(horns(DEEP)(a,h),pair(lambda s:a.leaf(s(22),27,s(7),22,4.4,TEAL)),a.leaf(33,16,30,1,5,DEEP)),front=lambda a,h,t:(pair(lambda s:tube(a,((s(24),31,1),(s(16),36,1),(s(12),32,.9)),DEEP)),drops(a,(3,8),(58,8),(58,56))),eye=('cute','blue'),mouth='grin',my=4)),
 ('Vulcanor',lambda: nag('big',mk('644850'),B=ORANGE,w=FIRE,wk=.95,sp=FIRE,pl=(255,230,120),ears=horns(FIRE,1.1),back=lambda a,h,t:(tube(a,((22,54,6),(11,54,4.6),(6,47,3.4)),mk('644850')),flame(a,6,45,5)),mid=lambda a,h,t:pair(lambda s:(a.E(s(15),33,7.5,5.5,STONE),a.dots([(round(s(12)),32),(round(s(13)),33),(round(s(14)),34),(round(s(16)),33)],(255,180,50))),34),front=lambda a,h,t:(a.poly([(24,17),(29,8),(39,8),(44,17)],STONE),flame(a,34,8,4.4)),eye=('fierce','red'),mouth='grin',my=4,cheek=False)),
 ('Stellaris',lambda: nag('slim',INDIGO,B=MOON,w=NIGHT,wk=1.08,sp=GOLD,pl=(150,160,220),ears=horns(MOON,1.15),front=lambda a,h,t:(star(a,33,17,(255,240,150),3),[star(a,x,y,(255,240,150),1) for x,y in ((8,28),(14,34),(6,36),(58,28),(52,34),(60,36))],[a.dots([q],(255,255,255)) for q in ((22,42),(44,45),(23,50),(43,38))]),eye=('cute','violet'),my=4)),
 ('Aeternus',lambda: nag('adult',CRIM,B=GOLD,w=GOLD,wk=0,pl=(190,100,30),feet=GOLD,back=lambda a,h,t:(tube(a,[(32+math.cos(g)*25,38+math.sin(g)*22,6.4-j*.1) for j,g in enumerate([.7+j*.36 for j in range(14)])],GREEN,bands=GOLD),pair(lambda s:[a.leaf(s(25),42,s(x),y,4.6,r,0,.6) for x,y,r in ((4,56,CRIM),(1,45,GOLD),(3,33,CRIM))])),ears=horns(GOLD,1.05),mid=lambda a,h,t:(a.E(33,37,11,3.6,GOLD),gem(a,34,41,TEAL,3.2)),front=lambda a,h,t:(crown(a,33,13,10,GOLD,TEAL),pair(lambda s:tube(a,((s(24),31,1),(s(17),36,1),(s(13),32,.9)),GOLD))),eye=('fierce','gold'),mouth='grin',my=4,cheek=False)),
]
