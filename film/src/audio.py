import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from kokoro_onnx import Kokoro
SR=48000; DUR=23.5; N=int(SR*DUR); r=np.random.default_rng(3); t=np.arange(N)/SR
CUT=118/24; BLACK=286/24   # shot change, smash to black
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x)
def env(pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
k=Kokoro('assets/kokoro-v1.0.onnx','assets/voices-v1.0.bin')
v=k.get_voice_style('bm_george')*.6+k.get_voice_style('am_onyx')*.4
LINES=[(0.7,"Three million years ago, you were not the hunter.",.80),(5.6,"You learned to stand. You learned to listen.",.80),(9.35,"So did I.",.72),(13.6,"I have taken almost everything that ever lived.",.76),(18.9,"You were supposed to be easy.",.72)]
vo=np.zeros(N); times=[]
for at,tx,sp in LINES:
    a,sr=k.create(tx,voice=v,speed=sp,lang='en-gb'); 
    a=resample_poly(a,2*106,100); a=a/np.abs(a).max()   # ~1 semitone deeper and slower
    i=int(at*SR); a=a[:N-i]; vo[i:i+len(a)]+=a; times.append((at,at+len(a)/SR,tx)); print(times[-1])
low=lp(vo,180)*.7; vo=vo+low
ir=r.normal(0,1,(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.6)[:,None]; ir=np.stack([bp(ir[:,c],180,3800) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=lambda x:np.stack([fftconvolve(x,ir[:,c])[:N] for c in(0,1)],1)
voS=np.repeat(vo[:,None],2,1)*.62+wet(vo)*.13
amb=env([(0,0),(1.5,1),(BLACK-.02,1),(BLACK,0),(DUR,0)])
wind=np.stack([bp(r.normal(0,1,N),140,620)*(.55+.45*np.sin(t*.7+c)) for c in(0,1)],1)*.10*amb[:,None]
cr=np.zeros(N)
for f,ph in((4150,0),(4420,.37),(3890,.7)):
    g=((t*1.7+ph)%1<.42)*(np.sin(2*np.pi*27*t)>.1); cr+=lp(g.astype(float),300)*np.sin(2*np.pi*f*t)
quiet=env([(0,1),(7.4,1),(7.7,0),(DUR,0)])  # crickets stop dead when the first eyes open
cr*=.012*amb*quiet
dr=sum(np.sin(2*np.pi*f*t+3*np.sin(t*.13*i))/(i+1) for i,f in enumerate((36.7,55.2,73.6,110.6)))*.10*env([(0,.0),(3,.6),(CUT,.7),(9,1.1),(BLACK-.02,2.0),(BLACK,0),(13,0),(15,.8),(22,.7),(DUR,0)])
st=sum(np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*4.7*t+f)) for f in(622,659.3,698.5,740,1318))*.011*env([(0,0),(7.6,0),(10.8,.9),(BLACK-.02,3.2),(BLACK,0),(DUR,0)])
hb=np.zeros(N)
def add(at,x):
    i=int(at*SR); n=min(len(x),N-i); hb[i:i+n]+=x[:n]
def thump(a,f=52,l=.28): u=np.arange(int(l*SR))/SR; return a*np.sin(2*np.pi*(f*u+9*(1-np.exp(-u*30))/6))*np.exp(-u*14)
T=7.7;gap=.95
while T<(118+147)/24: add(T,thump(.34)); add(T+.2,thump(.22)); T+=gap; gap*=.89
add(CUT,thump(.35,40,.8))
# low predator growl under the approach
gl=lp(np.sign(np.sin(2*np.pi*(31+5*np.sin(t*2.1))*t))+r.normal(0,.6,N),420)*(.6+.4*np.sin(2*np.pi*23*t))*.16*env([(0,0),(9.9,0),(10.8,.35),(11.2,.7),(BLACK-.02,2.2),(BLACK,0),(DUR,0)])
u=np.arange(int(2.4*SR))/SR; hit=np.sin(2*np.pi*(30*u+14*(1-np.exp(-u*9))/3))*np.exp(-u*2.2)*.8+lp(r.normal(0,1,len(u)),900)*np.exp(-u*16)*.8
add(BLACK-.03,hit); add(21.95,thump(.42,38,1.0))
shut=(118+147)/24; duck=env([(0,1),(shut,1),(shut+.06,.10),(BLACK-.02,.10),(BLACK,1),(DUR,1)]); wind=wind*duck[:,None]; dr=dr*duck; st=st*duck; gl=gl*env([(0,1),(shut,1),(shut+.1,.0),(BLACK-.38,.0),(BLACK-.03,1.5),(BLACK,0),(DUR,0)]); m=dr+st+hb+gl; mix=voS+wind+np.repeat((m+cr)[:,None],2,1)+wet(st+hb*.3+gl*.4)*.22
mix=np.tanh(mix*1.15); mix*=.93/np.abs(mix).max(); f=int(.6*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('out/mix.wav',mix,SR)
