import sys,os; sys.path.insert(0,'src'); from lib import *
shot,a,b,step,samples,w=sys.argv[-6],*map(int,sys.argv[-5:])
s=reset(w,int(w*536/1280)//2*2,samples); s.cycles.transparent_max_bounces=24
R=random.Random(7); rg=np.random.default_rng(7)
skin=mat('skin',(.035,.022,.016),.55); hair=hairmat('fur',(.10,.055,.03))
FIX=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(-math.pi/2,4,'X')   # scans are Y-forward; nose now points +X
def fossil(n,size,loc,rot,col=None,rough=.7):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'assets/fossil/{n}.glb')
    o=[x for x in bpy.data.objects if x not in old and x.type=='MESH'][0]; M=o.matrix_world.copy(); o.parent=None; o.data.transform(FIX@M); o.matrix_world=Matrix()
    c=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); mn,mx=c.min(0),c.max(0); k=size/(mx-mn).max()
    o.data.transform(Matrix.Scale(k,4)@Matrix.Translation(-Vector(((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]))))
    o.location=loc; o.rotation_mode='XYZ'; o.rotation_euler=rot; print('DIM',n,[round(float(v),2) for v in (mx-mn)*k]); return o
class Motes:
    """Points drifting in a wrapping box: marine snow, ash, embers, snow."""
    def __init__(s,n,lo,hi,rad,m,vel,wob=.1,streak=0,varr=.6):
        s.lo,s.hi=np.array(lo),np.array(hi); s.p=rg.uniform(s.lo,s.hi,(n,3)); s.v=np.array(vel)*rg.uniform(.6,1.4,(n,1)); s.w=wob; s.ph=rg.uniform(0,6.28,(n,3)); s.st=streak; s.n=n
        s.cu=bpy.data.hair_curves.new('m'); s.cu.add_curves([7]*n); s.cu.materials.append(m); o=bpy.data.objects.new('motes',s.cu); bpy.context.collection.objects.link(o); s.o=o
        r1=rad*rg.uniform(1-varr,1+varr,n); r=(r1[:,None]*np.sqrt(np.clip(1-np.linspace(-1,1,7)**2,.0004,1))).ravel().astype('f4'); at=s.cu.attributes.get('radius') or s.cu.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',r); s.r=r1; o.visible_shadow=False
    def update(s,f):
        q=s.p+s.v*f+s.w*np.sin(s.ph+f*.045); q=s.lo+np.mod(q-s.lo,s.hi-s.lo); d=s.v/(np.linalg.norm(s.v,axis=1,keepdims=True)+1e-9); L=np.maximum(s.r[:,None]*2,s.st)
        P=q[:,None]+(d*L)[:,None]*np.linspace(-.5,.5,7)[None,:,None]; s.cu.attributes['position'].data.foreach_set('vector',P.astype('f4').ravel()); s.cu.update_tag()
def em(name,col,st):
    def bd(n):
        e=n.nodes.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(e.outputs[0],o.inputs[0])
    return emis(name,bd)
def key(sock,ks):
    for f,v in ks: sock.default_value=v; sock.keyframe_insert('default_value',frame=f)
def rockground(size,amp,col,seed=0,cy=0,rough=.95,n=220,fr=.35):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=n,size=size/2)
    for v in bm.verts:
        v.co.y+=cy; q=Vector((v.co.x*fr,v.co.y*fr,seed)); v.co.z=amp*noise.fractal(q,1.0,2.1,6)
    me=bpy.data.meshes.new('g'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('ground',me); bpy.context.collection.objects.link(o); m=mat('g',col,rough); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.1; me.materials.append(m); return o
def place(cl,x,y,z,rot,sc,st,f0,n=1500,seed=1,**k):
    e,A,b_=make(cl,(0,0,z),rot,sc,st,n,seed,skin,hair,**k); s.frame_set(f0); p=A.matrix_world@A.pose.bones['pelvis'].head; e.location.x+=x-p.x; e.location.y+=y-p.y; return e,A
def sky(cols):
    n=s.world.node_tree; N=n.nodes.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); n.links.new(tc.outputs['Window'],sp.inputs[0]); n.links.new(sp.outputs[1],r.inputs[0])
    el=r.color_ramp.elements; el[0].position=cols[0][0]; el[0].color=(*cols[0][1],1); el[1].position=cols[-1][0]; el[1].color=(*cols[-1][1],1)
    for p,c in cols[1:-1]: q=el.new(p); q.color=(*c,1)
    n.links.new(r.outputs[0],n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value=1
class Jelly:
    def __init__(s,loc,sz,col,die,ph):
        s.l,s.z,s.ph,s.die=Vector(loc),sz,ph,die; K=28; V=[];F=[]; P=[(math.sin(t)*(1-.12*max(0,t-1.2)),math.cos(t)*.85) for t in np.linspace(0,1.85,16)]
        for i,(r,z) in enumerate(P):
            for k in range(K): an=k/K*6.2832; rr=r*(1+.05*math.cos(an*8)*(i/15)**2); V.append((rr*math.cos(an),rr*math.sin(an),z))
        for i in range(15):
            for k in range(K): F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
        me=bpy.data.meshes.new('j'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); s.o=bpy.data.objects.new('jelly',me); bpy.context.collection.objects.link(s.o)
        def bd(n):
            N=n.nodes.new; lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.2; n.links.new(lw.outputs['Facing'],pw.inputs[0])
            ml=N('ShaderNodeMath'); ml.operation='MULTIPLY_ADD'; ml.inputs[1].default_value=1.; ml.inputs[2].default_value=.045; n.links.new(pw.outputs[0],ml.inputs[0]); g=N('ShaderNodeMath'); g.operation='MULTIPLY'; g.name='G'; n.links.new(ml.outputs[0],g.inputs[0]); s.g=g.inputs[1]
            e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); n.links.new(g.outputs[0],e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.86,.9,.95,1); ad=N('ShaderNodeAddShader'); n.links.new(e.outputs[0],ad.inputs[0]); n.links.new(t.outputs[0],ad.inputs[1]); o=N('ShaderNodeOutputMaterial'); n.links.new(ad.outputs[0],o.inputs[0])
        s.m=emis('jm',bd); me.materials.append(s.m); s.n=34; s.K=22; s.cu=bpy.data.hair_curves.new('t'); s.cu.add_curves([s.K]*s.n); s.cu.materials.append(s.m); o=bpy.data.objects.new('tent',s.cu); bpy.context.collection.objects.link(o)
        s.an=rg.uniform(0,6.28,s.n); s.rr=np.where(np.arange(s.n)<8,.25,.9); s.L=np.where(np.arange(s.n)<8,2.3,rg.uniform(2.2,4.6,s.n))
        r=np.concatenate([np.linspace(1,.15,s.K)*(.055 if i<8 else .013) for i in range(s.n)])*sz; at=s.cu.attributes.get('radius') or s.cu.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',r.astype('f4'))
    def update(s,f):
        u=f*.085+s.ph; pu=.5+.5*math.sin(u+.5*math.sin(u)); rs=1-.20*pu; hs=1+.16*pu; al=1-ss(s.die,s.die+26,f) if s.die else 1
        c=s.l+Vector((.10*math.sin(f*.011+s.ph),.05*math.sin(f*.013),.0035*f*(1 if not s.die else 1)-(.00045*max(0,f-s.die)**1.7 if s.die else 0)))*1
        s.o.location=c; s.o.scale=(s.z*rs,s.z*rs,s.z*hs); s.g.default_value=1.25*al*(1+.25*math.sin(u))+.008
        t=np.linspace(0,1,s.K)[None]; A=s.an[:,None]; r=s.rr[:,None]*rs*(1-.35*t); L=s.L[:,None]
        x=np.cos(A)*r+.22*t*np.sin(f*.05+s.ph+t*5+A*.4); y=np.sin(A)*r+.22*t*np.cos(f*.043+t*4.4+A*.7); z=-.18*hs-L*t*(1+.06*pu)
        P=np.stack([x+0*t,y+0*t,z+0*t],2)*s.z+np.array(c); s.cu.attributes['position'].data.foreach_set('vector',P.astype('f4').ravel()); s.cu.update_tag()
def flame(loc,h,seed=0,st=9):
    """Fire: domain-warped noise climbing through a teardrop mask."""
    def bd(n):
        N=n.nodes.new; L=n.links.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'],sp.inputs[0])
        def M(op,a,b=None):
            m=N('ShaderNodeMath'); m.operation=op
            for i,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): m.inputs[i].default_value=v
                else: L(v,m.inputs[i])
            return m.outputs[0]
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.2,1.7,1); d=mp.inputs['Location'].driver_add('default_value',1).driver; d.expression=f'-frame*.075+{seed*5.3}'; mp.inputs['Location'].default_value[2]=seed; d=mp.inputs['Location'].driver_add('default_value',2).driver; d.expression=f'frame*.022+{seed}'
        L(tc.outputs['UV'],mp.inputs[0]); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.5; ns.inputs['Detail'].default_value=4; ns.inputs['Distortion'].default_value=.7; L(mp.outputs[0],ns.inputs['Vector'])
        nz=M('SUBTRACT',ns.outputs['Fac'],.5); x=M('ADD',M('SUBTRACT',sp.outputs[0],.5),M('MULTIPLY',M('MULTIPLY',nz,sp.outputs[1]),.75)); y=sp.outputs[1]
        wd=M('MULTIPLY',M('MULTIPLY',M('POWER',M('SUBTRACT',1.,y),.85),M('POWER',M('ADD',y,.02),.38)),.52); body=M('SUBTRACT',1.,M('DIVIDE',M('ABSOLUTE',x),M('MAXIMUM',wd,.001))); v=M('ADD',body,M('MULTIPLY',M('MULTIPLY',nz,M('ADD',y,.25)),2.6))
        r=N('ShaderNodeValToRGB'); el=r.color_ramp.elements; el[0].position=0; el[0].color=(0,0,0,1); el[1].position=1; el[1].color=(1,.80,.42,1)
        for p,c in((.18,(.30,.018,.002)),(.42,(1,.14,.012)),(.70,(1,.42,.08))): q=el.new(p); q.color=(*c,1)
        L(v,r.inputs[0]); e=N('ShaderNodeEmission'); g=N('ShaderNodeValue'); g.name='G'; g.outputs[0].default_value=st; L(g.outputs[0],e.inputs[1]); L(r.outputs[0],e.inputs[0]); t=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); L(e.outputs[0],ad.inputs[0]); L(t.outputs[0],ad.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0])
    return card('flame',(loc[0],loc[1],loc[2]+h/2),(h*.85,h),emis('flame',bd))
def eyes(x,y,z,ks,sz=1,back=0,col=(.80,.95,.30),st=4.5):
    E=em('eye',col,st); L=[]
    for sd in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.017*sz,segments=14,ring_count=8); o=bpy.context.object; o.data.materials.append(E); L.append((o,sd*.052*sz,1))
    L.append((glow('eg',(0,0,0),.55*sz,(.55,.85,.25) if st>3 else col,.18,p=3),0,1))
    for o,dx,_ in L:
        bs=o.scale.copy()
        for f,k in ks: o.scale=bs*k; o.keyframe_insert('scale',frame=f)
        for f in range(0,400,8): o.location=(x+dx,y+back*ss(ks[0][0]+30,ks[-1][0]+10,f)-(.05 if o.name.startswith('eg') else 0),z+.012*math.sin(f*.09+x)); o.keyframe_insert('location',frame=f)

if shot=='O1':   # jellyfish go dark one by one, 300f
    sky([(0,(.0004,.002,.006)),(.45,(.001,.010,.026)),(1,(.006,.052,.095))])
    C=[(.25,.55,1),(1,.36,.62),(.35,.85,.95),(.75,.42,1)]
    for i,(x,y,z,sz,d) in enumerate(((.9,1.2,.35,.42,268),(-1.7,3.2,.9,.5,196),(2.9,4.6,-.5,.5,170),(-.5,6.5,-.9,.55,150),(-4.2,7.5,-.2,.6,138),(4.8,9,1.6,.65,128),(.9,10.5,1.9,.6,120),(-2.6,12,1.5,.65,112),(7.2,13,-.8,.7,106),(-7.5,14,1.2,.7,102),(2.8,15,-.2,.7,98))): FURS.append(Jelly((x,y,z),sz,C[i%4],d,R.uniform(0,6)))
    for i in range(5): o=glow('shaft',(-5+i*2.4,16+i,5),7,(.10,.42,.62),.10,p=1.6); o.scale=(3.2,18,1); o.rotation_euler=(math.pi/2,-.28+.05*i,0)
    FURS.append(Motes(1500,(-6,-3,-3),(6,12,4),.0045,em('ms',(.45,.75,.9),.55),(.0012,0,-.0022)))
    camera([(0,(-.5,-4.6,-.5),(.2,3,.45),5.5),(300,(.55,-1.9,.55),(.75,3,.45),3.3)],32,1.8,.10)
if shot=='O2':   # a real trilobite fossil, 170f
    world((.002,.007,.014),1); g=rockground(6,.10,(.10,.085,.065),3,fr=1.2)
    o=fossil('tr2',1.25,(0,0,-.02),(0,0,float(os.environ.get('TR','3.14')))); sp=light('SPOT',(-1.2,1.6,2.2),(0,0,.12),190,(.62,.86,1),.25); sp.data.spot_size=.75; sp.data.spot_blend=.9; key2=light('AREA',(1.5,-1.0,.9),(0,0,.25),12,(1,.72,.45),.7)
    for L_,v in((sp,190),(key2,12)):
        for f,k in((0,.15),(35,1),(115,1),(160,0)): L_.data.energy=v*k; L_.data.keyframe_insert('energy',frame=f)
    FURS.append(Motes(500,(-1.4,-1.6,0),(1.4,1.4,1.4),.0022,mat('sd',(.8,.8,.7)),(.0009,0,-.0008),.03))
    camera([(0,(.66,-.66,.98),(.08,.05,.29),1.22),(170,(-.14,-.60,.88),(.07,.06,.31),.92)],50,2.0,.008)
if shot=='SP':   # asteroid, 190f
    world((0,0,0),1)
    def star(): FURS.append(Motes(1100,(-150,150,-90),(150,151,90),.07,em('st',(.85,.9,1),1.4),(0,0,0),0))
    star(); 
    def earth(n):
        N=n.nodes.new; L=n.links.new; tc=N('ShaderNodeTexCoord'); a_=N('ShaderNodeTexNoise'); a_.inputs['Scale'].default_value=.040; a_.inputs['Detail'].default_value=11; a_.inputs['Roughness'].default_value=.58; L(tc.outputs['Object'],a_.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.52; r.color_ramp.elements[0].color=(.004,.018,.055,1); r.color_ramp.elements[1].position=.56; r.color_ramp.elements[1].color=(.075,.075,.032,1); L(a_.outputs['Fac'],r.inputs[0])
        c=N('ShaderNodeTexNoise'); c.inputs['Scale'].default_value=.075; c.inputs['Detail'].default_value=13; c.inputs['Roughness'].default_value=.64; c.inputs['Distortion'].default_value=1.3; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,2.4); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],c.inputs['Vector']); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.48; cr.color_ramp.elements[1].position=.72; L(c.outputs['Fac'],cr.inputs[0])
        mx=N('ShaderNodeMixRGB'); L(cr.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[1]); mx.inputs[2].default_value=(.8,.82,.85,1); d=N('ShaderNodeBsdfDiffuse'); L(mx.outputs[0],d.inputs[0]); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.22; b2=N('ShaderNodeBsdfDiffuse'); b2.inputs[0].default_value=(.22,.50,1,1); m=N('ShaderNodeMixShader'); L(lw.outputs['Facing'],m.inputs[0]); L(d.outputs[0],m.inputs[1]); L(b2.outputs[0],m.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(m.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=30,segments=192,ring_count=96,location=(9,78,-22)); E_=bpy.context.object; bpy.ops.object.shade_smooth(); E_.data.materials.append(emis('earth',earth))
    for f in(0,190): E_.rotation_euler=(.3,.2,f*.0006); E_.keyframe_insert('rotation_euler',frame=f)
    glow('atm',(9,82,-22),76,(.18,.42,1),2.2,p=3.6)
    light('SUN',(-60,10,30),(0,60,-10),4.2,(1,.95,.88),.01)
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=7,radius=1)
    for v in bm.verts:
        n_=v.co.normalized(); d=.30*noise.fractal(n_*1.3,1,2,7)
        for k in range(26):
            c=Vector((math.sin(k*2.4)*math.cos(k*1.7),math.cos(k*2.4),math.sin(k*1.7)*math.sin(k*2.4+1))).normalized(); q=(n_-c).length/(.12+.20*((k*37)%10)/10)
            if q<1.25: d+=.075*(q*q-1 if q<1 else .35*(1.25-q)/.25)
        v.co=n_*(1+d)*1.0; v.co.x*=1.35
    me=bpy.data.meshes.new('a'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); A=bpy.data.objects.new('ast',me); bpy.context.collection.objects.link(A); me.materials.append(mat('rock',(.055,.047,.040),.95))
    P0,P1,P2=Vector((-2.1,-3.0,1.1)),Vector((.4,7,.5)),Vector((5,49.6,-7.5))
    for f in range(0,191,2):
        t=min(f/150,1); u=t**1.5; p=P0.lerp(P1,min(u*2.6,1)) if 0 else (1-u)**2*P0+2*u*(1-u)*P1+u*u*P2; A.location=p; A.rotation_euler=(f*.010,f*.016,f*.006); A.scale=(1,)*3 if f<150 else (0,)*3; A.keyframe_insert('location',frame=f); A.keyframe_insert('rotation_euler',frame=f); A.keyframe_insert('scale',frame=f)
    for nm,D,c,ks in(('fl',1,(1,.72,.38),((0,0),(147,0),(150,5),(162,24),(190,60))),('fl2',1,(1,.42,.12),((0,0),(149,0),(156,14),(190,46)))):
        g=glow(nm,(5,48.4,-7.3),D,c,8,p=2.2)
        for f,k in ks: g.scale=(max(k,1e-4),)*2+(1,); g.keyframe_insert('scale',frame=f)
    camera([(0,(0,-9,.4),(-.4,8,.1),7),(150,(.2,-7.6,.3),(3.2,30,-3.6),30),(190,(.2,-7.4,.3),(3.4,30,-3.8),40)],34,None,.05)
if shot=='T':    # triceratops in the ash; something small is alive, 230f
    sky([(0,(.012,.006,.004)),(.48,(.16,.052,.020)),(.62,(.085,.030,.016)),(1,(.010,.006,.006))]); rockground(60,.32,(.055,.050,.047),9,cy=14,fr=.3)
    o=fossil('tri',7.2,(0,2.6,-.15),(0,0,float(os.environ.get('TRI','0.5'))))
    light('AREA',(5,13,5.5),(0,2,1.2),2600,(1,.42,.16),5); light('AREA',(-5,-3,3.4),(0,2,1),120,(.45,.55,.75),3)
    glow('sun',(4,42,5.5),30,(1,.30,.08),.55,p=2)
    for i,(y,d) in enumerate(((-.4,.25),(6,.55),(14,.7),(28,.8))): fogcard((0,y,1.3+y*.05),(24+y*2,3.6+y*.2),(.30,.13,.07),.30,d,i+3,.0011)
    FURS.append(Motes(1500,(-6,-5,0),(6,9,6),.0085,mat('ash',(.32,.30,.29)),(.004,-.001,-.010),.12)); FURS.append(Motes(90,(-6,-4,0),(6,9,5),.0055,em('emb',(1,.26,.04),14),(.008,0,.012),.22))
    eyes(.42,-.42,.17,((0,0),(140,0),(150,1),(182,1),(184,.05),(187,1),(230,1)),.42,0,(1,.75,.45),2.6)
    camera([(0,(-4.6,-5.6,1.5),(.2,2,1.7),8.5),(120,(-.9,-3.9,.62),(.2,1.5,1.0),4.6),(230,(.10,-2.55,.34),(.40,.4,.26),2.2)],30,2.2,.03)
if shot in('F','F2'):    # first fire, 270f
    world((.006,.010,.022),1); rockground(40,.06,(.045,.032,.022),4,cy=8,fr=.6)
    G=[flame((.0,.05,-.03),.86,1,1.7),flame((-.09,-.03,-.03),.62,2,1.5),flame((.11,-.06,-.03),.52,3,1.5)]
    li=light('POINT',(0,-.10,.42),(0,0,0),0,(1,.42,.13)); li.data.shadow_soft_size=.16
    def lv(f): return ss(34,44,f)*.10+ss(60,130,f)*.90
    for f in range(0,272,2):
        l=lv(f); li.data.energy=70*l*(1+.16*math.sin(f*1.7)+.12*math.sin(f*.73+1)); li.data.keyframe_insert('energy',frame=f); li.location=(.035*math.sin(f*.9),-.10+.02*math.sin(f*1.3),.42+.03*math.sin(f*.6)); li.keyframe_insert('location',frame=f)
        for g in G:
            h=max(l,.0001)**.6
            if f==0: g['s']=list(g.scale); g['z']=g.location.z+.03
            g.scale=(g['s'][0]*h,g['s'][1]*h,1); g.location.z=-.03+(g['z'])*h; g.keyframe_insert('scale',frame=f); g.keyframe_insert('location',frame=f)
    wd=mat('wood',(.03,.018,.011),.9)
    for i in range(7): an=i*.9; bpy.ops.mesh.primitive_cylinder_add(radius=.028,depth=.62,location=(.13*math.cos(an),.13*math.sin(an),.09),rotation=(1.15,0,an+1.57),vertices=9); bpy.context.object.data.materials.append(wd)
    place('82_05',-1.0,.62,.0,-1.2,.8,60,10,1900,1); place('13_04',1.02,.75,-.12,.9,.78,120,10,1900,2); place('79_68',-.25,1.5,.0,-.2,.82,60,10,1700,3)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=.26,subdivisions=3,location=(1.1,.86,.08)); bpy.context.object.data.materials.append(wd)
    e_=Motes(70,(-.35,-.3,.2),(.35,.3,2.6),.0035,em('sp',(1,.36,.07),20),(.0015,0,.030),.09); FURS.append(e_)
    for i,(x,y,z) in enumerate(((-2.9,5.2,.62),(2.6,5.6,.58),(.7,6.4,.66),(-1.35,7.2,.6),(4.4,7.4,.68),(-5,7.6,.62))): eyes(x,y,z,((0,1),(66+i*9,1),(150+i*14,.8),(168+i*14,0),(270,0)),1.15,5)
    for i,(y,d) in enumerate(((4,.35),(9,.6))): fogcard((0,y,1.1),(24+y,3),(.06,.08,.12),.22,d,i+2,.0008)
    camera([(0,(.35,-2.0,.52),(0,0,.36),2.1),(100,(.2,-2.7,.72),(0,.3,.52),2.9),(270,(-.35,-4.0,1.0),(0,.8,.66),4.6)],34,2.0,.018)
if shot in('W','W2'):    # the cold, 300f
    sky([(0,(.05,.06,.075)),(.5,(.115,.135,.165)),(1,(.030,.038,.055))]); rockground(80,.55,(.62,.68,.78),12,cy=22,fr=.13)
    H=lambda x,y:.55*noise.fractal(Vector((x*.13,y*.13,12)),1.0,2.1,6)
    o=fossil('mam',5.0,(4.1,6.5,H(4.1,6.5)-.55),(0,0,float(os.environ.get('MAM','2.8')))); light('SUN',(9,18,7),(0,0,0),1.5,(.80,.88,1),.15); light('AREA',(-6,-4,5),(0,1,1),60,(.6,.72,1),5)
    for x,y,cl,st,sc,sd in((-.9,.2,'77_20',20,.84,1),(-1.9,1.75,'105_32',30,.88,2),(-3.4,.7,'77_30',10,.82,3),(-4.6,.3,'77_33',60,.70,4))[:1 if shot=='W2' else 4]:
        place(cl,x,y,H(x+.9,y)-.02,-math.pi/2 if cl=='105_32' else 0,sc,st,0,1500,sd,length=.055)
    for i,(y,d) in enumerate(((-1.5,.22),(3,.45),(8,.65),(16,.8),(30,.9))): fogcard((0,y,1.6+y*.06),(26+y*2,5+y*.25),(.42,.48,.56),.42,d,i+6,-.007+.001*i,scale=1.6)
    sm=em('snow',(.80,.88,1),.75); FURS.append(Motes(2600,(-7,-5,-.5),(7,12,5),.0095,sm,(.085,.006,-.026),.12,.035)); FURS.append(Motes(70,(-3,-5.6,0),(3,-3.2,3),.0052,sm,(.12,0,-.035),.1,.07))
    camera([(0,(-1.0,-6.6,1.05),(-1.0,.5,1.0),6.9),(300,(1.0,-5.7,.95),(1.5,.6,1.0),6.3)],36,2.4,.05)
if shot=='H':    # one kneels to comfort another, 170f
    sky([(0,(.03,.037,.05)),(.5,(.085,.10,.13)),(1,(.018,.024,.038))]); rockground(40,.12,(.60,.66,.76),5,cy=8,fr=.3)
    e1,A1,_=make('22_03',(0,0,.02),0,.86,0,2600,1,skin,hair); e2,A2,_=make('23_03',(0,0,.02),0,.80,0,2600,2,skin,hair)
    s.frame_set(100); p=[A.matrix_world@A.pose.bones['Head'].head for A in(A1,A2)]; print('HEADS',[[round(v,2) for v in q] for q in p]); m=(p[0]+p[1])/2
    for e in(e1,e2): e.location.x-=m.x; e.location.y-=m.y
    light('SUN',(5,9,5),(0,0,.5),2.4,(.75,.85,1),.08); light('AREA',(-2.4,-2.6,1.8),(0,0,.7),30,(1,.74,.52),1.2)
    for i,(y,d) in enumerate(((2.5,.45),(6,.7),(12,.85))): fogcard((0,y,1.2),(18+y*2,3.6+y*.2),(.34,.40,.48),.32,d,i+1,-.004)
    FURS.append(Motes(1100,(-3.5,-3.2,-.2),(3.5,6,3),.006,em('snow',(.80,.88,1),.7),(.018,0,-.013),.10,.012))
    camera([(0,(1.5,-4.2,1.0),(0,0,.72),4.4),(170,(.8,-3.5,.95),(0,0,.76),3.6)],42,2.0,.015)
if shot=='N':    # light spreads out of Africa, 290f
    world((0,0,0),1); FURS.append(Motes(1300,(-90,60,-50),(90,61,50),.028,em('st',(.85,.9,1),1.3),(0,0,0),0)); lat0,lon0=5.,34.
    def bd(n):
        N=n.nodes.new; L=n.links.new; tc=N('ShaderNodeTexCoord'); im=N('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath('assets/img/night.png')); L(tc.outputs['UV'],im.inputs[0])
        sc=N('ShaderNodeSeparateColor'); L(im.outputs[0],sc.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.16; mr.inputs[2].default_value=.85; L(sc.outputs[0],mr.inputs[0])
        la,lo=math.radians(lat0),math.radians(lon0); ce=N('ShaderNodeVectorMath'); ce.operation='DOT_PRODUCT'; ce.inputs[1].default_value=(math.cos(la)*math.cos(lo+math.pi),math.cos(la)*math.sin(lo+math.pi),math.sin(la)); nm=N('ShaderNodeVectorMath'); nm.operation='NORMALIZE'; L(tc.outputs['Object'],nm.inputs[0]); L(nm.outputs[0],ce.inputs[0]); ac=N('ShaderNodeMath'); ac.operation='ARCCOSINE'; L(ce.outputs['Value'],ac.inputs[0])
        nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; nz.inputs['Detail'].default_value=6; L(nm.outputs[0],nz.inputs['Vector']); ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; L(nz.outputs['Fac'],ad.inputs[0]); L(ac.outputs[0],ad.inputs[2])
        fr=N('ShaderNodeValue'); fr.name='front'; su=N('ShaderNodeMath'); su.operation='SUBTRACT'; L(fr.outputs[0],su.inputs[0]); L(ad.outputs[0],su.inputs[1]); mk=N('ShaderNodeMapRange'); mk.inputs[1].default_value=0; mk.inputs[2].default_value=.16; L(su.outputs[0],mk.inputs[0])
        for f,v in((0,.20),(40,.36),(230,3.6)): fr.outputs[0].default_value=v; fr.outputs[0].keyframe_insert('default_value',frame=f)
        ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; L(mr.outputs[0],ml.inputs[0]); L(mk.outputs[0],ml.inputs[1]); m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=9; L(ml.outputs[0],m2.inputs[0]); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.60,.26,1); L(m2.outputs[0],e.inputs[1])
        base=N('ShaderNodeEmission'); g=N('ShaderNodeMixRGB'); g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; g.inputs[2].default_value=(.16,.24,.40,1); L(im.outputs[0],g.inputs[1]); hs=N('ShaderNodeSeparateColor'); L(im.outputs[0],hs.inputs[0]); cc=N('ShaderNodeCombineColor')
        for i in range(3): L(hs.outputs[2],cc.inputs[i])
        L(cc.outputs[0],g.inputs[1]); cl=N('ShaderNodeMixRGB'); cl.blend_type='DARKEN'; cl.inputs[0].default_value=1; cl.inputs[2].default_value=(.030,.045,.075,1); L(g.outputs[0],cl.inputs[1]); L(cl.outputs[0],base.inputs[0])
        lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.30; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3.; L(lw.outputs['Facing'],pw.inputs[0]); rim=N('ShaderNodeEmission'); rim.inputs[0].default_value=(.13,.36,1,1); pm=N('ShaderNodeMath'); pm.operation='MULTIPLY'; pm.inputs[1].default_value=.55; L(pw.outputs[0],pm.inputs[0]); L(pm.outputs[0],rim.inputs[1])
        a1=N('ShaderNodeAddShader'); L(e.outputs[0],a1.inputs[0]); L(base.outputs[0],a1.inputs[1]); a2=N('ShaderNodeAddShader'); L(a1.outputs[0],a2.inputs[0]); L(rim.outputs[0],a2.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(a2.outputs[0],o.inputs[0])
    # sphere with explicit equirectangular UVs
    U,V_=257,129; V=[];F=[];uv=[]
    for j in range(V_):
        la=math.pi*(j/(V_-1)-.5)
        for i in range(U): lo=2*math.pi*i/(U-1); V.append((10*math.cos(la)*math.cos(lo),10*math.cos(la)*math.sin(lo),10*math.sin(la)))
    for j in range(V_-1):
        for i in range(U-1): F.append((j*U+i,j*U+i+1,(j+1)*U+i+1,(j+1)*U+i))
    me=bpy.data.meshes.new('e'); me.from_pydata(V,[],F); u=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; u.data[l.index].uv=((k%U)/(U-1),(k//U)/(V_-1))
    me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('earth',me); bpy.context.collection.objects.link(o); me.materials.append(emis('night',bd))
    for f in(0,290): o.rotation_euler=(.12,0,-math.pi/2-math.radians(lon0+180)+(-.18+.62*f/290)); o.keyframe_insert('rotation_euler',frame=f)
    glow('atm',(0,3,0),27.5,(.10,.32,1),1.1,p=3.4)
    camera([(0,(1.2,-15.5,2.4),(1.0,0,1.2),12),(290,(.0,-34,3.4),(0,0,0),30)],38,None,.03)
if shot in('K','K2'):    # torchlight along a painted wall; the paintings wake, 300f
    world((.002,.002,.003),1); import bmesh; bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=520,y_segments=140,size=1); uvl=bm.loops.layers.uv.new()
    for fc in bm.faces:
        for l in fc.loops: l[uvl].uv=((l.vert.co.x+1)/2,(l.vert.co.y+1)/2)
    for v in bm.verts:
        x,z=v.co.x*8,v.co.y*2; d=.30*noise.fractal(Vector((x*.42,z*.6,2)),1.0,2.0,3)+.05*noise.fractal(Vector((x*2.1,z*2.6,8)),.9,2.1,6); v.co=(x,d-.42*ss(.95,2.0,abs(z)),z)
    me=bpy.data.meshes.new('wall'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('wall',me); bpy.context.collection.objects.link(o)
    m=mat('rock',(.3,.2,.12),.92); n=m.node_tree; bs=n.nodes['Principled BSDF']; bs.inputs['Specular IOR Level'].default_value=.18; N=n.nodes.new; L=n.links.new
    im=N('ShaderNodeTexImage'); IM=[bpy.data.images.load(os.path.abspath(f'assets/cave/w{i:02d}.png')) for i in range(17)]; im.image=IM[0]; im.extension='CLIP'
    ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.2; ns.inputs['Detail'].default_value=12; tc=N('ShaderNodeTexCoord'); L(tc.outputs['Object'],ns.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=(.17,.10,.055,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.47,.34,.20,1); L(ns.outputs['Fac'],r.inputs[0])
    mx=N('ShaderNodeMixRGB'); L(im.outputs['Alpha'],mx.inputs[0]); L(r.outputs[0],mx.inputs[1]); L(im.outputs['Color'],mx.inputs[2]); L(mx.outputs[0],bs.inputs['Base Color']); me.materials.append(m)
    class Flip:
        def update(q,f): im.image=IM[((f-70)//2)%17 if f>=70 else 0]
    FURS.append(Flip())
    li=light('POINT',(0,-1,0),(0,0,0),0,(1,.60,.31)); li.data.shadow_soft_size=.10
    X=lambda f: -7.0+12.6*ss(-40,300,f)-.9
    for f in range(0,302,2): li.location=(X(f)+.55+.03*math.sin(f*.8),-1.35+.03*math.sin(f*1.1),.20+.04*math.sin(f*.67)); li.keyframe_insert('location',frame=f); li.data.energy=62*ss(0,24,f)*(1+.13*math.sin(f*1.63)+.10*math.sin(f*.71)); li.data.keyframe_insert('energy',frame=f)
    FURS.append(Motes(260,(-8,-2.6,-1.2),(8,-.4,1.4),.0022,mat('dust',(.8,.7,.6)),(.0006,0,.0004),.05))
    camera([(f,(X(f),-3.25+.55*ss(200,300,f),.02),(X(f)+.45,0,-.04),2.6) for f in range(0,301,10)],30,2.8,.03)
if shot=='F2': camera([(130,(.42,-1.75,1.02),(-.26,1.5,1.12),3.2),(270,(.28,-1.45,1.04),(-.26,1.5,1.13),2.95)],78,2.0,.012)
if shot=='W2': camera([(0,(-3.4,-9.5,2.3),(.2,2,1.15),9.8),(220,(-2.7,-11.6,3.0),(.6,2,1.35),12)],34,3.2,.05)
if shot=='K2':
    mp=N('ShaderNodeMapping'); q=4.6; mp.inputs['Scale'].default_value=(q,q,1); mp.inputs['Location'].default_value=(.865-q*.80,.47-q*.535,0); L(tc.outputs['UV'],mp.inputs[0]); L(mp.outputs[0],im.inputs[0])
    e,A=place('14_10',4.55,PY:=-.62,-1.02,float(os.environ.get('PR','3.14')),.84,60,0,2600,3); s.frame_set(100); print('HAND',[[round(v,2) for v in A.matrix_world@A.pose.bones[k].head] for k in('hand_l','hand_r','Head')])
    li.animation_data_clear(); li.data.animation_data_clear()
    for f in range(0,222,2): li.location=(5.35+.03*math.sin(f*.8),-1.0+.03*math.sin(f*1.1),-.30+.04*math.sin(f*.67)); li.keyframe_insert('location',frame=f); li.data.energy=60*(1+.13*math.sin(f*1.63)+.10*math.sin(f*.71)); li.data.keyframe_insert('energy',frame=f)
    camera([(0,(3.0,-2.7,.05),(4.95,-.25,-.02),3.1),(220,(3.45,-2.35,.12),(5.05,-.2,.05),2.8)],36,2.2,.015)
go(shot+('_t' if step>1 else ''),a,b,step)
