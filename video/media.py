"""Turns the recorded screens into clips, and draws the other pictures the video needs.

  python video/media.py <recorded dir>      needs Pillow, numpy and ffmpeg, and dist/pet.bin
"""
import io, json, math, random, struct, subprocess, sys, wave, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE=Path(__file__).parent; OUT=HERE/'media'; REC=Path(sys.argv[1]) if len(sys.argv)>1 else None
Z=zipfile.ZipFile(HERE.parent/'dist/pet.bin'); K=2; FPS=30; cache={}
def load(n):
    if n in cache: return cache[n]
    b=Z.read('assets/'+n); w,h=struct.unpack_from('<HH',b,12); pal=np.frombuffer(b[64:1088],np.uint8).reshape(256,4)[:,[2,1,0,3]]; px=b[1088:]
    if b[2]==9:
        a=np.frombuffer(px,np.uint8).reshape(-1,2); idx=np.repeat(a[:,1],(a[:,0]&127).astype(int)+1)
    else: idx=np.frombuffer(px,np.uint8)
    cache[n]=Image.fromarray(pal[idx].reshape(h,w,4),'RGBA'); return cache[n]
def big(n,k):
    key=(n,k)
    if key not in cache: im=load(n); cache[key]=im.resize((im.width*k,im.height*k),0)
    return cache[key]
fonts={}
def font(s): return fonts.setdefault(s,ImageFont.truetype(str(HERE/'fonts/Roboto-Regular.ttf'),s*K))
rgb=lambda c:((c>>16)&255,(c>>8)&255,c&255)
def screen(shot):
    ws=shot['w']
    im=Image.new('RGB',(192*K,490*K)); d=ImageDraw.Draw(im)
    for w in ws:
        t=w['type']
        if t=='IMG':
            s=big(w['src'],K); im.paste(s,(round(w['x']*K),round(w['y']*K)),s)
        elif t=='IMG_LEVEL' and shot['sky']>=0:                  # the band itself picks the picture of the weather right now
            s=big(w['image_array'][shot['sky']],K); im.paste(s,(round(w['x']*K),round(w['y']*K)),s)
        elif t=='FILL_RECT': d.rounded_rectangle((w['x']*K,w['y']*K,(w['x']+w['w'])*K-1,(w['y']+w['h'])*K-1),w['radius']*K,rgb(w['color']))
        elif t=='TEXT' and w.get('text'):
            f=font(w['text_size']); rows=[]
            for q in w['text'].split('\n'):
                row=''
                for word in q.split(' '):
                    if row and w.get('text_style')=='WRAP' and f.getlength(row+' '+word)>w['w']*K: rows.append(row); row=word
                    else: row=row+' '+word if row else word
                rows.append(row)
            a={'LEFT':'lm','RIGHT':'rm'}.get(w['align_h'],'mm'); x=(w['x']+{'lm':0,'rm':w['w'],'mm':w['w']/2}[a])*K; lh=w['text_size']*1.41*K
            top=w['y']*K+(0 if w.get('align_v')=='TOP' else (w['h']*K-lh*len(rows))/2)
            for n,r in enumerate(rows): d.text((x,top+(n+.5)*lh),r,rgb(w['color']),f,anchor=a)
    return im
def clip(name):
    film=json.loads((REC/(name+'.json')).read_text()); end=film[-1]['t']/1000
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','384x980','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','12','-preset','medium','-threads','2','-g','15','-movflags','+faststart',str(OUT/(name+'.mp4'))],stdin=subprocess.PIPE)
    i=0; raw=None; last=-1
    for f in range(round((end+5)*FPS)+1):                          # the last screen stays for a while
        while i+1<len(film) and film[i+1]['t']<=f*1000/FPS+1: i+=1
        if i!=last: raw=screen(film[i]).tobytes(); last=i
        p.stdin.write(raw)
    p.stdin.close(); assert p.wait()==0; return name,round(end,1)
def backdrop():                                                   # 480 x 270 pixels, shown four times as large
    rnd=random.Random(4); W,H,hz=480,270,176; im=Image.new('RGB',(W,H)); px=im.load()
    sky=[(104,180,244),(128,196,248),(156,212,250),(188,228,252),(212,240,252)]; g=[(152,216,104),(136,204,92),(116,190,84),(96,174,76)]
    def band(c,t,x,y): i=min(len(c)-1,int(t)); return c[min(len(c)-1,i+(1 if t-i>.78 and (x+y)%2 else 0))]
    for y in range(H):
        for x in range(W): px[x,y]=band(sky,y/hz*4.99,x,y) if y<hz else band(g,(y-hz)/(H-hz)*3.99,x,y)
    for x in range(W):
        for y in range(hz-22+int(12*math.sin(x/47)+5*math.sin(x/19+1)),hz): px[x,y]=(112,184,168)
        for y in range(hz-9+int(6*math.sin(x/31+2)+3*math.sin(x/13)),hz): px[x,y]=(80,160,116)
    for _ in range(150):
        x,y=rnd.randrange(3,W-3),rnd.randrange(hz+5,H-3)
        for q in ((x,y),(x-1,y-1),(x+1,y-1),(x+1,y-2)): px[q]=(68,146,66)
    im.resize((1920,1080),0).save(OUT/'world.png')
    c=Image.new('RGBA',(76,30)); d=ImageDraw.Draw(c)
    for x,y,r in ((16,19,9),(34,13,12),(52,17,10),(64,21,7)): d.ellipse((x-r,y-r*.8,x+r,y+r*.8),fill=(248,252,255,255))
    d.rectangle((0,25,76,30),fill=(0,0,0,0)); d.rectangle((10,23,68,24),fill=(204,228,246,255)); c.resize((456,180),0).save(OUT/'cloud.png')
def sprites():
    for i in range(80): big(f'p{i}.png',1).save(OUT/f'p{i}.png')
    for b in range(8):
        for e in range(8): big(f'm{b}{e}.png',1).transpose(Image.FLIP_LEFT_RIGHT).save(OUT/f'm{b}{e}.png')
    for n in ('b_nasi','b_suntik','b_walk','b_play','b_w4','b_task','b_eggs','b_book','b_compass','b_hall','b_bell1','heart','note','icon'): big(n+'.png',3).save(OUT/(n+'.png'))
def job(n): return clip(n) if n not in ('backdrop','sprites') else (globals()[n](),n)
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    for f in (HERE/'phone').glob('*.mp4'): (OUT/f.name).write_bytes(f.read_bytes())     # filmed from the phone app
    todo=['battle','evolve','hatch','feed','meds','fly','jump','catch','rain','forecast','night','quests','nav','sync','backdrop','sprites']
    with ProcessPoolExecutor(4) as pool:
        for r in pool.map(job,todo): print(*r,flush=True)
