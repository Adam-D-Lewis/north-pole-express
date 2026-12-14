"""Build the wool curtains for B21 and B22 in Blender Cycles.

Use a separate Python environment with bpy 5.2.5 and numpy. The resulting
RGBA texture fits the two outer strips of B14, so the window and the cloth
can be lit, moved or replaced independently. No geometry from the painted
window is projected onto the cloth.
"""

import argparse
import math
import random
from math import pi, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

W, H = 320, 944
rng = random.Random(8147)
scene = None


def setup(samples, resolution, cpu):
    global scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if not cpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.refresh_devices()
        for device in prefs.devices:
            device.use = device.type == "CUDA"
        scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = False
    scene.world = bpy.data.worlds.new("Warm carriage")
    scene.world.color = (0.035, 0.023, 0.035)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = W * resolution
    scene.render.resolution_y = H * resolution
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    camera = bpy.data.cameras.new("Straight on")
    camera.type = "ORTHO"
    camera.ortho_scale = H / 100
    scene.camera = bpy.data.objects.new("At the window", camera)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = (0, 0, 22)


def light(name, loc, target, power, size, tint):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = power
    data.size = size
    data.color = tint
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (
        (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
    )


def material(name, base, metal=0.0, roughness=0.77, hair=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metal
    if not metal:
        bsdf.inputs["Sheen Weight"].default_value = 0.23 if hair else 0.125
        bsdf.inputs["Sheen Tint"].default_value = (0.83, 0.091, 0.067, 1)
        bsdf.inputs["Specular IOR Level"].default_value = 0.1
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 153
        tex.inputs["Detail"].default_value = 2.6
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.64
        bump.inputs["Distance"].default_value = 0.0046
        link = mat.node_tree.links.new
        link(nodes.new("ShaderNodeTexCoord").outputs["Object"], tex.inputs["Vector"])
        link(tex.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


def placed(x, y, z):
    return np.stack(
        np.broadcast_arrays((x - W / 2) / 100, (H / 2 - y) / 100, z / 100), -1
    )


class Threads:
    def __init__(self, name, materials, radius, roundness=1):
        self.data = data = bpy.data.curves.new(name, type="CURVE")
        data.dimensions = "3D"
        data.bevel_depth = radius / 100
        data.bevel_resolution = roundness
        data.resolution_u = 1
        data.use_fill_caps = True
        for mat in materials:
            data.materials.append(mat)
        self.obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(self.obj)

    def add(self, xyz, relative_radius=1.0, material_index=0):
        line = self.data.splines.new("POLY")
        n = len(xyz)
        line.points.add(n - 1)
        coords = np.ones((n, 4), "f4")
        coords[:, :3] = xyz
        line.points.foreach_set("co", coords.ravel())
        line.points.foreach_set(
            "radius", np.broadcast_to(relative_radius, (n,)).astype("f4").copy()
        )
        line.material_index = material_index


def panel(u, y, right, raised=0):
    # u is the weft coordinate. The pleats narrow under the gold braid.
    mid = 454 if right else 438
    end = 975 if right else 856
    q = (y - mid) / (end - mid)
    onset = np.clip(-q, 0, 1.2)
    hem = np.clip(q, 0, 1.2)
    width = 36 + (50 if right else 56) * onset**1.59 + 39 * hem**0.83
    width += 6.5 * (1 - np.exp(-(((y - mid) / 76) ** 2)))
    shift = (-6 if right else 4) + 4.3 * np.sin(q * 3.2 + (1 if right else 0))
    phase = (u + 0.016 * np.sin(5.4 * u + 6.3 * q)) * (20.7 if right else 18.73)
    phase += 0.79 * np.cos(7.4 * u - 2.7 * q + right) + 1.14 * q
    fold = np.cos(phase) - 0.18 * np.cos(2 * phase + 0.51)
    z = (9.2 + 8.8 * np.abs(q)) * fold + 4.7 * np.sin(9.0 * u + 3.4 * q)
    z += 3.9 * (1 - u * u) + raised
    x = shift + u * width
    return placed(W - x if right else x, y, z)


def cloth(right, supporting, yarn, fuzz):
    end = 981 if right else 853
    u, y = np.meshgrid(np.linspace(-1, 1, 247), np.linspace(-20, end, 134))
    y += 5.6 * (y / end) ** 4 * np.cos(u * 21 + right * 2.9)
    points = panel(u, y, right)
    idx = np.arange(u.size).reshape(u.shape)
    quads = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)
    me = bpy.data.meshes.new("Gathered folds")
    me.from_pydata(points.reshape(-1, 3).tolist(), [], quads.reshape(-1, 4).tolist())
    me.materials.append(supporting)
    backing = bpy.data.objects.new("Wool backing", me)
    scene.collection.objects.link(backing)
    # Interlocking loop columns. A small displacement per twist catches the light.
    rand = np.random.default_rng(211 + right)
    cols, rows = 28, round((end + 23) / 5.89)
    for i, center in enumerate(np.linspace(-0.98, 0.98, cols)):
        origin = rng.uniform(-0.51, 0.51)
        for sign in (-1, 1):
            row = np.arange(rows * 10 + 1) / 10.0
            phase = tau * (row + origin)
            xx = (0.196 + 0.111 * np.sin(phase) - 0.038 * np.sin(2 * phase)) * sign
            xx += 0.024 * np.sin(0.179 * row + 0.4 * i)
            uu = center + (2 / cols) * xx + rand.normal(0, 0.00083, row.shape)
            yy = -19 + row * (end + 19) / rows + 0.44 * np.cos(phase)
            yy += 5.6 * (yy / end) ** 4 * np.cos(uu * 21 + right * 2.9)
            lift = 0.95 - 0.67 * np.cos(phase + 0.39) + 0.15 * np.sin(3 * phase)
            pos = panel(uu, yy, right, lift)
            thickness = 0.97 + 0.065 * np.cos(3 * phase + center)
            thickness *= 1 + rand.normal(0, 0.039, row.shape)
            yarn.add(pos, thickness, rng.choice([0, 1, 1, 1, 2]))
            if center < -0.22:
                continue
            # Fine, irregular raised nap and a few longer visible hairs at the hem.
            for j in range(0, len(row) - 15, 9):
                t = rng.uniform(0.008, 0.029)
                arc = pos[j : j + 12 : 2].copy()
                a = np.linspace(0, pi, len(arc))
                arc[:, 0] += t * np.sin(a) * rng.uniform(-1.91, 1.91)
                arc[:, 2] += np.sin(a) * (0.01 + t)
                fuzz.add(arc, 0.55 + 0.66 * np.sin(a))
    # Bound selvedge follows the last column.
    y = np.linspace(-22, end + 3, 1941)
    yarn.add(
        panel(1 + 0.010 * np.cos(1.41 * y), y, right, 1.16 + 0.7 * np.sin(1.41 * y)),
        1.39,
        2,
    )
    return backing


def braid(right, cord, gold, tassels, fuzz, drop=None):
    def loop(x, y, z):
        return placed(W - x if right else x, y, z)

    offset = -2.46 if right else 4
    mid = 454 if right else 438
    # Two turns around the gathering, each made from three twisted silk cords.
    for k in range(2):
        a = np.linspace(0, tau, 561)
        front = np.cos(a)
        x = offset + 42 * np.sin(a)
        y = mid + 10.2 * front + (k - 0.5) * 16.9 - 6 * np.sin(2 * a + 0.76 * k)
        z = 4.5 + 24.1 * front
        for j in range(3):
            twist = a * 14 + j * tau / 3 + k * 0.4
            cord.add(
                loop(
                    x + 4.02 * np.sin(twist) * np.sin(a),
                    y + 4.02 * np.cos(twist),
                    z + 4.02 * np.sin(twist) * front,
                ),
                1,
                j,
            )
    # Only the hanging end of the cord is free to move.
    if drop is not None:
        cord = drop
    # Small hanging cord and the rings of the tassel cap.
    cx = 11.5 if right else 22.5
    cy = mid + 72.5
    t = np.linspace(0, 1, 110)
    for j in range(3):
        a = t * tau * 3.25 + j * tau / 3
        cord.add(
            loop(
                cx - 5 + 5 * t + 2.96 * np.cos(a), mid + 8 + 60 * t, 33 + 3 * np.sin(a)
            ),
            0.77,
            j,
        )
    a = np.linspace(0, tau, 100)
    for i in range(5):
        radius = 12 + 0.71 * i
        gold.add(
            loop(
                cx + radius * np.cos(a),
                cy + i * 4.8 + 1.99 * np.sin(a),
                34 + radius * np.sin(a),
            ),
            1,
            i % 3,
        )
    # Strands have progressively wider swing towards their loose ends.
    for j in range(77):
        a = 2.4 * j
        length = rng.uniform(84, 106)
        t = np.linspace(0, 1, 92)
        spread = (10 + t * 23.7) * math.sqrt((j + 1) / 77)
        dx = cx + spread * np.cos(a + 0.1 * t) + 12 * t**1.6 + 1.3 * np.sin(17 * t + a)
        dy = cy + 7 + length * t
        dz = 34 + spread * 0.61 * np.sin(a + 0.1 * t) + 1.54 * np.sin(18 * t + a * 0.67)
        for side in (-1, 1):
            q = loop(
                dx + side * 1.28 * np.sin(t * 40), dy, dz + side * 1.28 * np.cos(t * 40)
            )
            tassels.add(q, 1.0 - np.maximum(0, t - 0.92) * 8, rng.randrange(3))
        fuzz.add(
            loop(
                dx + 1.83 * np.sin(t * 27 + a), dy + 3.29, dz + 2.2 * np.cos(t * 41 + a)
            )
        )


def materials():
    velvet = [material("Cranberry", (r, 0.0021, 0.0101)) for r in (0.152, 0.204, 0.291)]
    metal = [
        material("Gold silk", c, 0.68, 0.29)
        for c in [(0.76, 0.36, 0.094), (0.93, 0.56, 0.175), (0.54, 0.233, 0.042)]
    ]
    supporting = material("Velvet ground", (0.062, 0.0011, 0.0041))
    wool = material("Wool", (0.32, 0.053, 0.057), hair=True)
    return velvet, metal, supporting, wool


def lights():
    light("Lamp above", (0.12, 5.6, 1.83), (0, 0, 0), 367, 2.9, (1, 0.675, 0.52))
    light("Firelight", (-0.3, -3.4, 2.31), (0, -2, 0), 48, 1.6, (1, 0.49, 0.21))
    light("Snow light", (0, 0, 0.24), (1.44, 0, 0), 11, 2.6, (0.45, 0.63, 1))
    light("Snow light", (0, 0, 0.24), (-1.44, 0, 0), 11, 2.6, (0.45, 0.63, 1))
    light("Main lamp", (0, 0.26, 3.6), (0, 0, 0), 74, 1.3, (1, 0.725, 0.49))


def render(path, samples, size, cpu):
    setup(samples, size, cpu)
    velvet, metal, supporting, wool = materials()
    yarn = Threads("Wales", velvet, 1.39)
    fuzz = Threads("Loose fibres", [wool], 0.106, 0)
    cord = Threads("Braided tieback", metal, 3.92, 2)
    gold = Threads("Brass rings", metal, 2.83, 2)
    tassels = Threads("Tassels", velvet, 1.68)
    for side in (False, True):
        cloth(side, supporting, yarn, fuzz)
        braid(side, cord, gold, tassels, fuzz)
    lights()
    scene.render.filepath = str(path.absolute())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=128)
    parser.add_argument("--scale", type=int, default=3)
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    render(args.output, args.samples, args.scale, args.cpu)
