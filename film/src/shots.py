import sys,os; sys.path.insert(0,'src'); from lib import *
shot,a,b,step,samples,w=sys.argv[-6],*map(int,sys.argv[-5:])
s=reset(w,int(w*536/1280)//2*2,samples)
skin=mat('skin',(.035,.022,.016),.55); hair=hairmat('fur',(.10,.055,.03)); gh=mat('grass',(.10,.085,.045),.7); soil=mat('soil',(.006,.005,.004),1); soil.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; bark=mat('bark',(.012,.010,.009),.9)
if shot=='A':
    gh=mat('grassA',(.42,.34,.19),.7); soil=mat('soilA',(.028,.022,.015),1)
    world((.012,.022,.045),1.0)
    moon((3,75,11.5),19,st=3.2,halo=.32)
    light('SUN',(3,75,14),(0,0,0),4.5,(1,.80,.60),.01); light('SUN',(-20,-30,30),(0,0,0),.12,(.4,.55,1),.2)
    ground(70,30000,.55,gh,soil,amp=.5,f=.1,cy=22)
    for x,y,cl,st,sc,sd in((-1.9,0,'77_33',60,.80,1),(.1,.9,'77_30',10,.72,2),(-4.0,.8,'105_32',20,.86,3)):
        e,a_,_=make(cl,(0,0,gz(x+.8,y,.5,.1)),-math.pi/2 if cl=='105_32' else 0,sc,st,1500,sd,skin,hair)
        s.frame_set(0); p=a_.matrix_world@a_.pose.bones['pelvis'].head; e.location.x+=x-p.x; e.location.y+=y-p.y
    acacia((-14,30,0),9,3,bark); acacia((20,44,0),11,8,bark); acacia((-30,52,0),10,12,bark)
    for i,(y,d) in enumerate(((4,.25),(12,.45),(26,.6),(48,.7))): fogcard((0,y,1.6+y*.03),(50+y*1.5,5+y*.12),(.55,.42,.34) if y>20 else (.22,.24,.30),.35,d,i+1)
    camera([(0,(.6,-11.5,.75),(-.3,0,1.45),11.5),(132,(.1,-9.3,.7),(.3,0,1.35),9.3)],42,2.0,.03)
if shot=='B':
    world((.010,.018,.034),1.0)
    light('SUN',(-6,18,9),(0,0,0),2.3,(.62,.76,1),.01); light('AREA',(2.4,-1.9,1.5),(0,0,1.08),46,(.80,.86,1),.7); light('AREA',(-2.2,1.6,1.7),(0,0,1.1),22,(.55,.72,1),.8)
    ground(40,30000,.40,gh,soil,amp=.1,f=.1,cy=12)
    e,arm,_=make('77_34',(0,0,.0),-math.pi/2+.55,.82,95,3600,5,skin,hair,length=.045)
    s.frame_set(100); p=arm.matrix_world@arm.pose.bones['Head'].head; e.location.x+=-p.x; e.location.y+=-p.y; HZ=p.z
    act_head(arm,[(0,-10,0),(30,-14,0),(48,-34,8),(70,-34,8),(92,-30,48),(118,-30,48),(140,-30,-22),(170,-30,-22)])
    acacia((-7,20,0),8,5,bark); acacia((8,26,0),9,9,bark)
    for i,(y,d) in enumerate(((2.5,.30),(6,.5),(11,.65),(18,.8))): fogcard((0,y,1.2+y*.05),(26+y*2,3.4+y*.2),(.20,.27,.38),.22,d,i+5,.0009)
    R=random.Random(2)
    for i,(x,y,z,f0,sz) in enumerate(((1.75,5.2,.72,62,1.),(-2.6,7.0,.66,92,1.),(3.7,8.0,.75,106,1.),(-.95,8.8,.70,114,1.),(5.2,10.5,.8,120,1.),(-4.9,10.0,.72,124,1.))):
        rush=False
        def key(q,dx,dy):
            bs=q.scale.copy(); isg=q.name.startswith('eg')
            for f,k in((f0-1,0),(f0+5,1),(f0+30,1),(f0+32,.05),(f0+35,1)):
                if f>143: continue
                q.scale=(bs.x,bs.y*(k if isg else 1),bs.z*(1 if isg else k)) if k else (0,0,0); q.keyframe_insert('scale',frame=f)
            side=(-.14 if x>0 else .14)
            for f in range(f0,170,2 if rush else 20):
                u=(f-f0)/(170-f0); X=Vector((x+side*u,y-.5*u,z+.02*math.sin(f*.13)))
                if rush and f>146:
                    k=((f-146)/20)**2.2; X=X.lerp(Vector((.50,-1.0,1.02)),min(k,1)); X.z+=.10*math.sin((f-146)*.75)*(1-min(k,1))
                q.location=X+Vector((dx,dy,0)); q.keyframe_insert('location',frame=f)
            q.scale=bs; q.keyframe_insert('scale',frame=146); q.scale=(0,0,0); q.keyframe_insert('scale',frame=149)
        for sd in(-1,1):
            m=mat('eye',(0,0,0),.3,(.80,.95,.30),4.5); bpy.ops.mesh.primitive_uv_sphere_add(radius=.017*sz,location=(0,0,0),segments=16,ring_count=8); o=bpy.context.object; o.data.materials.append(m); key(o,sd*.052,0)
        key(glow('eg',(0,0,0),.60,(.55,.85,.25),.22,p=3),0,-.05)
    camera([(0,(.62,-2.5,1.10),(.28,0,1.05),2.4),(55,(.52,-2.0,1.12),(.30,0,1.08),1.95),(100,(.46,-1.85,1.12),(.34,0,1.09),1.8),(132,(.42,-1.75,1.12),(.38,0,1.09),4.5),(168,(.36,-1.55,1.11),(.40,0,1.08),7.5)],38,2.2,.025)
s.render.use_motion_blur=False; s.render.motion_blur_shutter=.35
for o in bpy.data.objects:
    if o.type!='CAMERA' and hasattr(o,'cycles') and not o.name.startswith(('Sphere','eg')): o.cycles.use_motion_blur=False
go(shot+('_t' if step>1 else ''),a,b,step)
