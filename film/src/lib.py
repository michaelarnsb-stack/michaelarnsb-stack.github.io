import os, bpy, math, random, sys
from mathutils import Vector, Matrix, noise
def reset(w=1280,h=536,samples=24,fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; r=s.render
    r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.fps=fps
    c=s.cycles; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=0.05
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False
    r.use_persistent_data=True; r.use_motion_blur=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s
def world(col,strength):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
def mat(name,col,rough=.8,emit=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    return m
def hairmat(name,col):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    h=n.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Color'].default_value=(*col,1); h.inputs['Roughness'].default_value=.35
    o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(h.outputs[0],o.inputs[0]); return m
def ss(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def hominin(clip,loc=(0,0,0),rot=0,scale=.8,offset=0,fur=True,seed=1,count=2200):
    """Load a mocap clip and reshape the modern body into an early hominin."""
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'assets/mo/{clip}.glb')
    new=[o for o in bpy.data.objects if o not in before]
    arm=[o for o in new if o.type=='ARMATURE'][0]
    body=[o for o in new if o.name.startswith('SuperHero')][0]
    for o in new:
        if o.name.startswith(('Icosphere','Eyebrows')): bpy.data.objects.remove(o)
    me=body.data
    hz=[v.co for v in me.vertices]
    headg=body.vertex_groups['Head'].index; hv=[]
    for v in me.vertices:
        w=sum(g.weight for g in v.groups if g.group==headg)
        if w>.3: hv.append((v,w))
    xs=[v.co for v,_ in hv]; info=[(min(c[i] for c in xs),max(c[i] for c in xs)) for i in range(3)]
    arm['headbox']=str(info)
    return arm,body,hv,info
def reshape(b,hv):
    top=1.81
    for v,w in hv:
        c=v.co; t=(top-c.z)/.238; f=ss(.02,-.09,c.y)
        muz=math.exp(-((t-.74)/.17)**2); brow=math.exp(-((t-.42)/.07)**2)
        c.y-=w*f*(.05*muz+.022*brow)
        if t<.38: c.y+=w*f*.035*(1-t/.38)
        c.z-=w*.035*ss(.5,0,t)
        c.x*=1+.10*w*muz
def proportion(a):
    P=a.pose.bones
    for fc in [f for f in a.animation_data.action.fcurves if f.data_path.endswith('scale')]: a.animation_data.action.fcurves.remove(fc)
    S={'upperarm':(.80,1.08,.80),'lowerarm':(.84,1.18,.84),'hand':(1.05,1.15,1.05),'thigh':(.86,.84,.86),'calf':(.88,.86,.88)}
    for k,v in S.items():
        for sd in 'lr':
            a.data.bones[f'{k}_{sd}'].inherit_scale='NONE'; P[f'{k}_{sd}'].scale=v
    for sd in 'lr': a.data.bones[f'foot_{sd}'].inherit_scale='NONE'
    a.data.bones['neck_01'].inherit_scale='NONE'; P['neck_01'].scale=(1.15,.8,1.15)
    a.data.bones['Head'].inherit_scale='NONE'; P['Head'].scale=(1.10,)*3
    for sd in 'lr': P[f'clavicle_{sd}'].scale=(.9,.80,.9)
def make(clip,loc,rot=0,scale=.8,start=0,count=2500,seed=1,skin=None,hair=None,length=.045,eyes=True):
    a,b,hv,_=hominin(clip); reshape(b,hv); proportion(a)
    act=a.animation_data.action
    for fc in act.fcurves:
        for k in fc.keyframe_points: k.co.x-=start; k.handle_left.x-=start; k.handle_right.x-=start
    e=bpy.data.objects.new('ctl',None); bpy.context.collection.objects.link(e)
    a.parent=e; e.scale=(scale,)*3; e.rotation_euler.z=rot; e.location=(loc[0],loc[1],loc[2]-.125*scale)
    b.data.materials.clear(); b.data.materials.append(skin); b.data.materials.append(hair)
    for o in a.children:
        if o.name.startswith('Eyes'):
            o.data.materials.clear(); o.data.materials.append(mat('wet',(.02,.012,.008),.08))
            for v in o.data.vertices: v.co.y-=.004
    FURS.append(Fur(e,a,b,count*22,seed,hair,length*1.0))
    return e,a,b
import numpy as np
FURS=[]
class Fur:
    """Strands rooted on the posed skin; groomed along each limb, then pulled by gravity and wind."""
    K=5
    def __init__(s,e,a,b,n,seed,hm,length):
        s.a,s.b,s.n=a,b,n; r=np.random.default_rng(seed); me=b.data; me.calc_loop_triangles()
        T=np.array([t.vertices for t in me.loop_triangles]); co=np.array([v.co for v in me.vertices])
        names={g.index:g.name for g in b.vertex_groups}; nv=len(co); dens=np.ones(nv); ln=np.ones(nv); s.bone=[]
        for v in me.vertices:
            d=max(((x.weight,names[x.group]) for x in v.groups),default=(0,'pelvis'))[1]; s.bone.append(d); c=v.co
            if d.startswith(('index','middle','ring','pinky','thumb','ball')): dens[v.index]=0
            elif d.startswith(('hand','foot')): dens[v.index]=.25; ln[v.index]=.35
            elif d.startswith(('lowerarm','calf')): ln[v.index]=.8
            elif d in('Head','neck_01') and c.z>1.55:
                face=ss(-.035,-.075,c.y)*ss(1.755,1.725,c.z)*ss(1.555,1.575,c.z); dens[v.index]=1-.97*face; ln[v.index]=.62-.45*face
            elif d.startswith('spine') and c.y<0: dens[v.index]=.55; ln[v.index]=.6
        P=co[T]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*dens[T].mean(1); f=r.choice(len(T),n,p=ar/ar.sum())
        s.T=T[f]; u=r.random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]; s.w=np.c_[1-u.sum(1),u]
        clump=r.integers(0,n,n)
        s.len=length*(ln[s.T]*s.w).sum(1)*r.uniform(.55,1.25,n); s.j=r.normal(0,1,(n,3))*.22; s.ph=r.uniform(0,6.28,n)
        s.bn=sorted(set(s.bone)); ix={k:i for i,k in enumerate(s.bn)}; s.vb=np.array([ix[k] for k in s.bone])
        s.cu=bpy.data.hair_curves.new('fur'); s.cu.add_curves([s.K]*n); s.cu.materials.append(hm)
        o=bpy.data.objects.new('fur',s.cu); bpy.context.collection.objects.link(o)
        rad=np.tile(np.linspace(1,.12,s.K),n)*.00042; at=s.cu.attributes.get('radius') or s.cu.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',rad.astype('f4'))
    def update(s,f):
        dg=bpy.context.evaluated_depsgraph_get(); ev=s.b.evaluated_get(dg); me=ev.data; nv=len(me.vertices)
        co=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(nv*3,'f4'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
        M=np.array(ev.matrix_world); R=M[:3,:3]; co=co@R.T+M[:3,3]; no=no@R.T; no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-9
        am=s.a.evaluated_get(dg); W=am.matrix_world; ax=[]
        for k in s.bn:
            m=(W@am.pose.bones[k].matrix).to_3x3(); d=np.array(m.col[1]); d/=np.linalg.norm(d)+1e-9
            if k.startswith(('spine','pelvis','neck')): d=-d if d[2]>0 else d
            if k=='Head': d=-d*.6+np.array((W@am.pose.bones[k].matrix).to_3x3().col[2])*0
            ax.append(d)
        ax=np.array(ax)[s.vb]
        w=s.w[:,:,None]; p=(co[s.T]*w).sum(1); n=(no[s.T]*w).sum(1); g=(ax[s.T]*w).sum(1)+np.array([0,0,-.45])
        g-=n*np.minimum(0,(g*n).sum(1))[:,None]*1.0; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
        wind=np.sin(f*.11+p[:,0]*3+p[:,2]*2+s.ph*.25)[:,None]*np.array([.16,.05,.02])
        t=np.linspace(0,1,s.K)[None,:,None]; d0=n*.62+g*.75+s.j; L=s.len[:,None,None]
        Q=p[:,None]+L*(t*d0[:,None]+t*t*(g*.35+wind+np.array([0,0,-.22]))[:,None])
        s.cu.attributes['position'].data.foreach_set('vector',Q.astype('f4').ravel()); s.cu.update_tag()
def ground(size=60,grass=26000,h=.5,hair=None,soil=None,amp=.35,f=.12,cx=0,cy=0,flat=None):
    N=160; import bmesh
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=N,y_segments=N,size=size/2)
    for v in bm.verts:
        v.co.x+=cx; v.co.y+=cy
        v.co.z=gz(v.co.x,v.co.y,amp,f)
    me=bpy.data.meshes.new('g'); bm.to_mesh(me); o=bpy.data.objects.new('ground',me); bpy.context.collection.objects.link(o)
    me.materials.append(soil); me.materials.append(hair)
    md=o.modifiers.new('gr','PARTICLE_SYSTEM'); st=md.particle_system.settings
    st.type='HAIR'; st.count=grass; st.hair_length=h; st.hair_step=4; st.render_step=3; st.length_random=.6; st.factor_random=h*.16; st.brownian_factor=h*.03
    st.child_type='SIMPLE'; st.rendered_child_count=22; st.child_radius=.26; st.child_length=1; st.roughness_2=.08
    st.root_radius=.5; st.tip_radius=.02; st.radius_scale=.0065; st.material=2; md.particle_system.seed=4
    return o
def gz(x,y,amp=.35,f=.12): return amp*noise.noise(Vector((x*f,y*f,3.1)))+.03*noise.noise(Vector((x*1.3,y*1.3,7)))
def emis(name,build):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); build(n); return m
def card(name,loc,size,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=(size[0],size[1],1); o.data.materials.append(m)
    o.visible_diffuse=o.visible_glossy=o.visible_shadow=False; return o
def moontex():
    from PIL import Image; im=np.asarray(Image.open('assets/img/moon.jpg').convert('RGB'),float)/255; H,Wd=im.shape[:2]; n=900
    y,x=np.mgrid[1:-1:n*1j,-1:1:n*1j]; r2=x*x+y*y; z=np.sqrt(np.clip(1-r2,0,1)); lat=np.arcsin(np.clip(y,-1,1)); lon=np.arctan2(x,z)
    o=im[np.clip(((.5-lat/np.pi)*H).astype(int),0,H-1),np.clip(((lon/(2*np.pi)+.5)*Wd).astype(int),0,Wd-1)]; o=np.clip((o/ o[r2<.9].mean())**1.25*.55,0,1)*(.55+.45*z[...,None]**.5)
    Image.fromarray((o*255).astype('u1')).save('assets/img/moondisc.png')
def moon(loc,d,col=(1,.80,.58),st=5,halo=1.0,rot=(math.pi/2,0,0)):
    def bd(n):
        N=n.nodes.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeVectorMath'); mp.operation='SUBTRACT'; mp.inputs[1].default_value=(.5,.5,0)
        ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; n.links.new(tc.outputs['UV'],mp.inputs[0]); n.links.new(mp.outputs[0],ln.inputs[0])
        ed=N('ShaderNodeMapRange'); ed.inputs[1].default_value=.5; ed.inputs[2].default_value=.488; n.links.new(ln.outputs['Value'],ed.inputs[0])
        r=N('ShaderNodeTexImage'); moontex(); r.image=bpy.data.images.load(bpy.path.abspath(os.path.abspath('assets/img/moondisc.png'))); n.links.new(tc.outputs['UV'],r.inputs[0])
        mx=N('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[1].default_value=(*col,1); n.links.new(r.outputs[0],mx.inputs[2])
        e=N('ShaderNodeEmission'); e.inputs[1].default_value=st; n.links.new(mx.outputs[0],e.inputs[0])
        t=N('ShaderNodeBsdfTransparent'); m=N('ShaderNodeMixShader'); n.links.new(ed.outputs[0],m.inputs[0]); n.links.new(t.outputs[0],m.inputs[1]); n.links.new(e.outputs[0],m.inputs[2])
        o=N('ShaderNodeOutputMaterial'); n.links.new(m.outputs[0],o.inputs[0])
    card('moon',loc,(d,d),emis('moon',bd),rot)
    glow('halo',(loc[0],loc[1]+.5,loc[2]),d*5,col,halo,rot)
def glow(name,loc,d,col,st,rot=(math.pi/2,0,0),p=2.6):
    def bd(n):
        N=n.nodes.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeVectorMath'); mp.operation='SUBTRACT'; mp.inputs[1].default_value=(.5,.5,0)
        ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; n.links.new(tc.outputs['UV'],mp.inputs[0]); n.links.new(mp.outputs[0],ln.inputs[0])
        mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.5; mr.inputs[2].default_value=0; n.links.new(ln.outputs['Value'],mr.inputs[0])
        pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=p; n.links.new(mr.outputs[0],pw.inputs[0])
        ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=st; ml.name='st'; n.links.new(pw.outputs[0],ml.inputs[0])
        e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); n.links.new(ml.outputs[0],e.inputs[1])
        t=N('ShaderNodeBsdfTransparent'); a=N('ShaderNodeAddShader'); n.links.new(e.outputs[0],a.inputs[0]); n.links.new(t.outputs[0],a.inputs[1])
        o=N('ShaderNodeOutputMaterial'); n.links.new(a.outputs[0],o.inputs[0])
    return card(name,loc,(d,d),emis(name,bd),rot)
def fogcard(loc,size,col,st,dens,seed,drift=.0006,rot=(math.pi/2,0,0),scale=2.2):
    """Drifting ground mist: brightest low, dissolving upward."""
    def bd(n):
        N=n.nodes.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(size[0]/size[1],1,1)
        d=mp.inputs['Location'].driver_add('default_value',0).driver; d.expression=f'frame*{drift}+{seed*3.7}'
        n.links.new(tc.outputs['UV'],mp.inputs[0]); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=scale; ns.inputs['Detail'].default_value=5; n.links.new(mp.outputs[0],ns.inputs['Vector'])
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.32; r.inputs[2].default_value=.72; n.links.new(ns.outputs['Fac'],r.inputs[0])
        sp=N('ShaderNodeSeparateXYZ'); n.links.new(tc.outputs['UV'],sp.inputs[0])
        g=N('ShaderNodeValToRGB'); el=g.color_ramp.elements; el[0].color=(0,0,0,1); el[1].color=(0,0,0,1); k=el.new(.22); k.color=(1,1,1,1); g.color_ramp.interpolation='EASE'; n.links.new(sp.outputs[1],g.inputs[0])
        gx=N('ShaderNodeValToRGB'); el=gx.color_ramp.elements; el[0].color=(0,0,0,1); el[1].color=(0,0,0,1)
        for q in(.2,.8): k=el.new(q); k.color=(1,1,1,1)
        n.links.new(sp.outputs[0],gx.inputs[0])
        def mul(a,b):
            m=N('ShaderNodeMath'); m.operation='MULTIPLY'; n.links.new(a,m.inputs[0])
            if isinstance(b,float): m.inputs[1].default_value=b
            else: n.links.new(b,m.inputs[1])
            return m.outputs[0]
        fac=mul(mul(mul(r.outputs[0],g.outputs[0]),gx.outputs[0]),float(dens))
        e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st
        t=N('ShaderNodeBsdfTransparent'); m=N('ShaderNodeMixShader'); n.links.new(fac,m.inputs[0]); n.links.new(t.outputs[0],m.inputs[1]); n.links.new(e.outputs[0],m.inputs[2])
        o=N('ShaderNodeOutputMaterial'); n.links.new(m.outputs[0],o.inputs[0])
    return card('fog',loc,size,emis('fog',bd),rot)
def acacia(loc,h,seed,m):
    R=random.Random(seed); cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=2; tips=[]
    def br(p,d,l,r,k):
        pts=[p]; 
        for i in range(5):
            d=(d+Vector((R.gauss(0,.17),R.gauss(0,.17),R.gauss(.02,.08)))).normalized(); pts.append(pts[-1]+d*l/5)
        sp=cu.splines.new('POLY'); sp.points.add(5)
        for i,q in enumerate(pts): sp.points[i].co=(*q,1); sp.points[i].radius=r*(1-.45*i/5)
        if k==0: tips.append(pts[-1]); return
        for i in range(3 if k>1 else 4):
            an=R.uniform(0,6.28); out=Vector((math.cos(an),math.sin(an),R.uniform(.25,.6))); br(pts[-1-(i%2)],(d*.35+out).normalized(),l*R.uniform(.6,.8),r*.52,k-1)
    br(Vector((0,0,-.3)),Vector((R.uniform(-.25,.25),0,1)),h*.5,h*.035,3)
    o=bpy.data.objects.new('tree',cu); o.location=loc; bpy.context.collection.objects.link(o); cu.materials.append(m)
    V=[];F=[]
    for t in tips:
        for _ in range(150):
            q=t+Vector((R.gauss(0,h*.085),R.gauss(0,h*.085),R.gauss(h*.02,h*.018))); 
            for j in range(3): V.append(q+Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.6)))*h*.008)
            F.append((len(V)-3,len(V)-2,len(V)-1))
    me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); me.materials.append(m); l=bpy.data.objects.new('leaf',me); l.location=loc; bpy.context.collection.objects.link(l)
def light(kind,loc,target,energy,col,size=1):
    d=bpy.data.lights.new('L',kind); d.energy=energy; d.color=col
    if kind=='SUN': d.angle=size
    elif kind=='AREA': d.size=size
    o=bpy.data.objects.new('L',d); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
def camera(keys,lens,fstop=None,shake=.0):
    """keys: (frame, position, target, focus_distance)"""
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); s=bpy.context.scene; s.camera=o; c.lens=lens; c.clip_end=500
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    q0=None
    for f in range(keys[0][0],keys[-1][0]+1,2):
        i=max(j for j in range(len(keys)) if keys[j][0]<=f); i=min(i,len(keys)-2) if len(keys)>1 else 0
        A,B=keys[i],keys[min(i+1,len(keys)-1)]; t=ss(A[0],B[0],f) if B[0]>A[0] else 0
        p=Vector(A[1]).lerp(Vector(B[1]),t); g=Vector(A[2]).lerp(Vector(B[2]),t); u=f*.035
        p+=shake*Vector((noise.noise(Vector((u,0,1))),noise.noise(Vector((u,5,2))),noise.noise(Vector((u,9,3)))))
        g+=shake*1.5*Vector((noise.noise(Vector((u,20,1))),0,noise.noise(Vector((u,29,3)))))
        o.location=p; q=(g-p).to_track_quat('-Z','Y'); 
        o.rotation_mode='QUATERNION'
        if q0 and q0.dot(q)<0: q.negate()
        q0=q; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        if fstop: c.dof.focus_distance=A[3]+(B[3]-A[3])*t; c.dof.keyframe_insert('focus_distance',frame=f)
    return o
def go(name,a,b,step=1):
    s=bpy.context.scene; import time,os
    os.makedirs(f'out/{name}',exist_ok=True)
    for f in range(a,b,step):
        p=f'out/{name}/{f:04d}.png'
        if os.path.exists(p) and step==1: continue
        s.frame_set(f); [x.update(f) for x in FURS]; s.render.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print('FR',name,f,round(time.time()-t,1),flush=True)
def act_head(a,keys,bone='Head'):
    """Layer directed head acting (pitch,yaw in degrees) over the captured motion."""
    from mathutils import Quaternion
    fcs=[a.animation_data.action.fcurves.find(f'pose.bones["{bone}"].rotation_quaternion',index=i) for i in range(4)]
    vals=[]
    for f in range(keys[0][0],keys[-1][0]+1):
        i=max(j for j in range(len(keys)-1) if keys[j][0]<=f); A,B=keys[i],keys[i+1]; t=ss(A[0],B[0],f)
        p=math.radians(A[1]+(B[1]-A[1])*t); y=math.radians(A[2]+(B[2]-A[2])*t)
        q=Quaternion([c.evaluate(f) for c in fcs])@Quaternion((0,1,0),y)@Quaternion((1,0,0),p); vals.append((f,q))
    ac=a.animation_data.action
    for c in fcs: ac.fcurves.remove(c)
    P=a.pose.bones[bone]
    for f,q in vals: P.rotation_quaternion=q; P.keyframe_insert('rotation_quaternion',frame=f)
