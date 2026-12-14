"""B22. Animate the B21 yarn, binding, brass caps and loose strands in Cycles.

Run with the Blender Python environment. The motion table comes from
suspension.py in the motion environment. Only the fabric below the tie moves.
"""

import argparse
from pathlib import Path
from time import monotonic

import bpy
import drapery as d
import numpy as np
from mathutils import Matrix, Vector

CROP = 400


def rotate_at(xyz, a, b):
    pivot = Matrix.Translation(xyz)
    return (
        pivot
        @ Matrix.Rotation(a, 4, "Z")
        @ Matrix.Rotation(-b, 4, "X")
        @ pivot.inverted()
    )


class Rig:
    def __init__(self, right, materials):
        velvet, metal, ground, wool = materials
        threads = d.Threads
        yarn = threads("Wales", velvet, 1.39)
        loose = threads("Loose fibres", [wool], 0.106, 0)
        band = threads("Fixed tieback", metal, 3.92, 2)
        cord = threads("Hanging cord", metal, 3.92, 2)
        gold = threads("Brass rings", metal, 2.83, 2)
        tassel = threads("Fringe", velvet, 1.68)
        hairs = threads("Tassel fibres", [wool], 0.106, 0)
        cloth = d.cloth(right, ground, yarn, loose)
        d.braid(right, band, gold, tassel, hairs, drop=cord)
        self.top = (cord.obj, gold.obj)
        self.bottom = (tassel.obj, hairs.obj)
        self.mid = 454 if right else 438
        self.end = 981 if right else 853
        cx = 11.5 if right else 22.5

        def anchor(x, y, z):
            return Vector(d.placed(d.W - x if right else x, self.mid + y, z))

        self.knot = anchor(cx - 5, 8, 33)
        self.hinge = anchor(cx, 83, 34)
        # One cage carries all of the pleats, knitted loops and loose hairs.
        # The tie is stationary under the braid. The panel flexes below it.
        cage = bpy.data.lattices.new("Fabric")
        cage.points_u, cage.points_v, cage.points_w = 4, 26, 3
        cage.interpolation_type_v = "KEY_CATMULL_ROM"
        self.frame = frame = bpy.data.objects.new("Hem", cage)
        d.scene.collection.objects.link(frame)
        self.side = 1 if right else -1
        frame.location = (self.side * 1.6, 0, 0)
        frame.scale = (0.917, 0.419, 0.45)
        self.points = []
        for p in cage.points:
            x, y, z = np.array(p.co_deform) * np.array(frame.scale)
            t = max(
                0.0, (d.H / 2 - 100 * y - self.mid - 22) / (self.end - self.mid - 22)
            )
            # First bending mode, with a little more freedom on the inner edge.
            f = t * t * (1.5 - 0.5 * t) * (1 - 0.135 * x * self.side)
            self.points.append((p, p.co_deform.copy(), f, x, z))
        for ob in (cloth, yarn.obj, loose.obj):
            modifier = ob.modifiers.new("Panel below the tie", "LATTICE")
            modifier.object = frame

    def pose(self, angles):
        a, b, c, e, dx, dz, twist = angles
        first = rotate_at(self.knot, a, b)
        # The tassel is a second, shorter link. Its top stays in the cap.
        lower = first @ rotate_at(self.hinge, c - a, e - b)
        for ob in self.top:
            ob.matrix_world = first
        for ob in self.bottom:
            ob.matrix_world = lower
        for p, rest, f, x, z in self.points:
            # Keep the length of the side seam as the wool arcs out.
            lift = 0.5 * (dx * dx + dz * dz) / (self.end - self.mid)
            shift = (dx * 0.01 + twist * z, lift * 0.01 * f, dz * 0.01 - twist * x)
            p.co_deform = rest + Vector(
                tuple(v * f / s for v, s in zip(shift, self.frame.scale))
            )
        self.frame.data.update_tag()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motion", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--scale", type=int, default=2)
    parser.add_argument("--cpu", action="store_true")
    options = parser.parse_args()
    folder = options.output
    folder.mkdir(exist_ok=True, parents=True)
    poses = np.load(options.motion, allow_pickle=False)
    if poses.ndim != 3 or poses.shape[1:] != (2, 7) or not np.isfinite(poses).all():
        raise ValueError("Expected one set of seven controls per curtain and frame")
    d.setup(options.samples, options.scale, options.cpu)
    materials = d.materials()
    rigs = [Rig(side, materials) for side in (False, True)]
    d.lights()
    render = d.scene.render
    render.use_persistent_data = True
    render.use_border = render.use_crop_to_border = True
    render.border_max_y = (d.H - CROP) / d.H
    render.image_settings.compression = 10
    d.scene.cycles.use_animated_seed = False
    start = monotonic()
    for i, pose in enumerate(poses):
        file = folder / f"{i:05}.png"
        if file.exists():
            continue
        for rig, row in zip(rigs, pose):
            rig.pose(row)
        tmp = file.with_suffix(".part.png")
        render.filepath = str(tmp.absolute())
        bpy.ops.render.render(write_still=True)
        tmp.replace(file)
        if i < 5 or i % 24 == 23:
            print(
                i + 1, "of", len(poses), "at", round(monotonic() - start, 2), flush=True
            )


if __name__ == "__main__":
    main()
