"""Contact sheet: python lembar.py out.png hewan1 ayam kadal ..."""
import sys,importlib
from PIL import Image, ImageDraw, ImageFont
from art import N
def pic(a,k):
    im=Image.new('RGBA',(N,N))
    for (x,y),c in a.p.items():
        if 0<=x<N and 0<=y<N: im.putpixel((x,y),tuple(c)+(255,))
    return im.resize((N*k,N*k),0)
def sheet(rows,k=3):
    w=N*k+10; o=Image.new('RGB',(9*w+10,len(rows)*(w+24)+10),(58,66,96)); d=ImageDraw.Draw(o); f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',19)
    for j,row in enumerate(rows):
        for i,(n,fn) in enumerate(row): im=pic(fn(),k); o.paste(im,(10+i*w,8+j*(w+24)),im); d.text((10+i*w+N*k/2,8+j*(w+24)+N*k+11),n,(255,240,190),f,anchor='mm')
    return o
if __name__=='__main__':
    m=importlib.import_module(sys.argv[2]); sheet([getattr(m,n) for n in sys.argv[3:]]).save(sys.argv[1])
