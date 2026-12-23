"""Night forms: one adult per species for well kept pets that hatched after dark."""
from hewan2 import *
from hewan1 import beak,snout,cears,cat as cat_
GLOW=mk('b8f860'); LAMP=mk('ffe870'); DUSKY=mk('585090'); MOTH=mk('b898d8'); GHOST=mk('d0e8f8'); OWL=mk('8a6848'); MIDN=mk('38488c')
def cap(a,x,y,rx,ry,r,spot): a.E(x,y,rx,ry,r,0,0,True,lambda px,py:py<y+ry*.25); [a.E(x+dx*rx,y+dy*ry,s,s*.8,spot,edge=False) for dx,dy,s in ((-.5,-.2,2.2),(.05,-.55,2.6),(.55,-.15,2))]
def moon(a,x,y,r,c=LAMP): a.E(x,y,r,r,c,0,0,True,lambda px,py:(px-x-r*.55)**2+(py-y+r*.3)**2>(r*.8)**2)
SPK=(255,250,190)
malam=[
 # a toadstool sprite: broad glowing cap, small mushrooms at its feet
 ('Glimmoss',lambda: mon('slim',mk('c8e8c0'),B=WHITE,A=GREEN,feet=GREEN,ears=None,back=lambda a,h,t:(a.leaf(26,50,7,40,5,GREEN,-3),a.leaf(40,50,58,40,5,GREEN,3)),
   front=lambda a,h,t:(cap(a,33,17,27,15,VIOLET,GLOW),a.leaf(12,22,9,29,1.6,GLOW,0,.5,False),a.leaf(54,22,57,29,1.6,GLOW,0,.5,False),tube(a,((9,61,1.6),(9,55,1.6)),CREAM),cap(a,9,54,5.5,4.5,TEAL,GLOW),tube(a,((56,61,1.6),(56,56,1.6)),CREAM),cap(a,56,55,5,4,ROSE,GLOW)),eye=('cute','violet'))),
 # an owl: ear tufts, wide face discs, folded barred wings
 ('Strigon',lambda: mon('big',OWL,B=SAND,feet=GOLD,arms='wing',A=mk('60483c'),mouth='none',ears=lambda a,h:pair(lambda s:a.leaf(s(25),20,s(12),1,5,OWL,0,.4),34),
   mid=lambda a,h,t:a.dots([(x+(j%2)*3,42+j*4) for j in range(4) for x in range(27,43,6)],(150,100,60)),
   face=lambda a,h:(pair(lambda s:(a.E(s(27),25,8.6,8.6,CREAM),a.E(s(27),25,6.4,6.4,LAMP,edge=False)),34),a.leaf(34,20,34,8,3,mk('60483c')),beak(a,(33,25),GOLD,1)),front=lambda a,h,t:(star(a,6,18,SPK),star(a,59,18,SPK)),eye=('cute','brown'),cheek=False)),
 # a lantern gecko: the curled tail carries a lamp over its head
 ('Lampyro',lambda: mon('adult',MIDN,B=LAMP,back=lambda a,h,t:tube(a,((22,54,5),(11,55,4.6),(4,47,4),(4,33,3.2),(7,20,2.6),(13,10,2)),MIDN,bands=TEAL),ears=lambda a,h:fan(a,36,25,8,22,[-75,-45,-15],4.4,TEAL,False,.4),
   face=snout(TEAL),mid=lambda a,h,t:pair(lambda s:a.E(s(23),44,2,2.6,GLOW,edge=False)),front=lambda a,h,t:(a.E(15,8,7,7,LAMP),a.E(14,7,3.4,3.4,WHITE,edge=False),[a.E(x,y,1.4,1.4,GLOW,edge=False) for x,y in ((56,12),(60,30),(54,56))]),my=2,eye=('cute','gold'),mouth='open')),
 # a witch cat: tall bent hat, broom tail
 ('Hexamew',lambda: cat_('slim',DUSKY,B=MOTH,ears=cears(DUSKY,ROSE,.7),back=lambda a,h,t:(tube(a,((40,52,2.6),(50,54,2.6),(57,47,2.6),(56,36,2.6)),DUSKY),tube(a,((4,62,1.5),(20,34,1.5)),BROWN),a.leaf(9,53,1,63,6,GOLD)),
   mid=lambda a,h,t:(a.poly([(22,37),(44,37),(50,58),(33,53),(16,58)],VIOLET),a.E(33,38,3,3,GOLD)),front=lambda a,h,t:(a.poly([(17,16),(25,4),(38,0),(53,4),(42,7),(47,16)],INDIGO),a.E(32,16.5,22,4.2,INDIGO),a.poly([(20,14),(46,14),(45,10.5),(22,10.5)],ORANGE),star(a,58,20,SPK),star(a,7,26,SPK)),eye=('slit','gold'),mouth='cat')),
 # a dozing penguin: night cap, blanket, pillow moon
 ('Somnolo',lambda: pen('big',MIDN,B=PEARL,w=PEARL,back=lambda a,h,t:moon(a,10,44,10.5),ears=None,mid=lambda a,h,t:(a.poly([(17,46),(51,46),(54,60),(14,60)],ROSE),[star(a,x,y,(255,240,250)) for x,y in ((24,53),(35,55),(45,52))]),
   front=lambda a,h,t:(a.poly([(20,17),(27,6),(39,3),(52,9),(58,22),(50,17),(47,18)],VIOLET),a.E(34,17,15,3.6,WHITE),a.E(58,24,4,4,WHITE)),eye=('calm','blue'))),
 # a jellyfish axolotl: clear bell with trailing arms instead of gills
 ('Medulume',lambda: mon('slim',mk('88a0e8'),B=ICE,A=VIOLET,feet=VIOLET,ears=None,back=lambda a,h,t:pair(lambda s:[tube(a,((s(24),18,2),(s(x),32,2),(s(x+3),44,1.7),(s(x-2),y,1.2)),r) for x,y,r in ((14,60,ROSE),(7,52,VIOLET),(3,38,ICE))]),
   front=lambda a,h,t:(a.E(33,14,26,14,VIOLET,0,0,True,lambda x,y:y<16+2*abs(math.sin((x-7)/8.7*math.pi/2))),a.E(26,8,8,3.6,PEARL,-18,edge=False),[a.E(x,14,1.8,1.8,GLOW,edge=False) for x in (13,23,33,43,53)]),eye=('cute','pink'),mouth='open')),
 # a spirit fox: no legs, a wisp for a body, blue fires around it
 ('Fantasma',lambda: fox('adult',GHOST,B=WHITE,tip=SKY,muz=WHITE,feet=GHOST,ears=fears(GHOST,VIOLET,1.1),back=lambda a,h,t:(tube(a,((32,44,9),(22,54,8),(10,57,5),(3,50,2)),GHOST,SKY),tube(a,((36,46,8),(46,55,6),(57,54,3.6),(61,46,1.4)),GHOST,SKY),flame(a,7,26,6,SKY),flame(a,59,28,5,SKY)),
   mid=lambda a,h,t:(a.E(33,37,10,2.8,CRIM),a.E(33,41,3,3,GOLD)),front=lambda a,h,t:(a.leaf(33,20,33,10,2.4,CRIM,0,.5,False),a.leaf(24,30,17,33,1.2,CRIM,0,.5,False),a.leaf(43,30,50,33,1.2,CRIM,0,.5,False),flame(a,33,7,3.6,SKY)),eye=('slit','blue'),mouth='cat')),
 # a moth dragon: broad eyed wings, feathered feelers, furry collar
 ('Falenor',lambda: nag('slim',MOTH,B=CREAM,wk=0,pl=(220,190,150),back=lambda a,h,t:pair(lambda s:(a.leaf(s(28),40,s(0),12,13,DUSKY,0,.62),a.leaf(s(28),44,s(4),59,9,VIOLET,0,.62),a.E(s(11),23,5,5,GOLD),a.E(s(11),23,2.4,2.4,DEEP,edge=False),a.E(s(13),53,2.8,2.8,ROSE))),
   ears=lambda a,h:pair(lambda s:(tube(a,((s(28),16,1.3),(s(23),7,1.2),(s(15),3,1)),GOLD),[a.leaf(s(x),y,s(x-4),y+5,1.2,GOLD,0,.5,False) for x,y in ((25,10),(20,5),(16,3))])),
   mid=lambda a,h,t:fan(a,33,34,2,14,[10,40,70,90,110,140,170],4.4,WHITE,False),eye=('cute','violet'),my=4,mouth='smile')),
]
