import bpy,sys
from pathlib import Path
from mathutils import Vector
import _bl_cli
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(p/'Art/Fastback.blend'))
s=bpy.context.scene
s.world=bpy.data.worlds.new('Studio')
s.world.color=(.24,.26,.32)
s.render.engine='CYCLES'
_bl_cli.cycles('AUTO')
s.cycles.samples=10
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
for pos,w,h,e in [((-4,4,5),4,2.5,470),((1,-3,5),5,1,530),((4,4,2),4,1,490)]:
    bpy.ops.object.light_add(type='AREA',location=pos);l=bpy.context.object
    l.data.shape='RECTANGLE';l.data.size=w;l.data.size_y=h;l.data.energy=e
    l.rotation_euler=(Vector((0,0,.58))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=90)
bpy.context.object.data.materials.append(bpy.data.materials.new('Pavement'))
bpy.ops.object.camera_add()
s.camera=bpy.context.object
for i,pt in enumerate([(-6.51,-.04,1.92),(6.32,3,2.36),(.002,-9.2,1.14),(-5.18,-4.02,1.85)]):
    s.camera.location=pt;s.camera.data.lens=57 if i==2 else 37
    s.camera.rotation_euler=(Vector((-.24,0,.65))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(p.parent/('review/Coupe%d.png'%i))
    bpy.ops.render.render(write_still=True)
