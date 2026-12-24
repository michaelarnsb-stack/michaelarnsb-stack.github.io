import numpy as np
from PIL import Image, ImageDraw, ImageFilter
r=np.random.default_rng(5); W,H=4096,1024
def nz(sc,o=5):
    a=np.zeros((H,W))
    for i in range(o): k=2**i*sc; a+=np.asarray(Image.fromarray(r.normal(0,1,(max(2,int(H/256*k)),max(2,int(W/256*k)))).astype('f4')).resize((W,H),Image.BICUBIC))/2**i
    return (a-a.min())/(a.max()-a.min())
def spline(P,n=14,closed=True):
    P=np.array(P,float); N=len(P); o=[]
    for i in range(N if closed else N-1):
        p=[P[(i+j)%N] if closed else P[min(max(i+j,0),N-1)] for j in(-1,0,1,2)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*p[1])+(-p[0]+p[2])*t+(2*p[0]-5*p[1]+4*p[2]-p[3])*t*t+(-p[0]+3*p[1]-3*p[2]+p[3])*t**3))
    return o
import os
rgb=np.zeros((H,W,3)); alpha=np.zeros((H,W)); grain=nz(9,5); blot=nz(2,4); wear=np.clip((grain-.27)*4.2,.12,1)
def lay(mask,col,a):
    global rgb,alpha
    m=np.clip(mask*a*wear,0,1); na=1-(1-alpha)*(1-m)
    rgb=(rgb*(alpha*(1-m))[...,None]+np.array(col)*m[...,None])/np.maximum(na,1e-6)[...,None]; alpha=na
def full(im,x,y): q=Image.new('L',(W,H)); q.paste(im,(int(x-im.width/2),int(y-im.height/2))); return q
B=lambda im,s: np.asarray(im.filter(ImageFilter.GaussianBlur(s)),float)/255
OC,RD,BK=(.40,.13,.035),(.33,.06,.022),(.018,.013,.010)
def close(im,r):
    big=im.resize((im.width//4,im.height//4)).filter(ImageFilter.MaxFilter(2*r+1)).filter(ImageFilter.MinFilter(2*r+1)).filter(ImageFilter.GaussianBlur(3)).point(lambda v:255 if v>120 else 0); return big.resize(im.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
_m=Image.open('assets/cave/mam.png').convert('L').point(lambda v:255 if v>60 else 0); MAM=close(_m.filter(ImageFilter.MaxFilter(9)),10); MAMs=_m.filter(ImageFilter.MaxFilter(5))
def mammoth(x,y,w,rot,col):
    h=int(w*.75); im=full(MAM.resize((w,h)).rotate(rot,Image.BICUBIC),x,y); sk=full(MAMs.resize((w,h)).rotate(rot,Image.BICUBIC),x,y); a=B(im,2); yy=(np.mgrid[0:H,0:W][0]-(y-h/2))/h
    lay(a*(.40+.75*np.clip(1.15-yy*1.6,0,1)),col,.72); edge=np.clip(B(im,3)-B(im.filter(ImageFilter.MinFilter(9)),3),0,1); lay(edge*(.7+.5*blot),BK,1.7); lay(np.asarray(sk,float)/255*np.clip((yy<.42)*.5,0,1),BK,.5)
hand=Image.open('assets/cave/hand.png').convert('L')
def stencil(x,y,s,rot,col,mir):
    h=hand.transpose(Image.FLIP_LEFT_RIGHT) if mir else hand; h=h.resize((s,s)).rotate(rot,expand=True); m=Image.new('L',(W,H)); m.paste(h,(int(x-h.width/2),int(y-h.height/2))); m=np.asarray(m.filter(ImageFilter.GaussianBlur(2)),float)/255
    yy,xx=np.mgrid[0:H,0:W]; d=np.hypot(xx-x,yy-y)/s; sp=np.clip(1.15-d*1.35,0,1)**.8*(.65+.7*blot); sp+=(r.random((H,W))<.05*np.clip(1.1-d,0,1))*.5; lay(np.clip(sp*(1-m*1.05),0,1),col,1.)
seq=[Image.open(f'out/hunt/{f:03d}.png').convert('L') for f in range(17)]
for a in((3330,400,300,12,(.45,.10,.03),0),(3560,300,285,-8,(.40,.085,.03),1),(3620,560,310,20,(.05,.03,.025),0),(3390,690,290,-16,(.50,.15,.05),1),(3830,430,300,4,(.45,.10,.03),0),(3850,720,280,-24,(.42,.09,.03),1),(3130,640,235,28,(.05,.03,.025),1)): stencil(*a)

H0=(rgb.copy(),alpha.copy())
for f in range(17):
    rgb,alpha=H0[0].copy(),H0[1].copy(); r2=np.random.default_rng(f); p=f/17*2*np.pi; J=lambda k:r2.normal(0,k)
    mammoth(1960+7*np.sin(p),560+6*np.sin(2*p),620,1.3*np.sin(p),OC); mammoth(2590+7*np.sin(p+2),500+5*np.sin(2*p+1),760,1.2*np.sin(p+2),RD); mammoth(2330+5*np.sin(p+4),250+4*np.sin(2*p+2),360,1.5*np.sin(p+4),BK)
    q=seq[f].resize((1500,562),Image.BICUBIC); im=full(q,850+J(1.2),560+J(1.2)); a=B(im,1.5); lay(a,RD,.95); lay(np.clip(B(im.filter(ImageFilter.MaxFilter(3)),1.5)-B(im.filter(ImageFilter.MinFilter(5)),2),0,1),BK,1.0)
    d=ImageDraw.Draw(sp:=Image.new('L',(W,H)))
    for i in range(4): x=850-750+ (i*1.05-1.6+2.3)/4.6*1500+28; y=545+6*np.sin(p*2+i); d.line((x-150,y-20+J(2),x+190,y-66+J(2)),fill=255,width=7)
    lay(B(sp,1.4),BK,.95)
    Image.fromarray((np.dstack([rgb,np.clip(alpha,0,1)])*255).clip(0,255).astype('u1'),'RGBA').save(f'assets/cave/w{f:02d}.png',compress_level=1)
bg=np.array([.42,.33,.24]); Image.fromarray(((rgb*alpha[...,None]+bg*(1-alpha[...,None]))**.6*255).clip(0,255).astype('u1')).resize((1536,384)).save('out/wall_prev.png')
