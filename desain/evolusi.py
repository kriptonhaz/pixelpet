"""Previews: the evolution scene as an animation."""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw
from mock import F, spr, round_
from art import *
OUT=Path(__file__).parent.parent/'docs'
def white(im,c=(255,255,255)):
    o=Image.new('RGBA',im.size,c+(0,)); o.putalpha(im.getchannel('A')); return Image.composite(Image.new('RGBA',im.size,c+(255,)),Image.new('RGBA',im.size),im.getchannel('A'))
def scene(old,new,name,kind,path=None):
    a,b=spr(old,3),spr(new,3); wa,wb=white(a),white(b); fr=[]; rnd=random.Random(2)
    P=[(rnd.randrange(8,184),rnd.randrange(200),rnd.choice((2,3,4))) for _ in range(16)]
    def frame(im,msg,bg=(16,20,48),spark=0,burst=0,flash=0,ms=100,ring=0,sub=''):
        o=Image.new('RGB',(192,490),bg); d=ImageDraw.Draw(o)
        if burst:
            for k in range(12):
                t=k*math.pi/6+burst*.09
                d.polygon([(96,226),(96+300*math.cos(t),226+300*math.sin(t)),(96+300*math.cos(t+.24),226+300*math.sin(t+.24))],fill=(40,72,128))
        if ring: d.ellipse((96-ring,226-ring,96+ring,226+ring),outline=(150,220,255),width=6)
        if spark:
            for x,y,s in P: yy=330-(y+spark*9)%210; d.rectangle((x,yy,x+s,yy+s),fill=(160,230,255) if s<4 else (255,240,160))
        if im: o.paste(im,(0,130),im)
        if flash: o=Image.blend(o,Image.new('RGB',o.size,(255,255,255)),flash); d=ImageDraw.Draw(o)
        d.text((96,372),msg,(40,44,72) if flash>.6 else (255,255,255),F(17),anchor='mm'); d.text((96,398),sub,(255,224,138),F(15,0),anchor='mm')
        fr.append((round_(o),ms))
    frame(a,'What?',ms=900)
    for i in range(8): frame(a if i%2 else wa,f'{name} is evolving!',spark=i+1,ms=160)
    n=9; gaps=[6,5,4,3,3,2,2,1,1,1,1,1,1,1]
    for i,g in enumerate(gaps):
        for q in range(g): frame(wb if i%2 else wa,f'{name} is evolving!',spark=n,ring=20+(n*14)%110); n+=1
    for v in (.35,.7,1,1): frame(wb,'',flash=v)
    for v in (.8,.5,.2): frame(b,'',bg=(24,44,92),flash=v,burst=1)
    for i in range(26): frame(b,'Congratulations!',bg=(24,44,92),burst=i+2,spark=i+1,sub=f'{name} became {kind}!')
    if not path: return fr
    pal=[f.quantize(128,dither=0) for f,_ in fr]
    pal[0].save(path,save_all=True,append_images=pal[1:],duration=[m for _,m in fr],loop=0,disposal=1); return fr
if __name__=='__main__':
    fr=scene(teen,lotus,'Basil','Nymphea',OUT/'animasi-evolusi.gif'); print(len(fr),'frames',sum(m for _,m in fr)/1000,'s')
    s=Image.new('RGB',(6*200,494),(58,60,70))
    for i,k in enumerate((0,3,14,30,43,60)): s.paste(fr[k][0],(i*200+4,2))
    s.save(sys.argv[1])
