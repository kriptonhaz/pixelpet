"""Fonts, sprites, scenery and panels shared by the previews."""
import random
from PIL import Image, ImageDraw, ImageFont
from art import *
F=lambda s,b=1: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',s,index=b)
def spr(f,k,flip=False):
    im=Image.new('RGBA',(64,64))
    for (x,y),c in f().p.items():
        if 0<=x<64 and 0<=y<64: im.putpixel((x,y),c+(255,))
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.resize((64*k,64*k),0)
def field(h):                                                    # 96 wide, shown at 2x
    im=Image.new('RGB',(96,h)); d=ImageDraw.Draw(im); hz=int(h*.42); rnd=random.Random(4)
    sky=[(88,168,240),(120,190,248),(152,210,250),(190,230,252)]
    for y in range(hz):
        t=y/hz*3.999
        for x in range(96):
            i=int(t); i=min(3,i+(1 if t-i>.72 and (x+y)%2 else 0)); im.putpixel((x,y),sky[i])
    for x,y,w in ((8,12,22),(62,24,26)):
        for dx,dy,r in ((0,0,4),(w*.3,-3,6),(w*.65,-1,5),(w,1,3)): d.ellipse((x+dx-r,y+dy-r*.7,x+dx+r,y+dy+r*.7),fill=(248,252,255))
        d.line((x-2,y+4,x+w+1,y+4),fill=(200,226,246))
    for x in range(96):
        y=hz-9+int(4*math.sin(x/11)+2*math.sin(x/5+1)); d.line((x,y,x,hz),fill=(96,168,152)); 
        y=hz-4+int(3*math.sin(x/8+2)); d.line((x,y,x,hz),fill=(64,144,104))
    g=[(152,216,104),(128,200,88),(104,184,80),(84,164,72)]
    for y in range(hz,h):
        t=(y-hz)/(h-hz)*3.999
        for x in range(96): i=int(t); i=min(3,i+(1 if t-i>.7 and (x+y)%2 else 0)); im.putpixel((x,y),g[i])
    for _ in range(26):
        x,y=rnd.randrange(2,93),rnd.randrange(hz+4,h-3); c=(60,136,60)
        for q in ((x,y),(x-1,y-1),(x+1,y-1),(x+1,y-2)): im.putpixel(q,c)
    return im
def pad(d,cx,cy,rx,ry):
    d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=(72,140,64)); d.ellipse((cx-rx+1,cy-ry,cx+rx-1,cy+ry-2),fill=(176,224,112)); d.ellipse((cx-rx+5,cy-ry+1,cx+rx-5,cy+ry-3),fill=(196,236,136))
def bar(d,x,y,w,v,c): d.rounded_rectangle((x,y,x+w,y+7),3,fill=(48,52,72)); v>.015 and d.rounded_rectangle((x+1,y+1,x+1+max(3,(w-2)*v),y+6),2,fill=c)
def panel(d,x,y,w,name,lv,hp,xp=None):
    h=36 if xp is None else 42
    d.rounded_rectangle((x,y,x+w,y+h),7,fill=(40,48,72)); d.rounded_rectangle((x+2,y+2,x+w-2,y+h-2),6,fill=(250,248,228))
    d.text((x+8,y+12),name,(48,48,72),F(14),anchor='lm'); d.text((x+w-8,y+12),'Lv%d'%lv,(48,48,72),F(13),anchor='rm')
    bar(d,x+8,y+22,w-16,hp,(72,200,96) if hp>.5 else (248,192,48) if hp>.2 else (232,72,64))
    if xp is not None: d.rectangle((x+8,y+33,x+w-8,y+35),fill=(200,200,190)); d.rectangle((x+8,y+33,x+8+(w-16)*xp,y+35),fill=(72,152,240))
def btn(d,x,y,w,h,t,sub,c,on=True):
    dark=tuple(int(v*.6) for v in c); d.rounded_rectangle((x,y,x+w,y+h),11,fill=dark); d.rounded_rectangle((x,y,x+w,y+h-4),11,fill=c)
    ink=(255,255,255) if on else (150,152,170); d.text((x+w/2,y+(h-4)/2-(6 if sub else 0)),t,ink,F(15),anchor='mm')
    if sub: d.text((x+w/2,y+(h-4)/2+9),sub,ink,F(11,0),anchor='mm')
def round_(im):
    m=Image.new('L',im.size); ImageDraw.Draw(m).rounded_rectangle((0,0,191,489),94,fill=255); o=Image.new('RGB',im.size,(58,60,70)); o.paste(im,(0,0),m); return o
