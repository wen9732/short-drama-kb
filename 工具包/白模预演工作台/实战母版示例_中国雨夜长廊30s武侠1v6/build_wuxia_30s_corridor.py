import math, time
from pathlib import Path
import bpy

out_dir = Path(r"C:\Users\Administrator\Videos\OpenPrevis\wuxia_30s")
out_dir.mkdir(parents=True, exist_ok=True)

def find_node(nt, ntype):
    for n in nt.nodes:
        if n.type == ntype:
            return n
    return None

def get_fcurves(id_obj, create=False):
    ad = id_obj.animation_data
    if ad is None:
        if not create:
            return None
        ad = id_obj.animation_data_create()
    act = ad.action
    if act is None:
        if not create:
            return None
        act = bpy.data.actions.new(f"{id_obj.name}_Act")
        ad.action = act
    if hasattr(act, "fcurves"):
        return act.fcurves
    slot = ad.action_slot
    if slot is None:
        slot = act.slots[0] if act.slots else (act.slots.new(id_type=id_obj.id_type, name=id_obj.name) if create else None)
        ad.action_slot = slot
    if slot is None:
        return None
    layer = act.layers[0] if act.layers else act.layers.new("Base")
    strip = layer.strips[0] if layer.strips else layer.strips.new(type="KEYFRAME")
    cb = strip.channelbag(slot, ensure=create)
    return cb.fcurves if cb else None

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 720
scene.frame_current = 1
scene.render.fps = 24
scene.render.fps_base = 1.0
scene.render.engine = "BLENDER_EEVEE"
if hasattr(scene.eevee, "use_raytracing"):
    scene.eevee.use_raytracing = False
if hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 6

if scene.world is None:
    scene.world = bpy.data.worlds.new("WuxiaNightWorld")
scene.world.use_nodes = True
bg = find_node(scene.world.node_tree, "BACKGROUND")
if bg:
    bg.inputs[0].default_value = (0.045, 0.06, 0.09, 1.0)
    bg.inputs[1].default_value = 0.95

def make_grid_mat(name, base_rgba, line_rgba, scale_u=0.6, rot_xyz=(0.0, 0.0, 0.0), roughness=0.55):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = find_node(nt, "BSDF_PRINCIPLED")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = rot_xyz
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = scale_u
    brick.inputs["Mortar Size"].default_value = 0.032
    brick.inputs["Mortar Smooth"].default_value = 0.04
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Color1"].default_value = base_rgba
    brick.inputs["Color2"].default_value = base_rgba
    brick.inputs["Mortar"].default_value = line_rgba
    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])
    if bsdf:
        nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def make_flat_mat(name, rgba, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = find_node(mat.node_tree, "BSDF_PRINCIPLED")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = rgba
    return mat

# Rotate Y by 90 deg so Y-Z side walls render crisp SQUARE grid tiles exactly like Adila's screenshot!
wall_grid_mat = make_grid_mat("Adila_WhiteGrid_Wall", (0.88, 0.90, 0.92, 1.0), (0.09, 0.10, 0.12, 1.0), scale_u=0.55, rot_xyz=(0.0, math.pi / 2.0, 0.0), roughness=0.55)
floor_grid_mat = make_grid_mat("Adila_DarkGrid_Floor", (0.10, 0.13, 0.18, 1.0), (0.34, 0.42, 0.52, 1.0), scale_u=0.70, rot_xyz=(0.0, 0.0, 0.0), roughness=0.35)
pillar_mat = make_flat_mat("Corridor_Pillar_Dark", (0.16, 0.18, 0.22, 1.0), roughness=0.5)

# Floor: 56m long
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 24.0, 0.0))
fl = bpy.context.active_object
fl.name = "Corridor_Floor"
fl.scale = (9.0, 58.0, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
fl.data.materials.append(floor_grid_mat)

# Left gridded wall
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.75, 24.0, 2.3))
wl = bpy.context.active_object
wl.name = "Wall_Left"
wl.scale = (0.28, 56.0, 4.6)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
wl.data.materials.append(wall_grid_mat)

# Right wall with open side-tracking viewing gallery (Y: 16..31)
for nm, cy, sy in [("Wall_Right_Entry", 6.5, 19.0), ("Wall_Right_Exit", 41.5, 21.0)]:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.75, cy, 2.3))
    wr = bpy.context.active_object
    wr.name = nm
    wr.scale = (0.28, sy, 4.6)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    wr.data.materials.append(wall_grid_mat)

# 15 Chinese corridor column bays
for idx in range(15):
    yp = idx * 3.5
    for side, xp in [("L", -2.42), ("R", 2.42)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(xp, yp, 2.3))
        col = bpy.context.active_object
        col.name = f"GatePillar_{side}_{idx:02d}"
        col.scale = (0.34, 0.34, 4.6)
        col.data.materials.append(pillar_mat)

    if idx < 7 or idx >= 10:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, yp, 4.45))
        lintel = bpy.context.active_object
        lintel.name = f"GateLintel_{idx:02d}"
        lintel.scale = (5.4, 0.36, 0.30)
        lintel.data.materials.append(pillar_mat)

    if idx % 2 == 0:
        bpy.ops.object.light_add(type="AREA", location=(0.0, yp + 1.5, 6.0))
        lt = bpy.context.active_object
        lt.name = f"CorridorLight_{idx:02d}"
        lt.data.energy = 340.0
        lt.data.size = 3.4
        lt.data.color = (0.86, 0.92, 1.0)

# 3-Face Orientation Colored Hero Monolith (height 1.82m, Z center = 0.91m -> sits firmly on floor Z=0!)
mat_red = make_flat_mat("Hero_RED_Front", (0.92, 0.08, 0.08, 1.0), roughness=0.45)
mat_blk = make_flat_mat("Hero_BLACK_Back", (0.03, 0.03, 0.04, 1.0), roughness=0.65)
mat_grn = make_flat_mat("Hero_GREEN_Sides", (0.10, 0.72, 0.22, 1.0), roughness=0.45)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 2.0, 0.91))
hero = bpy.context.active_object
hero.name = "Hero_Monolith_3Face"
hero.scale = (0.58, 0.32, 1.82)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
hero.data.materials.append(mat_grn)  # 0: sides & top GREEN
hero.data.materials.append(mat_red)  # 1: +Y Front RED
hero.data.materials.append(mat_blk)  # 2: -Y Back BLACK
for poly in hero.data.polygons:
    if poly.normal.y > 0.7:
        poly.material_index = 1
    elif poly.normal.y < -0.7:
        poly.material_index = 2
    else:
        poly.material_index = 0

# Hero walk beats (0-30s, Y: 2.0 -> 45.0)
hero_beats = [
    (1,   2.0),
    (72,  5.5),
    (120, 8.0),
    (168, 10.5),  # 7.0s douli sweep
    (192, 12.2),  # 8.0s N1 rush
    (240, 14.8),  # 10.0s elevated rear
    (288, 16.6),  # 12.0s N1 swept
    (312, 19.0),  # 13.0s N2
    (348, 21.8),  # 14.5s N3 side track
    (384, 24.8),  # 16.0s N4
    (408, 26.5),  # 17.0s God-View entry
    (480, 29.8),  # 20.0s N5 kick + 20.5s N6 drop
    (504, 30.8),  # 21.0s dive start
    (540, 33.2),  # 22.5s final duel
    (588, 36.2),  # 24.5s duel climax
    (624, 38.4),  # 26.0s N6 down
    (660, 41.2),  # 27.5s douli back on
    (720, 45.2),  # 30.0s walk-out hold
]
for fr, yv in hero_beats:
    hero.location = (0.0, yv, 0.91)
    hero.keyframe_insert(data_path="location", frame=fr)

# Target Null locked strictly to Hero Y + tiny lead & Z=1.08 so full body + headroom ALWAYS stay cleanly in frame!
tgt = bpy.data.objects.new("Cam_Target_Offset", None)
tgt.empty_display_type = "SPHERE"
tgt.empty_display_size = 0.22
bpy.context.collection.objects.link(tgt)

for fr, yv in hero_beats:
    z_tgt = 0.90 if (430 <= fr <= 510) else 1.06
    y_lead = 0.25 if fr >= 192 else 0.0
    tgt.location = (0.0, yv + y_lead, z_tgt)
    tgt.keyframe_insert(data_path="location", frame=fr)

# Continuous 30s One-Take Camera with generous framing (24-34mm) so Hero is NEVER cropped!
bpy.ops.object.camera_add(location=(0.0, 6.8, 1.35))
cam = bpy.context.active_object
cam.name = "Cam_Wuxia_30s_OneTake"
scene.camera = cam

trk = cam.constraints.new(type="TRACK_TO")
trk.target = tgt
trk.track_axis = "TRACK_NEGATIVE_Z"
trk.up_axis = "UP_Y"

cam_keys = [
    # Phase 1 (0-8s): Frontal retreat seeing FULL RED front face -> arc smoothly around right flank to rear
    (1,   (0.0,   6.8, 1.32), 28.0),
    (72,  (0.35, 10.2, 1.35), 30.0),
    (120, (1.85,  9.6, 1.40), 28.0),
    (168, (1.45,  7.2, 1.55), 28.0),   # 7.0s douli sweep
    (192, (0.55,  8.0, 1.85), 26.0),   # 8.0s behind BLACK back
    # Phase 2 (8-12s): Elevated rear push -> smooth sweep to right side profile
    (240, (0.95, 10.5, 2.35), 28.0),   # 10.0s elevated rear
    (288, (4.35, 16.4, 1.38), 30.0),   # 12.0s side profile
    # Phase 3 (12-17s): Lateral side-on profile tracking outside colonnade pillars (Hero dead-center!)
    (348, (4.85, 21.8, 1.36), 30.0),   # 14.5s pillar parallax wipe
    (408, (4.10, 26.6, 2.80), 24.0),   # 17.0s crane lift into God-View
    # Phase 4 (17-21s): God-View straight vertical top-down hold (Y centered slightly ahead for N5/N6!)
    (444, (0.75, 28.8, 8.80), 22.0),
    (480, (0.04, 30.2, 10.4), 22.0),   # 20.0s unobstructed top-down
    (504, (0.08, 30.8, 9.60), 22.0),   # 21.0s dive start
    # Phase 5 (21-26s): Dive down into low rear dynamic chase (Final Duel 22.5-26s)
    (540, (-0.95, 29.2, 1.30), 25.0),  # 22.5s low rear-left chase
    (588, (0.70,  31.8, 1.28), 28.0),  # 24.5s intense duel chase
    (624, (-0.20, 34.0, 1.35), 30.0),  # 26.0s N6 defeated
    # Phase 6 (26-30s): Symmetrical close rear walk-out (matches user's 0:30 screenshot!)
    (660, (0.0,   37.0, 1.32), 28.0),  # 27.5s douli back on
    (720, (0.0,   41.2, 1.28), 26.0),  # 30.0s full BLACK monolith centered in white square-grid corridor!
]
for fr, loc, lens in cam_keys:
    cam.location = loc
    cam.keyframe_insert(data_path="location", frame=fr)
    cam.data.lens = lens
    cam.data.keyframe_insert(data_path="lens", frame=fr)

for id_obj in (hero, tgt, cam, cam.data):
    fcs = get_fcurves(id_obj, create=False)
    if fcs:
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"

# Subtle 2-layer organic handheld
cam.keyframe_insert(data_path="rotation_euler", frame=1)
cfcs = get_fcurves(cam, create=True)
if cfcs:
    for ax in range(3):
        fc = next((f for f in cfcs if f.data_path == "rotation_euler" and f.array_index == ax), None)
        if fc:
            slow = fc.modifiers.new(type="NOISE")
            slow.scale = 115.0 + ax * 18.0
            slow.strength = 0.006 if ax != 1 else 0.003
            slow.phase = 2.1 + ax * 3.7
            slow.depth = 1

scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
img = scene.render.image_settings
if hasattr(img, "media_type"):
    img.media_type = "VIDEO"
else:
    img.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = str(out_dir / "wuxia_corridor_30s_1080p_24fps.mp4")

blend_path = out_dir / "wuxia_corridor_30s_onetake.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

# Re-render 6 check PNGs
old_media = getattr(img, "media_type", None)
old_fmt = img.file_format
old_fp = scene.render.filepath
scene.render.resolution_x = 960
scene.render.resolution_y = 540
if hasattr(img, "media_type"):
    img.media_type = "IMAGE"
img.file_format = "PNG"

for tag, fr in [("P1_01s_front", 24), ("P2_10s_rear", 240), ("P3_14s_side", 348), ("P4_20s_godview", 480), ("P5_24s_duel", 588), ("P6_30s_walkout", 720)]:
    scene.frame_set(fr)
    scene.render.filepath = str(out_dir / f"check_{tag}.png")
    bpy.ops.render.render(write_still=True)

scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
if old_media is not None:
    img.media_type = old_media
img.file_format = old_fmt
scene.render.filepath = old_fp
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
print("RECHECK_DONE: OK", flush=True)
t_mp4 = time.time()
bpy.ops.render.render(animation=True)
mp4p = out_dir / "wuxia_corridor_30s_1080p_24fps.mp4"
print(f"MP4_30S_DONE: exists={mp4p.exists()} size_kb={mp4p.stat().st_size//1024 if mp4p.exists() else 0} elapsed={time.time()-t_mp4:.1f}s", flush=True)
