"""Contact sheet of graded frames: still.py out.png SHOT:frame ... (SHOT:frame@folder reads another folder)"""
import sys; sys.path.insert(0,'src'); args=sys.argv[2:]; out=sys.argv[1]; src=open('src/cinema.py').read().split("out='out/preview.mp4'")[0]; exec(src)
ims=[]
for s in args:
    s,_,d=s.partition('@'); s,f=s.split(':'); f=int(f); a=look(grade(Image.open(f'{d or "out/"+s}/{f:04d}.png').convert('RGB')),s)
    if s=='SP' and f>=150: a=blast(a,f)
    ims.append(Image.fromarray((np.clip(a*vig[...,None],0,1)*255).astype('u1')).resize((640,268)))
im=Image.new('RGB',(1920,268*((len(ims)+2)//3)))
for i,x in enumerate(ims): im.paste(x,((i%3)*640,i//3*268))
im.save(out)
