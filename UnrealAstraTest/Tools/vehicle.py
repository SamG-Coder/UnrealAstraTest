"""Generate a single fleet vehicle at source resolution, export evaluated geometry and render review views."""
import bpy,sys,os,math,bl_shape,_bl_cli
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import *
roster=['sedan','suv','taxi','cargo_van','compact','pickup','midsize','minivan','coupe']
item=sys.argv[1];index=roster.index(item)
source=root/'Tools/Fleet'/(item+'.py')
out=art/'Vehicles';out.mkdir(exist_ok=True)
review=root.parent/'review';review.mkdir(exist_ok=True)
from_blend='--from-blend' in sys.argv
if from_blend:
    bpy.ops.wm.open_mainfile(filepath=str(out/(item+'.blend')))
    s=bpy.context.scene
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    exec(compile(source.read_text(encoding='utf-8-sig'),str(source),'exec'),{'__name__':'__main__','__file__':str(source)})
    print('subdivision review',bl_shape.preflight())
    bpy.context.view_layer.update()
    s=bpy.context.scene
    if item=='cargo_van':
        # Reshape in world space with an unchanged origin on each individual part.
        for ob in list(s.objects):
            if ob.type not in {'CURVE','MESH'}: continue
            if ob.data.users>1:ob.data=ob.data.copy()
            mat=ob.matrix_world.copy()
            def adjust(q):
                p=mat@Vector(q[:3])
                p.x*=.901
                if p.z>1.24:p.z=1.24+(p.z-1.24)*.735
                return mat.inverted()@p
            if ob.type=='MESH':
                for v in ob.data.vertices:v.co=adjust(v.co)
                ob.data.update()
            else:
                for spline in ob.data.splines:
                    for pp in spline.points:pp.co=(*adjust(pp.co),pp.co.w)
                    for pp in spline.bezier_points:
                        pp.co,pp.handle_left,pp.handle_right=[adjust(t) for t in (pp.co,pp.handle_left,pp.handle_right)]
        bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def registration():
    # Probe the mounting shelf after subdivision and size the plate to the recess.
    z=[.744,.842,.809,.496,.43,.714,.84,.84,.554][index]
    w=[.369,.381,.368,.347,.338,.331,.37,.362,.324][index]
    h=[.145,.12,.128,.143,.131,.133,.131,.136,.12][index]
    x=[]
    for row in [-.45,0,.45]:
        for u in [-.47,0,.47]:
            hit,v,*_=s.ray_cast(deps,(-4,w*u,z+row*h),(1,0,0))
            if hit:x.append(v.x)
    assert x and min(x)<-1.45,(item,x)
    d=min(x)-.005
    print('registration support',round(d,4),round(max(x)-min(x),4))
    def mat(n,c):
        m=bpy.data.materials.new('Tags · '+n);m.diffuse_color=(*c,1)
        if bpy.app.version<(5,0,0):m.use_nodes=True
        m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
        return m
    edge=mat('Seal',(.012,.014,.018));base=mat('Enamel',(.706,.737,.69));blue=mat('Ink',(.009,.036,.068))
    for tag,m,depth,offset,margin in [('Tray',edge,.027,.008,.015),('Enamel',base,.006,-.008,0),('Header',blue,.002,-.012,0)]:
        bpy.ops.mesh.primitive_cube_add(size=1,location=(d+offset,0,z+(.414*h if tag=='Header' else 0)))
        o=bpy.context.object;o.name='Registration '+tag
        o.dimensions=(depth,w+margin,h+margin if tag!='Header' else .14*h)
        o.data.materials.append(m)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        mod=o.modifiers.new('Edge pressing','BEVEL');mod.width=.002;mod.segments=4
    bpy.ops.object.text_add(location=(d-.012,0,z-h*.054),rotation=(pi/2,0,-pi/2))
    t=bpy.context.object;t.name='Registration stamp'
    t.data.body=['NBR 723','TCK 164','CAB 013','DAK 808','VGS 905','QTN 381','JHL 145','LST 410','CNR 182'][index]
    t.data.align_x='CENTER';t.data.align_y='CENTER'
    t.data.extrude=.007;t.data.bevel_depth=.003;t.data.bevel_resolution=2
    t.data.materials.append(blue);bpy.context.view_layer.update()
    t.scale=(w*.85/t.dimensions.x,h*.57/t.dimensions.y,.095)
    bpy.context.view_layer.update()
if not from_blend:registration()
# Bind the cabin glass explicitly. Lamp optics and mirrors also use "glass"
# in their names, and must retain their own lighting and opaque backings.
privacy={'tinted cargo glazing','privacy glass','privacy tint'}
windows=privacy|{'solar glass','heat absorbing windscreen','solar control glass',
                 'smoked solar glass','solar green','solar glazing','heat absorbing glass'}
panes=Model('Traffic'+str(index)+'_Glass')
mesh=Model('Traffic'+str(index))
def prep(mat,name,pts):
    c=np.array(mat.diffuse_color[:3]) if mat else np.ones(3)*.12
    rough,metal=.43,.12
    if mat and mat.node_tree:
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if bs is not None:
            a=np.array(bs.inputs['Base Color'].default_value[:3])
            if a.max()>.002:c=a
            rough=bs.inputs['Roughness'].default_value
            metal=bs.inputs['Metallic'].default_value
    desc=mat.name.lower() if mat else ''
    if desc in windows:
        dark=desc in privacy
        return surface('284657' if dark else '679199',.255 if dark else .135,0,.009,'Pane')
    p=name.lower()+' '+desc
    emission=.016
    if c[0]>.175 and c[1]<c[0]*.115 and ('calliper' not in p and 'caliper' not in p) and pts[:,0].mean()<-1.2:
        c=np.array([1,.004,.001])
        emission=10.5 if any(k in p for k in ['ribbon','guide','led','prism','brake','optic','emitter']) else 3.4
    elif pts[:,0].mean()>1.27 and .25<pts[:,2].mean()<1.55 and any(k in p for k in ['daytime','xenon','headlight','lamp lens','lamp glass','projector','lens facet','drl','daylight','running light','headlamp lens','headlight strip','headlamp inner','lamp lens','low beam','light guide','high beam']):
        if c.mean()>.2 or 'projector' in desc or 'daylight' in desc or 'drl' in desc:
            emission=9;c=np.array([.789,.897,1])
    elif 'glass' in desc or 'privacy' in desc or 'windscreen' in desc:
        c=np.array([.013,.024,.038]);metal=.39;rough=.14
    if 'roof light diffuser' in desc:emission=1.9
    if desc.startswith("tags · enamel"):emission=.34
    if item=='cargo_van':
        if 'porcelain' in desc: c=np.array([.312,.311,.308]);rough=.39
        if 'ruby reflector' in desc and pts[:,0].mean()<-1.4:
            c=np.array([.61,.00021,.00015]);emission=8.7;metal=.01;rough=.71
        if 'lens facets' in desc and pts[:,0].mean()<-1.2:c=np.array([.061,.031,.029])
    return surface(c,max(.135,rough),metal,emission,'Leaves')
for ob in list(s.objects):
    if ob.type not in ['MESH','CURVE','SURFACE','FONT'] or ob.hide_render:continue
    ev=ob.evaluated_get(deps);me=ev.to_mesh()
    if not me or len(me.polygons)==0:ev.to_mesh_clear();continue
    me.calc_loop_triangles()
    v=np.empty((len(me.vertices),3),'f')
    n=np.empty_like(v)
    me.vertices.foreach_get('co',v.ravel())
    me.vertices.foreach_get('normal',n.ravel())
    mat=np.array(ev.matrix_world)
    xyz=v@mat[:3,:3].T+mat[:3,3]
    n=unit(n@np.linalg.inv(mat[:3,:3]))
    faces=np.empty((len(me.loop_triangles),3),dtype='i')
    me.loop_triangles.foreach_get('vertices',faces.ravel())
    if np.linalg.det(mat[:3,:3])<0:faces=faces[:,::-1]
    ids=np.empty(len(faces),dtype='i')
    me.loop_triangles.foreach_get('material_index',ids)
    for k in np.unique(ids):
        tri=faces[ids==k]
        used,local=np.unique(tri,return_inverse=True)
        points=xyz[used];N=n[used]
        if ob.name=="Registration stamp":points[:,1]*=-1;N[:,1]*=-1;local=local.reshape(-1,3)[:,::-1]
        finish=prep(me.materials[k] if k<len(me.materials) else None,ob.name,points)
        target=panes if finish[0]=='Pane|' else mesh
        target.add(points,local.reshape(-1,3),finish,N,label=ob.name)
    ev.to_mesh_clear()
assert panes.groups and mesh.groups, item
print(item,'triangles',mesh.export(),'window triangles',panes.export())
if not from_blend:
    s.render.engine='CYCLES'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(item+'.blend')),compress=True)
if not from_blend and '--export-only' not in sys.argv:
    _bl_cli.cycles('AUTO')
    s.world=bpy.data.worlds.new('Gallery');s.world.color=(.25,.26,.29)
    s.cycles.samples=7;s.cycles.use_denoising=True
    s.render.resolution_x=768;s.render.resolution_y=448;s.render.resolution_percentage=100
    for pos,w,h,e in [((-4,4,5),4,2.5,530),((1,-3,5),5,1,820),((4,4,2),4,1,590)]:
        bpy.ops.object.light_add(type='AREA',location=pos);l=bpy.context.object
        l.data.shape='RECTANGLE';l.data.size=w;l.data.size_y=h;l.data.energy=e
        l.rotation_euler=(Vector((0,0,.62))-l.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=90)
    bpy.context.object.data.materials.append(bpy.data.materials.new('Pavement'))
    bpy.ops.object.camera_add()
    s.camera=bpy.context.object;s.camera.data.lens=44
    d=[8,8.3,8.5,9.65,6.66,10.25,7.79,8.65,7.74][index]
    for j,(a,h) in enumerate([(2.59,2.39),(-.682,2.16)]):
        s.camera.location=(d*cos(a),d*sin(a),h)
        s.camera.rotation_euler=(Vector((0,0,1.03 if index in [3,5] else .757))-s.camera.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(review/(item+str(j)+'.png'))
        bpy.ops.render.render(write_still=True)
