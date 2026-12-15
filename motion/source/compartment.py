"""Blender Cycles. The carriage seen by reflection in the B25 window.

The reflected eye is 92 cm beyond the glass. One opposing bay, the backs of
its two neighbours, curved luggage rails and a small parcel waiting on the
green seat. The suspended paper lights have a separate moving pass.
"""

import argparse
import random
from functools import lru_cache
from math import cos, pi, sin, tau
from pathlib import Path

import bmesh
import bpy
import drapery
import numpy as np
from mathutils import Vector

rng = random.Random(58132)


def finish(name, col, rough=0.46, metal=0.0, *, glow=0.0, grain=None, nap=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    b = nodes["Principled BSDF"]

    def setv(key, value):
        b.inputs[key].default_value = value

    setv("Base Color", (*col, 1))
    setv("Roughness", rough)
    setv("Metallic", metal)
    if glow:
        setv("Emission Color", (*col, 1))
        setv("Emission Strength", glow)
    if grain:
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 1.0
        tex.inputs["Detail"].default_value = 3.4
        tex.inputs["Roughness"].default_value = 0.66
        tex.inputs["Distortion"].default_value = 0.42
        vec = nodes.new("ShaderNodeVectorMath")
        vec.operation = "MULTIPLY"
        vec.inputs[1].default_value = grain
        link(nodes.new("ShaderNodeTexCoord").outputs["Object"], vec.inputs[0])
        link(vec.outputs[0], tex.inputs["Vector"])
        color = nodes.new("ShaderNodeValToRGB")
        for e, v, p in zip(color.color_ramp.elements, (0.28, 1.35), (0.19, 0.77)):
            e.position = p
            e.color = (*(c * v for c in col), 1)
        link(tex.outputs["Fac"], color.inputs[0])
        link(color.outputs[0], b.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.52 if nap else 0.28
        bump.inputs["Distance"].default_value = 0.0016 if nap else 0.002
        link(tex.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs["Normal"], b.inputs["Normal"])
    if nap:
        setv("Sheen Weight", nap)
        setv("Sheen Tint", (*(v + 0.13 for v in col), 1))
    return m


def put(data, pt):
    o = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(o)
    o.location = pt
    return o


@lru_cache(None)
def rounded(side, material, r):
    mesh = bpy.data.meshes.new(material.name)
    box = bmesh.new()
    bmesh.ops.create_cube(box, size=1.0)
    for v in box.verts:
        v.co = Vector(a * b for a, b in zip(v.co, side))
    if r:
        bmesh.ops.bevel(
            box,
            geom=list(box.edges),
            offset=min(r, 0.483 * min(side)),
            segments=6,
            profile=0.5,
            affect="EDGES",
        )
    box.to_mesh(mesh)
    box.free()
    mesh.materials.append(material)
    return mesh


def block(pt, side, mat, r=0.004, tilt=0.0):
    ob = put(rounded(tuple(side), mat, r), pt)
    ob.rotation_euler[1] = tilt
    return ob


@lru_cache(None)
def unit(mat):
    m = bpy.data.meshes.new(mat.name)
    data = bmesh.new()
    bmesh.ops.create_uvsphere(data, u_segments=24, v_segments=16, radius=1.0)
    data.to_mesh(m)
    data.free()
    for poly in m.polygons:
        poly.use_smooth = True
    m.materials.append(mat)
    return m


def bead(pt, rad, mat):
    ob = put(unit(mat), pt)
    ob.scale = (rad,) * 3 if isinstance(rad, float) else rad
    return ob


@lru_cache(None)
def cord(r, mat):
    curve = bpy.data.curves.new(mat.name, type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = r
    curve.bevel_resolution = 2 if r > 0.005 else 1
    curve.resolution_u = 1
    curve.use_fill_caps = True
    curve.materials.append(mat)
    put(curve, (0, 0, 0))
    return curve


def wire(points, r, mat):
    a = cord(r, mat).splines.new("POLY")
    a.points.add(len(points) - 1)
    for p, x in zip(a.points, points):
        p.co = (*x, 1.0)


def patch(x, y, z, mat):
    v = np.stack(np.broadcast_arrays(x, y, z), -1)
    m = bpy.data.meshes.new(mat.name)
    i = np.arange(v.shape[0] * v.shape[1]).reshape(v.shape[:2])
    quads = np.stack((i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), -1)
    m.from_pydata(v.reshape(-1, 3).tolist(), [], quads.reshape(-1, 4).tolist())
    m.materials.append(mat)
    for p in m.polygons:
        p.use_smooth = True
    put(m, (0, 0, 0))


def point(pt, power, color, r):
    data = bpy.data.lights.new("Lamp", type="POINT")
    data.energy = power
    data.color = color
    data.shadow_soft_size = r
    put(data, pt)


def upholstery(x, sign):
    # Piping, cast feet, a bent walnut back and folded wool on both faces.
    for y in (1.73, 2.60):
        block((x - sign * 0.18, y, 0.194), (0.134, 0.134, 0.381), ebony, 0.018)
        block((x - sign * 0.18, y, 0.05), (0.132, 0.133, 0.082), gold, 0.013)
    block((x - sign * 0.21, 2.20, 0.369), (0.603, 1.04, 0.153), walnut, 0.031)
    block((x - sign * 0.21, 2.20, 0.46), (0.579, 1.023, 0.172), velvet, 0.078)
    for d in (-1, 1):
        block(
            (x + d * 0.046, 2.20, 0.912),
            (0.149, 1.012, 0.832),
            walnut,
            0.074,
            sign * 0.094,
        )
        block(
            (x + d * 0.10, 2.2, 0.91),
            (0.144, 0.949, 0.763),
            velvet,
            0.066,
            sign * 0.094,
        )
        for y in np.linspace(1.874, 2.53, 4):
            for h in (0.737, 1.037):
                bead((x + d * 0.170 + (h - 0.91) * sign * 0.094, y, h), 0.016, braid)
        rail = []
        for a, b, ang in (
            (1, 1, 0),
            (-1, 1, pi * 0.5),
            (-1, -1, pi),
            (1, -1, 1.5 * pi),
        ):
            for theta in np.linspace(ang, ang + 0.5 * pi, 12):
                z = 0.91 + 0.296 * b + 0.067 * sin(theta)
                rail.append(
                    (
                        x + d * 0.149 + (z - 0.91) * sign * 0.094,
                        2.20 + 0.389 * a + 0.067 * cos(theta),
                        z,
                    )
                )
        wire(rail + rail[:1], 0.009, braid)
    for y in (1.69, 2.69):
        block((x - 0.245 * sign, y, 0.71), (0.61, 0.077, 0.076), walnut, 0.036)
        for t in (0.16, 0.48):
            u = x - sign * t
            wire([(u, y, 0.394), (u, y, 0.699)], 0.016, gold)
            bead((u, y, 0.622), 0.029, gold)
        wire(
            [
                (x - sign * 0.078, y, 0.45),
                (x + sign * 0.01, y, 1.22),
                (x + sign * 0.067, y, 1.267),
            ],
            0.022,
            walnut,
        )
        bead((x + sign * 0.066, y, 1.282), 0.041, gold)


def gathered(x, sign):
    # The folds converge under a pair of braided ties. Gather the hems at
    # slightly different levels to break the line under the opposing windows.
    u, z = np.meshgrid(np.linspace(-1, 1, 94), np.linspace(0, 1, 66))
    phase = 16.2 * u + 0.31 * np.sin(u * 8 + z * 3.7)
    v = z - 0.436
    w = 0.086 + 0.189 * np.abs(v * 1.81) ** 1.55
    hem = 0.785 - 0.034 * np.cos(phase) + 0.026 * np.sin(u * 2.7)
    patch(
        x + sign * (0.71 - w * (0.67 - u)),
        2.554 + 0.048 * np.cos(phase) + 0.029 * z - 0.027 * np.cos(6.4 * z),
        hem + (2.01 - hem) * z,
        red,
    )
    for h in (1.284, 1.307, 1.33):
        wire(
            [
                (
                    x + sign * (0.657 + 0.124 * cos(a)),
                    2.554 + 0.105 * sin(a),
                    h + 0.037 * cos(a),
                )
                for a in np.linspace(0, tau, 41)
            ],
            0.011,
            braid,
        )
    k = x + sign * 0.579
    wire(
        [(k + sign * 0.061, 2.452, 1.31), (k, 2.448, 1.205), (k + 0.019, 2.441, 1.172)],
        0.009,
        braid,
    )
    bead((k + 0.019, 2.441, 1.156), (0.029, 0.029, 0.042), gold)
    for i in range(36):
        p = np.array([k + 0.019, 2.441, 1.14])
        wire(
            [
                p,
                p
                + [
                    0.04 * cos(i * 2.4),
                    0.032 * sin(i * 2.4),
                    rng.uniform(-0.113, -0.087),
                ],
            ],
            0.0039,
            braid,
        )


def globe(x, y, z, r):
    # Opaque warm opal, a finial and slender cast ribs.
    wire([(x, y, z + 0.082), (x, y, z + 0.48)], 0.017, gold)
    bead((x, y, z), (r, r, 0.9 * r), milk)
    for a in np.arange(12) * tau / 12:
        wire(
            [
                (
                    x + r * 1.011 * cos(a) * cos(t),
                    y + r * 1.011 * sin(a) * cos(t),
                    z + r * 0.914 * sin(t),
                )
                for t in np.linspace(-1.1, 1.1, 32)
            ],
            r * 0.0104,
            gold,
        )
    for h, q in ((0.793, 0.74), (0.909, 0.54), (-0.814, 0.53), (-0.905, 0.28)):
        bead((x, y, z + r * h), (r * q, r * q, r * 0.125), gold)
    bead((x, y, z - r * 1.06), r * 0.131, gold)
    point((x, y - 0.167, z - 0.058), 5.2, (1, 0.54, 0.21), 0.135)


def glass(x):
    block((x, 2.833, 1.339), (1.497, 0.115, 1.183), ebony, 0.052)
    block((x, 2.761, 1.339), (1.399, 0.084, 1.081), walnut, 0.04)
    block((x, 2.702, 1.339), (1.326, 0.05, 1.003), outside, 0.023)
    for a in (-1, 1):
        block((x, 2.671, 1.339 + a * 0.521), (1.458, 0.045, 0.035), gold, 0.014)
        gathered(x, a)
    block((x, 2.65, 0.787), (1.527, 0.216, 0.082), walnut, 0.035)
    block((x, 2.596, 0.794), (1.533, 0.152, 0.018), gold)
    block((x, 2.666, 1.626), (1.266, 0.022, 0.038), walnut, 0.008)
    block((x, 2.64, 0.851), (0.151, 0.04, 0.033), gold)
    for a in np.linspace(-0.681, 0.681, 10):
        wire([(x + a, 2.254, 2.01), (x + a, 2.78, 2.01)], 0.009, gold)
    # Winter garland in a shallow catenary over each window.
    gar = []
    for i in range(134):
        u = i / 133
        p = np.array([x - 0.898 + 1.796 * u, 2.384, 2.021 - 0.136 * sin(pi * u)])
        gar.append(p)
        for j in (1, -1):
            v = bead(
                p + [0, rng.uniform(-0.039, 0.04), rng.uniform(-0.019, 0.023)],
                (0.055, 0.032, 0.017),
                pine,
            )
            v.rotation_euler[1] = j * rng.uniform(0.22, 1.15)
        if i % 6 == 1:
            bead(
                p + [0.011, -0.059, rng.uniform(-0.038, 0.028)],
                rng.uniform(0.009, 0.016),
                fairy,
            )
        if i % 17 == 2:
            bead(p + [0, -0.02, -0.048], 0.033, holly if i % 2 else gold)
    wire(gar, 0.014, pine)
    for side in (-1, 1):
        a = x + side * 0.909
        wire(
            [
                (a, 2.759, 2.22),
                (a, 2.26, 2.22),
                (a, 2.205, 2.164),
                (a, 2.205, 2.054),
                (a, 2.274, 1.986),
                (a, 2.76, 1.986),
            ],
            0.022,
            gold,
        )
        wire([(a, 2.72, 1.37), (a, 2.501, 1.498), (a, 2.501, 1.72)], 0.017, gold)
        block((a, 2.716, 1.467), (0.12, 0.053, 0.235), gold, 0.025)
        globe(a, 2.493, 1.63, 0.082)


def baggage(x, z, leather):
    block((x, 2.46, z), (0.683, 0.346, 0.264), leather, 0.044)
    block((x, 2.46, z + 0.061), (0.698, 0.352, 0.024), ebony, 0.01)
    for i in (-1, 1):
        block((x + i * 0.216, 2.46, z), (0.041, 0.362, 0.276), ebony)
        block((x + i * 0.216, 2.274, z + 0.025), (0.061, 0.024, 0.076), gold)
    wire(
        [
            (x - 0.082, 2.27, z + 0.015),
            (x - 0.073, 2.22, z + 0.016),
            (x + 0.073, 2.22, z + 0.016),
            (x + 0.082, 2.27, z + 0.015),
        ],
        0.012,
        ebony,
    )


def parcels():
    # A gift on the seat across the aisle and two little books.
    for x, y, z, w, h, d, m in [
        (-0.63, 1.99, 0.678, 0.33, 0.27, 0.285, holly),
        (-0.56, 2.20, 0.64, 0.29, 0.20, 0.264, blue),
    ]:
        block((x, y, z), (w, d, h), m, 0.006)
        block((x, y, z + 0.5 * h - 0.022), (w + 0.014, d + 0.014, 0.054), m)
        block((x, y, z), (0.042, d + 0.018, h + 0.016), braid)
        block((x, y, z), (w + 0.017, 0.035, h + 0.018), braid)
        for a in (-1, 1):
            wire(
                [
                    (
                        x + a * 0.062 * (1 - cos(q)),
                        y - 0.022 * sin(q),
                        z + h / 2 + 0.029 * (1 - cos(q)) + 0.021 * sin(q),
                    )
                    for q in np.linspace(0, tau, 21)
                ],
                0.012,
                braid,
            )
    for i, m in enumerate((red, blue)):
        z = 0.553 + i * 0.041
        block((0.713, 1.942, z), (0.204, 0.297, 0.033), pages)
        block((0.713, 1.94, z - 0.019), (0.212, 0.308, 0.009), m)
        block((0.713, 1.94, z + 0.019), (0.212, 0.308, 0.009), m)
        block((0.713, 1.789, z), (0.212, 0.016, 0.042), m)


def scarf():
    # One knitted scarf falls over the two seat backs nearest the books.
    # The ends follow gravity. Each cream stripe turns over the same fold.
    def shape(u, v):
        q = np.clip(v / 0.447, 0.0, 1.0) * pi
        x = 0.965 - 0.192 * np.cos(q)
        z = (
            1.288
            + 0.047 * np.sqrt(np.sin(q))
            - np.maximum(0.0, np.maximum(-v, v - 0.447))
        )
        z = z + 0.004 * np.sin(14 * u + v * 4.0)
        y = 1.91 + 0.114 * u + 0.042 * v + 0.015 * np.cos(v * 13.0)
        x = x + (
            0.013 * np.cos(11 * u + 0.64 * np.sin(16 * v)) - 0.016 * (z - 1.15)
        ) * np.cos(q)
        x -= 0.17 * np.maximum(-v, 0.0)
        return x, y, z

    for low, high, m in [
        (-0.514, -0.46, red),
        (-0.46, -0.437, pages),
        (-0.437, -0.416, red),
        (-0.416, -0.402, pages),
        (-0.402, 0.754, red),
        (0.754, 0.769, pages),
        (0.769, 0.829, red),
    ]:
        u, v = np.meshgrid(
            np.linspace(-1, 1, 40),
            np.linspace(low, high, max(3, round((high - low) * 110))),
        )
        patch(*shape(u, v), m)
    for j, u in enumerate(np.linspace(-1, 1, 25)):
        p = np.array(shape(u, -0.514))
        wire(
            [p, p + [-0.009, rng.uniform(-0.004, 0.004), rng.uniform(-0.078, -0.04)]],
            0.0032,
            pages if j % 4 == 2 else red,
        )


def build(width, samples, cpu):
    global \
        scene, \
        ebony, \
        walnut, \
        gold, \
        velvet, \
        red, \
        braid, \
        milk, \
        fairy, \
        holly, \
        pine, \
        blue, \
        pages, \
        outside
    drapery.setup(samples, 1, cpu)
    scene = drapery.scene
    scene.render.resolution_x = width
    scene.render.resolution_y = width * 9 // 16
    scene.render.film_transparent = False
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.adaptive_threshold = 0.016
    scene.render.image_settings.color_mode = "RGB"
    cam = scene.camera
    cam.data.type = "PERSP"
    cam.data.lens = 36 * 0.801
    cam.data.sensor_width = 36
    cam.data.shift_y = -0.083 * 9 / 16
    cam.location = (0.14, -0.92, 1.262)
    cam.rotation_euler = Vector((-0.126, 1, 0)).to_track_quat("-Z", "Y").to_euler()
    ebony = finish("Rosewood", (0.044, 0.014, 0.008), 0.3, grain=(6, 12, 48))
    walnut = finish("Polished walnut", (0.207, 0.055, 0.012), 0.31, grain=(5, 14, 124))
    oak = finish("Caramel oak", (0.242, 0.082, 0.023), 0.34, grain=(8, 56, 9))
    gold = finish("Brass", (0.738, 0.374, 0.089), 0.235, 0.91, grain=(18, 22, 95))
    velvet = finish(
        "Moss mohair", (0.035, 0.077, 0.037), 0.71, grain=(192, 197, 235), nap=0.44
    )
    red = finish(
        "Red velvet", (0.255, 0.006, 0.012), 0.69, grain=(317, 31, 64), nap=0.38
    )
    braid = finish("Cord", (0.638, 0.287, 0.069), 0.59, 0.20, grain=(72, 113, 94))
    pine = finish("Holly", (0.011, 0.067, 0.023))
    milk = finish("Opaline", (1.0, 0.514, 0.172), 0.28, glow=6.4)
    fairy = finish("Fairy lights", (1.0, 0.45, 0.068), 0.26, glow=14.0)
    holly = finish("Red lacquer", (0.444, 0.008, 0.003), 0.26)
    blue = finish("Teal", (0.013, 0.14, 0.126), 0.31)
    pages = finish("Paper", (0.86, 0.66, 0.395), 0.82)
    outside = finish("Glass", (0.004, 0.009, 0.028), 0.205, glow=0.6)
    block((0, 2.951, 1.25), (7, 0.153, 2.75), ebony)
    for x in np.arange(-3.3, 3.4, 0.163):
        block((x, 2.839, 1.1), (0.16, 0.081, 2.25), oak, 0.007)
    block((0, 1.476, 0.002), (8, 4, 0.087), walnut)
    block((0, 1.225, 0.053), (7, 0.768, 0.067), red, 0.021)
    for i in (-1, 1):
        for d in (0.306, 0.333):
            block((0, 1.225 + d * i, 0.089), (7, 0.014, 0.007), braid)
    # Gently arched roof boards, brass rack and a frosted ceiling light.
    for y in np.arange(0, 3.0, 0.12):
        block((0, y, 2.504 - 0.107 * (y - 1.38) ** 2), (8, 0.122, 0.083), walnut, 0.012)
    for y, z in (
        (2.237, 2.009),
        (2.315, 2.012),
        (2.46, 2.01),
        (2.59, 2.01),
        (2.213, 2.143),
    ):
        wire([(-3.22, y, z), (3.22, y, z)], 0.012, gold)
    for x in (-1.84, 0, 1.84):
        glass(x)
        baggage(x - 0.309, 2.159, walnut)
        baggage(x + 0.423, 2.159, ebony)
    for x in (-2.77, -0.92, 0.92, 2.77):
        upholstery(x, 1 if x > 0 else -1)
    globe(-0.22, 1.82, 1.85, 0.119)
    parcels()
    scarf()
    drapery.light(
        "Ceiling", (0, 1.33, 2.26), (0, 2.11, 0.63), 27, 1.24, (1.0, 0.54, 0.235)
    )
    drapery.light(
        "Cool light", (0, 0.15, 1.56), (0, 1.93, 0.91), 12.0, 1.77, (0.34, 0.52, 1)
    )
    for x in (-1.85, 0.92, 1.97):
        drapery.light(
            "Warm wall", (x, 1.24, 1.915), (x, 2.61, 1.03), 12, 0.713, (1, 0.476, 0.127)
        )
    return scene


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--samples", type=int, default=96)
    p.add_argument("--width", type=int, default=2304)
    p.add_argument("--cpu", action="store_true")
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    s = build(args.width, args.samples, args.cpu)
    s.render.filepath = str(args.output.absolute())
    bpy.ops.render.render(write_still=True)
