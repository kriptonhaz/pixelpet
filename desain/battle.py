"""Renders a simulated battle: python battle.py frames|video out"""
import math, random, subprocess, sys
from PIL import Image, ImageDraw
from mock import F, field, pad, panel, btn, round_
from lembar import pic
import art, hewan2
from evolusi import scene
FPS=25; W_,H_=192,490; GY=(0,166)
BUMP=(208,120,72); LEAFC=(64,160,80); WATER=(56,140,216); FIREC=(224,84,48); LOCK=(62,66,90); RUN=(96,104,132)
def spr(f,flip=False):
    im=pic(f(),2); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def tint(im,c): return Image.composite(Image.new('RGBA',im.size,c+(255,)),Image.new('RGBA',im.size),im.getchannel('A'))
def scenery(kind):
    g=field(166); d=ImageDraw.Draw(g); pad(d,64,86,31,8); pad(d,34,150,33,9)
    if kind=='dusk':
        r,gg,b=g.split(); g=Image.merge('RGB',(r.point(lambda v:min(255,int(v*.9+44))),gg.point(lambda v:int(v*.68+10)),b.point(lambda v:int(v*.66+22))))
    return g.resize((192,332),0)
class Fight:
    def __init__(s,me,name,lv,hp,foe,fname,flv,skills,kind='day',xp=.2):
        s.me,s.foe=spr(me),spr(foe,True); s.name,s.lv,s.hp,s.fname,s.flv,s.fhp=name,lv,hp,fname,flv,1.0; s.skills=skills; s.xp=xp; s.bg=scenery(kind)
        s.m=[0,0]; s.f=[0,0]; s.hide=set(); s.white=set(); s.msg=''; s.menu=False; s.press=-1; s.fx=None; s.shake=0; s.frames=[]; s.cut=0; s.panels=True; s.drop={'m':0,'f':0}; s.buzz=0
    def snap(s,n=1):
        for _ in range(n):
            o=Image.new('RGB',(W_,H_),(24,28,46)); ox=0
            if s.shake: ox=random.choice((-3,0,3)); s.shake-=1
            o.paste(s.bg,(ox,0))
            for k,im,(x,y) in (('f',s.foe,(64+s.f[0],50+s.f[1])),('m',s.me,(2+s.m[0],182+s.m[1]))):
                if k in s.hide: continue
                if k in s.white: im=tint(im,(255,255,255))
                cut=s.drop[k]; im=im.crop((0,0,128,128-cut)) if cut else im
                if im.height>0: o.paste(im,(int(x)+ox,int(y)+cut),im)
            d=ImageDraw.Draw(o)
            if s.fx: s.fx(d,o)
            if s.panels: panel(d,33,20,126,s.fname,s.flv,max(0,s.fhp)); panel(d,94,186,96,s.name,s.lv,max(0,s.hp),min(1,s.xp))
            d.rectangle((0,316,191,489),fill=(24,28,46))
            if s.menu:
                d.text((96,333),s.msg,(255,255,255),F(14,0),anchor='mm')
                for i,(t,u,c,on) in enumerate(s.skills):
                    btn(d,8+(i%2)*90,350+(i//2)*50+(2 if s.press==i else 0),86,46,t,u,tuple(min(255,v+50) for v in c) if s.press==i else c,on)
            else:
                d.rounded_rectangle((10,328,182,428),12,fill=(250,248,228)); d.rounded_rectangle((13,331,179,425),10,outline=(88,120,184),width=2)
                for i,l in enumerate(s.msg.split('\n')): d.text((24,358+i*30),l,(48,48,72),F(19),anchor='lm')
            if s.cut:
                for k in range(8):
                    w=int(W_*s.cut); y=k*62; d.rectangle((0,y,w,y+61) if k%2 else (W_-w,y,W_,y+61),fill=(8,8,16))
            s.frames.append((round_(o),s.buzz>0)); s.buzz=max(0,s.buzz-1)
    def say(s,t,hold=16):
        s.menu=False
        for i in range(2,len(t)+1,2): s.msg=t[:i]; s.snap()
        s.msg=t; s.snap(hold)
    def intro(s,x):
        s.panels=False; s.msg=''; s.f=[140,0]; s.m=[-140,0]
        for i in range(10): s.cut=1-i/10; s.snap()
        s.cut=0
        for i in range(16): t=(1-(i+1)/16)**2; s.f[0]=140*t; s.m[0]=-140*t; s.snap()
        s.panels=True; s.buzz=8; s.say(x,16)
    def choose(s,i,wait=20):
        s.menu=True; s.msg='What will %s do?'%s.name; s.snap(wait); s.press=i; s.snap(7); s.press=-1; s.menu=False
    def lunge(s,me=True):
        q,a,b=(s.m,1,-1) if me else (s.f,-1,1)
        for t in (-4,-8,-9,6,26,42): q[0]=a*t; q[1]=b*max(0,t)*.5; s.snap()
    def back(s,me=True):
        q=s.m if me else s.f; x,y=q
        for i in range(1,7): q[0]=x*(1-i/6); q[1]=y*(1-i/6); s.snap()
    def hit(s,who,dmg,word='',big=False):
        cx,cy=(128,116) if who=='f' else (64,250); s.buzz=10 if who=='m' or big else 5; s.shake=8 if big else 4; h0=s.fhp if who=='f' else s.hp; old=s.fx
        for i in range(18):
            r=8+i*5
            def fx(d,o,i=i,r=r):
                if i<6:
                    for k in range(8): a=k*math.pi/4+.3; d.line((cx+math.cos(a)*r*.5,cy+math.sin(a)*r*.5,cx+math.cos(a)*r,cy+math.sin(a)*r),fill=(255,248,170),width=4)
                y=cy-34-i*1.6
                for q in ((-1,0),(1,0),(0,-1),(0,1)): d.text((cx+q[0]*2,y+q[1]*2),'-%d'%dmg[1],(60,20,30),F(24 if big else 20),anchor='mm')
                d.text((cx,y),'-%d'%dmg[1],(255,232,120) if big else (255,255,255),F(24 if big else 20),anchor='mm')
            s.fx=fx; s.white={who} if i<3 else set(); s.hide={who} if 3<=i<13 and i%4<2 else set()
            v=h0-dmg[0]*min(1,i/13)
            if who=='f': s.fhp=v
            else: s.hp=v
            s.snap()
        s.fx=None; s.hide=set(); s.white=set(); s.snap(4)
        if word: s.say(word,16)
    def shots(s,me,draw,n=26):
        a,b=((70,238),(128,112)) if me else ((120,122),(62,248)); rnd=random.Random(5); P=[(rnd.uniform(0,.45),rnd.uniform(-16,16),rnd.uniform(-14,14)) for _ in range(13)]
        for i in range(n):
            t=i/(n-1)
            def fx(d,o,t=t):
                for dl,dx,dy in P:
                    u=(t-dl)/.55
                    if 0<u<1: draw(d,a[0]+(b[0]-a[0])*u+dx,a[1]+(b[1]-a[1])*u-math.sin(u*math.pi)*26+dy,u)
            s.fx=fx; s.snap()
        s.fx=None
    def faint(s):
        for i in range(0,129,10): s.drop['f']=i; s.snap()
        s.hide={'f'}; s.drop['f']=0; s.say('Wild %s\nfainted!'%s.fname,14)
    def gain(s,to,xp,lvl=False):
        s.say('%s gained\n%d XP!'%(s.name,xp),4); x0=s.xp; end=1 if lvl else to
        for i in range(1,17): s.xp=x0+(end-x0)*i/16; s.snap()
        if lvl:
            s.buzz=14; s.lv+=1; s.xp=0
            for i in range(20):
                def fx(d,o,i=i):
                    for k in range(7): x=16+k*17; y=300-((i*9+k*37)%130); d.rectangle((x,y,x+3,y+9),fill=(255,240,140))
                    d.text((66,176),'LEVEL UP!',(60,40,20),F(20),anchor='mm'); d.text((65,175),'LEVEL UP!',(255,232,96),F(20),anchor='mm')
                s.fx=fx; s.white={'m'} if i in (0,1,4,5) else set(); s.snap()
            s.fx=None; s.white=set(); s.xp=to; s.say('%s reached\nlevel %d!'%(s.name,s.lv),14)
        else: s.snap(8)
    def out(s):
        for i in range(11): s.cut=i/10; s.snap()
def leaf(d,x,y,u): a=u*9; dx,dy=math.cos(a)*8,math.sin(a)*8; d.polygon([(x-dx,y-dy),(x+dy*.5,y-dx*.5),(x+dx,y+dy),(x-dy*.5,y+dx*.5)],fill=(120,216,72),outline=(24,88,48))
def fire(d,x,y,u): r=8+3*math.sin(u*20); d.ellipse((x-r,y-r,x+r,y+r),fill=(240,88,40)); d.ellipse((x-r*.6,y-r*.4,x+r*.6,y+r*.8),fill=(255,208,72))
def bub(d,x,y,u): d.ellipse((x-7,y-7,x+7,y+7),fill=(96,192,248),outline=(24,72,152),width=2); d.rectangle((x-3,y-4,x-1,y-2),fill=(255,255,255))
def tide(s):
    for i in range(30):
        def fx(d,o,i=i):
            h=min(1,i/9)*(1 if i<20 else max(0,1-(i-20)/9)); top=176-86*h
            pts=[(x,top+(8*math.sin(x/13+i*.7)+4*math.sin(x/6-i*.5))*h) for x in range(0,193,4)]
            if h>0: d.polygon(pts+[(192,176),(0,176)],fill=(48,136,216)); d.line(pts,fill=(224,248,255),width=5); d.line([(x,y+16) for x,y in pts if y+16<176] or [(0,0),(0,0)],fill=(120,200,248),width=3)
            for k in range(6): art_x=(k*37+i*5)%190; y=top-10-(i*3+k*11)%26; d.ellipse((art_x,y,art_x+6,y+6),fill=(248,160,200) if k%2 else (200,240,255))
        s.fx=fx; s.f[0]=random.choice((-3,3)) if 9<i<22 else 0; s.snap()
    s.fx=None; s.f[0]=0
def film():
    random.seed(3); fr=[]
    a=Fight(art.teen,'Basil',11,.9,art.shroom,'Shroomi',9,[('Bump','',BUMP,True),('???','Lv 12',LOCK,False),('???','Evolve',LOCK,False),('Run','',RUN,True)],xp=.7)
    a.intro('A wild Shroomi\nappeared!'); a.choose(0); a.say('Basil used\nBump!',4); a.lunge(); a.hit('f',(.42,14)); a.back()
    a.say('Shroomi used\nBump!',4); a.lunge(False); a.hit('m',(.22,9)); a.back(False)
    a.choose(0,14); a.say('Basil used\nBump!',4); a.lunge(); a.hit('f',(.6,21),big=True); a.back(); a.say('Critical hit!',10); a.faint(); a.gain(.12,48,True)
    a.buzz=14; a.say('New skill:\nLeaf Lash!',12); a.skills[1]=('Leaf Lash','leaf',LEAFC,True); a.menu=True; a.msg='Skill unlocked!'
    for i in range(24): a.press=1 if i%8<4 else -1; a.snap()
    a.press=-1; a.out(); fr+=a.frames
    for im,ms in scene(art.teen,art.lotus,'Basil','Nymphea'): fr+=[(im,ms>=900 or im.getpixel((96,40))==(255,255,255))]*round(ms*FPS/1000)
    magma=dict(hewan2.axolotl)['Magmaro']
    b=Fight(art.lotus,'Basil',24,.95,magma,'Magmaro',25,[('Bump','',BUMP,True),('Leaf Lash','leaf',LEAFC,True),('Lotus Tide','water',WATER,True),('Run','',RUN,True)],'dusk',.45)
    b.intro('A wild Magmaro\nappeared!'); b.choose(1); b.say('Basil used\nLeaf Lash!',4); b.shots(True,leaf); b.hit('f',(.2,18),'Not very\neffective...')
    b.say('Magmaro used\nEmber Spit!',4); b.shots(False,fire); b.hit('m',(.38,34))
    b.choose(2,16); b.say('Basil used\nLotus Tide!',4); tide(b); b.hit('f',(.85,76),'Super effective!',True); b.faint(); b.gain(.86,132); b.say('Basil wins!',22); b.out(); return fr+b.frames
def canvas(im,buzz,i):
    o=Image.new('RGB',(720,1280),(44,48,66)); d=ImageDraw.Draw(o); x=(5 if i%2 else -5) if buzz else 0
    big=im.resize((480,1225),Image.NEAREST) if False else im.resize((384,980),Image.NEAREST)
    m=Image.new('L',(384,980)); ImageDraw.Draw(m).rounded_rectangle((0,0,383,979),188,fill=255)
    d.rounded_rectangle((252+x,-60,468+x,1340),70,fill=(30,32,44)); d.rounded_rectangle((146+x,128,574+x,1152),212,fill=(18,19,26)); d.rounded_rectangle((150+x,132,570+x,1148),208,outline=(70,74,96),width=3)
    o.paste(big,(168+x,150),m)
    if buzz:
        for k in (0,1): d.arc((96-k*34,560-k*30,176-k*34,720+k*30),120,240,fill=(255,224,138),width=6); d.arc((544+k*34,560-k*30,624+k*34,720+k*30),-60,60,fill=(255,224,138),width=6)
    return o
if __name__=='__main__':
    fr=film(); print(len(fr),'frames',len(fr)/FPS,'s')
    if sys.argv[1]=='frames':
        n=16; o=Image.new('RGB',(8*200,2*494),(58,60,70))
        for k in range(n): o.paste(fr[int((k+.6)*len(fr)/n)][0],((k%8)*200+4,(k//8)*494+2))
        o.save(sys.argv[2])
    else:
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','fast','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        for i,(im,b) in enumerate(fr): p.stdin.write(canvas(im,b,i).tobytes())
        p.stdin.close(); assert p.wait()==0
