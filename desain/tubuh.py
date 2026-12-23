"""Shared body, faces and ornaments for the 64x64 pets."""
import math
from art import *
def mk(h):
    c=[int(h[i:i+2],16) for i in (0,2,4)]; m=lambda t,k: tuple(round(a+(b-a)*k) for a,b in zip(c,t))
    return [m((255,255,244),.68),m((255,250,230),.34),tuple(c),m((70,36,110),.34),m((40,22,84),.6),m((18,12,40),.84)]
WHITE=mk('dfe6f0'); BLACK=mk('4a4866'); GREY=mk('8c94a8'); ORANGE=mk('f89030'); FIRE=mk('f05828'); SKY=mk('58b0f0'); DEEP=mk('3068c0'); TEAL=mk('38b8b0')
VIOLET=mk('8858c8'); LIME=mk('88d040'); GREEN=mk('48a850'); BROWN=mk('a87040'); SAND=mk('e8c078'); ROSE=mk('f890b0'); CRIM=mk('c83048'); ICE=mk('a8e0f8'); STONE=mk('98908c'); PEARL=mk('f0dce8'); INDIGO=mk('4848a8')
GEO={'baby':((32,42,18,15),None),'teen':((33,29,16,13),(32,48,12,11)),'adult':((33,25,15,12),(32,46,13,13)),'big':((34,24,14.5,11.5),(33,43,18.5,16)),'slim':((33,25,14,11.5),(32,45,9.5,12.5))}
COL={'green':((40,120,110),(96,216,176)),'blue':((40,80,190),(110,200,255)),'red':((180,24,48),(255,150,60)),'gold':((190,110,16),(255,220,90)),'violet':((100,50,180),(200,150,255)),'brown':((110,60,30),(210,140,80)),'pink':((190,50,120),(255,160,210))}
FIERCE=("kk... kkkk. kwkkk kwkgk .kgt. ..k..","...kk .kkkk kkwkk kkwkg .kgt. ..k..")
SLIT=("k..... kkk... kggkk. kgtgk. .kkk..","....k. ..kkkk kkggk. kkgtgk .kkkk.")
def look(a,x1,x2,y,kind,col):
    g,t=COL[col]; pal=dict(EP,g=g,t=t)
    if kind=='joy':
        for x in (x1,x2): a.stamp(x,y+2,"..kk.. .kkkk. kk..kk k....k",pal)
    elif kind=='calm':
        for x in (x1,x2): a.stamp(x,y+3,"k....k kk..kk .kkkk.",pal)
    else:
        L_,R_={'cute':(BIG[1],BIG[0]),'fierce':FIERCE,'slit':SLIT}[kind]; dy=0 if kind=='cute' else 2; a.stamp(x1,y+dy,L_,pal); a.stamp(x2,y+dy,R_,pal)
MOUTH={'smile':"m..m .mm.",'open':"mmmm .nn.",'fang':"k....k .kkkk. .w..w.",'grin':"kkkkkk .wkkw.",'cat':"k..k..k .kk.kk.",'flat':"kkkk",'none':"."}
def mon(geo,R,B=CREAM,feet=None,arms='arm',A=None,back=None,ears=None,mid=None,face=None,front=None,eye=('cute','green'),mouth='smile',my=0,cheek=True,belly=True):
    a=Art(); h,t=GEO[geo]; F_=feet or R; A=A or R
    if back: back(a,h,t)
    if ears: ears(a,h)
    hx,hy,rx,ry=h
    if t is None:
        a.E(23,58,5.5,3.6,F_); a.E(42,58,6,3.8,F_); a.E(*h,R)
        if belly: a.E(hx+2,hy+7,11,7,B,0,.05,False)
    else:
        tx,ty,sx,sy=t; w=sx*.66; fy=59 if geo!='big' else 58
        a.E(tx-w,fy,sx*.5,3.8 if geo!='big' else 5,F_); a.E(tx+w+1,fy,sx*.52,4 if geo!='big' else 5.2,F_)
        a.E(tx,ty,sx,sy,R)
        if belly: a.E(tx+2.5,ty+2,sx*.64,sy*.76,B,0,.05,False)
        y=ty-2; q=1.5 if geo=='big' else 1
        if arms=='arm': a.E(tx-sx+.5,y,3.6*q,7*q,A,28 if q==1 else 12); a.E(tx+sx,y,3.6*q,7*q,A,-32 if q==1 else -12)
        elif arms=='flip': a.leaf(tx-sx+4,y-7,tx-sx-8,y+11,4.4*q,A,2,rib=False); a.leaf(tx+sx-4,y-7,tx+sx+8,y+11,4.4*q,A,-2,rib=False)
        elif arms=='wing': a.leaf(tx-sx+5,y-6,tx-sx-9,y+8,5.5*q,A,3); a.leaf(tx+sx-5,y-6,tx+sx+9,y+8,5.5*q,A,-3)
        if mid: mid(a,h,t)
        a.E(*h,R)
    if face: face(a,h)
    ey=round(hy-5)+(1 if t else 0); x0=round(hx)-7
    look(a,x0,x0+12,ey-(0 if t else 0),*eye)
    if mouth!='none':
        m=MOUTH[mouth]; a.stamp(round(hx)+1-len(m.split()[0])//2+1,round(hy+5+my),m,EP)
    if cheek: blush(a,(x0-4,round(hy+3)),(x0+18,round(hy+3)))
    if front: front(a,h,t)
    return a
# ornaments ------------------------------------------------------------
def fan(a,cx,cy,r0,r1,angs,w,r,rib=True,fat=.55):
    for g in angs:
        t=math.radians(g); a.leaf(cx+math.cos(t)*r0,cy+math.sin(t)*r0,cx+math.cos(t)*r1,cy+math.sin(t)*r1,w,r,0,fat,rib)
def spikes(a,r,*q,w=3):
    for x0,y0,x1,y1 in q: a.leaf(x0,y0,x1,y1,w,r,0,.3,False)
def pair(f,cx=33):                                              # draw once per side
    f(lambda x:x); f(lambda x:2*cx-x)
def flame(a,x,y,s,r=FIRE):
    a.leaf(x-s*.35,y,x-s*.75,y-s*1.3,s*.5,r,0,.35,False); a.leaf(x+s*.35,y,x+s*.7,y-s*1.5,s*.5,r,0,.35,False); a.leaf(x,y+s*.3,x,y-s*2,s*.66,r,0,.35,False); a.leaf(x,y+s*.25,x,y-s*1.05,s*.38,GOLD,0,.35,False)
def drops(a,*q):
    for x,y in q: a.stamp(x,y,".c. ccb cwc .c.",EP)
def gem(a,x,y,r,s=3): a.poly([(x,y-s-1),(x+s,y),(x,y+s+1),(x-s,y)],r,.1)
def batwing(a,s,x,y,k,r,m):                                    # s maps x to its side
    P=lambda u,v:(s(x-u*k),y+v*k)
    a.poly([P(0,0),P(14,-17),P(25,-12),P(27,4),P(20,1),P(16,9),P(10,4),P(5,10)],m)
    for u,v in ((25,-12),(27,4),(16,9)): a.leaf(*P(12,-14),*P(u,v),1.3,r,0,.3,False)
    a.leaf(*P(0,1),*P(15,-18),2.2,r,0,.4,False)
def crown(a,x,y,w,r=GOLD,g=CRIM):
    a.poly([(x-w,y+4),(x-w-1,y-4),(x-w*.5,y),(x,y-7),(x+w*.5,y),(x+w+1,y-4),(x+w,y+4)],r); gem(a,x,y+1,g,1.8)
def bigtail(a,pts,r,tip=None,k=1.0):
    n=len(pts)
    for i,(x,y,w) in enumerate(pts): a.E(x,y,w*k,w*k,tip if tip and i>=n-2 else r,edge=True)
def tube(a,pts,r,tip=None,cut=.7,bands=None):
    """One smooth tapering tail through (x, y, half width); tip colours the end, bands alternates."""
    P=[pts[0]]+list(pts)+[pts[-1]]; C=[]
    for i in range(1,len(P)-2):
        for k in range(12):
            t=k/12; C.append(tuple(.5*(2*P[i][j]+(P[i+1][j]-P[i-1][j])*t+(2*P[i-1][j]-5*P[i][j]+4*P[i+1][j]-P[i+2][j])*t*t+(3*P[i][j]-P[i-1][j]-3*P[i+1][j]+P[i+2][j])*t**3) for j in (0,1,2)))
    C.append(tuple(pts[-1])); near={}
    for y in range(N):
        for x in range(N):
            b=min((math.hypot(x+.5-cx,y+.5-cy)/max(w,.8),i) for i,(cx,cy,w) in enumerate(C))
            if b[0]<1: near[x,y]=b
    def nrm(x,y):
        d,i=near[int(x),int(y)]; cx,cy,w=C[i]; u,v=(x-cx)/w,(y-cy)/w; return u,v,math.sqrt(max(0,1-u*u-v*v))
    n=len(C)
    if bands or tip:
        full=set(near); a.part(lambda x,y:(int(x),int(y)) in full,nrm,r)
        sel={q for q in full if (tip and near[q][1]>n*cut) or (bands and near[q][1]//9%2)}
        old={q:a.p[q] for q in sel}; edge={q for q in full if any((q[0]+i,q[1]+j) not in full for i,j in ((1,0),(-1,0),(0,1),(0,-1)))}
        a.part(lambda x,y:(int(x),int(y)) in sel-edge,nrm,tip or bands,edge=False)
    else: a.part(lambda x,y:(int(x),int(y)) in near,nrm,r)
