"""Weather backdrops in 2 px cells: 96x96 for the home page, 96x166 for battles. No Pillow needed."""
import math
def mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def scene(night,kind,frame,h=96,hz=46,pads=False):
    W=96; sky,far=((22,24,62),(52,54,112)) if night else ((88,170,242),(196,232,252)); hill1,hill2=((34,58,84),(28,70,70)) if night else ((112,178,168),(80,160,118))
    g1,g2=((40,96,76),(26,70,62)) if night else ((152,216,104),(88,168,76))
    if kind==2: sky,far=((58,28,72),(140,62,80)) if night else ((250,150,70),(255,226,140)); hill1,hill2,g1,g2=(mix(c,(224,160,70),.38) for c in (hill1,hill2,g1,g2))
    if kind==3: sky,far=mix(sky,(120,130,150),.45),mix(far,(170,176,190),.45)
    if kind in (4,5):
        k=.5 if kind==4 else .72; sky,far=mix(sky,(50,58,90),k),mix(far,(96,106,134),k); hill1,hill2,g1,g2=(mix(c,(40,52,84),k*.55) for c in (hill1,hill2,g1,g2))
    if kind==6: sky,far=mix(sky,(150,170,200),.4),mix(far,(214,224,236),.5); hill1,hill2,g1,g2=(mix(c,(232,242,255),.55 if night else .82) for c in (hill1,hill2,g1,g2))
    if kind==5 and frame==3: sky,far=(180,184,224),(222,226,246)
    g=[[mix(sky,far,min(4,int(y/hz*5))/4) if y<hz else mix(g1,g2,min(3,int((y-hz)/(h-hz)*4))/3) for _ in range(W)] for y in range(h)]
    def dot(x,y,c,w=1,t=1):
        for j in range(int(y),int(y)+t):
            for i in range(int(x),int(x)+w):
                if 0<=i<W and 0<=j<h: g[j][i]=tuple(c)
    def disc(cx,cy,rx,ry,c,cut=lambda x,y:True):
        for y in range(int(cy-ry),int(cy+ry)+2):
            for x in range(int(cx-rx),int(cx+rx)+2):
                if ((x+.5-cx)/rx)**2+((y+.5-cy)/ry)**2<=1 and cut(x,y) and 0<=x<W and 0<=y<h: g[y][x]=tuple(c)
    def cloud(x,y,l,d,k=1):
        for dx,dy,r in ((0,0,4),(6,-3,6),(14,-2,6),(21,1,4)): disc(x+dx*k,y+dy*k,r*k,r*k*.8,l)
        for i in range(int(27*k)): dot(x-3*k+i,y+3*k,d,1,1)
    if night and kind in (1,2,3):
        for i,(x,y) in enumerate(((7,9),(20,26),(34,7),(50,16),(88,30),(44,32),(12,36),(62,6))): dot(x,y,(255,250,214) if (i+frame)%3 else (120,128,170))
    if kind in (1,2,3):
        c=(255,250,220) if night else (255,120,48) if kind==2 else (255,220,80); r=10 if kind==2 else 7
        if night: disc(75,17,7,7,c,lambda x,y:(x-71)**2+(y-14)**2>34)
        else:
            if kind!=3:
                for q in range(12):
                    t=q*math.pi/6; 
                    for u in (r+3+frame*2,r+4+frame*2): dot(75+math.cos(t)*u,17+math.sin(t)*u,c)
            disc(75,17,r,r,c); disc(73,15,r*.6,r*.6,mix(c,(255,255,220),.6))
    for x in range(W):
        y=hz-9+int(4*math.sin(x/11)+2*math.sin(x/5+1)); dot(x,y,hill1,1,max(0,hz-y)); y=hz-4+int(3*math.sin(x/8+2)); dot(x,y,hill2,1,max(0,hz-y))
    tuft=mix(g2,(20,60,40),.4) if kind!=6 else (190,208,232)
    for i in range(18):
        x,y=(i*37+5)%92+1,hz+4+(i*23)%(h-hz-8)
        for q in ((0,0),(-1,-1),(1,-1),(1,-2)): dot(x+q[0],y+q[1],tuft)
        if i%4==0 and kind in (1,2,3) and not night: dot(x+6,y,(255,255,255) if i%8 else (255,190,210)); dot(x+6,y+1,tuft)
    w_,s_=((146,152,190),(104,110,146)) if night else ((255,255,255),(206,226,244))
    if kind==1: cloud(12+frame*2,20,w_,s_)
    if kind==3: cloud(4+frame*2,12,w_,s_); cloud(56-frame*2,24,w_,s_,.9); cloud(26+frame*2,32,mix(w_,(150,160,180),.3),s_,.8)
    if kind in (4,5,6):
        l,d=((158,166,190),(118,126,154)) if kind!=5 else ((92,96,124),(64,68,96))
        for x,y in ((-6,8),(16,6),(42,9),(66,6),(86,9)): cloud(x,y,l,d,1.1)
    if kind in (4,5):
        for i in range(34 if kind==4 else 52): dot((i*23+6-frame*2)%W,(i*37+frame*27)%(h-18)+13,(160,210,255),1,4)
        for i in range(7): x=(i*23+frame*11)%W; y=hz+10+(i*17)%(h-hz-14); dot(x-1,y,(200,230,255),4)
    if kind==5 and frame==3:
        for x,y in ((60,14),(58,18),(56,22),(60,24),(64,24),(62,28),(60,32),(58,36),(56,40)): dot(x,y,(255,240,120),4,4)
    if kind==6:
        for i in range(40): dot((i*29+(frame+i)%2)%W,(i*37+frame*29)%(h-12)+10,(255,255,255),1+i%2,1+i%2)
    if kind==7:
        hz_=(92,96,124) if night else (226,230,236)
        g=[[mix(c,hz_,.46+(.3 if y%14<7 and (x+frame*9+y//14*27)%96<66 else 0)) for x,c in enumerate(r)] for y,r in enumerate(g)]
    if pads:
        for cx,cy,rx,ry in ((64,86,31,8),(34,150,33,9)): disc(cx,cy,rx,ry,mix(g2,(20,50,40),.35)); disc(cx,cy-1.4,rx-1,ry-1.4,mix(g1,(255,255,190),.3)); disc(cx,cy-1.4,rx-6,ry-3.4,mix(g1,(255,255,200),.45))
    return g
