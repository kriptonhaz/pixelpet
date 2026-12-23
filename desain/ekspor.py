"""All new pictures of the app as (w, h, rgba list), drawn in parallel. No Pillow needed."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import art, hewan1 as p, hewan2 as q, latar, malam
from liar import *
FORMS=[art.baby,art.teen,art.bloom,art.oak,art.thorn,art.lotus,art.solar,art.moonlit,art.kalpataru]+[f for row in (p.ayam,p.kadal,p.kucing,q.pinguin,q.axolotl,q.rubah,q.naga,malam.malam) for _,f in row]
NONE=(0,0,0,0)
def cut(a,k,x0=0,y0=0,w=64,h=64,paint=None):
    get=a.p.get; row=[]
    for y in range(y0,y0+h):
        r=[]
        for x in range(x0,x0+w):
            c=get((x,y)); c=NONE if c is None else paint or tuple(c)+(255,); r+=[c]*k
        row+=r*k
    return w*k,h*k,row
def form(i):
    art.Art.mood=None; a=FORMS[i](); out={f'p{i}.png':cut(a,2),f'g{i}.png':cut(a,1),f'x{i}.png':cut(a,2,paint=(255,255,255,255))}; moods={}; box=set()
    for m in 'hbs':
        art.Art.mood=m; b=FORMS[i](); moods[m]=b; box|={c for c in set(a.p)|set(b.p) if a.p.get(c)!=b.p.get(c) and 0<=c[0]<64 and 0<=c[1]<64}
    art.Art.mood=None; assert box,i
    x0,y0=min(x for x,_ in box),min(y for _,y in box); w,h=max(x for x,_ in box)-x0+1,max(y for _,y in box)-y0+1
    for m,b in moods.items(): out[f'e{i}{m}.png']=cut(b,2,x0,y0,w,h)
    return out,(i,[x0*2,y0*2,w*2,h*2])
def wild(b):
    out={}
    tops=[]
    for e in range(8): a=body(b,e); tops.append(top(a)); out[f'm{b}{e}.png']=cut(a,2); out[f'n{b}{e}.png']=cut(a,1)
    return out,(80+b,tops)
EGG=[mk('f0e4cc'),mk('88d8a8'),mk('78a8f8'),mk('f8c840')]; SPOT=[mk('c8a878'),mk('409868'),mk('4860d0'),mk('e07828')]
def egg(r,crack):
    a=Art(); a.E(32,38,18.5,23.5,EGG[r])
    for x,y,s in ((25,30,4),(41,36,5),(29,49,5),(38,21,3),(44,51,3)): a.E(x,y,s,s*.8,SPOT[r],0,0,False)
    if crack:
        pts=[(15,37),(20,33),(25,39),(31,32),(36,39),(42,33),(48,38)]
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            for t in range(13): x,y=round(x0+(x1-x0)*t/12),round(y0+(y1-y0)*t/12); (x,y) in a.p and a.dots([(x,y),(x,y+1)],K)
    return a
def icon():                                                     # the first pet looking out of a round window
    pet=art.baby().p; px=[]
    for y in range(100):
        for x in range(100):
            c=pet.get((x//2+7,y//2+8)); b=y//10
            if (x-49.5)**2+(y-49.5)**2>49**2: c=NONE
            else: c=tuple(c)+(255,) if c else (88+b*12,176+b*8,248,255) if y<66 else (136,216,96,255) if y<80 else (96,184,80,255)
            px.append(c)
    return 100,100,px
def rest(_):
    out={'icon.png':icon()}
    for r in range(4):
        for c in (0,1): out[f'egg{r}_{c}.png']=cut(egg(r,c),2)
        out[f'h{r}.png']=cut(egg(r,0),1)
    a=Art(); a.E(32,58,24,5,GREEN); a.poly([(17,58),(17,24),(22,14),(32,9),(42,14),(47,24),(47,58)],STONE); a.dots([(26+x,24+y) for y,l in enumerate(('.###.###.','#########','#########','#########','.#######.','..#####..','...###...','....#....')) for x,c in enumerate(l) if c=='#'],STONE[4]); flower(a,18,55,4,PINK); out['grave.png']=cut(a,2)
    for i,k in enumerate(ORNS): out[f'o{i}.png']=cut(orn(k),2,0,0,32,20)
    a=Art(); a.E(32,34,20,22,mk('4a5070')); a.stamp(27,24,".wwwww. ww...ww .....ww ....ww. ...ww.. ...ww.. ....... ...ww.. ...ww..",EP); out['unk.png']=cut(a,1)
    for i,(w,h) in enumerate(((24,32),(28,44))):                # hurdles of the jump game: warm, so they stand out from sky and grass
        a=Art(); R=mk('ff8a28'); m=w/2; b=h*.55
        tube(a,((3.4,b-7,3),(3.6,b+1,3.2),(m,b+5,3)),R); tube(a,((w-3.4,b-10,3),(w-3.6,b-2,3.2),(m,b+2,3)),R); a.poly([(m-5.5,h),(m-5.5,9),(m-2.5,5),(m+2.5,5),(m+5.5,9),(m+5.5,h)],R)
        a.dots([(int(m)+(-2 if k%2 else 2),12+k*5) for k in range((h-14)//5)],WHITE[0]); a.E(m,4.4,4.6,3.8,PINK); a.E(m,4,1.6,1.4,GOLD); out[f'cactus{i}.png']=cut(a,1,0,0,w,h)
    dots=[mk('fff0b0'),LEAF,FIRE,BLUE,BROWN,VIOLET,WHITE,GOLD]
    for e,c in enumerate(dots):
        a=Art()
        if e==1: a.leaf(0,9,10,1,3.6,c)
        elif e==3: a.E(5,6,3.6,3.8,c); a.poly([(2.4,4),(5,0),(7.6,4)],c)
        elif e==4: a.poly([(1,4),(5,1),(9,3),(9,8),(4,9),(1,7)],c)
        elif e in (6,7): a.poly([(5,0),(6.5,3.5),(10,5),(6.5,6.5),(5,10),(3.5,6.5),(0,5),(3.5,3.5)],c,.3)
        else: a.E(5,5,4.6,4.6,c)
        out[f'fx{e}.png']=cut(a,2,0,0,10,10)
    return out,None
def view(j):
    kind,night,frame,big=j; g=latar.scene(night,kind,frame,166,69,True) if big else latar.scene(night,kind,frame); px=[]
    for r in g: px+=[tuple(c)+(255,) for c in r for _ in (0,1)]*2
    d='n' if night else 'd'; return {(f'f{kind}{d}.png' if big else f'w{kind}{d}{frame}.png'):(192,len(g)*2,px)},None
def job(t): return globals()[t[0]](t[1])
def images(frames):
    todo=[('form',i) for i in range(80)]+[('wild',b) for b in range(8)]+[('rest',0)]+[('view',(k,n,f,0)) for k,c in frames.items() for n in (0,1) for f in range(c)]+[('view',(k,n,0,1)) for k in frames for n in (0,1)]
    out={}; eyes=[None]*88
    with ProcessPoolExecutor(4) as pool:
        for pics,eye in pool.map(job,todo,chunksize=4):
            out.update(pics)
            if eye: eyes[eye[0]]=eye[1]
    return out,eyes[:80],eyes[80:]
