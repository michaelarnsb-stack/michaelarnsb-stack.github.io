import sys; sys.path.insert(0,'src'); from edit import *
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; N=int(SR*DUR); r=np.random.default_rng(3); t=np.arange(N)/SR
bp=lambda x,lo,hi,o=2: sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x); lp=lambda x,f,o=2: sosfilt(butter(o,f,fs=SR,output='sos'),x)
def env(*p): return np.interp(t,[a for a,_ in p],[b for _,b in p])
def scene(a,b,fi=.8,fo=.8): return env((0,0),(max(a-fi/2,0),0),(a+fi/2,1),(b-fo/2,1),(b+fo/2,0),(DUR+9,0))
def put(buf,at,x):
    i=int(at*SR); n=min(len(x),N-i); buf[i:i+n]+=x[:n]
from kokoro_onnx import Kokoro
k=Kokoro('assets/kokoro-v1.0.onnx','assets/voices-v1.0.bin'); v=k.get_voice_style('bm_george')*.6+k.get_voice_style('am_onyx')*.4
vo=np.zeros(N); prev=0; ends=[]
for at,tx,sp,_ in VO:
    a,_sr=k.create(tx,voice=v,speed=sp,lang='en-gb'); a=resample_poly(a,212,100); a=a/np.abs(a).max(); e=at+len(a)/SR
    if at<prev+.15: print('OVERLAP',tx,round(prev-at,2))
    put(vo,at,a); ends.append(e); prev=e; print(f'{at:6.1f}-{e:6.1f} {tx}')
np.save('out/ends.npy',ends); vo=vo+lp(vo,180)*.7
duckv=1-.42*np.clip(lp(np.abs(vo),3)*9,0,1)
def hall(L,d,lo,hi):
    n=int(L*SR); h=r.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*d)[:,None]; h=np.stack([bp(h[:,c],lo,hi) for c in(0,1)],1); return h/np.sqrt((h**2).sum(0))
big=hall(3.4,1.7,150,4200); wet=lambda x,h=big: np.stack([fftconvolve(x,h[:,c])[:N] for c in(0,1)],1)
E=T; end={}; ks=[c[0] for c in CUT]; ff=0
for c in CUT:
    d=c[1] if c[0]=='-' else c[2]-c[1]; ff+=d; end[c[0]]=ff/FPS
noise=lambda: r.normal(0,1,N); dry=np.zeros((N,2)); send=np.zeros(N)
def st2(f,a): 
    for c in(0,1): dry[:,c]+=f(c)*a
# ambiences
s=scene(E['O1'],end['O2'],2.5,1.2); st2(lambda c: lp(noise(),170,3)*(1+.4*np.sin(t*.5+c)),.75*s)
for _ in range(46):
    at=r.uniform(E['O1']+.5,end['O2']-1); n=int(.09*SR); u=np.arange(n)/SR; put(send,at,np.sin(2*np.pi*(r.uniform(380,900)*u+2600*u*u))*np.hanning(n)*.035)
s=scene(E['T'],end['T'],1,.4); st2(lambda c: bp(noise(),90,420)*(.6+.4*np.sin(t*.8+c*2)),.34*s)
s=scene(E['A'],HIT,1.5,.02)*env((0,1),(E['B']+6.1,1),(E['B']+6.2,.12),(DUR,1)); st2(lambda c: bp(noise(),140,620)*(.55+.45*np.sin(t*.7+c)),.11*s)
cr=sum(lp((((t*1.7+p)%1<.42)*(np.sin(2*np.pi*27*t)>.1)).astype(float),300)*np.sin(2*np.pi*f*t) for f,p in((4150,0),(4420,.37),(3890,.7))); q=scene(E['A'],E['B']+2.6,1.5,.2)+.6*scene(E['F'],E['F']+9,1,4); st2(lambda c: cr,.012*q)
s=env((0,0),(E['F']+1.3,0),(E['F']+1.9,.25),(E['F']+5.5,1),(end['F2']-.3,1),(end['F2']+.3,0),(DUR,0)); s2=.55*scene(E['K'],end['K2'],2,1); st2(lambda c: lp(noise(),260)*(.7+.3*np.sin(t*9+3*np.sin(t*2.3))),.30*(s+s2))
for _ in range(620):
    at=r.uniform(E['F']+1.4,end['F2']) if r.random()<.75 else r.uniform(E['K'],end['K2']-.2); n=int(r.uniform(.002,.016)*SR); x=r.normal(0,1,n)*np.exp(-np.arange(n)/n*5)*r.uniform(.03,.26)**1.2; c=r.integers(0,2); b=np.zeros(N); i=int(at*SR); dry[i:i+n,c]+=x[:max(0,N-i)]; dry[i:i+n,1-c]+=.4*x[:max(0,N-i)]
s=env((0,0),(end['F2']-.2,0),(E['W']+1,1),(E['W2'],1),(E['W2']+4,.75),(E['H'],.42),(end['H']-.5,.30),(end['H']+1,0),(DUR,0)); g=.6+.4*np.sin(t*.55)*np.sin(t*.23+1); st2(lambda c: bp(noise(),180,900)*g+.35*bp(noise(),700+300*c,1500+300*c,3)*np.clip(np.sin(t*.8+c),0,1),.40*s)
for at in np.arange(E['K']+1,end['K2'],2.7): 
    n=int(.12*SR); u=np.arange(n)/SR; put(send,at+r.uniform(0,1.4),np.sin(2*np.pi*(1300*u-1800*u*u))*np.exp(-u*46)*.10)
# impacts and heart
def boom(a,f=30,L=3.2,nz=.8): u=np.arange(int(L*SR))/SR; return a*(np.sin(2*np.pi*(f*u+14*(1-np.exp(-u*9))/3))*np.exp(-u*1.7)+nz*lp(r.normal(0,1,len(u)),700)*np.exp(-u*7))
m=np.zeros(N); im=E['SP']+150/24; put(m,im,boom(1.05,27,5,.9)); put(m,E['T'],boom(.5,34,3,.3)); put(m,HIT-.03,boom(.95)); put(m,VO[0][0]-1.2,boom(.35,33,3,.1)); put(m,ends[-1]+.35,boom(.75,29,4,.4)); put(m,5.75,boom(.55,36,3,.3))
rise=env((0,0),(E['SP']+1,0),(im-.05,1),(im,0),(DUR,0))**2; m+=lp(noise(),900)*rise*.45+np.sin(2*np.pi*(34*t))*rise*.3
th=lambda a,f=52: (lambda u:a*np.sin(2*np.pi*(f*u+9*(1-np.exp(-u*30))/6))*np.exp(-u*14))(np.arange(int(.28*SR))/SR)
x=E['B']+2.8; gp=.95
while x<E['B']+6.05: put(m,x,th(.34)); put(m,x+.2,th(.22)); x+=gp; gp*=.89
for j in range(3): put(m,E['T']+5.95+j*.95,th(.20,60)); put(m,E['T']+6.13+j*.95,th(.13,60))
for j in range(5): put(m,EYES+1.2+j*1.55,th(.22,46)); put(m,EYES+1.42+j*1.55,th(.14,46))
gw=E['B']+6.63; m+=(lp(np.sign(np.sin(2*np.pi*(31+5*np.sin(t*2.1))*t))+noise()*.6,420)*(.6+.4*np.sin(2*np.pi*23*t)))*.2*(env((0,0),(gw,0),(HIT-.03,1.4),(HIT,0),(DUR,0))+env((0,0),(EYES+4,0),(EYES+8,.35),(EYES+11,.35),(EYES+12.2,0),(DUR,0)))
# score: bowed-string pads and a felt piano, D minor -> F major lift for the human chapters
hz=lambda n:440*2**((n-69)/12)
def pad(a,b,notes,g,fi=2.,fo=2.,br=900):
    i0,i1=int(max(a-fi/2,0)*SR),min(N,int((b+fo)*SR)); u=np.arange(i1-i0)/SR; o=np.zeros(len(u))
    for n in notes:
        for d in(-.06,.05,.0): f=hz(n+d); ph=2*np.pi*f*u+.35*np.sin(2*np.pi*(4.6+d*6)*u+n); o+=sum(np.sin(h*ph+h*n)/h**1.25 for h in range(1,8))/3
    e=np.interp(u,[0,fi,max(fi+.01,b-a),b-a+fo],[0,1,1,0]); o=lp(o,br)*e*g/len(notes)**.7; m2[i0:i1]+=o
m2=np.zeros(N)
def key(at,n,g=.12,L=3.5): u=np.arange(int(L*SR))/SR; f=hz(n); put(pn,at,g*sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*u)*np.exp(-u*(1.1+.9*h))/h**1.5 for h in range(1,7))*(1-np.exp(-u*220)))
pn=np.zeros(N)
pad(0,8.5,(26,38),.20); L=(E['O2']+7-E['O1'])/4
for j,c in enumerate(((38,50,57,65),(34,50,58,65),(43,50,58,62),(33,49,57,64))): pad(E['O1']+j*L,E['O1']+(j+1)*L,c,.15,2.5,2.5,700)
for j,n in enumerate((74,77,81,76,74,72,69,70,69,65,62)): key(E['O1']+.8+j*1.55,n,.10-.004*j)
pad(E['SP'],im-1.2,(38,39,50),.15,2,.6,600); pad(E['T'],E['T']+9,(26,38,45,53),.16,2,1.5,650)
pad(E['A'],HIT-1.0,(26,38,45),.13,2,.1,500); d_=env((0,0),(E['B']+2.6,0),(E['B']+5.9,1),(E['B']+6.05,0),(DUR,0)); m+=sum(np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*4.7*t+f)) for f in(622,659.3,698.5,740,1318))*.016*d_
for j,c in enumerate(((41,53,57,60),(36,52,55,60),(38,50,57,65),(34,53,58,62))): a=E['F']+3.4+j*3.4; pad(a,a+3.4,c,.13+.015*j,2,2,1100)
pad(E['W'],E['W2'],(26,38,45,46),.17,3,2,600); pad(E['W2'],E['H'],(38,45,53,57),.18,3,2,900)
hum=(((41,53,60,65,69),4.2),((38,50,57,65,69),4.2),((34,50,58,65,70),4.2),((36,52,60,64,67),4.2)); a=E['H']; j=0
while a<E['N']+11: c,l=hum[j%4]; pad(a,a+l,c,.13+.012*min(j,6),2.2,2.4,1000+90*min(j,7)); a+=l; j+=1
mel=(69,72,77,76,72,69,70,74,77,79,76,72); a=E['H']+.3; j=0
while a<E['N']+9: key(a,mel[j%12]+(12 if j%24>=12 else 0),.115,4); a+=1.05 if j%3 else 2.1; j+=1
pad(EYES+.2,EYES+11.5,(26,27,38),.16,3,.5,420); pad(CRED+.3,DUR-2.5,(38,50,57,65),.13,1.5,2.,800); [key(CRED+.8+i*.9,n,.10,4) for i,n in enumerate((74,77,76,69))]
mute=env((0,1),(HIT-.9,1),(HIT-.88,.15),(HIT-.03,.15),(HIT,1),(HIT+.02,1),(DUR,1))
mus=(m2*1.05*mute+pn*.9)*duckv; mix=dry*duckv[:,None]+np.repeat((mus+m)[:,None],2,1)+wet(m2*.5*mute+pn*1.1+send+m*.10)*.40*duckv[:,None]+np.repeat(vo[:,None],2,1)*.60+wet(vo)*.10
mix=np.tanh(mix*1.05); mix*=.93/np.abs(mix).max(); f=int(2.2*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]; sf.write('out/film.wav',mix,SR)
rms=lambda a,b: round(20*np.log10(np.sqrt((mix[int(a*SR):int(b*SR)]**2).mean())+1e-6),1); print('DUR',round(DUR,1),{c:rms(E[c],end[c]) for c in ks if c!='-'})
