# blender -b -P render_assembly.py -- <mode assembled|exploded> <out.png>
import bpy, sys, math, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]; MODE, OUT = argv[0], argv[1]
S = '/workspace/evokin_repo/stl/'
PARTS = {  # name: (colour, exploded offset)
 'torso_front': ((0.44, 0.66, 0.29, 1), (0, -70, 0)), 'torso_back': ((0.36, 0.58, 0.24, 1), (0, 70, 0)),
 'head_front': ((0.52, 0.74, 0.36, 1), (0, -70, 120)), 'head_back': ((0.40, 0.62, 0.28, 1), (0, 70, 120)),
 'tray': ((0.25, 0.25, 0.27, 1), (0, 0, -60)), 'yaw_collar': ((0.2, 0.2, 0.22, 1), (0, 0, 20)),
 'yaw_retainer_A': ((0.3, 0.3, 0.33, 1), (40, 0, 30)), 'yaw_retainer_B': ((0.3, 0.3, 0.33, 1), (-40, 0, 30)),
 'yaw_coupler': ((0.15, 0.15, 0.17, 1), (0, 0, 45)), 'yaw_thrust_washer': ((0.5, 0.5, 0.52, 1), (0, 0, 60)),
 'neck_turret': ((0.22, 0.22, 0.25, 1), (0, 0, 80)), 'tilt_hub': ((0.1, 0.1, 0.12, 1), (-40, 0, 95)),
 'arm_L': ((0.27, 0.27, 0.3, 1), (60, -30, 0)), 'arm_R': ((0.27, 0.27, 0.3, 1), (-60, -30, 0)),
 'paw_pad_L': ((0.79, 0.72, 0.61, 1), (75, -60, 0)), 'paw_pad_R': ((0.79, 0.72, 0.61, 1), (-75, -60, 0)),
 'reference/dummy_servo_yaw': ((0.1, 0.3, 0.8, 1), (0, 0, 20)), 'reference/dummy_horn_yaw': ((0.9, 0.9, 0.9, 1), (0, 0, 35)),
 'reference/dummy_servo_tilt': ((0.1, 0.3, 0.8, 1), (0, 0, 80)), 'reference/dummy_horn_tilt': ((0.9, 0.9, 0.9, 1), (-25, 0, 95)),
 'reference/dummy_pi': ((0.1, 0.5, 0.2, 1), (0, -25, -60)), 'reference/dummy_cam': ((0.8, 0.2, 0.2, 1), (0, -95, 120)),
 'reference/dummy_speaker': ((0.6, 0.1, 0.6, 1), (0, 95, 0)), 'reference/dummy_amp': ((0.9, 0.6, 0.1, 1), (0, 20, -60)),
 'reference/dummy_mic': ((0.15, 0.68, 0.38, 1), (0, -95, 0)),
}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for n, (col, off) in PARTS.items():
    if MODE == 'cutaway' and n in ('torso_front', 'head_front'): continue
    bpy.ops.wm.stl_import(filepath=S + n + '.stl')
    o = bpy.context.selected_objects[0]
    if MODE == 'exploded': o.location = off
    m = bpy.data.materials.new(n); m.diffuse_color = col; o.data.materials.append(m)
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_xray = False; sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True
sc.display.shading.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 1600, 1400
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.96, 0.96, 0.95)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
tgt = mathutils.Vector((0, 0, 75 if MODE != 'exploded' else 115))
d = 330 if MODE != 'exploded' else 720
az, el = math.radians(-35), math.radians(18)
cam.location = tgt + mathutils.Vector((d * math.cos(el) * math.sin(az), -d * math.cos(el) * math.cos(az), d * math.sin(el)))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 50
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
