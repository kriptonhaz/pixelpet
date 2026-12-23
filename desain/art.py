import math
N=64
def ramp(*c): return [tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in c]   # light..dark, outline last
MINT=ramp('d8ffe0','9ceab8','66cc98','3f9f7c','2a7468','143c44')
LEAF=ramp('d8f878','98e048','58b838','2f8a38','1f6038','103830')
DARKL=ramp('b8a8e0','8870c0','644c9c','463478','30245a','181030')
CREAM=ramp('fffff0','f8f4d0','e4dca8','c4b484','98885c','4c4430')
PINK=ramp('ffe8f0','ffb8d0','f880a8','d85088','a03068','581840')
GOLD=ramp('fffcc8','ffe868','f8c030','d89020','a06018','583010')
WOOD=ramp('e8c890','c89858','a07038','785028','543820','2c1c14')
DUSK=ramp('c8d8c8','8cb0a0','5c8480','426068','304458','181c34')
RED=ramp('ffd0b0','ff8868','e84848','b82848','801c40','400c28')
BLUE=ramp('e8ffff','a8e8ff','60c0f8','3888d8','2858a0','142c58')
L=(-.48,-.68,.555)
class Art:
    def __init__(s): s.p={}
    def part(s,mask,normal,r,flat=0,edge=True):
        px={(x,y) for y in range(N) for x in range(N) if mask(x+.5,y+.5)}
        for x,y in px:
            nx,ny,nz=normal(x+.5,y+.5); v=nx*L[0]+ny*L[1]+nz*L[2]+flat
            i=0 if v>.93 else 1 if v>.68 else 2 if v>.3 else 3 if v>-.08 else 4
            c=r[i]
            rim=[(a,b) for a,b in((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if (a,b) not in px]
            if edge and rim: c=r[5] if any(q not in s.p for q in rim) or v<.3 else r[4]
            s.p[x,y]=c
        return px
    def E(s,cx,cy,rx,ry,r,rot=0,flat=0,edge=True,clip=None):
        a=math.radians(rot);ca,sa=math.cos(a),math.sin(a)
        def uv(x,y): dx,dy=x-cx,y-cy; return (dx*ca+dy*sa)/rx,(-dx*sa+dy*ca)/ry
        def m(x,y): u,v=uv(x,y); return u*u+v*v<=1 and (clip is None or clip(x,y))
        def n(x,y):
            u,v=uv(x,y); z=math.sqrt(max(0,1-u*u-v*v)); nx,ny=u*ca-v*sa,u*sa+v*ca; return nx,ny,z
        return s.part(m,n,r,flat,edge)
    def leaf(s,x0,y0,x1,y1,w,r,bend=0,fat=.45,rib=True):
        d=math.hypot(x1-x0,y1-y0);ux,uy=(x1-x0)/d,(y1-y0)/d
        def tv(x,y):
            t=((x-x0)*ux+(y-y0)*uy)/d; o=(x-x0)*-uy+(y-y0)*ux-bend*4*t*(1-t); return t,o
        def wd(t):
            if t<=0 or t>=1: return 0
            return w*(math.sin(math.pi*(t**(math.log(.5)/math.log(fat)))))**.8
        def m(x,y): t,o=tv(x,y); return 0<t<1 and abs(o)<=max(wd(t),.6)
        def n(x,y):
            t,o=tv(x,y); k=o/max(wd(t),.6); k=max(-1,min(1,k)); q=.75*k; return -uy*q,ux*q,math.sqrt(1-q*q)
        px=s.part(m,n,r)
        if rib and w>=3:
            for x,y in px:
                t,o=tv(x+.5,y+.5)
                if .1<t<.82 and abs(o)<.55: s.p[x,y]=r[3]
        return px
    def poly(s,pts,r,flat=0):
        def m(x,y):
            c=False;j=len(pts)-1
            for i in range(len(pts)):
                (xi,yi),(xj,yj)=pts[i],pts[j]
                if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: c=not c
                j=i
            return c
        cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts);R=max(math.hypot(a-cx,b-cy) for a,b in pts)
        def n(x,y): u,v=(x-cx)/R,(y-cy)/R; return u,v,math.sqrt(max(0,1-u*u-v*v))
        return s.part(m,n,r,flat)
    mood=None                                                   # set to redraw every pet with other eyes
    def stamp(s,x,y,rows,pal):
        R=rows.split()
        if s.mood and 'k' in rows and (len(R)>=4 or R[0]=='k....k' and R[-1]=='.kkkk.' and len(R)==3):               # an eye
            left=x<32; w=len(R[0]); y+=len(R)//2-1; x+=(w-6)//2
            rows={'h':"..kk.. .kkkk. kk..kk k....k",'b':"...... k....k kk..kk .kkkk.",'s':("....kk ..kkkk kkkk.. ..cc.. ..cc.." if left else "kk.... kkkk.. ..kkkk ..cc.. ..cc..")}[s.mood]; pal=EP
        for j,row in enumerate(rows.split()):
            for i,ch in enumerate(row):
                if ch!='.': s.p[x+i,y+j]=pal[ch]
    def dots(s,pts,c):
        for q in pts: s.p[q]=c
    def grid(s): return [[s.p.get((x,y)) for x in range(N)] for y in range(N)]
K=(24,20,40);W=(255,255,255)
EP={'k':K,'w':W,'g':(40,120,110),'t':(96,216,176),'r':(224,48,64),'o':(255,176,48),'p':(120,60,180),'m':(120,28,52),'n':(255,120,130),'b':(48,88,176),'c':(120,200,255)}
BIG=("..kkkk. .kkkkkk kkwwkkk kkwwkkk kkkkkgk kkkkgtk .kggtk. ..kkk..","..kkk. .kkkkk kwwkkk kwwkkk kkkkgk kkkgtk .kgtk. ..kk..")
def eyes(a,x1,x2,y,near=0): a.stamp(x1,y,BIG[1],EP); a.stamp(x2,y,BIG[0],EP)
def blush(a,*q):
    for x,y in q: a.dots([q for q in ((x,y),(x+1,y),(x+2,y),(x+1,y+1)) if q in a.p],PINK[1])
def flower(a,cx,cy,r,ram,core=GOLD,n=5,rot=-90):
    for i in range(n):
        t=math.radians(rot+i*360/n); a.E(cx+math.cos(t)*r,cy+math.sin(t)*r*.82,r*.72,r*.6,ram,rot+i*360/n)
    a.E(cx,cy,r*.52,r*.45,core)

def baby():
    a=Art()
    a.leaf(31,30,14,17,5,LEAF,-3); a.leaf(33,30,51,15,6,LEAF,4)
    a.E(24,58,5,3.4,MINT); a.E(42,58,5.5,3.6,MINT)
    a.E(33,45,18,14.5,MINT); a.E(36,51,11,7,CREAM,0,.05,False)
    eyes(a,25,38,40); a.stamp(34,48,"m..m .mm.",EP); blush(a,(21,48),(45,48)); return a
def teen():
    a=Art()
    a.leaf(20,47,5,41,4.5,LEAF,-2)
    a.leaf(29,24,8,10,6,LEAF,-4); a.leaf(36,23,58,10,6.5,LEAF,4); a.leaf(32,24,33,3,4.5,LEAF,0)
    a.E(24,58,6,4,MINT); a.E(41,58.5,6.5,4,MINT)
    a.E(32,48,12.5,11.5,MINT); a.E(35,50,8,8.5,CREAM,0,.05,False)
    a.E(20,46,3.6,6.5,MINT,35); a.E(45,46,3.6,6.5,MINT,-40)
    a.E(33,29,16.5,13,MINT); a.leaf(21,38,30,45,3,LEAF,0); a.leaf(43,39,33,46,3.4,LEAF,0)
    eyes(a,26,38,25); a.stamp(34,35,"mmmm .nn.",EP); blush(a,(21,33),(44,33)); return a
def bloom():                                                   # cheerful
    a=Art()
    a.leaf(22,40,2,28,6.5,LEAF,-4); a.leaf(42,40,62,28,6.5,LEAF,4)
    a.E(25,60,5,3,MINT); a.E(40,60,5.5,3.2,MINT)
    for x,r in ((17,-28),(47,28),(24,-12),(41,12),(32,0)): a.E(x+(32-x)*.25,50,7,10.5,PINK,r)
    a.E(32,41,8.5,8,MINT); a.E(20,42,2.8,7,MINT,48); a.E(45,41,2.8,7,MINT,-52)
    flower(a,15,16,6,PINK); 
    a.leaf(26,14,14,4,4,LEAF,-2); a.leaf(39,13,53,3,4.5,LEAF,2)
    a.E(33,24,15,12.5,MINT); flower(a,46,13,6.5,PINK)
    eyes(a,26,37,20); a.stamp(33,30,"m...m .mmm. .nnn.",EP); blush(a,(21,28),(43,28)); return a
def oak():                                                     # strong
    a=Art()
    for x0,y0,x1,y1,w in ((28,16,8,5,6),(38,15,59,6,6.5),(32,14,24,0,5.5),(35,14,43,0,5.5)): a.leaf(x0,y0,x1,y1,w,LEAF,0)
    a.E(20,57,8,5.5,WOOD); a.E(45,57,8.5,5.5,WOOD)
    a.E(11,42,7,11,MINT,12); a.E(33,42,19,16,MINT); a.E(36,46,11.5,11,CREAM,0,.05,False)
    a.E(14,29,9.5,7,WOOD,-18); a.E(51,29,9.5,7,WOOD,18); a.leaf(8,28,1,17,3,LEAF); a.leaf(56,28,63,17,3,LEAF)
    a.E(55,43,6.5,11,MINT,-10); a.E(11,51,6.5,5.5,WOOD); a.E(55,52,7,6,WOOD)
    a.E(34,24,14.5,11.5,MINT); a.poly([(20,20),(26,12),(43,12),(50,20),(42,18),(35,21),(27,18)],WOOD)
    a.stamp(26,22,"kk... kkkk. kwkkk kwkgk .kgt. ..k..",EP); a.stamp(38,22,"....kk ..kkkk kkwkkk kkwkgk .kkgt. ..kk..",EP)
    a.stamp(32,31,"kkkkkk .wkkw.",EP); return a
def thorn():                                                   # dark
    a=Art()
    a.leaf(24,42,2,24,5.5,DARKL,-7); a.leaf(26,46,3,46,4.5,DARKL,-5)
    a.leaf(30,20,12,1,5,DARKL,-6); a.leaf(38,19,60,3,5.5,DARKL,7); a.leaf(34,18,37,0,3.5,DARKL,0)
    a.E(26,57,4.5,5.5,DUSK,10); a.E(41,57,5,5.5,DUSK,-8)
    for x in (22,27,38,43): a.poly([(x-1,60),(x+3,60),(x-1.5,63.5)],CREAM)
    a.E(33,44,10,11.5,DUSK); a.E(35,46,6,8,DARKL,0,.1,False)
    a.leaf(26,38,10,55,4.2,DUSK,3,rib=False); a.leaf(42,38,57,53,4.4,DUSK,-3,rib=False)
    a.E(33,25,15,11.5,DUSK); a.leaf(22,34,33,43,4,DARKL); a.leaf(45,34,34,44,4.4,DARKL)
    a.E(34,14,4.5,4,RED)
    a.stamp(25,21,"k..... kkk... krrkk. krokk. .kkk..",EP); a.stamp(36,21,"......k ...kkkk .kkrrkk .kkorrk ..kkkk.",EP)
    a.stamp(31,31,"k....k .kkkk. .w..w.",EP); return a
def shroom():                                                  # a wild one
    a=Art()
    a.E(25,58,5.5,3.8,CREAM); a.E(40,58,6,3.8,CREAM); a.E(32,46,12,12.5,CREAM)
    a.E(18,47,3.4,5.5,CREAM,40); a.E(47,47,3.4,5.5,CREAM,-40)
    a.E(32,28,27,19,BLUE,0,0,True,lambda x,y:y<36+2.5*math.cos((x-32)/9))
    for x,y,r in ((19,24,4.6),(36,17,5.2),(50,27,4),(29,31,2.6)): a.E(x,y,r,r*.8,CREAM)
    a.stamp(26,41,"kkk.. .kkkk .kwbk .kbck ..kk.",EP); a.stamp(37,41,"..kkkk kkkkk. kwbkk. kbckk. .kkk..",EP); a.stamp(32,49,"mmmmm .wmw.",EP); return a
AQUA=ramp('e0fff8','a0f0e0','58ccc8','2c94a8','20607c','10304c')
SUN=ramp('fff8c0','ffe050','ffb020','e87818','a84418','501c10')
WARM=ramp('f8f0b0','d8d870','a8b848','708838','486028','202c18')
MOON=ramp('ffffff','e4ecff','b8c8f0','8494cc','56609c','20244c')
NIGHT=ramp('b8c0ff','7c84e0','4c50b0','343480','242258','10102c')
JADE=ramp('f0fff0','b8f8d0','6ce0a8','30a880','1c7064','0c3438')
def star(a,x,y,c=(255,255,255),n=2):
    a.dots([(x+i,y) for i in range(-n,n+1)]+[(x,y+i) for i in range(-n,n+1)],c)
def lotus():                                                   # rain
    a=Art()
    a.leaf(20,48,1,40,6,AQUA,-3); a.leaf(44,48,63,40,6,AQUA,3)
    a.E(24,59,6,3.4,AQUA); a.E(41,59,6.5,3.6,AQUA)
    a.E(32,48,12.5,11,AQUA); a.E(34,50,8,8,CREAM,0,.05,False)
    a.E(18,45,3.4,8,AQUA,35); a.E(47,45,3.4,8,AQUA,-38)
    a.E(32,20,26,6.5,LEAF)                                     # lily pad hat
    a.E(32,31,15.5,11.5,AQUA); a.E(32,21,24,5,LEAF,0,.25,False,lambda x,y:y<22)
    for x,r in ((22,-50),(42,50),(26,-25),(38,25),(32,0)): a.E(32+(x-32)*.8,13+abs(x-32)*.28,3.6,8,PINK,r)
    a.E(32,18,4,2.4,GOLD)
    eyes(a,25,37,27); a.stamp(33,37,"m..m .mm.",EP); blush(a,(20,35),(43,35))
    for x,y in ((6,24),(58,27),(10,56),(56,54)): a.stamp(x,y,".c. ccb cwc .c.",EP)
    return a
def solar():                                                   # heat
    a=Art()
    for x0,y0,x1,y1 in ((22,46,5,34),(43,46,60,34),(22,50,4,51),(43,50,61,51)): a.leaf(x0,y0,x1,y1,4.4,LEAF)
    a.E(25,58.5,6,4,WARM); a.E(41,58.5,6.5,4,WARM)
    a.E(33,47,11.5,11.5,WARM); a.E(35,49,7.5,8.5,GOLD,0,.05,False)
    a.E(20,47,3.4,7,WARM,38); a.E(46,47,3.4,7,WARM,-42)
    for k in range(14):
        t=k*2*math.pi/14+.2; a.leaf(33+math.cos(t)*9,24+math.sin(t)*8,33+math.cos(t)*25,24+math.sin(t)*23,4.4,SUN,rib=False)
    a.E(33,25,14.5,12,WARM)
    a.stamp(25,21,"k.... kkk.. kwkkk kwkok .kok. ..k..",EP); a.stamp(37,21,"....k ..kkk kkwkk kkwko .kko. ..k..",EP)
    a.stamp(32,31,"mmmmm wmmmw .nnn.",EP); return a
def moonlit():                                                 # rare
    a=Art()
    a.leaf(24,44,3,24,6,NIGHT,-6); a.leaf(41,44,61,24,6,NIGHT,6); a.leaf(24,48,4,50,5,NIGHT,-4); a.leaf(41,48,60,50,5,NIGHT,4)
    a.poly([(20,62),(26,42),(40,42),(47,62),(40,59),(33,63),(27,59)],MOON)
    a.E(32,43,8.5,8,MOON); a.E(21,45,2.8,7,MOON,46); a.E(45,45,2.8,7,MOON,-46)
    a.leaf(25,20,11,3,4.6,NIGHT,-4); a.leaf(40,20,54,3,4.6,NIGHT,4)
    a.E(33,27,15,12,MOON)
    a.E(33,10,8.5,8.5,GOLD,0,0,True,lambda x,y:(x-36)**2+(y-7)**2>49)   # crescent
    a.stamp(25,24,"..kkk. .kkkkk kkwwkk kwwkpk kkkkpk .kpck. ..kk..",EP); a.stamp(37,24,"..kkk. .kkkkk kkwwkk kwwkpk kkkkpk .kpck. ..kk..",EP)
    a.stamp(33,34,"p..p .pp.",EP); blush(a,(21,32),(43,32))
    for x,y in ((8,14),(56,16),(4,38),(60,42)): star(a,x,y,(255,240,150))
    return a
def kalpataru():                                               # legend
    a=Art()
    for x0,y0,x1,y1,b in ((27,16,8,8,5),(38,16,57,8,-5),(16,12,12,0,-2),(49,12,53,0,2),(28,14,24,1,-2),(37,14,41,1,2)): a.leaf(x0,y0,x1,y1,2.6,GOLD,b,.3,False)
    for x,y in ((7,8),(12,2),(24,2),(41,2),(53,2),(58,8)): a.E(x,y+1,4,3.4,JADE)
    a.leaf(20,44,0,26,8,JADE,-6); a.leaf(45,44,63,26,8,JADE,6); a.leaf(20,48,1,46,6,GOLD,-3,rib=False); a.leaf(45,48,63,46,6,GOLD,3,rib=False)
    a.E(22,58,7.5,4.6,GOLD); a.E(43,58,8,4.6,GOLD)
    a.E(32.5,46,15,13,JADE); a.E(34,49,9.5,9.5,CREAM,0,.08,False)
    a.E(17,46,4.6,8,JADE,25); a.E(49,46,4.6,8,JADE,-25); a.E(14,52,4.4,3.6,GOLD); a.E(52,52,4.4,3.6,GOLD)
    a.E(32.5,27,14.5,11.5,JADE); a.poly([(20,24),(24,16),(33,13),(42,16),(46,24),(39,20),(33,24),(27,20)],GOLD)
    a.E(33,18,2.8,3,RED); a.E(34,45,3.4,3.6,RED)
    a.stamp(25,25,"kk... kkkk. kwkkk kwkgk .kgt. ..k..",EP); a.stamp(37,25,"...kk .kkkk kkwkk kkwkg .kgt. ..k..",EP)
    a.stamp(32,34,"k..k .kk.",EP); return a
FORMS=[('Bayi',baby),('Remaja',teen),('Kembang',bloom),('Jati',oak),('Duri',thorn),('Teratai',lotus),('Surya',solar),('Purnama',moonlit),('Kalpataru',kalpataru),('Liar',shroom)]
