"""Small-scale scenery workshop for Blender Cycles. Distances in metres."""

import os
from pathlib import Path
import random, math, time
from functools import lru_cache
from math import pi, sin, cos, sqrt, atan2, radians, tau
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from story import EYE, FOCAL, HORIZON, W, FPS, seat, clamp, ease, keyed, bump

X = Vector((1, 0, 0))
Y = Vector((0, 1, 0))
Z = Vector((0, 0, 1))
O = Vector((0, 0, 0))


def v(x, y, z):
    return Vector((x, y, z))


def rx(a):
    return Matrix.Rotation(a, 3, "X")


def ry(a):
    return Matrix.Rotation(a, 3, "Y")


def rz(a):
    return Matrix.Rotation(a, 3, "Z")


def rot(a=0, b=0, c=0):
    return Euler((a, b, c)).to_matrix()


def matrix(value):
    if value is None:
        return Matrix.Identity(3)
    if isinstance(value, Matrix):
        return value
    return Euler(value).to_matrix()


def lin(x):
    return ((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92


def rgb(s):
    if not isinstance(s, str):
        return tuple(s[:3])
    return tuple(lin(int(s[i : i + 2], 16) / 255.0) for i in [0, 2, 4])


def rgba(s):
    return (*rgb(s), 1)


def ramp(c, tints):
    r = c.color_ramp
    for i, (p, col) in enumerate(tints):
        e = r.elements[i] if i < 2 else r.elements.new(p)
        e.position = p
        e.color = rgba(col)
    return c


MATS = {}


def surfaced(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    p = n.get("Principled BSDF")
    return m, n, p, m.node_tree.links.new


def color(
    name,
    col,
    rough=0.65,
    metal=0,
    emit=None,
    glow=0,
    nap=0,
    grain=0,
    scale=42,
    stripe=None,
    mottled=None,
    coat=0,
    ss=0,
):
    if name in MATS:
        return MATS[name]
    m, n, p, ln = surfaced(name)
    MATS[name] = m
    c = rgb(col)
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if nap:
        p.inputs["Sheen Weight"].default_value = nap
        p.inputs["Sheen Roughness"].default_value = 0.56
        p.inputs["Sheen Tint"].default_value = tuple(0.68 * x**0.5 + 0.32 for x in c) + (1.0,)
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.245
    if ss:
        p.inputs["Subsurface Weight"].default_value = ss
        p.inputs["Subsurface Scale"].default_value = 0.006
    if glow:
        p.inputs["Emission Color"].default_value = rgba(col if emit is None else emit)
        p.inputs["Emission Strength"].default_value = glow
        if hasattr(m.cycles, "emission_sampling"):
            m.cycles.emission_sampling = "NONE"
    if grain or mottled:
        tex = n.new("ShaderNodeTexCoord").outputs["Object"]
        if stripe:
            node = n.new("ShaderNodeVectorMath")
            node.operation = "MULTIPLY"
            ln(tex, node.inputs[0])
            node.inputs[1].default_value = stripe
            tex = node.outputs[0]
        no = n.new("ShaderNodeTexNoise")
        ln(tex, no.inputs["Vector"])
        no.inputs["Scale"].default_value = scale
        no.inputs["Detail"].default_value = 2.45
        no.inputs["Roughness"].default_value = 0.71
        if mottled:
            if isinstance(mottled, (int, float)):
                colors = [
                    (0.21, tuple(x * (1.0 - mottled) for x in c)),
                    (0.78, tuple(x * (1.0 + mottled) for x in c)),
                ]
            else:
                colors = [(0.26, mottled[0]), (0.73, mottled[1])]
            tone = ramp(n.new("ShaderNodeValToRGB"), colors)
            ln(no.outputs[0], tone.inputs[0])
            ln(tone.outputs[0], p.inputs["Base Color"])
        if grain:
            bp = n.new("ShaderNodeBump")
            bp.inputs["Distance"].default_value = 0.45 / scale
            bp.inputs["Strength"].default_value = grain
            ln(no.outputs[0], bp.inputs["Height"])
            ln(bp.outputs[0], p.inputs["Normal"])
    return m


def felt(col, name=None, scale=116, nap=0.25, grain=0.48, **kw):
    return color(
        name or ("Felt " + col), col, 0.84, nap=nap, grain=grain, scale=scale, mottled=0.62, **kw
    )


def wood(col, name=None, axis=0, scale=19, **kw):
    grain = [1, 1, 1]
    grain[axis] = 0.041
    return color(
        name or f"Timber {col} {axis}",
        col,
        grain=0.25,
        scale=scale,
        mottled=0.68,
        stripe=tuple(grain),
        **kw,
    )


def brass(col="b47935", name=None, **kw):
    return color(name or "Brass " + col, col, 0.32, 0.77, grain=0.125, scale=71, coat=0.19, **kw)


def glow(col="ffbb64", power=4):
    return color("Light " + col + str(power), col, 0.41, glow=power)


def plain(col):
    return color("Paint " + col, col, 0.55)


def mat(m):
    if isinstance(m, str):
        return plain(m)
    return m


def add_obj(name, data, parent=None):
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=None):
    e = add_obj(name, None, parent)
    e.location = loc
    e.empty_display_size = 0.085
    if rot is not None:
        e.rotation_euler = matrix(rot).to_euler()
    return e


def instances(ob, name, xyz, turn=0, size=1.0, parent=None):
    n = add_obj(name, ob.data, parent)
    n.location = xyz
    n.rotation_euler = (0, 0, turn) if isinstance(turn, (int, float)) else matrix(turn).to_euler()
    n.scale = (size,) * 3 if isinstance(size, (int, float)) else size
    return n


def lamp(name, pos, energy, radius, col="ffb767", kind="POINT", at=None, parent=None, rect=None):
    l = bpy.data.lights.new(name, kind)
    ob = add_obj(name, l, parent)
    ob.location = pos
    l.color = rgb(col)
    l.energy = energy
    if at is not None:
        ob.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if kind == "POINT":
        l.shadow_soft_size = radius
    elif kind == "AREA":
        l.size = radius
        if rect:
            l.shape = "RECTANGLE"
            l.size_y = rect
    elif kind == "SUN":
        l.angle = radius
    return ob


def base_light(sky="8fa8eb", intensity=0.9):
    w = bpy.data.worlds.new("Northern twilight")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = rgba(sky)
    bg.inputs[1].default_value = intensity
    bpy.context.scene.world = w


def cat(path, sub=4, closed=False):
    path = [Vector(x) for x in path]
    if sub < 2:
        return path
    pts = []
    for i, b in enumerate(path):
        if i == len(path) - 1 and not closed:
            break
        a = path[i - 1] if i or closed else b
        c = path[(i + 1) % len(path)]
        d = path[(i + 2) % len(path)] if i + 2 < len(path) or closed else c
        for j in range(sub):
            t = j / sub
            pts.append(
                (
                    b * 2
                    + (c - a) * t
                    + (a * 2 - b * 5 + c * 4 - d) * t * t
                    + (-a + b * 3 - c * 3 + d) * (t * t * t)
                )
                * 0.5
            )
    if not closed:
        pts.append(path[-1])
    return pts


@lru_cache(None)
def angles(n):
    return [(cos(tau * i / n), sin(tau * i / n)) for i in range(n)]


@lru_cache(None)
def boxgeom(n):
    # Rounded box surface on a cube map. A shared vertex runs round each radius.
    axes = ((1, 2), (2, 0), (0, 1))
    lookup = {}
    pairs = []
    faces = []
    step = list(range(-n - 1, 0)) + list(range(1, n + 2))
    for ax in range(3):
        ix, iy = axes[ax]
        for sign in [-1, 1]:
            grid = []
            for j in step:
                for i in step:
                    q = [0, 0, 0]
                    q[ax] = sign * (n + 1)
                    q[ix] = i
                    q[iy] = j
                    k = tuple(q)
                    if k not in lookup:
                        lookup[k] = len(pairs)
                        a = Vector(tuple(1 if x > 0 else -1 for x in k))
                        norm = (Vector(k) - a).normalized()
                        pairs.append((a, norm - a))
                    grid.append(lookup[k])
            w = len(step)
            for j in range(w - 1):
                for i in range(w - 1):
                    p = i + w * j
                    f = (grid[p], grid[p + 1], grid[p + 1 + w], grid[p + w])
                    faces.append(f if sign > 0 else f[::-1])
    return pairs, faces


BASIC = [
    (-1, -1, -1),
    (1, -1, -1),
    (1, 1, -1),
    (-1, 1, -1),
    (-1, -1, 1),
    (1, -1, 1),
    (1, 1, 1),
    (-1, 1, 1),
]
BF = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


@lru_cache(None)
def net(nx, ny, cyclic_x=True, cyclic_y=False):
    faces = []
    for j in range(ny if cyclic_y else ny - 1):
        for i in range(nx if cyclic_x else nx - 1):
            a = i + j * nx
            b = (i + 1) % nx + j * nx
            d = ((j + 1) % ny) * nx
            faces.append((a, b, d + (i + 1) % nx, d + i))
    return faces


@lru_cache(None)
def unit_ball(n, s):
    pts = [(0.0, 0.0, -1.0)]
    for j in range(1, s):
        theta = pi * (j / s - 0.5)
        pts.extend((x * cos(theta), y * cos(theta), sin(theta)) for x, y in angles(n))
    pts.append((0.0, 0.0, 1.0))
    face = [(0, 1 + (i + 1) % n, i + 1) for i in range(n)]
    face.extend((a + 1, b + 1, c + 1, d + 1) for a, b, c, d in net(n, s - 1))
    face.extend((1 + (s - 2) * n + i, 1 + (s - 2) * n + (i + 1) % n, len(pts) - 1) for i in range(n))
    return pts, face


class Geo:
    """Combine the individual hand-built pieces of each prop into one mesh."""

    def __init__(self):
        self.verts = []
        self.faces = []
        self.index = []
        self.sm = []
        self.slots = {}

    def __len__(self):
        return len(self.verts)

    def add(self, verts, faces, m, smooth=True):
        i = len(self.verts)
        self.verts.extend(verts)
        self.faces.extend(tuple(p + i for p in row) for row in faces)
        k = self.slots.setdefault(m, len(self.slots))
        self.index.extend([k] * len(faces))
        self.sm.extend([smooth] * len(faces))

    def quad(self, a, b, c, d, m):
        self.add([a, b, c, d], [(0, 1, 2, 3)], m, False)

    def box(self, p, size, m, edge=0, r=None, n=1):
        p = Vector(p)
        h = Vector(size) * 0.5
        if edge > 0:
            edge = min(edge, min(h) * 0.995)
            data, faces = boxgeom(n)
            ps = [h * sign + d * edge for sign, d in data]
        else:
            ps = [v(i * h.x, j * h.y, k * h.z) for i, j, k in BASIC]
            faces = BF
        pts = [p + q for q in ps] if r is None else [p + r @ q for q in ps]
        self.add(pts, faces, m, bool(edge))

    def plank(self, p, q, w, d, m, edge=0, up=Y):
        p = Vector(p)
        q = Vector(q)
        z = (q - p).normalized()
        x = up.cross(z).normalized()
        if x.length < 0.01:
            x = X.cross(z).normalized()
        y = z.cross(x)
        self.box((p + q) * 0.5, (w, d, (q - p).length), m, edge, Matrix((x, y, z)).transposed())

    def ball(self, p, d, m, n=12, r=None, s=None, lump=0, seed=0):
        if np.isscalar(d):
            d = (d, d, d)
        center = Vector(p)
        dx, dy, dz = d
        verts, faces = unit_ball(n, s or max(4, int(n * 0.62)))
        pts = [v(x * dx, y * dy, z * dz) for x, y, z in verts]
        if lump:
            for idx, (x, y, z) in enumerate(verts):
                pts[idx] *= 1 + lump * (
                    0.51 * sin(3.9 * x + 2.8 * z + seed) * sin(4 * y - 1.8 * z + seed * 0.3)
                    + 0.32 * cos(6 * z + 1.7 * y + seed)
                    + 0.17 * sin(11 * y + 8 * x - 10 * z)
                )
        self.add([center + r @ q for q in pts] if r is not None else [center + q for q in pts], faces, m)

    def rings(self, pts, n, m, caps=False, loop=False, smooth=True):
        count = len(pts) // n
        fs = net(n, count, True, loop)
        if caps:
            fs = fs + [tuple(range(n))[::-1], tuple(range(n * (count - 1), n * count))]
        self.add(pts, fs, m, smooth)

    def rod(self, a, b, r, m, n=10, end=None, caps=True, smooth=True):
        a = Vector(a)
        b = Vector(b)
        d = b - a
        if d.length < 1e-9:
            return
        z = d.normalized()
        x = (X if abs(z.x) < 0.94 else Z).cross(z).normalized()
        y = z.cross(x)
        e = r if end is None else max(r * 0.0002, end)
        ring = [x * u + y * w for u, w in angles(n)]
        self.rings([a + t * r for t in ring] + [b + t * e for t in ring], n, m, caps, False, smooth)

    def tube(self, points, radius, m, n=8, sub=1, loop=False, caps=True, normal=None):
        path = cat(points, sub, loop)
        if len(path) < 2:
            return
        pts = []
        x = normal
        for i, u in enumerate(path):
            a = path[i - 1] if i or loop else u
            b = path[(i + 1) % len(path)] if i < len(path) - 1 or loop else u
            z = (b - a).normalized()
            if x is None or abs(z.dot(x)) > 0.9999:
                x = z.cross(Y if abs(z.y) < 0.95 else X).normalized()
            y = z.cross(x).normalized()
            x = y.cross(z)
            f = i / (len(path) if loop else (len(path) - 1))
            rr = radius(f) if callable(radius) else radius
            if np.isscalar(rr):
                rw = rh = rr
            else:
                rw, rh = rr
            pts.extend(u + x * (a * max(rw, 1.0e-7)) + y * (b * max(rh, 1.0e-7)) for a, b in angles(n))
        self.rings(pts, n, m, caps and not loop, loop)

    def hoop(self, c, r, d, m, n=24, k=6, rot=None):
        w, h = (r, r) if np.isscalar(r) else r
        center = Vector(c)
        a = X if rot is None else rot @ X
        b = Y if rot is None else rot @ Y
        self.tube(
            [center + a * (s * w) + b * (t * h) for s, t in angles(n)],
            d,
            m,
            k,
            loop=True,
            normal=a.cross(b),
        )

    def lathe(self, c, profile, m, n=24, sub=1, r=None):
        # Height, X radius, Y radius, lateral X and Y offsets.
        center = Vector(c)
        pts = []
        prof = [(u[0], u[1], u[2] if len(u) > 2 else u[1], u[3] if len(u) > 3 else 0) for u in profile]
        ys = cat([(k[4] if len(k) > 4 else 0, 0) for k in profile], sub)
        for j, (z, w, h, dx) in enumerate(cat(prof, sub)):
            pts.extend(
                v(dx + a * max(0.000001, w), ys[j][0] + b * max(0.000001, h), z) for a, b in angles(n)
            )
        self.rings(
            [center + r @ p for p in pts] if r is not None else [center + p for p in pts], n, m, True
        )

    def star(self, p, r, inner, m, n=5, depth=0.22, spin=0, orient=None):
        c = Vector(p)
        face = orient if orient is not None else Matrix.Identity(3)
        verts = [c + face @ v(0, -r * depth, 0), c + face @ v(0, r * depth, 0)]
        fs = []
        for k in range(n * 2):
            t = spin + pi * k / n
            l = r if k % 2 == 0 else r * inner
            verts.append(c + face @ v(l * sin(t), 0, l * cos(t)))
            a = k + 2
            b = (k + 1) % (n * 2) + 2
            fs += [(0, b, a), (1, a, b)]
        self.add(verts, fs, m, False)

    def mesh(self, name, parent=None, loc=None, r=None):
        if not self.verts:
            raise ValueError("Empty mesh " + name)
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        for m in self.slots:
            me.materials.append(mat(m))
        me.polygons.foreach_set("material_index", np.asarray(self.index, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.asarray(self.sm, dtype=bool))
        me.update()
        ob = add_obj(name, me, parent)
        if loc is not None:
            ob.location = loc
        if r is not None:
            ob.rotation_euler = matrix(r).to_euler()
        return ob


def clear():
    MATS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def setup(width=W, samples=24, alpha=True, dof=0, focus=8, blur=0, denoise=True, z=False):
    sc = clear()
    prefs = bpy.context.preferences.addons["cycles"].preferences
    dev = os.environ.get("RENDER_DEVICE", "OPTIX")
    if dev != "CPU":
        prefs.compute_device_type = dev
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == dev
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU" if dev == "CPU" else "GPU"
    cy.samples = samples
    cy.use_adaptive_sampling = False
    cy.use_denoising = denoise
    cy.denoiser = "OPENIMAGEDENOISE"
    if hasattr(cy, "denoising_use_gpu"):
        cy.denoising_use_gpu = dev != "CPU"
    cy.max_bounces = 3
    cy.diffuse_bounces = 1
    cy.glossy_bounces = 2
    cy.transmission_bounces = 2
    cy.transparent_max_bounces = 5
    cy.sample_clamp_indirect = 3.0
    cy.blur_glossy = 0.94
    cy.use_animated_seed = False
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 16
    sc.render.resolution_x = width
    sc.render.resolution_y = round(width * 9 / 16)
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.film_transparent = alpha
    sc.render.use_motion_blur = bool(blur)
    sc.render.motion_blur_shutter = float(blur)
    if hasattr(sc.render, "filter_size"):
        sc.render.filter_size = 1.23
    sc.frame_start = 0
    sc.frame_end = FPS * 60
    sc.view_layers[0].use_pass_z = z
    img = sc.render.image_settings
    img.media_type = "MULTI_LAYER_IMAGE" if z else "IMAGE"
    img.file_format = "OPEN_EXR_MULTILAYER" if z else "OPEN_EXR"
    img.color_mode = "RGBA"
    img.color_depth = "16"
    img.exr_codec = "ZIP"
    cam = bpy.data.cameras.new("Window seat")
    ob = add_obj("Window seat", cam)
    ob.location = (0, 0, EYE)
    ob.rotation_euler = (pi / 2, 0, 0)
    cam.lens = 36 * FOCAL
    cam.sensor_width = 36
    cam.shift_y = (HORIZON - 0.5) * 9 / 16
    cam.clip_start = 0.02
    cam.clip_end = 7500
    if dof > 0:
        cam.dof.use_dof = True
        cam.dof.focus_distance = focus
        cam.dof.aperture_fstop = dof
        cam.dof.aperture_blades = 8
    sc.camera = ob
    base_light()
    return sc, ob


def save(filename):
    sc = bpy.context.scene
    a = time.time()
    f = Path(filename).resolve()
    f.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(f.with_name(f.stem + ".tmp.exr"))
    bpy.ops.render.render(write_still=True)
    Path(sc.render.filepath).replace(f)
    print("Rendered", f.name, round(time.time() - a, 3), "seconds", flush=True)
