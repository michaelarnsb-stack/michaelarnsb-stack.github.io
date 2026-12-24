# silhouettes for the cave wall: running hunters (sequence) and an open hand
import sys; sys.argv+=['X','0','1','2','4','512']; src=open('src/scenes.py').read(); exec(src[:src.index("if shot=='O1'")])
s.render.resolution_x=1024; s.render.resolution_y=384; s.cycles.samples=4; s.cycles.use_denoising=False; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; world((0,0,0),0)
W=em('w',(1,1,1),1); c=bpy.data.cameras.new('c'); C=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(C); s.camera=C; c.type='ORTHO'; C.rotation_euler=(math.pi/2,0,0)
def flat(cl,st):
    a_,b_,hv,_=hominin(cl); 
    for o in a_.children:
        o.data.materials.clear(); o.data.materials.append(W)
    for fc in a_.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.co.x-=st; k.handle_left.x-=st; k.handle_right.x-=st
    return a_
if sys.argv[1]=='hand':
    a_=flat('77_30',0); a_.animation_data_clear(); [setattr(p,'matrix_basis',Matrix()) for p in a_.pose.bones]; bpy.context.view_layer.update(); h=a_.matrix_world@a_.pose.bones['middle_01_l'].head
    C.rotation_euler=(0,0,-math.pi/2); C.location=(h.x-.02,h.y,5); c.ortho_scale=.30; s.render.resolution_x=s.render.resolution_y=512; s.render.filepath='assets/cave/hand.png'; bpy.ops.render.render(write_still=True)
else:
    for i,(cl,st) in enumerate((('16_35',6),('09_02',4),('16_45',14),('09_06',9))):
        a_=flat(cl,st); s.frame_set(0); p=a_.matrix_world@a_.pose.bones['pelvis'].head; s.frame_set(15); q=a_.matrix_world@a_.pose.bones['pelvis'].head; d=q-p; r=-math.atan2(d.y,d.x)
        e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); a_.parent=e; e.rotation_euler.z=r; e.scale=(.62,)*3; e['x']=i*1.05-1.6; e['a']=a_.name
    C.location=(0,-8,.66); c.ortho_scale=4.6; E=[o for o in bpy.data.objects if 'a' in o]
    for f in range(0,17):
        s.frame_set(f)
        for e in E: e.location.x=0; e.location.y=0
        bpy.context.view_layer.update()
        for e in E: q=bpy.data.objects[e['a']].matrix_world@bpy.data.objects[e['a']].pose.bones['pelvis'].head; e.location.x=e['x']-q.x; e.location.y=-q.y
        s.render.filepath=f'out/hunt/{f:03d}.png'; bpy.ops.render.render(write_still=True)
