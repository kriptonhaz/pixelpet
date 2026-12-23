"""Buttons, food, medicine and small signs, drawn like the pets. Each drawing is 24 x 24
and serves both the button and the thing held up next to the pet."""
import math
from liar import *
GREY=mk('a0a8c0'); STEEL=mk('687090'); COAL=mk('403c60'); CRUST=mk('d89048'); BREAD=mk('f8dca0'); MEAT=mk('885038'); SNOW=mk('f0f4ff'); STORM=mk('7c84a8'); APPLE=mk('e83c48'); YEL=mk('ffd040'); CYAN=mk('58b8f8'); TEA=mk('d09860'); HOT=mk('f86030'); LIME=mk('60c858')
WH=(255,255,255)
from art import star
def blob(a,balls,r,clip=None,flat=0):                           # several balls as one shape, no seams
    def z(b,x,y): return 1-((x-b[0])/b[2])**2-((y-b[1])/b[3])**2
    def top(x,y): return max(balls,key=lambda b:z(b,x,y))
    def n(x,y): b=top(x,y); k=z(b,x,y); return (x-b[0])/b[2],(y-b[1])/b[3],math.sqrt(max(0,k))
    return a.part(lambda x,y:z(top(x,y),x,y)>=0 and (clip is None or clip(x,y)),n,r,flat)
def bar(a,x0,y0,x1,y1,w,r,flat=.1):
    d=math.hypot(x1-x0,y1-y0); u,v=(x1-x0)/d,(y1-y0)/d
    def m(x,y): t=(x-x0)*u+(y-y0)*v; return 0<=t<=d and abs((y-y0)*u-(x-x0)*v)<=w
    def n(x,y): k=max(-1,min(1,((y-y0)*u-(x-x0)*v)/w))*.8; return -v*k,u*k,math.sqrt(1-k*k)
    return a.part(m,n,r,flat)
def box(a,x0,y0,x1,y1,r,flat=.1): return a.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],r,flat)
def fill(a,x0,y0,x1,y1,c): a.dots([(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)],c)
def heart_(a,x,y,k,r):
    q=[(x+16*math.sin(t)**3*k,y-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*k) for t in (i*math.pi/20 for i in range(40))]
    a.poly(q,r,.1)
def ink(a,x,y,rows,c):                                          # letters with a dark rim
    p=[(x+i,y+j) for j,row in enumerate(rows.split()) for i,ch in enumerate(row) if ch!='.']
    a.dots([(i+u,j+v) for i,j in p for u in (-1,0,1) for v in (-1,0,1)],K); a.dots(p,c)
def sun(a,x,y,r,k,c,ray,n=8):
    for i in range(n):
        t=i*2*math.pi/n; a.leaf(x+math.cos(t)*(r-1),y+math.sin(t)*(r-1),x+math.cos(t)*k,y+math.sin(t)*k,2.3,ray,0,.4,False)
    a.E(x,y,r,r,c)
def cloud(a,x,y,k,r,clip=True): blob(a,[(x-5.5*k,y+1.5*k,4.6*k,4*k),(x,y-1.5*k,5.8*k,5.8*k),(x+5.8*k,y+1.2*k,4.8*k,4.3*k)],r,lambda u,v:v<y+4.6*k)
def bell(a,r,c): a.E(12,20,3,2.4,c); a.E(12,3,2,2,r); a.poly([(12,2.6),(16,4),(18.4,8),(19,14),(22,18.6),(2,18.6),(5,14),(5.6,8),(8,4)],r,.1)
def drops(a,pts):
    for x,y in pts: a.dots([(x,y),(x-1,y+1),(x-1,y+2)],CYAN[1]); a.dots([(x,y+1)],CYAN[2])

def apel(a): bar(a,12,7,13.5,1.5,1.1,BROWN); a.leaf(13,5,21,2,2.6,LIME,0,.5,False); blob(a,[(8.4,13.4,6.6,7),(15.6,13.4,6.6,7),(12,15.5,7.4,7.4)],APPLE); a.dots([(5,11),(6,10),(5,12),(6,11)],WH)
def pisang(a): tube(a,((19,3,1.3),(19.5,8,2.8),(16.5,14,3.9),(10.5,18,3.7),(3.5,18.5,1.5)),YEL); a.dots([(19,1),(19,2),(18,2),(2,18),(3,18)],BROWN[4]); a.dots([(16,10),(15,12),(13,14)],YEL[0])
def semangka(a):
    up=lambda x,y:y>5
    a.E(12,5,11.6,17,LEAF,0,0,True,up); a.E(12,5,9.6,14.4,CREAM,0,.3,False,up); a.E(12,5,8.6,12.8,APPLE,0,.15,False,up); a.dots([(7,8),(12,8),(16,8),(9,11),(14,11),(12,14)],K); a.dots([(7,7),(12,7),(16,7)],APPLE[4])
def nasi(a):
    blob(a,[(7,10,5,4.6),(12,7.5,6.4,6),(17,10,5,4.6)],SNOW,None,.1); a.dots([(9,6),(13,4),(15,8),(8,9),(12,8)],SNOW[2])
    box(a,8,20,16,23,APPLE); a.E(12,11.5,11.4,10,APPLE,0,0,True,lambda x,y:y>11.5); a.dots([(x+i,15) for x in (5,11,17) for i in (0,1)]+[(x+i,16) for x in (5,11,17) for i in (0,1)],CREAM[1])
def ikan(a): a.poly([(14,12),(20,4.4),(23.8,3.6),(22,12),(23.8,20.4),(20,19.6)],CYAN); a.leaf(8,8,15,3,3,BLUE,0,.5,False); a.E(10,12,9.4,6.6,CYAN); a.leaf(11,13,16,17,2,BLUE,0,.5,False); a.dots([(5,10),(5,11),(6,10),(6,11)],K); a.dots([(5,10)],WH); a.dots([(9,8),(9,9),(10,10),(10,12),(10,11),(9,13),(9,14)],CYAN[3])
def roti(a): a.poly([(3.4,11.5),(1.4,9),(1.4,5.5),(4.5,2.6),(19.5,2.6),(22.6,5.5),(22.6,9),(20.6,11.5),(20.6,22),(3.4,22)],CRUST,.1); a.part(lambda x,y:5.6<x<18.4 and 5<y<19.6 or 3.8<x<20.2 and 5<y<9,lambda x,y:((x-12)/14,(y-12)/14,.8),BREAD,.15,False); a.dots([(8,8),(13,11),(9,15),(15,14),(15,7)],BREAD[2])
def burger(a):
    a.E(12,17.5,10.4,5.2,CRUST,0,0,True,lambda x,y:y>17); bar(a,2,16.5,22,16.5,2,MEAT); a.poly([(2,13),(22,13),(18.5,17),(15,14.6),(9,14.6),(6,17)],YEL,.2); blob(a,[(x,12.4,2.6,2) for x in (3.6,7.8,12,16.2,20.4)],LIME)
    a.E(12,11.4,10.6,9,CRUST,0,.05,True,lambda x,y:y<11.4); a.dots([(8,5),(9,5),(13,4),(14,4),(17,7),(18,7),(12,8),(13,8),(6,9),(7,9)],CREAM[0])
def pizza(a): a.poly([(2.4,6),(21.6,6),(12,23.4)],YEL,.12); a.E(8.4,9.6,2.5,2.3,APPLE); a.E(15.6,10.4,2.5,2.3,APPLE); a.E(11.8,15.6,2.2,2.1,APPLE); a.dots([(12,8),(13,13),(9,13),(12,19)],LIME[2]); tube(a,((3,5.4,2.4),(12,3.8,2.6),(21,5.4,2.4)),CRUST)
def kentang(a):
    for x,t,u in ((5.4,4,4),(18.6,4,20),(9.6,1,9),(14.6,2,15.4),(12,3.6,12),(7.4,6,7),(16.8,6,17.4)): bar(a,x,14,u,t,1.6,YEL)
    a.poly([(3,9.6),(7.5,12),(12,12.8),(16.5,12),(21,9.6),(19,23),(5,23)],APPLE,.1); a.E(12,17.6,3.2,2.8,YEL,edge=False)
def air(a):
    a.poly([(4.4,2.6),(19.6,2.6),(17.4,22.6),(6.6,22.6)],ICE,.15); a.poly([(6.4,8.4),(17.6,8.4),(16.2,21),(7.8,21)],CYAN,.1); a.E(12,8.6,5.4,1.4,ICE,0,.3,False); a.dots([(8,12),(8,13),(8,14),(9,17)],WH); a.dots([(14,13),(13,17)],CYAN[0])
def susu(a): box(a,9,.8,15,4,APPLE); a.poly([(4.6,9.4),(8,3.4),(16,3.4),(19.4,9.4)],SNOW,.1); box(a,4.6,9,19.4,23,SNOW,.2); a.E(8,13,2.6,2.2,COAL,edge=False); a.E(16,12,2,1.6,COAL,edge=False); a.E(15.4,18.6,3,2.4,COAL,edge=False); a.E(8,19.6,1.6,1.4,COAL,edge=False)
def boba(a):
    bar(a,16.6,.6,13.4,12,1.5,ROSE); a.poly([(4.8,7),(19.2,7),(17,23),(7,23)],TEA,.12)
    for x,y in ((9,20.4),(12.2,21),(15,20),(10.6,17.6),(13.8,17.2)): a.E(x,y,1.7,1.7,COAL)
    box(a,3.6,5,20.4,8,SNOW,.2); a.dots([(7,11),(7,12),(7,13),(8,15)],TEA[0])
def suntik(a): bar(a,7,17,1.6,22.4,.8,GREY,.3); bar(a,15,9,20.6,3.4,1.1,GREY); bar(a,18,1.4,22.6,6,1.4,GREY); bar(a,5.8,18.2,16,8,3.6,ICE,.15); bar(a,6.8,17.2,12.4,11.6,2.2,CYAN,.1); bar(a,12.6,4.8,19.2,11.4,1.4,GREY); a.dots([(12,9),(13,10),(14,11)],BLUE[3])
def tablet(a):
    px=tube(a,((7.6,7.6,5.4),(16.4,16.4,5.4)),SNOW)
    for q,c in list(a.p.items()):
        if q[0]+q[1]<23 and c in SNOW: a.p[q]=APPLE[SNOW.index(c)]
        elif q[0]+q[1]==23 and c!=SNOW[5]: a.p[q]=APPLE[4]
    a.dots([(7,5),(6,5),(5,6),(5,7)],APPLE[0])
def sirup(a): box(a,9,3,15,9,MEAT); box(a,7.4,.8,16.6,5,SNOW,.1); a.poly([(9,7.4),(15,7.4),(19,10.6),(19,23),(5,23),(5,10.6)],BROWN,.1); box(a,5,12,19,20,CREAM,.25); fill(a,11,13,12,18,APPLE[2]); fill(a,9,15,14,16,APPLE[2])
def heart(a): heart_(a,12,11.4,.68,APPLE); a.dots([(5,6),(6,5),(5,7),(6,6)],WH)
def drop(a): a.poly([(12,1.4),(15,6),(18.6,11),(19.4,15.6),(17.6,20),(12,22.6),(6.4,20),(4.6,15.6),(5.4,11),(9,6)],CYAN,.1); a.dots([(8,14),(8,15),(8,16),(9,18)],WH)
def zzz(a): ink(a,12,1,"####### ####### ....##. ...##.. ..##... .##.... ####### #######",WH); ink(a,2,13,"###### ###### ...##. ..##.. .##... ###### ######",(200,216,255))
def bomb(a): tube(a,((14,7,1.2),(16,3.6,1.1),(19.6,3.6,1)),TEA); a.E(10.6,14.4,9,9,COAL); bar(a,12.4,8.4,15.6,5.2,2.4,STEEL); star(a,20,3,YEL[1]); a.dots([(20,3)],HOT[2]); a.dots([(6,11),(7,10),(6,12),(7,11)],WH)
def note(a): bar(a,8.4,4,8.4,19,1.1,ROSE); bar(a,19.4,3,19.4,17,1.1,ROSE); a.poly([(7.4,3.6),(20.6,1.4),(20.6,6.4),(7.4,8.6)],ROSE,.1); a.E(5.6,19.4,4.2,3.4,ROSE,-15); a.E(16.6,17.4,4.2,3.4,ROSE,-15)
def play(a):
    blob(a,[(5.4,10.4,4.8,5),(18.6,10.4,4.8,5),(12,9.6,7.6,4.8),(4,15.6,3.6,4.8),(20,15.6,3.6,4.8)],PEARL); fill(a,5,8,6,13,COAL[3]); fill(a,3,10,8,11,COAL[3])
    for x,y,c in ((17,7,YEL),(17,12,LIME),(15,9,CYAN),(19,9,APPLE)): fill(a,x,y,x+1,y+1,c[2])
    fill(a,11,10,12,10,GREY[3])
def more(a): [a.E(x,12,3.7,3.9,SNOW) for x in (4,12,20)]
def close(a): a.poly([(6.4,2.4),(12,8),(17.6,2.4),(21.6,6.4),(16,12),(21.6,17.6),(17.6,21.6),(12,16),(6.4,21.6),(2.4,17.6),(8,12),(2.4,6.4)],APPLE,.1)
def next(a): a.poly([(10,2.4),(19.6,12),(10,21.6),(6,17.6),(11.6,12),(6,6.4)],SNOW,.1)
def compass(a): a.E(12,12,11.4,11.4,GOLD); a.E(12,12,8.6,8.6,SNOW,0,.2); a.poly([(17,7),(13.8,13.8),(10.2,10.2)],APPLE,.2); a.poly([(7,17),(13.8,13.8),(10.2,10.2)],CYAN,.1); a.dots([(11,11),(12,12),(11,12),(12,11)],K)
def bell1(a): bell(a,YEL,ORANGE); a.dots([(8,7),(8,8),(8,9),(7,11)],WH)
def bell0(a): bell(a,GREY,STEEL); bar(a,2.4,2.4,21.6,21.6,1.8,APPLE,.2)
def tag(a): a.poly([(1.4,12),(8,4),(22.4,4),(22.4,20),(8,20)],YEL,.12); a.E(6.6,12,1.9,1.9,COAL); fill(a,11,9,19,10,BROWN[3]); fill(a,11,13,17,14,BROWN[3])
def door(a): a.E(12,22,11.4,2.6,LIME); box(a,4,1.4,20,22.4,CRUST,.1); box(a,6,3.6,18,22.4,MEAT,.1); box(a,8,5.6,16,11.4,BROWN,.1); box(a,8,13.4,16,20,BROWN,.1); a.E(16,12.6,1.5,1.5,YEL,edge=False)
def book(a): a.poly([(1,4.6),(23,4.6),(23,20.6),(13.4,20.6),(12,22),(10.6,20.6),(1,20.6)],APPLE,.05); a.poly([(3,3.4),(8,2.6),(12,4.6),(12,19),(8,17.4),(3,18)],CREAM,.25); a.poly([(21,3.4),(16,2.6),(12,4.6),(12,19),(16,17.4),(21,18)],CREAM,.25); a.E(7.6,8.4,2.5,2.4,LIME); a.E(16.6,8.4,2.5,2.4,ROSE); fill(a,5,13,9,13,GREY[3]); fill(a,14,13,18,13,GREY[3]); fill(a,5,15,8,15,GREY[3])
def stat(a):
    heart_(a,8,8.4,.45,APPLE); a.dots([(4,5),(5,4)],WH)
    for y,w,c in ((3,22,YEL),(9,20,CYAN)): box(a,16,y,23.4,y+4,COAL,.1); fill(a,17,y+1,w-1,y+2,c[2])
    box(a,1,17,23,22.4,COAL,.1); fill(a,2,18,16,20,LIME[2]); fill(a,2,18,16,18,LIME[1])
def task(a):
    box(a,3,3,21,23,CRUST,.1); box(a,5,5,19,21.4,CREAM,.3); box(a,8.4,1,15.6,6,GREY,.1)
    for y in (9,13,17): fill(a,12,y,16,y,GREY[3])
    for y in (9,13): a.dots([(7,y),(8,y+1),(9,y),(10,y-1)],LEAF[3])
    a.dots([(7,17),(8,17),(9,17),(7,18),(9,18),(7,16),(8,16),(9,16)],GREY[2]); a.dots([(8,17)],CREAM[1])
def eggs(a): a.E(8.6,10.6,7,9,SNOW); a.E(6.4,8,1.8,1.8,CYAN,edge=False); a.E(10.6,12,1.8,1.6,CYAN,edge=False); a.E(6.6,15,1.5,1.3,CYAN,edge=False); a.E(16.6,15.4,6.4,7.8,YEL); a.E(15,12.6,1.6,1.6,ORANGE,edge=False); a.E(18.4,16.4,1.8,1.6,ORANGE,edge=False); a.E(14.4,18.6,1.3,1.2,ORANGE,edge=False)
def hall(a): tube(a,((6,4.6,1.3),(2.4,5,1.3),(3,9.6,1.3),(8,11.4,1.3)),YEL); tube(a,((18,4.6,1.3),(21.6,5,1.3),(21,9.6,1.3),(16,11.4,1.3)),YEL); bar(a,12,12,12,19,1.8,YEL); a.poly([(5,2),(19,2),(18.4,8),(15.6,12.6),(12,14.4),(8.4,12.6),(5.6,8)],YEL,.1); box(a,6,18,18,23,BROWN,.15); a.dots([(8,4),(8,5),(8,6),(8,7),(9,9)],WH); star(a,13,7,ORANGE[2],1)
def info(a): a.E(12,12,11,11,CYAN); fill(a,11,5,13,7,WH); fill(a,10,10,13,11,WH); fill(a,11,10,13,17,WH); fill(a,10,17,14,18,WH)
def fly(a):
    for x in (0,17): box(a,x+1,0,x+6,6,LEAF); box(a,x,4,x+7,8,LEAF); box(a,x+1,18,x+6,24,LEAF); box(a,x,16,x+7,20,LEAF)
    a.E(12,12,6,5.4,YEL); a.poly([(16.6,10.6),(21.6,12.4),(16.6,14.4)],ORANGE); a.leaf(12,12,3.6,8.4,3,YEL,0,.4,False); a.dots([(14,10),(15,10),(14,11),(15,11)],K); a.dots([(14,10)],WH)
def run(a): a.E(12,22,10.6,2.2,SAND); R=mk('ff8a28'); tube(a,((4,9,2),(4.4,13.4,2),(12,16,2)),R); tube(a,((20,6.4,2),(19.6,11,2),(12,14,2)),R); a.poly([(8,22),(8,6),(10,3.4),(14,3.4),(16,6),(16,22)],R,.1); a.dots([(10,8),(13,11),(10,14),(13,17)],WHITE[0]); a.E(12,3,3.6,2.8,PINK); a.E(12,2.8,1.2,1,GOLD,edge=False)
def catch(a): bar(a,12,3,13,.6,.8,BROWN); a.E(12,6.4,4.6,4.4,APPLE); a.dots([(10,5),(10,6)],WH); a.poly([(2.6,14),(21.4,14),(18.6,23),(5.4,23)],TEA,.1); [fill(a,x,y,x+1,y,TEA[4]) for y in (17,19,21) for x in range(6+(y//2)%2*2,18,4)]; bar(a,1,13.6,23,13.6,1.8,CRUST)
def walk(a): a.poly([(3,7.4),(5,5),(10.4,4.6),(12.6,8.6),(17,12),(21.6,13.4),(23,17),(23,19),(2,19)],CYAN,.1); a.poly([(3,7.4),(5,5),(10.4,4.6),(11,6.6),(7,8.4),(3,9)],SNOW,.1); tube(a,((3,19.4,1.9),(12,19.8,1.9),(21.4,19.4,1.9)),SNOW); a.dots([(12,10),(13,9),(14,12),(15,11),(16,13),(17,12)],WH); a.poly([(4,14),(8,11),(8,13.4),(12,13.4),(6,16.4)],SNOW,.1)
def w0(a): ink(a,7,2,"..######.. .########. ###....### ###....### .......### ......###. .....###.. ....###... ....###... ....###... .......... .......... ....###... ....###... ....###...".replace('###....###','###...####'),WH); a.dots([(11+i,16) for i in range(3)],WH)
def w1(a): sun(a,12,12,6.6,12,YEL,ORANGE)
def w2(a): sun(a,10,11,6,11,HOT,YEL); bar(a,19,3,19,18,2,SNOW,.2); a.E(19,19.6,3.6,3.6,APPLE); fill(a,18,8,19,18,APPLE[2])
def w3(a): sun(a,16.4,7.6,4.6,8.6,YEL,ORANGE); cloud(a,11,14.4,1,SNOW)
def w4(a): cloud(a,12,8.4,1.08,GREY); drops(a,((5,15),(10,15),(15,15),(20,15),(7,19),(12,20),(17,19)))
def w5(a): cloud(a,12,8.4,1.08,STORM); a.poly([(13,10.6),(8,17),(11.4,17),(9,23.4),(17,15),(13,15),(16.4,10.6)],YEL,.2); drops(a,((5,15),(4,19),(20,15),(19,19)))
def w6(a): cloud(a,12,8.4,1.08,PEARL); [star(a,x,y,WH,1) for x,y in ((4,16),(12,16),(20,16),(8,20),(16,20))]
def w7(a): [tube(a,((x0,y,2.3),((x0+x1)/2,y-.6,2.4),(x1,y,2.3)),PEARL) for x0,x1,y in ((4,15,3),(8,21,9),(3,16,15),(7,20,21))]

FOOD={'apel':0,'pisang':0,'semangka':0,'nasi':1,'ikan':1,'roti':1,'burger':2,'pizza':2,'kentang':2,'air':3,'susu':3,'boba':3}
MED=('suntik','tablet','sirup')
MENU=('play','more','close','next','bell1','bell0','tag','door','compass','book','stat','task','eggs','hall','info','fly','run','catch')
BACK=[(44,96,62),(104,76,44),(112,48,60),(44,80,124)]
def draw(n): a=Art(); globals()[n](a); return a.p
def px2(at,n): return n*2,n*2,[at(x//2,y//2) for y in range(n*2) for x in range(n*2)]
def button(p,c):                                                # a rounded tile lit from above
    def tone(k): return tuple(max(0,min(255,round(v*k))) for v in c)+(255,)
    def inside(x,y): u=max(0,abs(x-13.5)-5.5); v=max(0,abs(y-13.5)-5.5); return u*u+v*v<=8.4**2
    def at(x,y):
        q=p.get((x-2,y-2))
        if not inside(x,y): return (0,0,0,0)
        if q: return tuple(q)+(255,)
        return tone(1.5) if not inside(x,y-1) else tone(.55) if not inside(x,y+1) else tone(1.12 if y<10 else 1 if y<19 else .86)
    return px2(at,28)
def thing(p,bite=False):
    def at(x,y):
        q=p.get((x,y))
        if not q or bite and any((x-u)**2+(y-v)**2<r*r for u,v,r in ((20,3,6.5),(15,1,4.5),(22,9,4.5))): return (0,0,0,0)
        return tuple(q)+(255,)
    return px2(at,25)
def pictures():
    out={}
    for f,k in FOOD.items(): p=draw(f); out[f+'.png'],out[f+'_2.png'],out[f'b_{f}.png']=thing(p),thing(p,True),button(p,BACK[k])
    for m in MED: p=draw(m); out[m+'.png'],out[f'b_{m}.png']=thing(p),button(p,(80,64,132))
    for m in MENU: out[f'b_{m}.png']=button(draw(m),(66,68,108))
    for k in range(8): out[f'b_w{k}.png']=button(draw(f'w{k}'),(48,86,150))
    out['b_walk.png']=button(draw('walk'),(48,98,68))
    for m in ('heart','drop','zzz','bomb','note'): out[m+'.png']=thing(draw(m))
    return out
