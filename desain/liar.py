"""Wild monsters: 8 bodies in 8 element colours, plus ornaments laid on top by the band."""
from tubuh import *
ELEM=[mk('c8b090'),mk('60b848'),mk('f06838'),mk('48a0e8'),mk('a08058'),mk('7050a8'),mk('f0e090'),mk('f8b820')]   # normal leaf fire water earth dark light gold
BELLY=[CREAM,mk('e0f0a0'),mk('ffd070'),mk('d8f4ff'),mk('e0cca0'),mk('b8a0e0'),WHITE,mk('fff0b0')]
EYEC=['brown','green','red','blue','gold','red','violet','red']
def eyes_(a,x1,x2,y,kind,c): look(a,x1,x2,y,kind,EYEC[c])
def shroom(R,B,c):
    a=Art(); a.E(25,58,5.5,3.8,B); a.E(40,58,6,3.8,B); a.E(32,46,12,12.5,B); a.E(18,47,3.4,5.5,B,40); a.E(47,47,3.4,5.5,B,-40)
    a.E(32,28,27,18,R,0,0,True,lambda x,y:y<36+2.5*math.cos((x-32)/9))
    for x,y,r in ((45,24,4.6),(28,17,5.2),(14,27,4),(35,31,2.6)): a.E(x,y,r,r*.8,B)
    eyes_(a,22,34,40,'fierce',c); a.stamp(28,50,"mmmmm .wmw.",EP); return a
def blob(R,B,c):
    a=Art(); a.E(32,54,27,8,R); a.E(32,43,22,18,R); a.E(24,36,6,4,B,-30,.2,False); a.E(12,56,6,5,R); a.E(53,56,6,5,R)
    eyes_(a,20,34,40,'cute',c); a.stamp(28,51,"m....m .mmmm. ..nn..",EP); return a
def wing(R,B,c):
    a=Art(); pair(lambda s:batwing(a,s,22,40,1.15,R,B),32); a.poly([(20,32),(17,12),(30,24)],R); a.poly([(44,32),(47,12),(34,24)],R)
    a.E(32,38,14.5,14,R); a.E(31,44,8.5,6.5,B,0,.05,False); a.E(26,55,3,4,R); a.E(38,55,3,4,R)
    eyes_(a,22,34,32,'slit',c); a.stamp(28,44,MOUTH['fang'],EP); return a
def claw(R,B,c):
    a=Art()
    for d in (-1,1):
        for i in range(3): a.leaf(32+d*14,50+i*2,32+d*(28-i*3),56+i*3,2.2,R,0,.4,False)
        tube(a,((32+d*15,46,3),(32+d*24,40,3),(32+d*24,33,3)),R); a.E(32+d*24,25,7.5,9,R,d*15); a.poly([(32+d*24-2,13),(32+d*24+3,13),(32+d*24+1,25)],B)
    a.E(32,48,20,12.5,R); a.E(32,53,13,6,B,0,.05,False); a.E(25,36,2.4,5,R); a.E(39,36,2.4,5,R)
    eyes_(a,20,36,30,'cute',c); a.stamp(28,49,MOUTH['grin'],EP); return a
def lith(R,B,c):
    a=Art(); a.E(20,57,8,5.5,R); a.E(44,57,8,5.5,R)
    a.poly([(12,34),(22,26),(43,26),(53,34),(50,54),(15,54)],R); a.poly([(24,38),(40,38),(43,50),(21,50)],B,.1)
    for d in (-1,1): a.E(32+d*23,32,8,7,R); a.E(32+d*25,46,6.5,9,R)
    a.poly([(20,12),(28,7),(41,8),(46,15),(43,27),(21,27)],R); eyes_(a,22,34,14,'fierce',c)
    a.dots([(18,38),(19,39),(19,40),(20,41),(46,44),(45,45),(45,46),(28,29),(29,30),(29,31),(38,9),(38,10),(37,11)],R[5]); a.stamp(29,23,"kkkkk",EP); return a
def moth(R,B,c):
    a=Art()
    for d in (-1,1): a.leaf(32+d*4,36,32+d*30,10,11,R,0,.62); a.leaf(32+d*4,42,32+d*25,58,8.5,B,0,.62); a.E(32+d*20,21,4.5,4.5,B); a.E(32+d*20,21,2,2,R)
    for d in (-1,1): tube(a,((32+d*4,22,1.1),(32+d*8,13,1),(32+d*13,10,1)),R)
    a.E(32,48,7,11,B); a.E(32,35,9.5,7,WHITE); a.E(32,28,12,10,R); eyes_(a,22,34,24,'cute',c); a.stamp(29,34,"m..m .mm.",EP); return a
def wisp(R,B,c):
    a=Art(); a.poly([(12,60),(10,36),(16,20),(32,12),(48,20),(54,36),(52,60),(45,54),(39,62),(32,54),(25,62),(19,54)],R)
    a.E(32,36,14,15,B,0,.05,False); a.E(9,42,4,6.5,R,30); a.E(55,42,4,6.5,R,-30)
    eyes_(a,20,34,29,'slit',c); a.stamp(28,41,"kkkkkk kmmmmk kmnnmk .kkkk.".replace('k','m'),EP); return a
def coil(R,B,c):
    a=Art(); tube(a,((55,46,2),(57,53,4),(46,57,6),(28,57,7),(12,55,6),(12,47,5.5),(26,45,6.5),(44,46,6.5),(47,38,6),(36,33,6.5)),R,bands=B)
    a.E(30,24,16,13,R); a.E(25,29,10,6.5,B,0,.1,False); a.dots([(21,27),(26,27)],K); eyes_(a,18,32,17,'slit',c)
    a.stamp(22,32,"mmmmmm ..n... ..n... .n.n..",EP); return a
# --- 56 more, each with its own shape ---
def feet(a,x1,x2,R,y=59,r=5): a.E(x1,y,r,3.6,R); a.E(x2,y,r,3.6,R)
def mouth(a,k,x=29,y=48): a.stamp(x,y,MOUTH[k],EP)
def legs(a,R,*q,w=2): [tube(a,tuple((x,y,w) for x,y in p),R) for p in q]
def snail():
    a=Art(); R=mk('c88850'); B=mk('f0d8a8'); a.E(30,57,27,5.5,B); tube(a,((50,56,6),(53,46,5),(53,38,6)),B)
    a.E(26,36,20,20,R); a.E(27,37,13.5,13.5,mk('e8b070')); a.E(28,38,8,8,R); a.E(28,38,3.4,3.4,CREAM)
    legs(a,B,((50,34),(47,24)),((56,34),(59,25)),w=1.3); a.E(47,22,3,3,WHITE); a.E(59,23,3,3,WHITE); a.dots([(47,22),(48,22),(47,23),(59,23),(60,23),(59,24)],K); a.stamp(51,41,"m..m .mm.",EP); return a
def mouse():
    a=Art(); R=mk('a8a4b8'); tube(a,((48,56,2),(58,54,1.6),(60,44,1.4),(55,38,1.2)),PINK); pair(lambda s:(a.E(32+s*17,19,11,11,R),a.E(32+s*17,20,7,7,PINK)),32) if False else None
    for d in (-1,1): a.E(32+d*18,18,11.5,11.5,R); a.E(32+d*18,19,7.5,7.5,PINK)
    feet(a,24,40,PINK); a.E(32,45,14,14,R); a.E(32,50,8.5,7.5,WHITE,0,.05,False); a.E(32,33,13,10,R); look(a,22,34,28,'cute','red'); a.E(32,38,2.4,1.8,PINK); a.stamp(30,42,"wkw wkw",EP); return a
def owl():
    a=Art(); R=mk('9c6c48'); a.poly([(15,24),(13,7),(28,16)],R); a.poly([(49,24),(51,7),(36,16)],R); a.E(32,38,20,23,R); a.E(32,48,12,12,CREAM,0,.05,False)
    for d in (-1,1): a.leaf(32+d*17,28,32+d*21,57,6,mk('6c4830'),d*2); a.E(32+d*8,27,8.5,8.5,WHITE); a.E(32+d*8,27,5,5,GOLD); a.E(32+d*8,27,2.6,2.6,BLACK)
    a.poly([(28,31),(36,31),(32,39)],ORANGE); a.dots([(x,y) for y in (45,50,55) for x in range(25+(y%2)*2,40,4)],R[3]); feet(a,26,38,ORANGE,61,3.6); return a
def hedgehog():
    a=Art(); R=mk('6c5040')
    for i in range(13): t=math.pi*(1.02+i*.075); a.poly([(34+17*math.cos(t-.13),44+17*math.sin(t-.13)),(34+30*math.cos(t),44+31*math.sin(t)),(34+17*math.cos(t+.13),44+17*math.sin(t+.13))],R)
    a.E(36,45,23,16,R); feet(a,22,46,CREAM); a.E(22,48,15,10.5,CREAM); a.E(7,49,3,2.6,BLACK); look(a,13,25,41,'cute','brown'); a.stamp(13,53,"m..m .mm.",EP); return a
def bear():
    a=Art(); R=mk('b88858')
    for d in (-1,1): a.E(32+d*14,13,6.5,6.5,R); a.E(32+d*14,14,3.6,3.6,CREAM); a.E(32+d*18,44,5.5,10,R,-d*24)
    a.E(32,46,16,14,R); a.E(32,48,10,9,CREAM,0,.05,False); feet(a,20,44,R,58,7); a.E(32,24,18,15,R); a.E(32,31,8,6,CREAM); a.E(32,28,3,2.2,BLACK); look(a,18,38,18,'cute','brown'); a.stamp(29,32,"k..k .kk.",EP); return a
def sheep():
    a=Art(); R=WHITE; legs(a,BLACK,((20,50),(20,60)),((28,52),(28,61)),((42,52),(42,61)),((50,50),(50,60)),w=2.6)
    for x,y,r in ((14,38,10),(50,38,10),(22,28,11),(42,28,11),(32,24,11),(20,46,10),(44,46,10),(32,48,11),(32,36,16)): a.E(x,y,r,r,R)
    a.E(17,35,6,3.4,BLACK,20); a.E(47,35,6,3.4,BLACK,-20); a.E(32,37,12,12.5,mk('6a6480')); look(a,22,35,31,'calm','violet'); a.stamp(30,43,"n..n .nn.",EP); a.E(32,23,8,5.5,R); return a
def rabbit():
    a=Art(); R=mk('e0b890')
    a.leaf(24,24,16,0,6,R,0,.6,False); a.leaf(24,22,17,4,3,PINK,0,.6,False); a.leaf(40,24,52,6,6,R,3,.6,False); a.E(52,49,6,6,WHITE); a.E(33,49,15,12,R); a.E(33,51,9,8,WHITE,0,.05,False); feet(a,22,44,R,59,8); a.E(32,31,14,12,R); look(a,21,35,25,'cute','red'); a.E(32,36,2,1.5,PINK); a.stamp(29,39,"kwwk .ww.",EP); return a
def cactus():
    a=Art(); R=mk('48a060'); a.poly([(17,50),(47,50),(43,62),(21,62)],mk('d07848')); a.E(32,50,17,3.4,mk('e89860')); tube(a,((12,22,4.5),(12,34,5),(24,37,4.5)),R); tube(a,((53,28,4.5),(53,40,5),(40,42,4.5)),R); a.E(32,31,12.5,21,R); flower(a,32,9,6,PINK); look(a,22,34,25,'joy','green'); a.stamp(29,37,"m..m .mm.",EP)
    a.dots([(x,y) for x,y in ((25,18),(38,17),(31,20),(24,42),(39,43),(32,45),(12,28),(53,34))],WHITE[0]); return a
def bug():
    a=Art(); R=mk('90c840')
    for i,(x,y) in enumerate(((55,54),(46,51),(37,54),(28,51))): a.E(x,60,2,2.6,ORANGE); a.E(x,y,8,8,R if i%2 else mk('e8d048'))
    a.E(17,59,2,2.6,ORANGE); a.E(18,40,15.5,16,R); legs(a,BLACK,((12,26),(7,14)),((22,25),(26,13)),w=1.1); a.E(7,13,2.8,2.8,CRIM); a.E(26,12,2.8,2.8,CRIM); look(a,8,21,34,'cute','red'); a.stamp(15,48,"m..m .mm.",EP); return a
def stump():
    a=Art(); R=WOOD; legs(a,R,((14,56),(6,61)),((50,56),(58,61)),((26,58),(24,62)),((39,58),(41,62)),w=3); legs(a,R,((46,20),(54,10),(60,8)),((54,11),(53,3)),((17,22),(9,14)),w=2.2); a.leaf(58,9,63,1,3,LEAF); a.leaf(9,15,1,8,4,LEAF); a.leaf(53,5,46,0,3,LEAF)
    a.poly([(14,58),(16,22),(48,22),(50,58)],R); a.E(32,22,16.5,7,CREAM); a.E(32,22,10,4,mk('d0a870')); a.E(32,22,4,1.6,CREAM); a.E(23,37,5,6,BLACK); a.E(41,37,5,6,BLACK); a.E(23,37,2.2,3,GOLD); a.E(41,37,2.2,3,GOLD); a.E(32,49,7,4,BLACK); return a
def flytrap():
    a=Art(); R=mk('58b848'); a.leaf(32,60,4,52,6,LEAF,3); a.leaf(32,60,60,52,6,LEAF,-3); a.leaf(32,60,10,60,4,LEAF); tube(a,((32,60,3),(27,50,3),(32,40,3)),R)
    a.E(32,24,25,17,R,-8); a.poly([(6,27),(59,16),(56,33),(34,41),(12,37)],CRIM)
    for i in range(7): x=9+i*7.6; y=26-i*1.5; a.poly([(x-2,y),(x+3,y-1),(x+1,y+7)],WHITE); a.poly([(x+1,y+11),(x+5,y+10),(x+2,y+4)],WHITE) if 0<i<6 else None
    look(a,20,34,10,'fierce','gold'); return a
def pumpkin():
    a=Art(); R=ORANGE; a.leaf(34,18,54,8,6,LEAF); tube(a,((32,20,3),(31,12,3),(25,7,2.4)),mk('688038')); 
    for x,r in ((12,10),(52,10),(21,12),(43,12),(32,12)): a.E(x,40,r,20 if r>10 else 17,R)
    for d in (-1,1): a.poly([(32+d*17,40),(32+d*6,40),(32+d*12,29)],BLACK)
    a.poly([(14,46),(22,49),(26,46),(32,50),(38,46),(42,49),(50,46),(44,55),(38,53),(32,57),(26,53),(20,55)],BLACK); a.dots([(20,37),(21,37),(43,37),(44,37)],GOLD[1]); return a
def radish():
    a=Art(); R=mk('e05080')
    for x,y,b in ((14,6,-2),(24,0,0),(40,0,0),(50,6,2)): a.leaf(32,24,x,y,5.5,LEAF,b)
    a.poly([(24,52),(40,52),(33,63)],WHITE); a.E(32,38,18,17,R); a.E(32,50,11,7,WHITE,0,0,False); a.E(12,42,4.5,3,R,-20); a.E(52,42,4.5,3,R,20); look(a,21,35,31,'cute','green'); mouth(a,'open',30,43); return a
def pineapple():
    a=Art(); R=mk('f0b830')
    for x,y in ((10,12),(18,3),(32,0),(46,3),(54,12)): a.leaf(32,26,x,y,5,GREEN)
    feet(a,24,40,BROWN,60); a.E(32,42,15.5,18.5,R); a.dots([(x,y) for x in range(16,48) for y in range(24,60) if (x+y)%7==0 or (x-y)%7==0 if (x,y) in a.p and a.p[x,y]!=R[5]],R[3]); a.E(32,39,12,7.5,CREAM,0,0,False); look(a,22,35,34,'fierce','brown'); a.stamp(29,43,"kkkkk",EP); return a
def candle():
    a=Art(); R=CREAM; a.E(32,58,20,5,GOLD); a.poly([(19,58),(19,32),(45,32),(45,58)],R); a.E(32,32,13,4,R); a.E(20,39,3.5,7,R); a.E(43,37,3.2,6,R); a.E(37,34,3,4,R)
    a.poly([(20,24),(24,12),(29,15),(33,1),(39,13),(44,10),(44,24),(32,32)],FIRE); a.poly([(26,24),(30,14),(35,10),(38,24),(32,29)],GOLD); look(a,22,34,42,'cute','red'); mouth(a,'smile',30,53); return a
def ember():
    a=Art(); R=mk('504858'); a.poly([(16,26),(20,6),(28,16),(33,2),(40,15),(48,7),(48,26)],FIRE); a.poly([(22,26),(26,14),(33,10),(41,17),(43,26)],GOLD)
    legs(a,R,((14,44),(5,38)),((50,44),(59,38)),((24,56),(23,61)),((41,56),(42,61)),w=3); a.poly([(12,32),(24,22),(42,22),(53,33),(50,52),(34,58),(15,52)],R)
    for q in (((17,34),(22,38),(20,43)),((47,34),(43,40),(47,46)),((28,54),(33,50),(38,54))): legs(a,FIRE,q,w=.9)
    look(a,22,34,31,'fierce','red'); a.stamp(27,43,"oooooooo .o.oo.o.",EP); return a
def lantern():
    a=Art(); tube(a,((22,14,1.6),(26,5,1.6),(38,5,1.6),(42,14,1.6)),BLACK); a.poly([(16,20),(22,12),(42,12),(48,20)],BLACK); a.E(32,37,20,19,CRIM); a.E(32,37,13,18,mk('f06848')); a.E(32,38,8,12,GOLD,0,.1,False); a.poly([(18,52),(46,52),(42,58),(22,58)],BLACK); legs(a,GOLD,((26,58),(26,62)),((32,58),(32,63)),((38,58),(38,62)),w=1.1); look(a,18,38,30,'slit','red'); a.stamp(27,42,"kkkkkkkk .kwkwkk. ..kkkk..",EP); return a
def bull():
    a=Art(); R=mk('a84038')
    for d in (-1,1): tube(a,((32+d*13,20,4),(32+d*25,20,3.4),(32+d*28,9,2)),CREAM); a.E(32+d*19,28,6,3.4,R,d*16); a.poly([(32+d*22,60),(32+d*22,40),(32+d*10,40),(32+d*12,60)],R); a.E(32+d*17,60,6,3,BLACK)
    a.E(32,45,19,12,R); a.E(32,29,15,15,R); a.E(32,38,11,7.5,PINK); a.dots([(28,37),(28,38),(36,37),(36,38)],K); tube(a,((28,42,1.2),(32,46,1.2),(36,42,1.2)),GOLD); a.poly([(26,16),(32,4),(38,16)],FIRE); look(a,20,35,24,'fierce','gold'); return a
def pepper():
    a=Art(); R=CRIM; a.leaf(38,14,54,8,4.5,LEAF); a.leaf(38,14,24,6,4.5,LEAF); tube(a,((39,16,2.4),(41,8,2.2),(47,3,1.8)),GREEN); tube(a,((38,24,13),(36,36,13),(29,48,9),(18,56,5),(8,57,2)),R); legs(a,R,((50,32),(58,26)),((24,32),(15,28)),((34,54),(37,61)),w=2.4); look(a,28,41,22,'fierce','gold'); a.stamp(33,34,MOUTH['fang'],EP); return a
def lizard():
    a=Art(); R=mk('f07030'); tube(a,((44,50,6),(56,52,4.6),(60,40,3.4),(54,32,2.4)),R); a.poly([(48,34),(50,20),(55,26),(60,18),(61,34)],FIRE); a.poly([(52,34),(55,26),(58,34)],GOLD)
    for x in (16,28,42): a.leaf(x,46,x-6,61,3.6,R,0,.4,False)
    a.E(32,46,19,9.5,R); a.E(17,37,15,11,R); a.E(15,42,11,5,GOLD,0,.05,False); spikes(a,GOLD,(24,28,29,19),(31,37,37,28),(40,38,46,31),w=4); look(a,8,21,30,'cute','red'); a.stamp(12,43,"m...m .mmm.",EP); return a
def volcano():
    a=Art(); R=mk('786068'); a.E(20,12,8,6,GREY); a.E(33,7,9,6.5,GREY); a.E(45,12,8,6,GREY); feet(a,16,48,R,60,8); a.poly([(4,60),(22,20),(42,20),(60,60)],R); a.E(32,20,11,4,FIRE); a.poly([(24,20),(22,36),(27,30),(30,44),(34,28),(38,38),(42,20)],FIRE); a.poly([(28,20),(30,34),(35,20)],GOLD); look(a,18,39,40,'fierce','gold'); a.stamp(27,51,"kkkkkkkkk .kookook. ..kkkkk..",EP); return a
def firebird():
    a=Art(); R=FIRE
    for x,y in ((52,30),(58,40),(57,51)): a.leaf(40,48,x,y,5,GOLD)
    legs(a,GOLD,((27,54),(26,62)),((35,54),(36,62)),w=1.5); a.E(31,44,14,13,R); a.leaf(36,38,50,60,8,CRIM,3); a.E(23,26,12,11,R); a.poly([(20,17),(16,3),(24,10),(28,0),(32,18)],GOLD); a.poly([(11,24),(1,30),(12,32)],GOLD); look(a,16,27,20,'fierce','red'); return a
def puffer():
    a=Art(); R=mk('f0c848')
    for i in range(16): t=i*math.pi/8; a.poly([(32+19*math.cos(t-.12),35+19*math.sin(t-.12)),(32+29*math.cos(t),35+28*math.sin(t)),(32+19*math.cos(t+.12),35+19*math.sin(t+.12))],CREAM)
    a.E(32,35,22,21,R); a.E(32,44,16,11,WHITE,0,.05,False); a.leaf(12,36,0,28,5,ORANGE); a.leaf(52,36,63,28,5,ORANGE); look(a,18,38,27,'cute','blue'); a.E(32,41,5,3.4,PINK); a.E(32,41,2.6,1.4,BLACK); return a
def jelly():
    a=Art(); R=mk('b088f0')
    for i,x in enumerate((14,22,32,42,50)): tube(a,((x,32,2.4),(x+(-4 if i%2 else 4),42,2.2),(x+(3 if i%2 else -3),52,2),(x,61,1.4)),PINK if i%2 else R)
    a.E(32,26,25,23,R,0,0,True,lambda x,y:y<34+2*math.sin(x/2.4)); a.E(22,13,5,3.4,WHITE,-24,.2,False); look(a,21,36,21,'cute','violet'); a.stamp(30,31,"m..m .mm.",EP); return a
def octopus():
    a=Art(); R=mk('f07080')
    for d in (-1,1):
        tube(a,((32+d*8,42,5),(32+d*20,48,4.4),(32+d*28,42,3),(32+d*28,34,2)),R); tube(a,((32+d*8,46,5),(32+d*17,57,4),(32+d*27,59,2.4)),R); tube(a,((32+d*4,48,4.6),(32+d*7,60,3)),R)
    a.E(32,24,19,21,R); a.E(42,10,3,2,WHITE,30,.2,False); look(a,20,36,24,'cute','blue'); a.E(32,38,4,3.4,CRIM); a.E(32,38,1.8,1.6,BLACK); return a
def seahorse():
    a=Art(); R=mk('40b8c8'); tube(a,((30,22,8),(38,34,9),(35,46,7),(27,54,4.6),(18,54,3.4),(17,47,2.6),(22,46,2)),R,bands=GOLD); a.leaf(43,36,59,28,8,GOLD); a.E(29,18,12,11,R); tube(a,((20,21,4),(8,25,3.2),(4,25,3.6)),R); spikes(a,GOLD,(24,10,20,1),(31,8,31,0),(38,12,43,4),w=4); a.E(27,17,5,5,WHITE); a.E(26,17,2.8,3,BLACK); a.dots([(25,16),(26,16)],W); return a
def turtle():
    a=Art(); R=mk('70c070'); S=mk('3878a8'); feet(a,14,48,R,58,7); a.E(60,53,4,2.4,R); a.E(36,42,25,19,S,0,0,True,lambda x,y:y<54); a.E(36,54,25,4,CREAM)
    for x,y in ((36,34),(24,42),(48,42),(36,47)): a.poly([(x-6,y),(x-3,y-5),(x+3,y-5),(x+6,y),(x+3,y+5),(x-3,y+5)],mk('68b0d0'))
    a.E(12,36,11.5,11,R); look(a,5,15,30,'calm','green'); a.stamp(8,41,"k...k .kkk.",EP); return a
def whale():
    a=Art(); R=mk('4878d0'); tube(a,((25,20,1.6),(24,8,1.6),(17,5,1.6)),ICE); tube(a,((25,20,1.6),(27,8,1.6),(34,5,1.6)),ICE); a.leaf(50,40,63,20,6,R,2); a.leaf(50,40,48,18,6,R,-2); a.E(29,42,27,19,R); a.E(27,51,22,9,WHITE,0,.05,False); a.dots([(x,y) for x in range(8,46,5) for y in range(50,58) if (x,y) in a.p],WHITE[3]); a.leaf(40,50,53,61,5,R); look(a,8,28,36,'cute','blue'); a.stamp(17,46,"m....m .mmmm.",EP); return a
def frog():
    a=Art(); R=mk('58c058')
    for d in (-1,1): a.E(32+d*20,52,9,9,R); a.E(32+d*22,60,8,2.8,GOLD); a.E(32+d*8,60,5,2.6,GOLD); a.E(32+d*13,18,9,9,R); a.E(32+d*13,18,6,6,WHITE); a.E(32+d*13,19,3.2,3.6,BLACK)
    a.E(32,46,18,15,R); a.E(32,33,23,14,R); a.E(32,49,12,10,CREAM,0,.05,False); tube(a,((14,35,1),(24,40,1),(40,40,1),(50,35,1)),mk('287038')); a.E(14,38,3,2,PINK,0,0,False); a.E(50,38,3,2,PINK,0,0,False); return a
def mole():
    a=Art(); R=mk('786078'); a.E(32,60,29,4,BROWN); a.E(32,41,17,21,R)
    for d in (-1,1): a.E(32+d*20,45,8,6.5,PINK,d*30); [a.poly([(32+d*(20+k*4)-1.5,41),(32+d*(20+k*4)+1.5,41),(32+d*(22+k*5),32)],CREAM) for k in (-1,0,1)]
    a.E(32,34,10,7,mk('c0a0a0')); a.E(32,30,5,4,PINK); a.E(23,24,6.5,6,BLACK); a.E(41,24,6.5,6,BLACK); a.E(23,24,4,3.6,ICE); a.E(41,24,4,3.6,ICE); tube(a,((29,23,1),(35,23,1)),BLACK); a.stamp(29,38,"wkw wkw",EP); return a
def worm():
    a=Art(); R=mk('e09880'); a.E(14,59,13,4,BROWN); a.E(48,60,14,3.6,BROWN); tube(a,((13,57,7),(14,42,7.5),(24,34,8),(36,40,8),(46,46,8),(52,34,8.5),(48,20,10)),R,bands=mk('b86858')); a.E(47,19,13,13,R); a.E(47,23,8,6.5,BLACK)
    for x in (41,45,49,53): a.poly([(x-1.6,17),(x+1.8,17),(x,22)],WHITE); a.poly([(x-1.6,29),(x+1.8,29),(x,24)],WHITE)
    a.dots([(x,y) for x in (39,40,54,55) for y in (12,13,14)],K); return a
def scorpion():
    a=Art(); R=mk('c08838')
    tube(a,((40,46,6),(54,42,5),(58,28,4.4),(50,16,4),(38,13,3.4)),R,bands=mk('805020')); a.poly([(38,8),(26,16),(38,18)],CRIM)
    for i in range(3): legs(a,R,((22+i*8,50),(18+i*10,61)),w=1.6)
    a.E(30,49,18,9.5,R); tube(a,((18,46,2.6),(8,42,2.6),(9,34,2.6)),R); a.E(9,29,6.5,7.5,R); a.poly([(7,20),(12,20),(9,31)],K and BLACK); look(a,17,29,42,'fierce','red'); a.stamp(24,52,MOUTH['fang'],EP); return a
def totem():
    a=Art(); R=mk('b08850'); a.poly([(17,62),(17,42),(47,42),(47,62)],mk('88a058')); a.poly([(14,42),(14,22),(50,22),(50,42)],R); a.poly([(18,22),(18,5),(46,5),(46,22)],mk('c86048')); a.leaf(16,14,2,8,5,GOLD); a.leaf(48,14,62,8,5,GOLD); a.leaf(16,33,3,38,5,GREEN); a.leaf(48,33,61,38,5,GREEN)
    a.dots([(x,y) for x in (24,25,26,38,39,40) for y in (11,12,13)],K); a.stamp(28,16,"kwkwkwk",EP); a.E(24,30,4,4,WHITE); a.E(40,30,4,4,WHITE); a.dots([(24,30),(25,30),(40,30),(39,30),(24,31),(40,31)],K); a.stamp(26,36,"kkkkkkkkkkkk kwkwkwkwkwkk",EP); a.stamp(22,49,"kkkk k..k",EP); a.stamp(38,49,"kkkk k..k",EP); a.stamp(28,56,"k.k.k.k .k.k.k.",EP); return a
def mammoth():
    a=Art(); R=mk('8c5838')
    for x in (16,27,40,51): a.poly([(x-5,46),(x+5,46),(x+5,61),(x-5,61)],R); a.E(x,60,5,2.4,CREAM)
    a.E(36,36,25,18,R); a.E(22,25,17,16,R); a.E(22,11,10,6,mk('b07850')); a.E(36,27,8,10,mk('a87048')); tube(a,((12,30,5.4),(9,42,4.6),(7,52,3.8),(13,57,3)),R); tube(a,((19,37,3),(18,48,2.8),(27,52,1.8)),CREAM); look(a,10,23,20,'fierce','brown'); return a
def rhino():
    a=Art(); R=mk('6c7838'); 
    for d in (-1,1): legs(a,BLACK,((32+d*14,36),(32+d*26,32),(32+d*28,26)),((32+d*16,46),(32+d*28,48),(32+d*29,54)),((32+d*12,54),(32+d*20,61)),w=1.9)
    a.E(32,45,18,17,R); a.dots([(32,y) for y in range(32,61)]+[(31,y) for y in range(32,61)],R[4]); a.E(24,42,3.4,3.4,GOLD); a.E(41,50,3.8,3.8,GOLD); a.E(24,54,2.8,2.8,GOLD); a.E(41,39,2.8,2.8,GOLD); a.E(32,27,12.5,9,BLACK); tube(a,((32,22,4),(32,11,3.2),(26,3,2)),BLACK); tube(a,((32,12,2.4),(39,5,1.8)),BLACK); a.E(25,27,3,3,GOLD); a.E(39,27,3,3,GOLD); a.dots([(25,27),(39,27)],K); return a
def pot():
    a=Art(); R=mk('d08050'); a.E(32,59,12,3.4,R); a.E(32,40,22,20,R); a.poly([(22,24),(20,12),(44,12),(42,24)],R); a.E(32,12,14,4.4,mk('e8a070')); a.E(32,12,9.5,2.4,BLACK); a.dots([(28,12),(29,12),(35,12),(36,12)],GOLD[0])
    for d in (-1,1): tube(a,((32+d*12,16,2),(32+d*25,18,2.2),(32+d*22,32,2)),R)
    a.dots([(x,30+(x//3%2)*2) for x in range(13,52) if (x,32) in a.p]+[(x,54) for x in range(20,45)],mk('285080')[3]); a.E(24,40,4.6,5.6,BLACK); a.E(41,40,4.6,5.6,BLACK); a.dots([(23,38),(24,38),(40,38),(41,38)],GOLD[1]); a.poly([(24,48),(41,48),(32,53)],BLACK); return a
def spider():
    a=Art(); R=mk('504070')
    for d in (-1,1): legs(a,R,((32+d*10,38),(32+d*20,20),(32+d*28,32)),((32+d*12,42),(32+d*24,32),(32+d*30,48)),((32+d*12,46),(32+d*23,44),(32+d*27,61)),((32+d*8,50),(32+d*15,52),(32+d*16,62)),w=1.8)
    a.E(32,24,15,13,R); a.poly([(27,17),(37,17),(33,24),(37,31),(27,31),(31,24)],CRIM); a.E(32,45,14,11.5,R); look(a,21,35,40,'fierce','red'); [a.E(x,y,1.7,1.7,CRIM) for x,y in ((26,37),(38,37))]; a.stamp(28,51,"w....w kw..wk",EP); return a
def cyclops():
    a=Art(); R=mk('7848a0'); legs(a,R,((22,52),(20,61)),((42,52),(44,61)),((14,40),(5,47)),((50,40),(59,47)),w=3.4); a.poly([(17,20),(13,5),(26,14)],CREAM); a.poly([(47,20),(51,5),(38,14)],CREAM); a.E(32,34,22,22,R); a.E(32,30,12.5,12,WHITE); a.E(32,31,7,7.5,mk('c03050')); a.E(32,31,3.6,5,BLACK); a.dots([(28,26),(29,26),(28,27),(29,27)],W); a.stamp(24,47,"kkkkkkkkkkkkkkkk .kwkkwkkkwkkwkk. ..kkkkkkkkkkkk..",EP); return a
def crow():
    a=Art(); R=mk('3c3c58'); legs(a,GOLD,((27,54),(26,62)),((37,54),(38,62)),w=1.5); a.leaf(42,48,62,58,7,R); a.E(32,42,16,16,R); a.leaf(20,34,8,56,7.5,R,-3); a.leaf(44,34,56,54,7.5,R,3); a.E(30,22,15,13.5,R); a.poly([(18,20),(1,28),(18,31)],GOLD); a.poly([(30,10),(28,1),(35,6),(41,1),(39,12)],R); a.E(29,21,5,5,WHITE); a.E(28,21,2.6,2.8,CRIM); a.E(40,40,0.1,0.1,R) if False else None; gem(a,32,40,CRIM,4.5); return a
def skull():
    a=Art(); R=mk('e8e0d0'); a.poly([(18,40),(46,40),(43,58),(21,58)],R); a.E(32,28,24,22,R); a.E(22,30,7,7.5,BLACK); a.E(42,30,7,7.5,BLACK); a.E(22,31,3,3.4,VIOLET); a.E(42,31,3,3.4,VIOLET); a.poly([(29,42),(35,42),(32,36)],BLACK); a.dots([(x,y) for x in (25,29,34,38) for y in range(48,58)],K); a.dots([(x,47) for x in range(21,43)],K); a.dots([(36,8),(37,9),(36,10),(38,11),(39,12),(38,13)],R[4])
    a.poly([(10,18),(4,2),(20,10)],VIOLET); a.poly([(54,18),(60,2),(44,10)],VIOLET); return a
def imp():
    a=Art(); R=mk('b03858'); pair(lambda s:batwing(a,s,34,14,.85,R,VIOLET),32); tube(a,((38,54,2),(50,58,1.8),(56,50,1.6)),R); a.poly([(51,50),(61,50),(57,42)],R); legs(a,R,((27,50),(26,60)),((37,50),(38,60)),((22,42),(16,48)),((42,42),(48,48)),w=2.6); a.E(32,45,10,10,R); a.poly([(18,16),(14,2),(27,11)],BLACK); a.poly([(46,16),(50,2),(37,11)],BLACK); a.leaf(20,24,6,18,4.6,R); a.leaf(44,24,58,18,4.6,R); a.E(32,23,15,13,R); look(a,21,35,18,'slit','gold'); a.stamp(27,29,"kkkkkkkkk .wkkkkkw. ..kkkkk..",EP); return a
def reaper():
    a=Art(); R=mk('484868'); a.poly([(50,10),(54,10),(57,62),(53,62)],WOOD); a.leaf(53,12,28,5,5,GREY,-4,.4,False); a.poly([(10,62),(18,28),(30,12),(42,28),(50,62),(42,57),(36,62),(30,57),(22,62),(16,57)],R); a.E(30,29,12,14,R); a.E(30,31,8.5,10,BLACK); a.E(26,30,2.2,2.6,CRIM); a.E(34,30,2.2,2.6,CRIM); a.E(49,42,5,4,R); a.E(52,42,2.6,2.6,CREAM); return a
def star():
    a=Art(); P=[]
    for i in range(10): t=-math.pi/2+i*math.pi/5; r=30 if i%2==0 else 15; P.append((32+r*math.cos(t),33+r*math.sin(t)))
    a.poly(P,GOLD,.1); look(a,21,35,27,'joy','gold'); a.stamp(29,37,"mmmmm .nnn.",EP); a.E(20,36,2.6,1.6,PINK,0,0,False); a.E(44,36,2.6,1.6,PINK,0,0,False); return a
def cloud():
    a=Art(); R=mk('e8f0ff'); a.poly([(26,44),(18,56),(25,55),(20,63),(35,52),(29,52),(34,44)],GOLD); a.poly([(44,44),(39,53),(44,52),(41,59),(52,50),(47,50),(50,44)],GOLD)
    for x,y,r in ((13,36,11),(52,36,10),(24,26,14),(42,25,13),(32,37,14),(22,40,9),(43,40,9)): a.E(x,y,r,r*.92,R)
    look(a,21,36,28,'cute','blue'); a.stamp(30,40,"m..m .mm.",EP); return a
def moon():
    a=Art(); R=mk('f8e8a0'); a.E(30,32,27,28,R,0,0,True,lambda x,y:(x-46)**2+(y-26)**2>410); a.E(12,42,3,3,R); a.E(20,52,3.4,3,R); a.E(12,26,2.2,2.2,R); look(a,10,20,30,'calm','gold') ; a.stamp(17,40,"m..m .mm.",EP); a.poly([(50,18),(52,24),(58,26),(52,28),(50,34),(48,28),(42,26),(48,24)],GOLD); a.poly([(36,2),(38,8),(44,10),(38,12)],BLUE); tube(a,((50,34,.9),(50,42,.9)),GOLD); return a
def swan():
    a=Art(); R=WHITE; a.leaf(48,46,63,34,6,R,2); a.E(36,50,23,11.5,R); a.leaf(26,48,58,30,11,R,-3); a.leaf(28,52,58,40,8,ICE,-3); tube(a,((18,50,6),(12,38,5),(18,26,4.6),(20,17,5)),R); a.E(18,14,9,8,R); a.poly([(11,12),(1,17),(11,20)],ORANGE); a.dots([(15,12),(16,12),(15,13),(16,13),(15,14)],K); crown(a,20,6,5); return a
def crystal():
    a=Art(); R=mk('a0d8f8'); a.poly([(6,60),(4,38),(12,30),(20,42),(18,60)],mk('d0a0f0')); a.poly([(46,60),(44,40),(53,26),(60,38),(58,60)],mk('f0a8d0')); a.poly([(18,61),(14,22),(32,2),(50,22),(46,61)],R); a.poly([(32,2),(50,22),(46,61),(34,61),(36,24)],mk('78b8e8')); a.poly([(14,22),(32,2),(36,24)],WHITE); look(a,21,35,31,'cute','violet'); a.stamp(30,43,"m..m .mm.",EP); return a
def snowman():
    a=Art(); R=WHITE; legs(a,WOOD,((17,42),(5,33),(3,27)),((6,34),(0,36)),((47,42),(59,33),(61,27)),w=1.3); a.E(32,48,20,14.5,R); a.E(32,25,14.5,13,R); a.poly([(20,14),(22,1),(42,1),(44,14)],BLACK); a.E(32,14,17,3.4,BLACK); a.dots([(x,11) for x in range(22,43)]+[(x,10) for x in range(22,43)],CRIM[2]); a.E(32,37,13,4,CRIM); a.leaf(40,37,46,52,4,CRIM); look(a,21,36,18,'cute','blue'); a.poly([(30,26),(30,31),(43,30)],ORANGE); a.E(31,46,2,2,BLACK); a.E(31,53,2,2,BLACK); return a
def unicorn():
    a=Art(); R=WHITE; tube(a,((50,44,4),(59,48,4),(60,58,3)),PINK); [a.poly([(x-3.6,46),(x+3.6,46),(x+3,61),(x-3,61)],R) for x in (22,31,42,49)]; [a.E(x,60,3.8,2.2,GOLD) for x in (22,31,42,49)]; a.E(36,43,18,10.5,R); tube(a,((28,42,8),(22,28,7)),R); a.E(18,22,12.5,10.5,R); a.E(10,27,7.5,6,PEARL); a.poly([(15,13),(12,-1),(21,11)],GOLD); a.leaf(25,14,28,4,3.6,R)
    for x,y,r,c in ((28,13,5,PINK),(33,21,5.5,VIOLET),(35,30,5.5,SKY),(36,38,5,PINK)): a.E(x,y,r,r,c)
    look(a,11,22,17,'cute','violet'); a.dots([(6,26),(6,27)],K); return a
def bee():
    a=Art(); R=GOLD; a.leaf(28,26,8,6,10,ICE,0,.62,False); a.leaf(38,26,56,6,10,ICE,0,.62,False); a.poly([(52,40),(63,45),(52,50)],BLACK); a.E(34,43,21,15.5,R)
    for x in (34,44): a.E(x,43,3.4,14.5 if x==34 else 12.6,BLACK,0,0,False)
    a.E(18,40,14,13,R); legs(a,BLACK,((13,28),(8,19)),((21,27),(23,17)),((26,56),(25,62)),((38,57),(38,62)),w=1.3); a.E(8,18,2.4,2.4,BLACK); a.E(23,16,2.4,2.4,BLACK); look(a,8,20,34,'cute','brown'); a.stamp(15,47,"m..m .mm.",EP); return a
def chest():
    a=Art(); R=mk('a05c30'); a.poly([(6,28),(10,10),(54,10),(58,28)],R); a.poly([(6,28),(58,28),(56,38),(8,38)],BLACK); a.poly([(7,38),(57,38),(55,61),(9,61)],R)
    for x in (13,21,29,37,45): a.poly([(x-3,28),(x+4,28),(x,34)],WHITE); a.poly([(x,39),(x+7,39),(x+3.5,33)],WHITE)
    for x in (12,47): a.poly([(x,40),(x+5,40),(x+5,60),(x,60)],GOLD); a.poly([(x,12),(x+5,12),(x+5,27),(x,27)],GOLD)
    a.E(32,48,5.5,5.5,GOLD); a.dots([(32,47),(32,48),(32,49),(31,47),(33,47)],K); a.leaf(30,38,20,52,5,PINK,-3) ; a.E(24,20,4,4,GOLD); a.E(40,20,4,4,GOLD); a.dots([(24,20),(40,20),(24,21),(40,21)],K); return a
def scarab():
    a=Art(); R=mk('20a090')
    for d in (-1,1): a.leaf(32+d*8,34,32+d*31,14,8,GOLD,-d*2); a.leaf(32+d*10,40,32+d*30,30,6,BLUE,-d*2); legs(a,GOLD,((32+d*13,46),(32+d*24,50),(32+d*24,58)),((32+d*10,54),(32+d*15,62)),w=1.5)
    a.E(32,45,16,16,R); a.dots([(31,y) for y in range(33,61)]+[(32,y) for y in range(33,61)],R[4]); a.E(32,29,12,7.5,GOLD); a.E(32,19,8.5,7,R); a.E(32,7,6.5,6.5,CRIM); a.E(28,19,2,2,GOLD); a.E(36,19,2,2,GOLD); return a
def knight():
    a=Art(); R=mk('a8b0c8'); a.poly([(28,10),(24,0),(40,0),(50,10),(38,14)],CRIM); a.poly([(52,60),(52,22),(56,14),(60,22),(60,60)],WHITE); a.poly([(48,46),(63,46),(63,50),(48,50)],GOLD); feet(a,24,42,R,59,7); a.E(33,46,15,12,R); a.E(32,25,17,17,R); a.poly([(16,22),(48,22),(48,31),(16,31)],BLACK); a.E(25,26,2.6,2.6,GOLD); a.E(39,26,2.6,2.6,GOLD); a.dots([(x,y) for x in (27,32,37) for y in range(34,40)],K); a.poly([(3,34),(23,34),(22,48),(13,58),(4,48)],BLUE); gem(a,13,45,GOLD,5); return a
def pharaoh():
    a=Art(); R=GOLD; a.poly([(16,6),(48,6),(58,44),(46,50),(18,50),(6,44)],R); [a.poly([(x0,y),(x0+9,y),(x0+9,y+3),(x0,y+3)],DEEP) for y in range(16,46,7) for x0 in (9,46)]; a.E(32,53,16,9,CREAM); a.E(32,28,15,17,mk('d8a070')); a.poly([(17,18),(47,18),(45,11),(19,11)],DEEP); tube(a,((32,14,2),(32,5,2.4),(36,2,1.8)),GREEN); look(a,20,35,24,'slit','blue'); a.stamp(29,37,"mmmmm .mmm.",EP); a.poly([(29,45),(35,45),(34,57),(30,57)],DEEP); [a.dots([(x,51),(x,52),(x,55)],CRIM[2]) for x in range(20,45,4) if not 28<x<36]; return a
def lamp():
    a=Art(); V=mk('58b0e8'); tube(a,((14,46,1.6),(10,34,3),(18,28,5)),V); a.E(29,17,17,15.5,V); a.E(12,22,5,4,V); a.E(47,22,5,4,V); a.poly([(20,6),(29,0),(39,6)],GOLD); a.E(29,7,11,3,GOLD); look(a,20,32,14,'fierce','gold'); a.stamp(26,25,"mmmmmm .nnnn.",EP); tube(a,((48,42,1.8),(61,42,1.8),(58,53,1.8),(48,53,1.8)),GOLD); a.poly([(20,46),(4,42),(3,46),(18,56)],GOLD); a.E(34,49,18,9,GOLD); a.E(34,60,12,2.8,GOLD); a.E(34,41,7,2.6,GOLD); gem(a,34,49,CRIM,4.5); return a
def lion():
    a=Art(); R=mk('f0c060'); tube(a,((46,54,2),(57,52,1.8),(58,42,1.8)),R); a.E(58,39,4.4,4.4,CRIM); a.E(33,50,14,10,R); feet(a,22,44,R,59,6)
    for i in range(12): t=i*math.pi/6; a.leaf(31+9*math.cos(t),27+9*math.sin(t),31+28*math.cos(t),27+24*math.sin(t),6.5,CRIM if i%2 else ORANGE,0,.5,False)
    a.E(31,28,15.5,14,R); a.E(31,34,7,5,CREAM); a.E(31,31,2.6,2,BLACK); look(a,19,35,22,'fierce','gold'); a.stamp(28,35,"k..k..k .kk.kk.",EP); crown(a,31,10,8); return a
def of(f,e): return lambda: f(ELEM[e],BELLY[e],e)
KINDS=[                                                          # rows are album pages, columns normal leaf fire water earth dark light royal
 (snail,of(shroom,1),candle,puffer,mole,spider,star,bee),
 (of(blob,0),cactus,ember,jelly,worm,cyclops,cloud,chest),
 (mouse,bug,lantern,octopus,scorpion,of(wing,5),moon,scarab),
 (owl,stump,bull,of(claw,3),totem,crow,swan,knight),
 (hedgehog,flytrap,pepper,seahorse,of(lith,4),skull,crystal,pharaoh),
 (bear,pumpkin,lizard,turtle,mammoth,imp,of(moth,6),lamp),
 (sheep,radish,volcano,whale,rhino,of(wisp,5),snowman,lion),
 (rabbit,pineapple,firebird,frog,pot,reaper,unicorn,of(coil,7))]
def body(b,e): return KINDS[b][e]()
def top(a):                                                      # where an ornament sits
    q=[(x,y) for x,y in a.p if 20<=x<44 and y>=0]; y0=min(y for _,y in q); xs=[x for x,y in q if y<y0+3]; return round(sum(xs)/len(xs)),max(8,y0+2)
def orn(k):                                                     # 32x20 tile, its base at (16,18)
    a=Art()
    if k=='leaf': a.leaf(16,18,6,6,4,LEAF); a.leaf(16,18,27,5,4.4,LEAF)
    elif k=='flower': flower(a,16,11,6,PINK)
    elif k=='horns': a.leaf(10,18,3,2,3.4,CREAM,3,.3,False); a.leaf(22,18,29,2,3.4,CREAM,-3,.3,False)
    elif k=='bolt': a.poly([(18,0),(9,11),(15,11),(11,19),(23,7),(17,7),(22,0)],GOLD,.1)
    elif k=='spikes': spikes(a,CRIM,(6,18,2,7),(11,18,9,3),(16,18,16,0),(21,18,23,3),(26,18,30,7),w=3)
    elif k=='gem': gem(a,16,10,AQUA,5.5)
    elif k=='halo': a.E(16,10,13,5,GOLD); [a.p.pop((x,y),None) for x in range(32) for y in range(20) if ((x+.5-16)/9)**2+((y+.5-10)/2.4)**2<1]
    elif k=='crown': crown(a,16,12,11)
    return a
ORNS=('leaf','flower','horns','bolt','spikes','gem','halo','crown')
