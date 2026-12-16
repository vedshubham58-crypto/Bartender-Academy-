import numpy as np, wave, sys, os
R=44100
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(7)
def save(n,x):
    x=np.clip(x/ (np.abs(x).max()+1e-9)*0.9,-1,1)
    with wave.open(os.path.join(out,n+'.wav'),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype(np.int16).tobytes())
def t(d): return np.arange(int(R*d))/R
# boom: sub drop + click
x=t(1.2); f=np.linspace(90,32,len(x)); ph=2*np.pi*np.cumsum(f)/R
boom=np.sin(ph)*np.exp(-x*3.2)+0.4*rng.standard_normal(len(x))*np.exp(-x*40)
save('boom',boom)
# whoosh: filtered noise swell
x=t(0.45); n=rng.standard_normal(len(x)); env=np.sin(np.pi*x/0.45)**2
k=np.ones(30)/30; wh=np.convolve(n,k,'same')*env; save('whoosh',wh)
# tick (clock)
x=t(0.06); tick=np.sin(2*np.pi*2600*x)*np.exp(-x*120)+0.3*rng.standard_normal(len(x))*np.exp(-x*300); save('tick',tick)
# heartbeat: two thumps
x=t(0.7)
def thump(at):
    y=np.zeros(len(x)); m=x>=at; xx=x[m]-at; y[m]=np.sin(2*np.pi*55*xx)*np.exp(-xx*18); return y
hb=thump(0.0)+0.7*thump(0.18); save('heartbeat',hb)
# record scratch: fast pitch wobble on noise+saw
x=t(0.55); f=600+500*np.sin(2*np.pi*7*x)*np.exp(-x*2); ph=2*np.pi*np.cumsum(f)/R
sc=(np.sign(np.sin(ph))*0.5+rng.standard_normal(len(x))*0.6)*np.exp(-x*3)
sc=np.convolve(sc,np.ones(6)/6,'same'); save('scratch',sc)
# wrong buzzer
x=t(0.6); bz=(np.sign(np.sin(2*np.pi*110*x))+np.sign(np.sin(2*np.pi*116*x)))*np.exp(-x*2.5); bz=np.convolve(bz,np.ones(8)/8,'same'); save('buzzer',bz)
# correct ding (two bells)
x=t(1.2)
def bell(f0,at):
    y=np.zeros(len(x)); m=x>=at; xx=x[m]-at
    y[m]=(np.sin(2*np.pi*f0*xx)+0.4*np.sin(2*np.pi*f0*2.76*xx))*np.exp(-xx*4); return y
ding=bell(1318,0)+bell(1760,0.12); save('ding',ding)
# riser: noise + rising tone 1.5s
x=t(1.5); f=np.linspace(200,1400,len(x)); ph=2*np.pi*np.cumsum(f)/R
ri=(0.5*np.sin(ph)+0.5*np.convolve(rng.standard_normal(len(x)),np.ones(4)/4,'same'))*(x/1.5)**2; save('riser',ri)
# pop / punch-in
x=t(0.15); pop=np.sin(2*np.pi*np.linspace(400,120,len(x))*x)*np.exp(-x*30); save('pop',pop)
# vine-style "bruh" substitute: low descending honk
x=t(0.7); f=np.linspace(220,140,len(x)); ph=2*np.pi*np.cumsum(f)/R
honk=(np.sign(np.sin(ph))*0.6+np.sin(2*ph)*0.4)*np.minimum(1,x*30)*np.exp(-x*2); honk=np.convolve(honk,np.ones(10)/10,'same'); save('honk',honk)
