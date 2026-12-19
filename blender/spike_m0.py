"""M0 spike: prove the risky pipeline end to end, headless.

  1. MPFB elderly bearded man, posed arms-down, white beard.
  2. Blue sleeveless coat generated around the body and draped with cloth sim.
  3. One linen cloth draped over a 3-frame mock-up of the tent walls.
  4. Cycles preview renders + GLB export for the browser viewer.

Run:  blender -b -P blender/spike_m0.py
Outputs: renders/m0/*.png, viewer/public/models/m0.glb
"""
import glob
import math
import os
import sys
import time

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENDERS = os.path.join(ROOT, "renders", "m0")
BUILD = os.path.join(ROOT, "build", "m0")
MODELS = os.path.join(ROOT, "viewer", "public", "models")
for d in (RENDERS, BUILD, MODELS):
    os.makedirs(d, exist_ok=True)

from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402
from bl_ext.user_default.mpfb.services.locationservice import LocationService  # noqa: E402

CUBIT = 0.445
T0 = time.time()


def log(*a):
    print(f"[m0 {time.time() - T0:6.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- scene
def reset_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def find_asset(name, ext="mhclo"):
    data = LocationService.get_user_data()
    hits = glob.glob(os.path.join(data, "**", f"{name}.{ext}"), recursive=True)
    if not hits:
        sys.exit(f"Asset not found: {name}.{ext} under {data}")
    return hits[0]


def principled(name, color, rough=0.5, metal=0.0, sheen=0.0):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except AttributeError:
        pass
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    return mat


def set_material(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


# ---------------------------------------------------------------- priest
def whiten_hair_textures(ob, tag):
    """Turn brown beard/hair/brow textures white-grey (old man). Writes new PNGs so glTF export keeps them."""
    for slot in ob.material_slots:
        if not slot.material or not slot.material.node_tree:
            continue
        for node in slot.material.node_tree.nodes:
            if node.type != "TEX_IMAGE" or not node.image:
                continue
            img = node.image
            name = img.name.lower()
            if any(k in name for k in ("normal", "_nm", "_h.", "bump", "spec")):
                continue
            w, h = img.size
            if w == 0:
                continue
            px = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(-1, 4)
            lum = px[:, :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
            grey = np.clip(0.55 + lum * 0.55, 0, 1)
            px[:, 0] = grey * 0.97
            px[:, 1] = grey * 0.96
            px[:, 2] = grey * 0.93
            new = bpy.data.images.new(f"{tag}_{img.name}_white", w, h, alpha=True)
            new.pixels.foreach_set(px.ravel())
            new.filepath_raw = os.path.join(BUILD, f"{tag}_white_{len(bpy.data.images)}.png")
            new.file_format = "PNG"
            new.save()
            node.image = new


def pose_arms_down(rig, abduct_deg=16.0):
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    to_arm = rig.matrix_world.inverted().to_3x3()  # pose-bone matrices are in armature space, not world
    for side, sx in ((".L", 1), (".R", -1)):
        pb = rig.pose.bones["upperarm01" + side]
        elbow = rig.pose.bones["lowerarm01" + side].head
        cur = (elbow - pb.head).normalized()
        a = math.radians(abduct_deg)
        target = (to_arm @ Vector((sx * math.sin(a), -0.05, -math.cos(a)))).normalized()
        q = cur.rotation_difference(target)
        m = pb.matrix.copy()
        loc = m.to_translation()
        new = q.to_matrix().to_4x4() @ m.to_3x3().to_4x4()
        new.translation = loc
        pb.matrix = new
        bpy.context.view_layer.update()
        # slight natural elbow bend forward
        lb = rig.pose.bones["lowerarm01" + side]
        lcur = (lb.tail - lb.head).normalized()
        ltarget = (lcur + to_arm @ Vector((0, -0.18, 0))).normalized()
        lq = lcur.rotation_difference(ltarget)
        lm = lb.matrix.copy()
        lnew = lq.to_matrix().to_4x4() @ lm.to_3x3().to_4x4()
        lnew.translation = lm.to_translation()
        lb.matrix = lnew
        bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")


def build_priest():
    macro = TargetService.get_default_macro_info_dict()
    macro.update(gender=1.0, age=0.85, muscle=0.45, weight=0.55, height=0.55, proportions=0.6)
    macro["race"] = {"asian": 0.2, "caucasian": 0.55, "african": 0.25}
    basemesh = HumanService.create_human(macro_detail_dict=macro)
    basemesh.name = "Priest_Body"
    log("human created")
    rig = HumanService.add_builtin_rig(basemesh, "default")
    rig.name = "Priest_Rig"
    log("rig added")

    parts = {
        "Eyes": "high-poly",
        "Eyebrows": "eyebrow001",
        "Eyelashes": "eyelashes01",
        "Clothes": "rehmanpolanski_beard_viking",
    }
    extra = []
    for atype, name in parts.items():
        ob = HumanService.add_mhclo_asset(find_asset(name), basemesh, asset_type=atype,
                                          subdiv_levels=1, material_type="MAKESKIN")
        if ob is None:
            ob = next((o for o in bpy.data.objects if name.lower() in o.name.lower()), None)
        if ob is not None:
            ob.name = f"Priest_{atype if atype != 'Clothes' else 'Beard'}"
            extra.append(ob)
        log("added", atype, name, "->", ob.name if ob else None)
    hair = HumanService.add_mhclo_asset(find_asset("short02"), basemesh, asset_type="Hair",
                                        subdiv_levels=1, material_type="MAKESKIN")
    if hair is not None:
        hair.name = "Priest_Hair"
        extra.append(hair)

    HumanService.set_character_skin(find_asset("onlytheghosts_old_eurasian_male", "mhmat"), basemesh,
                                    skin_type="ENHANCED_SSS")
    log("skin set")
    for ob in extra:
        if "Beard" in ob.name or "Hair" in ob.name or "Eyebrows" in ob.name:
            whiten_hair_textures(ob, ob.name)
    pose_arms_down(rig)
    log("posed")
    return basemesh, rig, extra


# ---------------------------------------------------------------- garment
def hull2d(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def ray_hull(cx, cy, ang, hull):
    dx, dy = math.cos(ang), math.sin(ang)
    best = 0.0
    n = len(hull)
    for i in range(n):
        x1, y1 = hull[i]
        x2, y2 = hull[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = ((x1 - cx) * ey - (y1 - cy) * ex) / den
        s = ((x1 - cx) * dy - (y1 - cy) * dx) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6:
            best = max(best, t)
    return best


def body_points(basemesh, exclude_prefixes):
    """World-space posed body vertices (no helpers), excluding arm/hand verts."""
    saved = {}
    for m in basemesh.modifiers:
        if m.type in ("SUBSURF", "MASK"):
            saved[m.name] = m.show_viewport
            m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    ev = basemesh.evaluated_get(dg)
    me = ev.to_mesh()
    vg_index = {vg.index: vg.name for vg in basemesh.vertex_groups}
    body_idx = basemesh.vertex_groups.get("body")
    pts = []
    for v in basemesh.data.vertices:
        groups = {vg_index[g.group]: g.weight for g in v.groups}
        if body_idx is not None and groups.get("body", 0) <= 0:
            continue
        arm_w = sum(w for n, w in groups.items() if n.startswith(exclude_prefixes))
        if arm_w > 0.5:
            continue
        pts.append(basemesh.matrix_world @ me.vertices[v.index].co)
    ev.to_mesh_clear()
    for name, val in saved.items():
        basemesh.modifiers[name].show_viewport = val
    return pts


def build_coat(basemesh, rig):
    arms = ("upperarm", "lowerarm", "wrist", "finger", "metacarpal")
    pts = body_points(basemesh, arms)
    pb = rig.pose.bones
    w = rig.matrix_world
    z_neck = (w @ pb["neck01"].head).z
    z_hip = (w @ pb["upperleg01.L"].head).z
    z_knee = (w @ pb["lowerleg01.L"].head).z
    z_hem = z_knee - 0.22
    log(f"coat z: neck {z_neck:.3f} hip {z_hip:.3f} knee {z_knee:.3f} hem {z_hem:.3f}")

    zs = np.arange(z_neck, z_hem, -0.02)
    arr = np.array([(p.x, p.y, p.z) for p in pts])
    N = 56
    rings, centres = [], []
    for z in zs:
        sel = arr[np.abs(arr[:, 2] - z) < 0.015]
        if len(sel) < 6:
            sel = arr[np.abs(arr[:, 2] - z) < 0.04]
        hull = hull2d([(round(x, 4), round(y, 4)) for x, y, _ in sel])
        cx, cy = float(np.mean([h[0] for h in hull])), float(np.mean([h[1] for h in hull]))
        rings.append(hull)
        centres.append((cx, cy))
    # smooth centres along height
    c = np.array(centres)
    k = 5
    cs = np.array([c[max(0, i - k):i + k + 1].mean(axis=0) for i in range(len(c))])

    verts = []
    for i, (z, hull) in enumerate(zip(zs, rings)):
        if z > z_hip:
            margin = 0.024 if z < z_neck - 0.03 else 0.016
        else:
            margin = 0.024 + (z_hip - z) / (z_hip - z_hem) * 0.075
        cx, cy = cs[i]
        for j in range(N):
            ang = 2 * math.pi * j / N
            r = ray_hull(cx, cy, ang, hull) + margin
            verts.append((cx + r * math.cos(ang), cy + r * math.sin(ang), z))
    # smooth radii across rings to remove slice noise
    V = np.array(verts).reshape(len(zs), N, 3)
    for _ in range(2):
        V[1:-1, :, :2] = (V[:-2, :, :2] + 2 * V[1:-1, :, :2] + V[2:, :, :2]) / 4

    me = bpy.data.meshes.new("Garment_BlueCoat")
    bm = bmesh.new()
    bv = [[bm.verts.new(V[i, j]) for j in range(N)] for i in range(len(zs))]
    uv_l = bm.loops.layers.uv.new("UVMap")
    for i in range(len(zs) - 1):
        for j in range(N):
            j2 = (j + 1) % N
            f = bm.faces.new((bv[i][j], bv[i + 1][j], bv[i + 1][j2], bv[i][j2]))
            for loop, (a, b) in zip(f.loops, ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))):
                loop[uv_l].uv = (a / N, 1 - b / (len(zs) - 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # armholes: delete faces near where each upper arm leaves the torso
    kill = []
    for side in (".L", ".R"):
        head = w @ pb["upperarm01" + side].head
        elbow = w @ pb["lowerarm01" + side].head
        d = (elbow - head).normalized()
        a, b = head - d * 0.03, head + d * 0.16
        for f in bm.faces:
            p = f.calc_center_median()
            t = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
            if (p - (a + (b - a) * t)).length < 0.072:
                kill.append(f)
    bmesh.ops.delete(bm, geom=list(set(kill)), context="FACES")
    # clean the cut: drop slivers hanging by one edge, then relax the boundary into a smooth curve
    for _ in range(3):
        loose = [f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary) >= 3]
        if not loose:
            break
        bmesh.ops.delete(bm, geom=loose, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    rim = [v for v in bm.verts if v.is_boundary and v.co.z < z_neck - 0.03 and v.co.z > z_hem + 0.03]
    for _ in range(12):
        new = {}
        for v in rim:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, co in new.items():
            v.co = co
    bm.to_mesh(me)
    bm.free()
    coat = bpy.data.objects.new("Garment_BlueCoat", me)
    bpy.context.collection.objects.link(coat)
    for p in coat.data.polygons:
        p.use_smooth = True
    log("coat mesh", len(me.vertices), "verts")
    return coat


def drape(ob, colliders, frames, setup):
    for c in colliders:
        if not any(m.type == "COLLISION" for m in c.modifiers):
            c.modifiers.new("Collision", "COLLISION")
        c.collision.thickness_outer = 0.004
        c.collision.cloth_friction = 8.0
    mod = ob.modifiers.new("Cloth", "CLOTH")
    s = mod.settings
    s.quality = 8
    s.mass = 0.3
    s.air_damping = 2.0
    s.tension_stiffness = 20
    s.compression_stiffness = 20
    s.shear_stiffness = 8
    s.bending_stiffness = 0.6
    mod.collision_settings.distance_min = 0.004
    mod.collision_settings.collision_quality = 4
    setup(mod)
    mod.point_cache.frame_start = 1
    mod.point_cache.frame_end = frames
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, frames
    before = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", before)
    for f in range(1, frames + 1):  # must be every frame in order: cloth sim can't skip frames
        scene.frame_set(f)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    after = np.array([c for v in ev.data.vertices for c in v.co])
    moved = np.linalg.norm((after - before).reshape(-1, 3), axis=1)
    log(f"{ob.name}: mean move {moved.mean() * 100:.1f} cm, max {moved.max() * 100:.1f} cm")
    assert moved.max() > 0.002, f"cloth sim did not run for {ob.name}"
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")
    log("draped", ob.name, frames, "frames")


def finish_garment(ob, thickness=0.003):
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    sub = ob.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")


# ---------------------------------------------------------------- linen test
def linen_texture(size=1024):
    """Placeholder linen weave with a blue/purple/scarlet woven band. Real cherub embroidery comes in M2."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    weave = 0.92 + 0.05 * np.sin(xx * 1.6) * np.sin(yy * 1.6) + 0.02 * np.random.default_rng(1).random((size, size))
    img = np.stack([weave * 0.93, weave * 0.90, weave * 0.82], axis=-1)
    bands = [(0.05, 0.07, (0.10, 0.12, 0.45)), (0.08, 0.10, (0.38, 0.08, 0.30)), (0.11, 0.13, (0.62, 0.05, 0.08))]
    for lo, hi, col in bands:
        for edge in (lambda v: v, lambda v: 1 - v):
            a, b = sorted((int(edge(lo) * size), int(edge(hi) * size)))
            img[a:b, :, :] = np.array(col, dtype=np.float32) * weave[a:b, :, None]
    rgba = np.concatenate([img, np.ones((size, size, 1), np.float32)], axis=-1)
    im = bpy.data.images.new("linen_m0", size, size)
    im.pixels.foreach_set(np.ascontiguousarray(rgba[::-1], dtype=np.float32).ravel())
    im.filepath_raw = os.path.join(BUILD, "linen_m0.png")
    im.file_format = "PNG"
    im.save()
    return im


def box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_material(ob, mat)
    return ob


def build_cloth_test(offset_x=7.0):
    gold = principled("Gold", (1.0, 0.77, 0.34), rough=0.22, metal=1.0)
    silver = principled("Silver", (0.96, 0.95, 0.92), rough=0.3, metal=1.0)
    parts = []
    inner = 5 * CUBIT  # half inner width
    depth = 1 * CUBIT
    fw = 1.5 * CUBIT
    H = 10 * CUBIT
    for sx in (-1, 1):
        xc = offset_x + sx * (inner + depth / 2)
        for k in range(3):
            yc = (k - 1) * fw
            for side in (-1, 1):  # two uprights per frame
                parts.append(box("Frame_Upright", (depth, 0.09, H), (xc, yc + side * (fw / 2 - 0.045), H / 2), gold))
            for zz in (0.6, 1.6, 2.6, 3.6, H - 0.05):
                parts.append(box("Frame_Rung", (depth * 0.9, fw - 0.1, 0.06), (xc, yc, zz), gold))
            for side in (-1, 1):
                parts.append(box("Pedestal_Silver", (depth * 1.05, fw / 2 - 0.01, 0.06),
                                 (xc, yc + side * fw / 4, 0.03), silver))
        for zz in (0.9, 2.2, 3.5):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=3 * fw, location=(xc + sx * (depth / 2 + 0.05), 0, zz),
                                                rotation=(math.pi / 2, 0, 0))
            bar = bpy.context.active_object
            bar.name = "Frame_Bar"
            set_material(bar, gold)
            parts.append(bar)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    frames = bpy.context.active_object
    frames.name = "Test_Frames"

    L, W = 28 * CUBIT, 4 * CUBIT
    Z0 = H + 0.03
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=int(L / 0.06), y_subdivisions=int(W / 0.06), size=1,
                                    location=(offset_x, 0, Z0))
    cloth = bpy.context.active_object
    cloth.name = "Covering_Linen"
    cloth.scale = (L, W, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # start pre-folded as an inverted U just clear of the walls, so the sim only relaxes it
    a = inner + depth + 0.03
    r = 0.06
    for v in cloth.data.vertices:
        s = v.co.x
        if abs(s) <= a:
            continue
        sgn = 1 if s > 0 else -1
        t = abs(s) - a
        if t < r * math.pi / 2:
            th = t / r
            v.co.x = sgn * (a + r * math.sin(th))
            v.co.z = -(r - r * math.cos(th))
        else:
            v.co.x = sgn * (a + r)
            v.co.z = -(r + (t - r * math.pi / 2))
    lin = principled("Linen", (1, 1, 1), rough=0.9, sheen=0.4)
    tex = lin.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = linen_texture()
    bsdf = next(n for n in lin.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    set_material(cloth, lin)
    pin = cloth.vertex_groups.new(name="pin")
    ids = [v.index for v in cloth.data.vertices if inner - 0.02 <= abs(v.co.x) <= inner + depth + 0.02]
    pin.add(ids, 1.0, "REPLACE")
    bpy.ops.mesh.primitive_plane_add(size=60, location=(offset_x, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    set_material(ground, principled("Sand", (0.62, 0.50, 0.36), rough=0.95))

    def setup(mod):
        mod.settings.vertex_group_mass = "pin"
        mod.settings.mass = 0.25
        mod.settings.quality = 10
        mod.settings.tension_stiffness = 80
        mod.settings.compression_stiffness = 80
        mod.settings.bending_stiffness = 0.15

    drape(cloth, [frames, ground], 90, setup)
    for p in cloth.data.polygons:
        p.use_smooth = True
    finish_garment(cloth, 0.002)
    return frames, cloth, ground


# ---------------------------------------------------------------- render
def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            if any(d.type == dev_type for d in prefs.devices):
                break
        except TypeError:
            continue
    for d in prefs.devices:
        d.use = d.type != "CPU"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 160
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("World") if not scene.world else scene.world
    scene.world = world
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.42, 0.52, 0.68, 1)
    bg.inputs["Strength"].default_value = 0.7
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
    sun = bpy.context.active_object
    sun.data.energy = 4.5
    sun.data.color = (1.0, 0.82, 0.62)
    sun.data.angle = math.radians(1.5)
    sun.rotation_euler = (math.radians(62), 0, math.radians(-125))  # low evening sun from the west
    bpy.ops.object.light_add(type="AREA", location=(-1.6, -2.2, 2.2))
    fill = bpy.context.active_object
    fill.data.energy = 120
    fill.data.size = 2.0
    look_at(fill, (0, 0, 1.4))
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    scene.camera = cam
    return cam


def render(cam, loc, target, lens, res, name):
    scene = bpy.context.scene
    cam.location = loc
    look_at(cam, target)
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = os.path.join(RENDERS, name)
    bpy.ops.render.render(write_still=True)
    log("rendered", name)


# ---------------------------------------------------------------- export
def export_glb(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_skins=False,  # bake the pose: no skinning needed for a statue-still priest
                              export_yup=True, export_materials="EXPORT")
    log("exported", path, f"{os.path.getsize(path) / 1e6:.1f} MB")


def main():
    reset_scene()
    basemesh, rig, extra = build_priest()
    coat = build_coat(basemesh, rig)
    set_material(coat, principled("BlueWool", (0.018, 0.026, 0.16), rough=0.85, sheen=0.25))

    def coat_setup(mod):
        mod.settings.mass = 0.35
        mod.settings.bending_stiffness = 0.25

    drape(coat, [basemesh], 60, coat_setup)
    finish_garment(coat)

    frames, cloth, ground = build_cloth_test()

    cam = setup_render()
    render(cam, (0.9, -3.4, 1.45), (0, 0, 1.0), 45, (1200, 1600), "priest_full.png")
    render(cam, (0.35, -1.25, 1.66), (0, 0, 1.58), 85, (1200, 1200), "priest_portrait.png")
    render(cam, (0.0, -6.5, 2.0), (7.0, 0, 2.2), 24, (1600, 1000), "linen_test.png")
    render(cam, (7.0, -1.2, 1.7), (7.0, 0.5, 3.6), 18, (1600, 1000), "linen_inside.png")

    # glTF can't read MPFB's enhanced skin node group: switch to the export-friendly skin
    HumanService.set_character_skin(find_asset("onlytheghosts_old_eurasian_male", "mhmat"), basemesh,
                                    skin_type="GAMEENGINE")
    export_glb([basemesh, *extra, coat, frames, cloth], os.path.join(MODELS, "m0.glb"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "m0.blend"))
    log("done")


if __name__ == "__main__":
    main()
