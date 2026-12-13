# SPDX-License-Identifier: GPL-3.0-or-later
"""
Open-Previs Studio — Blender 5.2+ Open-Source 3D Previs & Updream CLI Bridge
Replaces paid Higgsfield Blender Plugin with:
  1. Red/Blue oriented blocking mannequins & local FBX/GLB import
  2. Director camera tools: Target Offset, Subtle Handheld (Blender 5.x Slotted Actions),
     Speed Ramp Bezier curves, Multi-Camera Timeline Markers
  3. One-click 1920x1080 24fps MPEG-4 Playblast & 0-camera PNG visual self-check
  4. Direct non-blocking Updream CLI bridge (Seedance 2.5 / b-3 / Kling / Wan)
  5. Blogger Reference Demo Builder (Corridor One-Take Orbit -> Side Track -> Top-Down)
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
from pathlib import Path

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
    StringProperty,
)
from bpy_extras.io_utils import ImportHelper


# ---------------------------------------------------------------------------
# Blender 5.x Slotted-Actions F-Curve Helper (compatible with 4.x & 5.2+)
# ---------------------------------------------------------------------------
def get_object_fcurves(id_obj, create: bool = False):
    """Return iterable/collection of F-Curves for id_obj across Blender 4.x and 5.x."""
    ad = id_obj.animation_data
    if ad is None:
        if not create:
            return None
        ad = id_obj.animation_data_create()
    action = ad.action
    if action is None:
        if not create:
            return None
        action = bpy.data.actions.new(name=f"{id_obj.name}_Action")
        ad.action = action

    # Blender 4.x fallback
    if hasattr(action, "fcurves"):
        return action.fcurves

    # Blender 5.x Slotted Actions API
    slot = ad.action_slot
    if slot is None:
        if action.slots:
            slot = action.slots[0]
            ad.action_slot = slot
        elif create:
            slot = action.slots.new(id_type=id_obj.id_type, name=id_obj.name)
            ad.action_slot = slot
        else:
            return None

    if not action.layers:
        if not create:
            return None
        layer = action.layers.new(name="Base")
    else:
        layer = action.layers[0]

    if not layer.strips:
        if not create:
            return None
        strip = layer.strips.new(type="KEYFRAME")
    else:
        strip = layer.strips[0]

    cbag = strip.channelbag(slot, ensure=create)
    return cbag.fcurves if cbag is not None else None


def find_updream_exe() -> str:
    """Locate updream.exe on PATH or standard user bin."""
    found = shutil.which("updream")
    if found:
        return found
    fallback = Path.home() / "bin" / "updream.exe"
    if fallback.exists():
        return str(fallback)
    return "updream"


def find_node_by_type(node_tree, node_type: str):
    """Language-independent node lookup (safe under Chinese/English Blender UI)."""
    for node in node_tree.nodes:
        if node.type == node_type:
            return node
    return None


def ensure_clay_material(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.55):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
    bsdf = find_node_by_type(mat.node_tree, "BSDF_PRINCIPLED")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = rgba
    return mat


def create_blocking_mannequin(
    name: str,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    color: tuple[float, float, float, float] = (0.85, 0.16, 0.16, 1.0),
    mat_name: str = "Previs_Red_Clay",
    height: float = 1.78,
):
    """Create a 1.78m oriented blocking humanoid with clear nose/visor facing +Y."""
    scale = height / 1.78
    mat = ensure_clay_material(mat_name, color, roughness=0.45)
    visor_mat = ensure_clay_material(f"{mat_name}_Visor", (0.98, 0.95, 0.25, 1.0), roughness=0.25)

    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.4
    root.location = location
    bpy.context.collection.objects.link(root)

    parts = [
        ("Torso", "CUBE", (0.0, 0.0, 1.14 * scale), (0.20 * scale, 0.12 * scale, 0.25 * scale), mat, None),
        ("Pelvis", "CUBE", (0.0, 0.0, 0.85 * scale), (0.17 * scale, 0.11 * scale, 0.08 * scale), mat, None),
        ("Neck", "CYLINDER", (0.0, 0.0, 1.43 * scale), (0.055 * scale, 0.055 * scale, 0.06 * scale), mat, None),
        ("Head", "SPHERE", (0.0, 0.0, 1.60 * scale), (0.11 * scale, 0.12 * scale, 0.13 * scale), mat, None),
        # Sleek forward-facing visor bar along +Y (clear facing cue without Pinocchio silhouette)
        ("FacingVisor", "CUBE", (0.0, 0.105 * scale, 1.62 * scale), (0.085 * scale, 0.028 * scale, 0.026 * scale), visor_mat, None),
        # Limbs parented to true shoulder/hip joint pivots so walk stride swings anatomically
        ("Arm_L", "CYLINDER", (0.0, 0.0, -0.27 * scale), (0.052 * scale, 0.052 * scale, 0.27 * scale), mat, (-0.27 * scale, 0.0, 1.35 * scale)),
        ("Arm_R", "CYLINDER", (0.0, 0.0, -0.27 * scale), (0.052 * scale, 0.052 * scale, 0.27 * scale), mat, (0.27 * scale, 0.0, 1.35 * scale)),
        ("Leg_L", "CYLINDER", (0.0, 0.0, -0.41 * scale), (0.066 * scale, 0.066 * scale, 0.41 * scale), mat, (-0.11 * scale, 0.0, 0.82 * scale)),
        ("Leg_R", "CYLINDER", (0.0, 0.0, -0.41 * scale), (0.066 * scale, 0.066 * scale, 0.41 * scale), mat, (0.11 * scale, 0.0, 0.82 * scale)),
    ]

    for suffix, shape, loc, scl, m, pivot_loc in parts:
        parent_obj = root
        if pivot_loc is not None:
            piv = bpy.data.objects.new(f"{name}_{suffix}_Pivot", None)
            piv.location = pivot_loc
            piv.parent = root
            bpy.context.collection.objects.link(piv)
            parent_obj = piv

        if shape == "CUBE":
            bpy.ops.mesh.primitive_cube_add(size=2.0, location=loc)
        elif shape == "SPHERE":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=loc)
        elif shape == "CYLINDER":
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1.0, depth=2.0, location=loc)

        obj = bpy.context.active_object
        obj.name = f"{name}_{suffix}"
        obj.scale = scl
        obj.data.materials.append(m)
        obj.parent = parent_obj

    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    return root


def configure_standard_playblast(scene, output_dir: str, filename: str = "playblast_1080p_24fps.mp4"):
    """Apply Blogger SOP output config: 1920x1080, 24fps, Video MPEG-4 H.264."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    full_path = str(out_path / filename)

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1.0

    img = scene.render.image_settings
    if hasattr(img, "media_type"):
        img.media_type = "VIDEO"
    else:
        img.file_format = "FFMPEG"

    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.filepath = full_path
    return full_path


def create_oriented_monolith(
    name: str = "Hero_3Face",
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    height: float = 1.78,
):
    """
    Adila Law 1 — 3-Face Orientation Coloring Proxy:
      +Y front face = PURE RED (facing direction)
      -Y back face  = PURE BLACK (back)
      Sides & top   = PURE GREEN (left/right/top)
    Eliminates AI facing-direction errors in 360-degree orbits and top-down shots.
    """
    mat_red = ensure_clay_material("Previs_Face_RED_Front", (0.92, 0.10, 0.10, 1.0), roughness=0.45)
    mat_blk = ensure_clay_material("Previs_Face_BLACK_Back", (0.04, 0.04, 0.05, 1.0), roughness=0.55)
    mat_grn = ensure_clay_material("Previs_Face_GREEN_Sides", (0.12, 0.72, 0.24, 1.0), roughness=0.48)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(location[0], location[1], location[2] + height / 2.0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (0.46, 0.28, height)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    mesh = obj.data
    mesh.materials.clear()
    mesh.materials.append(mat_grn)  # slot 0: sides/top GREEN
    mesh.materials.append(mat_red)  # slot 1: +Y front RED
    mesh.materials.append(mat_blk)  # slot 2: -Y back BLACK

    for poly in mesh.polygons:
        ny = poly.normal.y
        if ny > 0.7:
            poly.material_index = 1  # +Y Front RED
        elif ny < -0.7:
            poly.material_index = 2  # -Y Back BLACK
        else:
            poly.material_index = 0  # Sides/Top GREEN

    return obj


def apply_subtle_handheld(cam_obj, strength: float = 0.014, scale: float = 18.0):
    """
    Adila Law 4 — Two-Layer Real Handheld Wave (Blender 5.x Slotted Actions):
      Layer 1: Slow lazy body sway (4-6s wave = ~110 frames)
      Layer 2: Tiny high-frequency micro-tremor (subtle organic weight)
      Plus gentle breathing drift on TRACK_TO target null if present.
    """
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=bpy.context.scene.frame_start)
    fcurves = get_object_fcurves(cam_obj, create=True)
    if fcurves is None:
        return 0

    added = 0
    phases = (1.7, 5.3, 9.1)
    for axis_idx in range(3):
        fc = next(
            (f for f in fcurves if f.data_path == "rotation_euler" and f.array_index == axis_idx),
            None,
        )
        if fc is None:
            continue
        for mod in list(fc.modifiers):
            if mod.type == "NOISE":
                fc.modifiers.remove(mod)
        # Layer 1: Slow lazy body sway (4-6s wave @ 24fps ~= 96-144 frames)
        slow = fc.modifiers.new(type="NOISE")
        slow.scale = max(72.0, scale * 5.5) + axis_idx * 18.0
        slow.strength = strength * (0.55 if axis_idx == 1 else 1.0)
        slow.phase = phases[axis_idx]
        slow.depth = 1
        # Layer 2: Tiny organic micro-tremor
        micro = fc.modifiers.new(type="NOISE")
        micro.scale = max(8.0, scale * 0.65) + axis_idx * 2.5
        micro.strength = strength * 0.22
        micro.phase = phases[axis_idx] + 11.4
        micro.depth = 2
        added += 1

    # Also add slow breathing drift to TRACK_TO target null (Adila's real-camera secret)
    for c in cam_obj.constraints:
        if c.type == "TRACK_TO" and c.target is not None:
            tgt = c.target
            tgt.keyframe_insert(data_path="location", frame=bpy.context.scene.frame_start)
            tfc = get_object_fcurves(tgt, create=True)
            if tfc:
                for axis_idx in range(3):
                    fc = next((f for f in tfc if f.data_path == "location" and f.array_index == axis_idx), None)
                    if fc is None:
                        continue
                    for mod in list(fc.modifiers):
                        if mod.type == "NOISE":
                            fc.modifiers.remove(mod)
                    drift = fc.modifiers.new(type="NOISE")
                    drift.scale = 120.0 + axis_idx * 24.0
                    drift.strength = 0.045 if axis_idx != 2 else 0.03
                    drift.phase = 3.1 + axis_idx * 4.7
                    drift.depth = 1
    return added


def build_robo_arm_6hold_demo(scene, frame_end: int = 240):
    """
    Adila Law 5 — Robo-Arm Rooftop 6-Point Dead-Stop Hold Previs (10s / 240f @ 24fps):
      6 high-speed curved moves snapping into 6 distinct heights/angles with ZERO DRIFT dead-stops.
    """
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene.frame_start = 1
    scene.frame_end = frame_end
    scene.frame_current = 1

    floor_mat = ensure_clay_material("Rooftop_Floor", (0.16, 0.17, 0.19, 1.0), roughness=0.65)
    parapet_mat = ensure_clay_material("Rooftop_Parapet", (0.10, 0.11, 0.13, 1.0), roughness=0.7)
    bpy.ops.mesh.primitive_plane_add(size=16.0, location=(0.0, 0.0, 0.0))
    bpy.context.active_object.name = "Rooftop_Deck"
    bpy.context.active_object.data.materials.append(floor_mat)

    for name, loc, scl in [
        ("Parapet_N", (0.0, 7.8, 0.6), (16.0, 0.4, 1.2)),
        ("Parapet_S", (0.0, -7.8, 0.6), (16.0, 0.4, 1.2)),
        ("Parapet_E", (7.8, 0.0, 0.6), (0.4, 16.0, 1.2)),
        ("Parapet_W", (-7.8, 0.0, 0.6), (0.4, 16.0, 1.2)),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        p = bpy.context.active_object
        p.name = name
        p.scale = scl
        p.data.materials.append(parapet_mat)

    bpy.ops.object.light_add(type="AREA", location=(3.0, -3.5, 6.0))
    lt = bpy.context.active_object
    lt.data.energy = 600.0
    lt.data.size = 4.0

    hero = create_oriented_monolith("Hero_3Face_Rooftop", location=(0.0, 0.0, 0.0))

    tgt = bpy.data.objects.new("RoboArm_Target_Head", None)
    tgt.location = (0.0, 0.0, 1.48)
    bpy.context.collection.objects.link(tgt)

    bpy.ops.object.camera_add(location=(0.0, -3.2, 1.45))
    cam = bpy.context.active_object
    cam.name = "Cam_RoboArm_6Hold"
    scene.camera = cam
    trk = cam.constraints.new(type="TRACK_TO")
    trk.target = tgt
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    # 6 distinct Robo-Arm positions: fast 8-frame snap arc + dead-stop flat hold (zero drift!)
    holds = [
        (1, 32, (0.0, -3.4, 1.45), 35.0),     # Hold 1: Front eye-level
        (40, 72, (2.4, -1.8, 0.65), 40.0),    # Hold 2: Low right 3/4 upward
        (80, 112, (2.6, 1.9, 2.35), 45.0),    # Hold 3: High rear-right
        (120, 152, (-2.5, 1.6, 1.15), 50.0),  # Hold 4: Mid-low rear-left
        (160, 192, (-2.1, -2.0, 2.85), 32.0), # Hold 5: High front-left crane
        (200, frame_end, (0.35, -2.2, 1.55), 55.0),  # Hold 6: Dead-stop front hero lock
    ]
    for f_in, f_out, loc, lens in holds:
        for fr in (f_in, f_out):
            cam.location = loc
            cam.keyframe_insert(data_path="location", frame=fr)
            cam.data.lens = lens
            cam.data.keyframe_insert(data_path="lens", frame=fr)

    # Set flat vector handles on hold segments so holds have ZERO drift!
    for id_obj in (cam, cam.data):
        fcs = get_object_fcurves(id_obj, create=False)
        if not fcs:
            continue
        for fc in fcs:
            for idx, kp in enumerate(fc.keyframe_points):
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"

    scene.render.engine = "BLENDER_EEVEE"
    return {"hero": hero.name, "camera": cam.name, "holds": 6}


def insert_fluid_black_gap(scene, duration_frames: int = 48):
    """
    Adila Law 6 — Fluid Shot BLACK GAP Placeholder:
      Creates a pure black card + Cam_BlackGap and binds 2 Timeline Markers around current frame.
    """
    main_cam = scene.camera
    start_f = scene.frame_current
    end_f = min(scene.frame_end, start_f + duration_frames)

    gap_cam = bpy.data.objects.get("Cam_BlackGap")
    if gap_cam is None:
        blk_mat = bpy.data.materials.new("Previs_PureBlack_Gap")
        blk_mat.use_nodes = True
        bsdf = find_node_by_type(blk_mat.node_tree, "BSDF_PRINCIPLED")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
            bsdf.inputs["Roughness"].default_value = 1.0
        bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, -50.0, -50.0))
        card = bpy.context.active_object
        card.name = "BlackGap_Card"
        card.data.materials.append(blk_mat)

        bpy.ops.object.camera_add(location=(0.0, -50.0, -47.0))
        gap_cam = bpy.context.active_object
        gap_cam.name = "Cam_BlackGap"
        gap_cam.rotation_euler = (0.0, 0.0, 0.0)

    mk_in = scene.timeline_markers.new(f"BLACK_GAP_IN_F{start_f}", frame=start_f)
    mk_in.camera = gap_cam
    if main_cam is not None:
        mk_out = scene.timeline_markers.new(f"BLACK_GAP_OUT_F{end_f}", frame=end_f)
        mk_out.camera = main_cam
    return start_f, end_f


def apply_speed_ramp(cam_obj):
    """Set smooth Bezier handles with expressive ease-in/out on camera location & lens curves."""
    fcurves = get_object_fcurves(cam_obj, create=False)
    if fcurves is None:
        return 0
    count = 0
    for fc in fcurves:
        if fc.data_path in {"location", "rotation_euler"}:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"
            count += 1
    # Also check camera lens data fcurves
    if cam_obj.data:
        lens_fc = get_object_fcurves(cam_obj.data, create=False)
        if lens_fc:
            for fc in lens_fc:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"
                count += 1
    return count


def build_blogger_corridor_demo(scene, frame_end: int = 240):
    """
    Build Blogger Case 1 (Corridor One-Take Previs) matching NotebookLM Guide:
      - Textured architectural corridor with repeating structural ribs, ceiling light panels,
        side doorways, and floor tiles (clear parallax speed cues)
      - Walking Red Protagonist (+Y) + distant Blue Guard revealed around the turn/end
      - Continuous one-take camera with Target Offset:
          0-4s (F1-96):   Behind-back semi-orbit follow (32mm -> 45mm)
          4-7.5s (F96-180): Full-body side tracking shot sweeping past corridor ribs (45mm -> 28mm)
          7.5-10s (F180-240): Smooth crane-up to high top-down establishing reveal (28mm -> 22mm)
      - Subtle Handheld noise + Speed Ramp Bezier curves + 1920x1080 24fps MP4 settings
    """
    # Clear existing scene objects cleanly
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene.frame_start = 1
    scene.frame_end = frame_end
    scene.frame_current = 1

    # World dark architectural ambience
    if scene.world is None:
        scene.world = bpy.data.worlds.new("PrevisWorld")
    scene.world.use_nodes = True
    bg = find_node_by_type(scene.world.node_tree, "BACKGROUND")
    if bg:
        bg.inputs[0].default_value = (0.04, 0.05, 0.07, 1.0)
        bg.inputs[1].default_value = 0.7

    # Procedural textured concrete wall material (fulfilling blogger prompt "补充墙面纹理质感")
    wall_mat = bpy.data.materials.new("Corridor_Wall_Concrete")
    wall_mat.use_nodes = True
    nt = wall_mat.node_tree
    bsdf = find_node_by_type(nt, "BSDF_PRINCIPLED")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.18, 0.20, 0.23, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.42, 0.45, 0.49, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    if bsdf:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.72

    floor_mat = ensure_clay_material("Corridor_Floor_Slate", (0.14, 0.16, 0.19, 1.0), roughness=0.32)
    rib_mat = ensure_clay_material("Corridor_Rib_DarkSteel", (0.09, 0.10, 0.12, 1.0), roughness=0.45)
    emissive_mat = bpy.data.materials.new("Corridor_LightStrip")
    emissive_mat.use_nodes = True
    e_bsdf = find_node_by_type(emissive_mat.node_tree, "BSDF_PRINCIPLED")
    if e_bsdf:
        e_bsdf.inputs["Base Color"].default_value = (0.85, 0.93, 1.0, 1.0)
        e_bsdf.inputs["Emission Color"].default_value = (0.80, 0.92, 1.0, 1.0)
        e_bsdf.inputs["Emission Strength"].default_value = 4.5

    # Corridor dimensions: width 5.6m (X: -2.8..2.8), length 28m (Y: -2..26), height 4.6m
    # Note: Right wall has wide arch openings so the side-tracking shot has dramatic foreground pillar parallax!
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 12.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Corridor_Floor"
    floor.scale = (6.4, 30.0, 1.0)
    floor.data.materials.append(floor_mat)

    # Left solid textured wall
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.9, 12.0, 2.3))
    wall_l = bpy.context.active_object
    wall_l.name = "Corridor_Wall_Left"
    wall_l.scale = (0.3, 30.0, 4.6)
    wall_l.data.materials.append(wall_l_mat := wall_mat)

    # Far end wall (closed hall end)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 26.5, 2.3))
    wall_end = bpy.context.active_object
    wall_end.name = "Corridor_Wall_End"
    wall_end.scale = (6.2, 0.4, 4.6)
    wall_end.data.materials.append(wall_mat)

    # Repeating architectural columns, ribs, baseboard & ceiling lights (NO solid ceiling so Top-Down reveal sees cleanly!)
    for idx in range(10):
        y_pos = idx * 2.8
        # Left pilaster
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-2.55, y_pos, 2.3))
        pl = bpy.context.active_object
        pl.name = f"Pillar_L_{idx:02d}"
        pl.scale = (0.45, 0.45, 4.6)
        pl.data.materials.append(rib_mat)

        # Right open-colonnade pillar (gives cinema foreground wipe parallax during Side Tracking!)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.65, y_pos, 2.3))
        pr = bpy.context.active_object
        pr.name = f"Pillar_R_{idx:02d}"
        pr.scale = (0.45, 0.45, 4.6)
        pr.data.materials.append(rib_mat)

        # Overhead open beam ONLY in corridor entry (idx < 5) so final atrium top-down reveal has ZERO occlusion!
        if idx % 2 == 0 and idx < 5:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_pos, 4.45))
            beam = bpy.context.active_object
            beam.name = f"Overhead_Beam_{idx:02d}"
            beam.scale = (5.8, 0.32, 0.30)
            beam.data.materials.append(rib_mat)

            # Practical light strip + real Area light for clean clay shading
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_pos + 1.4, 4.4))
            strip = bpy.context.active_object
            strip.name = f"LightStrip_{idx:02d}"
            strip.scale = (1.6, 0.14, 0.06)
            strip.data.materials.append(emissive_mat)

        if idx % 2 == 0:
            bpy.ops.object.light_add(type="AREA", location=(0.0, y_pos + 1.4, 5.6))
            lt = bpy.context.active_object
            lt.name = f"AreaLight_{idx:02d}"
            lt.data.energy = 210.0
            lt.data.size = 2.6
            lt.data.color = (0.82, 0.90, 1.0)

    # Walking Protagonist (Red Mannequin) moving along corridor Y: 1.5 -> 16.5 with anatomical hip/shoulder stride
    hero = create_blocking_mannequin(
        "Hero_Red",
        location=(0.0, 1.5, 0.0),
        color=(0.86, 0.18, 0.16, 1.0),
        mat_name="Previs_Hero_Red",
    )
    leg_l = bpy.data.objects.get("Hero_Red_Leg_L_Pivot")
    leg_r = bpy.data.objects.get("Hero_Red_Leg_R_Pivot")
    arm_l = bpy.data.objects.get("Hero_Red_Arm_L_Pivot")
    arm_r = bpy.data.objects.get("Hero_Red_Arm_R_Pivot")

    step_frames = list(range(1, frame_end + 1, 12))
    if step_frames[-1] != frame_end:
        step_frames.append(frame_end)
    for k, fr in enumerate(step_frames):
        t = (fr - 1) / max(1, frame_end - 1)
        y_walk = 1.5 + t * 15.0
        z_bob = 0.045 * abs(math.sin(k * math.pi / 2.0))
        hero.location = (0.0, y_walk, z_bob)
        hero.keyframe_insert(data_path="location", frame=fr)

        swing = 0.38 * math.sin(k * math.pi / 2.0)
        if leg_l and leg_r:
            leg_l.rotation_euler = (swing, 0.0, 0.0)
            leg_r.rotation_euler = (-swing, 0.0, 0.0)
            leg_l.keyframe_insert(data_path="rotation_euler", frame=fr)
            leg_r.keyframe_insert(data_path="rotation_euler", frame=fr)
        if arm_l and arm_r:
            arm_l.rotation_euler = (-swing * 0.7, 0.0, 0.0)
            arm_r.rotation_euler = (swing * 0.7, 0.0, 0.0)
            arm_l.keyframe_insert(data_path="rotation_euler", frame=fr)
            arm_r.keyframe_insert(data_path="rotation_euler", frame=fr)

    # Guard (Blue Mannequin) standing at end of corridor facing Hero (-Y) — revealed by camera move!
    guard = create_blocking_mannequin(
        "Guard_Blue",
        location=(0.55, 21.0, 0.0),
        color=(0.14, 0.42, 0.90, 1.0),
        mat_name="Previs_Guard_Blue",
    )
    guard.rotation_euler = (0.0, 0.0, math.pi)  # Faces -Y toward Hero

    # Target Offset Empty (Blogger Secret: never lock rigidly to head center — offset slightly ahead/side)
    target = bpy.data.objects.new("Cam_Target_Offset", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.25
    bpy.context.collection.objects.link(target)

    # Target moves organically from Hero shoulder -> ahead of Hero -> midpoint revealing Hero + Blue Guard
    target_keys = [
        (1, (0.18, 2.2, 1.38)),
        (60, (0.15, 5.8, 1.32)),
        (96, (0.10, 8.2, 1.25)),
        (150, (0.05, 11.8, 1.15)),
        (180, (0.10, 14.0, 1.10)),
        (frame_end, (0.25, 18.2, 1.0)),
    ]
    for fr, loc in target_keys:
        target.location = loc
        target.keyframe_insert(data_path="location", frame=fr)

    # Continuous One-Take Camera (Half-Orbit Behind -> Full-Body Side Track -> High Top-Down Establishing)
    bpy.ops.object.camera_add(location=(-1.1, -1.2, 1.55))
    cam = bpy.context.active_object
    cam.name = "Cam_OneTake_Master"
    scene.camera = cam

    trk = cam.constraints.new(type="TRACK_TO")
    trk.target = target
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    cam_keys = [
        # Phase 1 (0-4s): Low behind-back -> semi-orbit around hero's right shoulder
        (1, (-1.15, -1.35, 1.48), 32.0),
        (48, (0.85, 2.20, 1.55), 38.0),
        (96, (2.35, 6.40, 1.42), 45.0),
        # Phase 2 (4-7.5s): Full-body side tracking outside right colonnade pillars (dramatic parallax!)
        (140, (4.20, 10.60, 1.38), 35.0),
        (180, (3.80, 13.80, 2.60), 28.0),
        # Phase 3 (7.5-10s): Smooth crane rise to high top-down establishing shot showing Hero vs Blue Guard
        (215, (1.60, 15.80, 6.20), 24.0),
        (frame_end, (0.15, 16.80, 9.60), 22.0),
    ]
    for fr, loc, lens in cam_keys:
        cam.location = loc
        cam.keyframe_insert(data_path="location", frame=fr)
        cam.data.lens = lens
        cam.data.keyframe_insert(data_path="lens", frame=fr)

    # Apply Blogger's signature Speed Ramp + Subtle Handheld!
    apply_speed_ramp(cam)
    apply_subtle_handheld(cam, strength=0.011, scale=20.0)

    # Configure EEVEE for fast crisp clay rendering if headless
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    return {"hero": hero.name, "guard": guard.name, "camera": cam.name, "target": target.name}


# ---------------------------------------------------------------------------
# Add-on Scene Properties
# ---------------------------------------------------------------------------
class OpenPrevisSettings(bpy.types.PropertyGroup):
    output_dir: StringProperty(
        name="输出目录",
        subtype="DIR_PATH",
        default=str(Path.home() / "Videos" / "OpenPrevis"),
    )
    playblast_name: StringProperty(
        name="视频文件名",
        default="playblast_1080p_24fps.mp4",
    )
    handheld_strength: FloatProperty(
        name="手持微抖幅度",
        default=0.014,
        min=0.001,
        max=0.08,
        precision=3,
    )
    handheld_scale: FloatProperty(
        name="手持抖动频率",
        default=18.0,
        min=4.0,
        max=60.0,
    )
    updream_model: EnumProperty(
        name="Updream 模型",
        items=[
            ("sed2-5", "Seedance 2.5 (sed2-5)", "视频预演成片渲染"),
            ("happywan", "Wan 2.7 (happywan)", "万相视频模型"),
            ("kling-v4", "Kling V4 (kling-v4)", "可灵视频模型"),
            ("b-3", "Nano Banana (b-3)", "视口图生风格首帧"),
        ],
        default="sed2-5",
    )
    updream_project_id: StringProperty(
        name="Updream 项目 ID",
        description="默认指向 Open-Previs 测试项目，也可替换为你的其他项目 ID",
        default="390474088159420416",
    )
    updream_prompt: StringProperty(
        name="风格层提示词",
        description="双层提示词的风格层（结构由灰模 Playblast 锁定）",
        default="赛博暗黑电影写实质感，潮湿混凝土走廊，冷蓝顶灯与暖红轮廓光，高速胶片颗粒",
    )
    updream_status_msg: StringProperty(
        name="状态",
        default="未检测（点击检查 Updream CLI）",
    )
    local_3d_endpoint: StringProperty(
        name="本地 3D 接口",
        description="预留第 2 层本地开源 Hunyuan3D-2 / TRELLIS.2 接口",
        default="http://localhost:8080",
    )
    headless_fallback: BoolProperty(
        name="后台兼容渲染",
        default=True,
        description="若无视口上下文则自动回退 EEVEE 极速渲染",
    )


# ---------------------------------------------------------------------------
# Operators
# ---------------------------------------------------------------------------
class PREVIS_OT_add_mannequin(bpy.types.Operator):
    bl_idname = "previs.add_mannequin"
    bl_label = "添加标准白模角色"
    bl_options = {"REGISTER", "UNDO"}

    role: EnumProperty(
        items=[("RED", "红方主角", ""), ("BLUE", "蓝方对手", "")],
        default="RED",
    )

    def execute(self, context):
        if self.role == "RED":
            obj = create_blocking_mannequin(
                "Char_Red", location=(-1.5, 0.0, 0.0), color=(0.86, 0.18, 0.16, 1.0), mat_name="Previs_Red_Clay"
            )
        else:
            obj = create_blocking_mannequin(
                "Char_Blue", location=(1.5, 4.0, 0.0), color=(0.14, 0.42, 0.90, 1.0), mat_name="Previs_Blue_Clay"
            )
            obj.rotation_euler = (0.0, 0.0, math.pi)
        self.report({"INFO"}, f"已生成白模角色: {obj.name}（黄色锥尖朝向为正前方）")
        return {"FINISHED"}


class PREVIS_OT_import_asset(bpy.types.Operator, ImportHelper):
    bl_idname = "previs.import_asset"
    bl_label = "导入 FBX / GLB 资产"
    bl_options = {"REGISTER", "UNDO"}

    filter_glob: StringProperty(default="*.fbx;*.glb;*.gltf", options={"HIDDEN"})

    def execute(self, context):
        ext = Path(self.filepath).suffix.lower()
        if ext == ".fbx":
            bpy.ops.import_scene.fbx(filepath=self.filepath)
        elif ext in {".glb", ".gltf"}:
            bpy.ops.import_scene.gltf(filepath=self.filepath)
        else:
            self.report({"ERROR"}, f"不支持的格式: {ext}")
            return {"CANCELLED"}
        self.report({"INFO"}, f"已导入资产: {Path(self.filepath).name}")
        return {"FINISHED"}


class PREVIS_OT_build_corridor_demo(bpy.types.Operator):
    bl_idname = "previs.build_corridor_demo"
    bl_label = "一键搭建：博主走廊一镜到底"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        info = build_blogger_corridor_demo(context.scene, frame_end=240)
        self.report({"INFO"}, f"已搭建博主案例一（240帧/10s）：{info['camera']}，按 0 键预览！")
        return {"FINISHED"}


class PREVIS_OT_add_3face_monolith(bpy.types.Operator):
    bl_idname = "previs.add_3face_monolith"
    bl_label = "三面定向色人偶 (红前/黑背/绿侧)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = create_oriented_monolith("Hero_3Face", location=(0.0, 0.0, 0.0))
        self.report({"INFO"}, f"已生成三面定向色人偶 {obj.name}（红=+Y正面 / 黑=背面 / 绿=侧顶面）")
        return {"FINISHED"}


class PREVIS_OT_build_robo_arm_6hold(bpy.types.Operator):
    bl_idname = "previs.build_robo_arm_6hold"
    bl_label = "一键搭建：机械臂 6 拍死停天台"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        info = build_robo_arm_6hold_demo(context.scene, frame_end=240)
        self.report({"INFO"}, f"已搭建机械臂 6 拍死停预演（{info['holds']} 拍零漂移死停），按 0 键预览！")
        return {"FINISHED"}


class PREVIS_OT_insert_black_gap(bpy.types.Operator):
    bl_idname = "previs.insert_black_gap"
    bl_label = "插入 2 秒流体黑屏留白 (BLACK GAP)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        s, e = insert_fluid_black_gap(context.scene, duration_frames=48)
        self.report({"INFO"}, f"已在第 {s}–{e} 帧插入纯黑流体留白（交给 Seedance 2.5 补液态特效）")
        return {"FINISHED"}


class PREVIS_OT_add_target_offset(bpy.types.Operator):
    bl_idname = "previs.add_target_offset"
    bl_label = "绑定目标偏移 (Target Offset)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        cam = context.scene.camera
        if cam is None:
            self.report({"ERROR"}, "场景中未设置主相机")
            return {"CANCELLED"}
        active = context.active_object
        base_loc = active.location.copy() if (active and active != cam) else (0.0, 0.0, 1.3)
        tgt = bpy.data.objects.new("Cam_Target_Offset", None)
        tgt.empty_display_type = "SPHERE"
        tgt.empty_display_size = 0.25
        tgt.location = (base_loc[0] + 0.2, base_loc[1] + 0.3, base_loc[2] + 1.25 if active else 1.3)
        context.collection.objects.link(tgt)
        trk = cam.constraints.new(type="TRACK_TO")
        trk.target = tgt
        trk.track_axis = "TRACK_NEGATIVE_Z"
        trk.up_axis = "UP_Y"
        self.report({"INFO"}, f"相机 {cam.name} 已绑定目标偏移点 {tgt.name}")
        return {"FINISHED"}


class PREVIS_OT_add_handheld(bpy.types.Operator):
    bl_idname = "previs.add_handheld"
    bl_label = "注入手持呼吸微抖"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        cam = context.scene.camera
        if cam is None:
            self.report({"ERROR"}, "未找到主相机")
            return {"CANCELLED"}
        cfg = context.scene.open_previs
        n = apply_subtle_handheld(cam, strength=cfg.handheld_strength, scale=cfg.handheld_scale)
        self.report({"INFO"}, f"已为 {cam.name} 注入 {n} 轴 Subtle Handheld 噪波")
        return {"FINISHED"}


class PREVIS_OT_apply_speed_ramp(bpy.types.Operator):
    bl_idname = "previs.apply_speed_ramp"
    bl_label = "应用变速曲线 (Speed Ramp)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        cam = context.scene.camera
        if cam is None:
            self.report({"ERROR"}, "未找到主相机")
            return {"CANCELLED"}
        n = apply_speed_ramp(cam)
        self.report({"INFO"}, f"已对 {cam.name} 的 {n} 条曲线应用 Speed Ramp 贝塞尔缓动")
        return {"FINISHED"}


class PREVIS_OT_bind_camera_marker(bpy.types.Operator):
    bl_idname = "previs.bind_camera_marker"
    bl_label = "当前帧绑定切镜 Marker"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        cam = context.active_object if (context.active_object and context.active_object.type == "CAMERA") else context.scene.camera
        if cam is None:
            self.report({"ERROR"}, "请先选中一个相机")
            return {"CANCELLED"}
        fr = context.scene.frame_current
        mk = context.scene.timeline_markers.new(f"Cut_{cam.name}_F{fr}", frame=fr)
        mk.camera = cam
        self.report({"INFO"}, f"已在第 {fr} 帧绑定切镜相机: {cam.name}")
        return {"FINISHED"}


class PREVIS_OT_config_playblast(bpy.types.Operator):
    bl_idname = "previs.config_playblast"
    bl_label = "配置 1080p 24fps MP4"

    def execute(self, context):
        cfg = context.scene.open_previs
        full = configure_standard_playblast(context.scene, cfg.output_dir, cfg.playblast_name)
        self.report({"INFO"}, f"已锁定 SOP 输出标准: {full}")
        return {"FINISHED"}


class PREVIS_OT_snapshot_preview(bpy.types.Operator):
    bl_idname = "previs.snapshot_preview"
    bl_label = "截取 0 号相机自检图 (PNG)"

    def execute(self, context):
        scene = context.scene
        cfg = scene.open_previs
        out_dir = Path(cfg.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        snap_path = str(out_dir / f"preview_F{scene.frame_current:04d}.png")

        # Save previous format settings
        img = scene.render.image_settings
        old_media = getattr(img, "media_type", None)
        old_fmt = img.file_format
        old_path = scene.render.filepath
        old_x, old_y = scene.render.resolution_x, scene.render.resolution_y

        try:
            scene.render.resolution_x = 960
            scene.render.resolution_y = 540
            if hasattr(img, "media_type"):
                img.media_type = "IMAGE"
            img.file_format = "PNG"
            scene.render.filepath = snap_path
            if bpy.app.background:
                bpy.ops.render.render(write_still=True)
            else:
                bpy.ops.render.opengl(write_still=True)
        finally:
            scene.render.resolution_x = old_x
            scene.render.resolution_y = old_y
            if old_media is not None:
                img.media_type = old_media
            img.file_format = old_fmt
            scene.render.filepath = old_path

        self.report({"INFO"}, f"视口自检图已保存: {snap_path}")
        return {"FINISHED"}


class PREVIS_OT_export_playblast(bpy.types.Operator):
    bl_idname = "previs.export_playblast"
    bl_label = "导出 Playblast MP4"

    def execute(self, context):
        scene = context.scene
        cfg = scene.open_previs
        full = configure_standard_playblast(scene, cfg.output_dir, cfg.playblast_name)
        if bpy.app.background:
            if cfg.headless_fallback:
                bpy.ops.render.render(animation=True)
            else:
                self.report({"ERROR"}, "后台模式无法运行 OpenGL Playblast")
                return {"CANCELLED"}
        else:
            bpy.ops.render.opengl(animation=True)
        self.report({"INFO"}, f"Playblast 导出完成: {full}")
        return {"FINISHED"}


class PREVIS_OT_check_updream(bpy.types.Operator):
    bl_idname = "previs.check_updream"
    bl_label = "检查 Updream CLI 状态"

    def execute(self, context):
        import json

        exe = find_updream_exe()
        try:
            proc = subprocess.run([exe, "auth", "status"], capture_output=True, text=True, timeout=10)
            raw = (proc.stdout or proc.stderr).strip()
            summary = ""
            try:
                payload = json.loads(raw)
                data = payload.get("data", payload)
                acct = data.get("account") or data.get("user") or {}
                cred = data.get("credits") if isinstance(data.get("credits"), dict) else {}
                name = acct.get("nickname") or acct.get("name") or data.get("username") or "Updream"
                plan = cred.get("membership") or acct.get("plan") or acct.get("tier") or ""
                bal = cred.get("balance_credits") or acct.get("balance") or (data.get("credits") if not isinstance(data.get("credits"), dict) else None)
                parts = [f"已登录: {name}"]
                if plan:
                    parts.append(str(plan))
                if bal is not None:
                    parts.append(f"积分:{bal}")
                summary = " | ".join(parts)
            except Exception:
                lines = raw.splitlines()
                summary = " | ".join(lines[:2]) if lines else f"exit={proc.returncode}"
            context.scene.open_previs.updream_status_msg = summary[:120]
            self.report({"INFO"}, f"Updream CLI: {summary[:100]}")
        except Exception as exc:
            context.scene.open_previs.updream_status_msg = f"异常: {exc}"
            self.report({"ERROR"}, str(exc))
        return {"FINISHED"}


class PREVIS_OT_push_updream(bpy.types.Operator):
    bl_idname = "previs.push_updream"
    bl_label = "一键上传并调 Updream 生成视频"

    def execute(self, context):
        import json as _json

        cfg = context.scene.open_previs
        mp4 = Path(cfg.output_dir) / cfg.playblast_name
        if not mp4.exists():
            self.report({"ERROR"}, f"未找到 Playblast 文件，请先导出: {mp4}")
            return {"CANCELLED"}
        pid = cfg.updream_project_id.strip()
        if not pid:
            self.report({"WARNING"}, "请先填写 Updream 项目 ID（如 390474088159420416）")
            return {"CANCELLED"}

        exe = find_updream_exe()
        out_dir = Path(cfg.output_dir)
        log_file = out_dir / "updream_last_run.log"
        runner_py = out_dir / "_updream_dispatch.py"
        duration_sec = max(4, min(30, round((context.scene.frame_end - context.scene.frame_start + 1) / max(1, context.scene.render.fps))))
        script_body = (
            "import json, subprocess, sys\n"
            f"exe = {exe!r}\n"
            f"mp4 = {str(mp4)!r}\n"
            f"pid = {pid!r}\n"
            f"model = {cfg.updream_model!r}\n"
            f"prompt = {cfg.updream_prompt!r}\n"
            f"dur = {duration_sec}\n"
            "up = subprocess.run([exe, 'asset', 'upload', mp4, '--project', pid], capture_output=True, text=True, encoding='utf-8')\n"
            "print('UPLOAD:', up.stdout, up.stderr)\n"
            "data = json.loads(up.stdout)\n"
            "url = data['data']['asset']['url']\n"
            "params = {'generate_type': 'ref2v', 'duration': dur, 'aspect_ratio': '16:9', 'resolution': '720p', 'ref_videos': [url]}\n"
            f"pfile = {str(out_dir / '_updream_params.json')!r}\n"
            "open(pfile, 'w', encoding='utf-8').write(json.dumps(params, ensure_ascii=False))\n"
            "gen = subprocess.run([exe, 'generate', 'video', '--project', pid, '--new-node', '--title', 'OpenPrevis_Blender直出', '--model', model, '--prompt', prompt, '--params-json', pfile, '--wait'], capture_output=True, text=True, encoding='utf-8')\n"
            "print('GENERATE:', gen.stdout, gen.stderr)\n"
        )
        runner_py.write_text(script_body, encoding="utf-8")
        with open(log_file, "w", encoding="utf-8") as lf:
            subprocess.Popen([os.sys.executable, str(runner_py)], stdout=lf, stderr=subprocess.STDOUT)
        cfg.updream_status_msg = f"已后台上传并提交 {cfg.updream_model}（{duration_sec}s，日志见 updream_last_run.log）"
        self.report({"INFO"}, cfg.updream_status_msg)
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Sidebar N-Panel UI
# ---------------------------------------------------------------------------
class PREVIS_PT_main(bpy.types.Panel):
    bl_label = "Open-Previs Studio (开源平替)"
    bl_idname = "PREVIS_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Open-Previs"

    def draw(self, context):
        layout = self.layout
        cfg = context.scene.open_previs

        # 1. Characters & Demo
        box = layout.box()
        box.label(text="1. 白模角色 & 资产", icon="ARMATURE_DATA")
        row = box.row(align=True)
        op_r = row.operator("previs.add_mannequin", text="红方主角")
        op_r.role = "RED"
        op_b = row.operator("previs.add_mannequin", text="蓝方对手")
        op_b.role = "BLUE"
        box.operator("previs.add_3face_monolith", icon="COLOR")
        box.operator("previs.import_asset", icon="IMPORT")
        box.operator("previs.build_corridor_demo", icon="SCENE_DATA")
        box.operator("previs.build_robo_arm_6hold", icon="CON_ROTLIKE")

        # 2. Camera Director Tools
        box = layout.box()
        box.label(text="2. 导演运镜修饰器 (Adila 升级)", icon="CAMERA_DATA")
        box.operator("previs.add_target_offset", icon="EMPTY_AXIS")
        row = box.row(align=True)
        row.prop(cfg, "handheld_strength", text="幅度")
        row.prop(cfg, "handheld_scale", text="频率")
        box.operator("previs.add_handheld", text="注入双层波真手持", icon="MOD_NOISE")
        box.operator("previs.apply_speed_ramp", icon="IPO_BEZIER")
        box.operator("previs.bind_camera_marker", icon="MARKER_HLT")
        box.operator("previs.insert_black_gap", icon="SEQ_STRIP_META")

        # 3. Playblast & Visual Self-Check
        box = layout.box()
        box.label(text="3. 视口自检 & Playblast 导出", icon="RENDER_ANIMATION")
        box.prop(cfg, "output_dir", text="目录")
        box.prop(cfg, "playblast_name", text="文件名")
        box.operator("previs.config_playblast", icon="PREFERENCES")
        row = box.row(align=True)
        row.operator("previs.snapshot_preview", text="0号机自检图", icon="IMAGE_DATA")
        row.operator("previs.export_playblast", text="导 Playblast", icon="FILE_MOVIE")

        # 4. Updream CLI Bridge
        box = layout.box()
        box.label(text="4. Updream CLI 渲染联动", icon="URL")
        box.operator("previs.check_updream", icon="CHECKMARK")
        box.label(text=cfg.updream_status_msg)
        box.prop(cfg, "updream_model", text="模型")
        box.prop(cfg, "updream_project_id", text="项目ID")
        box.prop(cfg, "updream_prompt", text="风格层")
        box.operator("previs.push_updream", icon="EXPORT")

        # 5. Tier-2 Local 3D Placeholder
        box = layout.box()
        box.label(text="5. 本地 3D 后端预留 (Tier 2)", icon="MESH_MONKEY")
        box.prop(cfg, "local_3d_endpoint", text="URL")


CLASSES = (
    OpenPrevisSettings,
    PREVIS_OT_add_mannequin,
    PREVIS_OT_import_asset,
    PREVIS_OT_build_corridor_demo,
    PREVIS_OT_add_3face_monolith,
    PREVIS_OT_build_robo_arm_6hold,
    PREVIS_OT_insert_black_gap,
    PREVIS_OT_add_target_offset,
    PREVIS_OT_add_handheld,
    PREVIS_OT_apply_speed_ramp,
    PREVIS_OT_bind_camera_marker,
    PREVIS_OT_config_playblast,
    PREVIS_OT_snapshot_preview,
    PREVIS_OT_export_playblast,
    PREVIS_OT_check_updream,
    PREVIS_OT_push_updream,
    PREVIS_PT_main,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.open_previs = bpy.props.PointerProperty(type=OpenPrevisSettings)


def unregister():
    del bpy.types.Scene.open_previs
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
