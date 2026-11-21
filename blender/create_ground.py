"""
A New World — ground plane + barriers
Run this in Blender: Scripting workspace → Run Script
"""
import bpy
import bmesh

# --- clean entire scene ---
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for c in list(bpy.context.scene.collection.children):
    bpy.context.scene.collection.children.unlink(c)

# --- ground plane ---
bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = 'World_Ground'

bm = bmesh.new()
bm.from_mesh(ground.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=19, use_grid_fill=True)
bm.to_mesh(ground.data)
bm.free()

mat = bpy.data.materials.new('Ground_Mat')
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.12, 0.20, 0.08, 1.0)
bsdf.inputs['Roughness'].default_value  = 0.9
bsdf.inputs['Specular IOR Level'].default_value = 0.0
ground.data.materials.append(mat)

# --- camera ---
cam_data = bpy.data.cameras.new('World_Cam')
cam = bpy.data.objects.new('World_Cam', cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = (0, 0, 400)
cam.rotation_euler = (0, 0, 0)
bpy.context.scene.camera = cam

# --- sun ---
bpy.ops.object.light_add(type='SUN', location=(10, 10, 50))
sun = bpy.context.active_object
sun.name = 'World_Sun'
sun.data.energy = 3.0
sun.rotation_euler = (0.3, 0.1, 0.5)

# --- barrier material ---
wall_mat = bpy.data.materials.new('Barrier_Mat')
wall_mat.use_nodes = True
wall_bsdf = wall_mat.node_tree.nodes.get('Principled BSDF')
wall_bsdf.inputs['Base Color'].default_value = (0.55, 0.52, 0.48, 1.0)
wall_bsdf.inputs['Roughness'].default_value  = 0.85
wall_bsdf.inputs['Specular IOR Level'].default_value = 0.05

# --- barriers ---
HALF = 250   # half of 500 m
H    = 10    # height
T    = 2     # thickness

barrier_col = bpy.data.collections.new('Barriers')
bpy.context.scene.collection.children.link(barrier_col)

walls = [
    #  name           x       y       scale_x    scale_y
    ('Barrier_N',     0,      HALF,   502,       T),
    ('Barrier_S',     0,     -HALF,   502,       T),
    ('Barrier_E',     HALF,   0,      T,         502),
    ('Barrier_W',    -HALF,   0,      T,         502),
]

for name, x, y, sx, sy in walls:
    mesh = bpy.data.meshes.new(name)
    obj  = bpy.data.objects.new(name, mesh)

    bm2 = bmesh.new()
    bmesh.ops.create_cube(bm2, size=1)
    bm2.to_mesh(mesh)
    bm2.free()

    obj.location = (x, y, H / 2)
    obj.scale    = (sx, sy, H)
    obj.data.materials.append(wall_mat)

    barrier_col.objects.link(obj)

print("[A New World] 500x500 m ground + 4 barriers — done")
