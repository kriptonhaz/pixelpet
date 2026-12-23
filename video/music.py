"""The tune of the video, made here from square waves, a triangle and noise: 94 s at 120 beats a minute."""
import wave
from pathlib import Path
import numpy as np
R=44100; T=94; mix=np.zeros((T*R+R,2)); rnd=np.random.default_rng(5)
N=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def hz(n): k=N[n[0]]+(n[1]=='#'); return 440*2**((k-9)/12+int(n[-1])-4)
def put(t,s,v,pan=0):
    i=int(t*R); s=s*v; j=min(len(mix),i+len(s)); mix[i:j,0]+=(s*(1-max(0,pan)))[:j-i]; mix[i:j,1]+=(s*(1+min(0,pan)))[:j-i]
def env(n,d=6.,a=.004): t=np.arange(n)/R; return np.minimum(1,t/a)*np.exp(-t*d)*np.minimum(1,(n-np.arange(n))/(R*.01))
def pulse(f,d,duty=.25,decay=4): 
    t=np.arange(int(d*R))/R; h=sum(np.sin(np.pi*k*duty)/k*np.cos(2*np.pi*k*f*t) for k in range(1,int(min(18,9000/f))+1)); return h*env(len(t),decay)
def tri(f,d): t=np.arange(int(d*R))/R; return (2*np.abs(2*((t*f)%1)-1)-1)*env(len(t),2.2)
def noise(d,decay,lp=0):
    n=rnd.uniform(-1,1,int(d*R)); n=np.convolve(n,np.ones(lp)/lp,'same') if lp else n-np.roll(n,1)*.8; return n*env(len(n),decay,.001)
def kick(): t=np.arange(int(.16*R))/R; return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*env(len(t),16,.001)
def sweep(a,b,d): t=np.arange(int(d*R))/R; f=a*(b/a)**(t/d); return np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*env(len(t),1.2)
CH={'C':('C4','E4','G4','C5'),'G':('B3','D4','G4','B4'),'Am':('A3','C4','E4','A4'),'F':('A3','C4','F4','A4'),'Dm':('A3','D4','F4','A4'),'E':('G#3','B3','E4','G#4'),'Em':('B3','E4','G4','B4')}
CH={k:tuple(x.replace('G#3','G#3') for x in v) for k,v in CH.items()}
BASS={'C':'C2','G':'G1','Am':'A1','F':'F1','Dm':'D2','E':'E1','Em':'E2'}
happy=['C','G','Am','F']; dark=['Am','F','Dm','E']; soft=['F','G','Em','Am']
HOOK=[['E5','G5','C6','G5','A5','G5','E5',''],['D5','G5','B5','G5','A5','G5','D5',''],['C5','E5','A5','E5','G5','E5','C5','D5'],['F5','A5','C6','A5','G5','F5','E5','D5']]
FIGHT=[['A5','','A5','C6','B5','A5','E5',''],['F5','','F5','A5','G5','F5','C5',''],['D5','F5','A5','F5','D5','F5','A5','D6'],['E5','G#5','B5','G#5','E5','B4','E5','G#5']]
bars=T//2
for b in range(bars):
    t=b*2; fight=20<=t<38; build=38<=t<43; end=t>=88
    prog=dark if fight or build else soft if 62<=t<70 else happy; k=b%4; c=prog[k]
    for i in range(16):                                           # arpeggio
        put(t+i*.125,pulse(hz(CH[c][[0,1,2,3,2,1,2,3][i%8]]),.14,.5 if fight else .25,14),.05 if not end else .035,.35*(-1)**i)
    for i in range(8 if fight else 4):
        d=.25 if fight else .5; put(t+i*d,tri(hz(BASS[c])*(2 if i%2 else 1),d*.95),.3)
    if t>=2 and not build and not end:
        for i,n in enumerate((FIGHT if fight else HOOK)[k]):
            if n: put(t+i*.25,pulse(hz(n),.3,.5,5),.075 if t>=6 else .05)
            if n and t>=14: put(t+i*.25+.1875,pulse(hz(n),.2,.25,9),.02,.6)
    if t>=6 and not build and not end:
        for i in range(8):
            if i%4==0 or fight and i%2==0: put(t+i*.25,kick(),.42)
            if i%4==2: put(t+i*.25,noise(.16,22,3),.2)
            put(t+i*.25+.125,noise(.04,70),.035); put(t+i*.25,noise(.03,90),.025)
for i in range(40): put(38.4+4.6*(1-(1-i/40)**1.6),pulse(hz('A4')*2**(i/30),.1,.5,12),.045+.001*i)   # the pet flickers ever faster
put(42.4,sweep(180,1500,.6),.05); put(43,noise(1.2,4,6),.22)
for i,n in enumerate(('C5','E5','G5','C6','E6','G6')): put(43+i*.09,pulse(hz(n),1.1,.25,2.4),.09,(-.4,.4)[i%2])
for t in (6,14,20,46,54,62,70,80,88): put(t-.22,sweep(260,900,.2),.022); put(t,noise(.35,11,8),.12)
for t in (6.4,8.4,10.4,14.4,15,15.6,62.4,63,63.6): put(t,pulse(hz('C6'),.1,.25,20),.05); put(t+.06,pulse(hz('G6'),.14,.25,16),.05)
for i,n in enumerate(('C5','G5','C6','E6')): put(92+i*.12,pulse(hz(n),1.6,.25,2),.07)
mix=mix[:T*R]; m=np.ones(T*R); m[-R:]=np.linspace(1,0,R)**1.5; mix*=m[:,None]; mix=np.tanh(mix*1.5); mix*=.82/np.abs(mix).max()
with wave.open(str(Path(__file__).parent/'media/tune.wav'),'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix*32767).astype('<i2').tobytes())
