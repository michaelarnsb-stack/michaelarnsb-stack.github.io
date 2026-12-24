"""Grade, title, subtitles, credits. Usage: cinema.py [preview]"""
import sys; sys.path.insert(0,'src'); from edit import *
import numpy as np, subprocess, os
from PIL import Image, ImageFilter, ImageDraw, ImageFont
W,H=1920,804; r=np.random.default_rng(1); ENDS=np.load('out/ends.npy'); CL=ENDS[-1]+.35; PRE='preview' in sys.argv
def ts(s): return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"
head="[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Liberation Sans,46,&H00D8DEE4,&H00000000,&H00000000,0,1,0,2,60,60,42,177\n[Events]\nFormat: Start,End,Style,Text\n"
ev=''
for i,(a,_,_,he) in enumerate(VO):
    b=min(ENDS[i]+.45,VO[i+1][0]-.05 if i+1<len(VO) else 1e9); ev+=f"Dialogue: {ts(a)},{ts(b)},D,{{\\fad(200,250)}}\u202b{he}\u200f\u202c\n"
open('out/film.ass','w').write(head+ev)
yy,xx=np.mgrid[0:H,0:W].astype('f4'); vig=1-.42*np.clip(((xx/W-.5)**2*2.2+(yy/H-.5)**2*2.0)*1.6,0,1)
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
_n=np.asarray(Image.fromarray(r.normal(0,1,(360,24)).astype('f4')).resize((720,200),Image.BICUBIC))
def eyes(t):
    """Leopard eyes: round pupils, wet dark irises, tapetum shine; mostly swallowed by shadow."""
    op=.80*ss(EYES+.9,EYES+3.6,t)*(1-ss(CL,CL+.18,t)); o=op*(1-np.exp(-((t-EYES-6.9)/.06)**2)); im=np.zeros((H,W,3),'f4')
    if o<.01: return im
    s=1+.030*(t-EYES); dx=5*np.sin(t*.9); dy=4*np.sin(t*.63)
    for sd in(-1,1):
        X=(xx-W/2-dx-sd*128*s)/(50*s); Y=(yy-H/2-dy)/(50*s); Xt=X*sd; Y=Y+.20*Xt
        c=np.clip(1-(X/1.12)**2,0,1); up=-.80*c**.55*o; dn=.62*c**.8*(.35+.65*o)
        lid=ss(0,.13,Y-up)*ss(0,.13,dn-Y)*(c>0); R=np.hypot(X,Y); A=((np.arctan2(Y,X)/np.pi+1)/2*359).astype(int)
        fib=1+.10*_n[np.clip((R*190).astype(int),0,199),A*2]
        iris=ss(1.02,.84,R)*ss(.36,.46,R)*(.55+.45*ss(.95,.5,R))*fib; shade=ss(-.05,.55,Y-up)*(1-.45*ss(-.3,.9,Xt))
        shine=ss(.44,.30,R)
        gl=np.exp(-(((X+.20)/.055)**2+((Y+.26)/.055)**2))
        im+=(iris*shade*lid)[...,None]*np.array([.50,.36,.085])*.85+(shine*lid*(.5+.5*shade))[...,None]*np.array([.42,.62,.26])*.62+(gl*lid)[...,None]*.7
        im+=(np.exp(-np.hypot(X,Y*1.2)*1.5)*o*.075)[...,None]*np.array([.55,.6,.22])
    q=Image.fromarray((np.clip(im,0,1)*255).astype('u1')); b=np.asarray(q.filter(ImageFilter.GaussianBlur(1.6)),'f4')/255; g=np.asarray(q.filter(ImageFilter.GaussianBlur(26)),'f4')/255
    return b+g*.9

FT=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationS%s.ttf'%('erif-Regular' if not b else 'ans-Regular'),s)
def text(lines,gap):
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); tot=sum(s*gap for _,s,_,_ in lines); y=(H-tot)/2
    for tx,s,tr,b in lines:
        f=FT(s,b); w=sum(d.textlength(c,font=f)+tr for c in tx)-tr; x=(W-w)/2
        for c in tx: d.text((x,y),c,font=f,fill=255); x+=d.textlength(c,font=f)+tr
        y+=s*gap
    return np.asarray(im,'f4')/255
TITLE=text([("EASY PREY",92,34,False)],1.3)
CR=text([("EASY PREY",44,16,False),(" ",18,0,True),("Written, directed, animated and scored by Claude (Anthropic)",25,1,True),("Rendered in Blender",22,1,True),(" ",20,0,True),("Fossil scans: Smithsonian Institution",20,1,True),("Moon and night lights: NASA Scientific Visualization Studio / Black Marble",20,1,True),("Motion data: mocap.cs.cmu.edu, funded by NSF EIA-0196217",20,1,True),("Narration: Kokoro-82M",20,1,True),(" ",14,0,True),("Marine loss at the end of the Permian: about 81% of species (Stanley, PNAS 2016)",17,1,True)],1.62)
def grade(im):
    im=im.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,55,2)); a=np.asarray(im,'f4')/255
    lo=np.asarray(im.resize((W//8,H//8)).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC),'f4')/255; return 1-(1-a)*(1-.20*lo**1.5)
def blast(a,f):
    """Impact flash, burning front and shock ring over the globe (frame coordinates measured from the render)."""
    u=np.clip((f-150)/40,0,1); cx,cy=.503*W,.565*H; d=np.hypot(xx-cx,yy-cy); ex,ey,er=973,669,627
    e=np.hypot(xx-ex,yy-ey); disc=np.clip((er-e)/3,0,1); R=40+900*u**.62
    n=NOISE; edge=d+n*(18+70*u); burn=np.clip((R-edge)/(30+110*u),0,1)*disc
    ring=np.exp(-((edge-R)/(5+16*u))**2)*disc*(1-u)**.5
    core=np.exp(-(d/(38+330*u**.7))**2); halo=np.exp(-d/(120+520*u))*(.55+.5*u)
    rim=np.exp(-np.clip(e-er,0,None)/(14+60*u))*(e>er)*np.clip((R-d+80)/160,0,1)
    a=a*(1-.75*burn[...,None])+burn[...,None]*(np.array([1.,.36,.10])*(.55+.45*(n[...,None]*.5+.5)))*(1-.3*u)
    a=a+ring[...,None]*np.array([1.,.86,.62])+core[...,None]*np.array([1.5,1.3,1.05])+halo[...,None]*np.array([.62,.34,.16])+rim[...,None]*np.array([1.,.45,.16])
    w=np.clip((f-178)/11,0,1)**1.5; return a*(1-w)+w*WARM
WARM=np.array([1.,.93,.82]); _q=np.random.default_rng(5); NOISE=sum(np.asarray(Image.fromarray(_q.normal(0,1,(H//s,W//s)).astype('f4')).resize((W,H),Image.BICUBIC))*g for s,g in((160,.55),(64,.35),(24,.22),(10,.12)))
def look(a,s):
    if s in('W','W2'): a=np.clip((a-.10)/.80,0,1); a=a*a*(3-2*a)*.55+a*.45; a=a*np.array([.93,.99,1.06])
    if s=='H': a=np.clip((a-.05)/.86,0,1)
    if s=='N': a=1-np.exp(-a*2.1)
    return a
FADE={'O1':(30,0),'O2':(20,14),'SP':(18,0),'T':(0,26),'A':(24,0),'F':(6,0),'F2':(0,16),'W':(16,0),'H':(0,14),'K':(14,0),'K2':(0,18),'N':(18,40)}
out='out/preview.mp4' if PRE else 'out/film.mp4'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','out/film.wav','-vf',"pad=1920:1080:0:138:black,ass=out/film.ass",'-c:v','libx264','-crf','28' if PRE else '18','-preset','veryfast' if PRE else 'medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
F=0; miss=0; last=None
for c in CUT:
    black=c[0]=='-'; n=c[1] if black else c[2]-c[1]
    for i in range(n):
        t=F/FPS
        if PRE and F%4 and last is not None: p.stdin.write(last); F+=1; continue
        if black:
            a=np.zeros((H,W,3),'f4')
            if t<9: a+=(TITLE*ss(5.7,6.6,t)*(1-ss(7.7,8.4,t)))[...,None]*np.array([.86,.83,.78])
            elif EYES<=t<CRED: a=eyes(t)
            elif t>=CRED: a+=(CR*ss(CRED+.2,CRED+1.1,t)*(1-ss(DUR-1.3,DUR-.3,t)))[...,None]*np.array([.74,.73,.71])
        else:
            fn=f'out/{c[0]}/{c[1]+i:04d}.png'
            try: a=grade(Image.open(fn).convert('RGB'))
            except FileNotFoundError: miss+=1; a=np.full((H,W,3),.12,'f4')
            a=look(a,c[0]); f=c[1]+i
            if c[0]=='SP' and f>=150: a=blast(a,f)
            if c[0]=='T' and i<30: w=(1-i/30)**2; a=a*(1-w)+w*WARM
            fi,fo=FADE.get(c[0],(0,0)); a=a*(min(1,(i+1)/fi) if fi else 1)*(min(1,(n-1-i)/fo) if fo else 1)
        g=np.asarray(Image.fromarray(r.normal(0,1,(H//2,W//2)).astype('f4')).resize((W,H),Image.BICUBIC)); a=a*vig[...,None]+g[...,None]*(.004 if black else .015); last=(np.clip(a,0,1)*255).astype('u1').tobytes(); p.stdin.write(last); F+=1
p.stdin.close(); p.wait(); print('frames',F,'missing',miss,out,'exit',p.returncode)
