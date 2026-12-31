"""Optional orthographic view of existing meshes. Run blender -b --python render.py in carrier/."""
import bpy
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=14
sc.cycles.use_denoising=False
sc.render.resolution_x=1700
sc.render.resolution_y=679
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new("Studio")
sc.world.use_nodes=True
sc.world.node_tree.nodes.get("Background").inputs[0].default_value=(.82,.9,1,1)
sc.world.node_tree.nodes.get("Background").inputs[1].default_value=.80
def colour(code):
 return tuple((v/255.)**2.2 for v in bytes.fromhex(code))+(1.,)
def paint(o,col,shine=0):
 m=bpy.data.materials.new(name=col)
 m.use_nodes=True
 b=m.node_tree.nodes.get("Principled BSDF")
 b.inputs['Base Color'].default_value=colour(col)
 b.inputs['Metallic'].default_value=shine
 b.inputs['Roughness'].default_value=.36
 if o.name.startswith('wrap'):b.inputs['Alpha'].default_value=.42
 o.data.materials.append(m)
color={'top':'304C6B','rail':'304C6B','cell':'3C9C97','board':'126143','key':'F4A727','guard':'FBFCFC','leaf_left':'B8B9BC','leaf_right':'B8B9BC','bead':'EF470D','wrap':'F6CB76','band1':'D4AD60','band2':'D4AD60','w2':'FFE78C','w3':'3F4A51','w0':'B34833','w1':'27334B','splice1':'151A23','splice2':'151A23','power':'54677C'}
for name,col in color.items():
 bpy.ops.wm.stl_import(filepath=str(Path('meshes',name+'.stl').resolve()))
 o=bpy.context.object
 o.name=name
 paint(o,col,.62 if name.startswith('leaf') else .09)
center=Vector((63,0,0))
for pos,power,size in (((8,-32,122),180000,82),((99,76,45),82000,60)):
 bpy.ops.object.light_add(type='AREA',location=pos)
 l=bpy.context.object
 l.data.energy=power
 l.data.shape='DISK'
 l.data.size=size
 l.rotation_euler=(center-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=2000,location=(50,0,-12.3))
paint(bpy.context.object,'E5EEF4')
bpy.ops.object.camera_add(location=center+Vector((-9,55,140)))
o=bpy.context.object
sc.camera=o
o.data.type='ORTHO'
o.data.ortho_scale=110
o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(Path('carrier.png').resolve())
bpy.ops.render.render(write_still=True)
