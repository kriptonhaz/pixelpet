"""Every pet and form on one sheet, plus checks on the pictures."""
import sys, zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent))
from PIL import Image, ImageDraw
from build import tga
from lembar import pic
from mock import F
import art, hewan1 as p, hewan2 as q
tunas=list(zip(('Budling','Sprigg','Florabel','Robur','Spinoir','Nymphea','Solara','Lunaflor','Arborion'),(art.baby,art.teen,art.bloom,art.oak,art.thorn,art.lotus,art.solar,art.moonlit,art.kalpataru)))
PETS=[('Sprout',tunas),('Chick',p.ayam),('Gecko',p.kadal),('Cat',p.kucing),('Penguin',q.pinguin),('Axolotl',q.axolotl),('Fox',q.rubah),('Dragon',q.naga)]
HEAD=[('Baby',''),('Teen','level 10'),('Joyful','plays a lot'),('Mighty','healthy, walks'),('Shadow','neglected'),('Rain','weather'),('Sun','weather'),('Rare','1 in 8 chance'),('Legend','level 40, 50 wins')]
TINT=[(48,56,84)]*2+[(96,56,82),(82,66,48),(56,46,86),(34,82,108),(122,74,30),(52,58,114),(28,86,76)]
if __name__=='__main__':
    k=2; w,h,x0,y0=150,160,110,86; o=Image.new('RGB',(x0+9*w+10,y0+8*h+10),(30,34,50)); d=ImageDraw.Draw(o); total=0; seen={}; names=set()
    for i,(a,b) in enumerate(HEAD):
        d.rounded_rectangle((x0+i*w+3,8,x0+i*w+w-3,y0+8*h),14,fill=TINT[i]); d.text((x0+i*w+w/2,34),a,(255,224,138),F(21),anchor='mm'); d.text((x0+i*w+w/2,60),b,(206,212,234),F(13,0),anchor='mm')
    for j,(n,row) in enumerate(PETS):
        assert len(row)==9,n; d.text((x0/2,y0+j*h+h/2),n,(255,255,255),F(20),anchor='mm')
        for i,(name,fn) in enumerate(row):
            a=fn(); im=pic(a,k); o.paste(im,(int(x0+i*w+(w-128)/2),y0+j*h),im); d.text((x0+i*w+w/2,y0+j*h+142),name,(255,255,255),F(16),anchor='mm')
            key=bytes(im.tobytes()); assert key not in seen and name not in names,name; seen[key]=1; names.add(name)
            box=im.getbbox(); assert box[3]>=118,(name,box); g=pic(a,3); total+=len(zlib.compress(tga(192,192,list(g.getdata())),9))
    o.save(Path(__file__).parent.parent/'docs/semua-hewan.png'); assert all(n.isalpha() and len(n)<=10 for n in names); print(len(names),'forms, all different; one pose each, zipped',total//1024,'KB')
