import numpy as np, subprocess, os
from PIL import Image, ImageFilter
FPS=24; W,H=1920,804; r=np.random.default_rng(1); NF=int(23.5*FPS)
SUB=[(0.7,4.7,"לפני שלושה מיליון שנה, לא אתם הייתם הציידים."),(5.6,9.1,"למדתם לעמוד. למדתם להקשיב."),(9.35,11.4,"גם אני."),(13.6,18.3,"לקחתי כמעט את כל מה שחי אי פעם."),(18.9,22.2,"אתם הייתם אמורים להיות קלים.")]
ts=lambda s:f"0:00:{s:05.2f}"
open('out/s.ass','w').write("[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Liberation Sans,46,&H00D8DEE4,&H00000000,&H00000000,0,1,0,2,60,60,42,177\n[Events]\nFormat: Start,End,Style,Text\n"+''.join(f"Dialogue: {ts(a)},{ts(b)},D,{{\\fad(250,250)}}\u202b{x}\u200f\u202c\n" for a,b,x in SUB))
yy,xx=np.mgrid[0:H,0:W].astype('f4'); vig=1-.42*np.clip(((xx/W-.5)**2*2.2+(yy/H-.5)**2*2.0)*1.6,0,1)
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
_n=np.asarray(Image.fromarray(r.normal(0,1,(360,24)).astype('f4')).resize((720,200),Image.BICUBIC))
def eyes(t):
    """Leopard eyes: round pupils, wet dark irises, tapetum shine; mostly swallowed by shadow."""
    op=.80*ss(16.4,18.6,t)*(1-ss(22.2,22.4,t)); o=op*(1-np.exp(-((t-20.25)/.06)**2)); im=np.zeros((H,W,3),'f4')
    if o<.01: return im
    s=1+.045*(t-16.5); dx=5*np.sin(t*.9); dy=4*np.sin(t*.63)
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
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','out/mix.wav','-vf',"pad=1920:1080:0:138:black,ass=out/s.ass",'-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','out/trial.mp4'],stdin=subprocess.PIPE)
for f in range(NF):
    t=f/FPS
    if f<286:
        fn=f'out/A/{f:04d}.png' if f<118 else f'out/B/{f-118:04d}.png'; im=Image.open(fn).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,55,2)); a=np.asarray(im,'f4')/255
        lo=np.asarray(im.resize((W//8,H//8)).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC),'f4')/255; a=1-(1-a)*(1-.20*lo**1.5)
        a*=min(1,f/30) if f<118 else 1
    else: a=eyes(t)
    g=r.normal(0,1,(H//2,W//2)).astype('f4'); g=np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC))
    a=a*vig[...,None]+g[...,None]*(.016 if f<286 else .005); p.stdin.write((np.clip(a,0,1)*255).astype('u1').tobytes())
p.stdin.close(); p.wait()
