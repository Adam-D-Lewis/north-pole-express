"""B33. Render the original station and jointed conductor in Blender Cycles.

Run by all_aboard.py with the same bpy interpreter as the curtain rig. The
camera file is sampled from the actual carriage at 48 Hz in the main process.
"""

import argparse
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pilot/source"))

import bpy
from atelier import Geo, net, save, setup
from conductor import pose_rig, warm
from country import ground, lighting, smooth
from platform_set import depot
from scipy.ndimage import gaussian_filter
from woods import Forest, snowfield


def powder():
    """A small piece of the original ground cloth, draped over the platform."""
    x = np.linspace(-49, 14, 421)
    y = np.linspace(0, 22, 165)
    xx, yy = np.meshgrid(x, y)
    zz = ground(-xx, yy)
    rng = np.random.default_rng(3201)
    noise = rng.standard_normal(xx.shape)
    zz += 0.034 * (0.91 * gaussian_filter(noise, 0.78) + 0.096 * noise)
    # Tuck the edge behind the first bank of village snow.
    zz -= smooth(33, 47, -xx + 0.43 * np.sin(yy)) * (0.27 + smooth(9, 21, yy) * 1.5)
    zz -= 0.43 * smooth(19, 22, yy)
    g = Geo()
    g.add(
        np.stack((xx, yy, zz), axis=-1).reshape(-1, 3).tolist(),
        net(len(x), len(y), False),
        snowfield(),
    )
    g.mesh("Powder on the platform")


def conductor(sc, cam, args, frames):
    """Keep the lamp, hand, boots and nod on the platform call's clock."""
    warm()
    cam.location = (0, 0, 1.75)
    pose = pose_rig()
    root = bpy.data.objects["Porter"]
    # The root carries every part of the puppet through the exposure.
    # Keep the hand and face articulation crisp against the passing lantern.
    marks = []
    for n in range(frames[0] - 1, frames[-1] + 2):
        breath, light, voice = pose(n / sc.render.fps)
        marks.append([n, *breath, *light, voice])
        root.keyframe_insert(data_path="location", frame=n)
        root.keyframe_insert(data_path="rotation_euler", frame=n)
    np.save(args.output / "marks.npy", marks)
    for n in frames:
        file = args.output / f"{n:04}.exr"
        if file.exists():
            continue
        sc.frame_set(n)
        pose(n / sc.render.fps)
        save(file)


def platform(sc, cam, args, frames):
    lighting()
    powder()
    vents = []
    depot(Forest(), vents)
    np.save(args.output / "chimney.npy", [(*p, s) for p, s in vents])
    poses = np.load(args.camera)
    cam.rotation_mode = "QUATERNION"
    from mathutils import Matrix

    for n, pose in enumerate(poses):
        cam.location = pose[:3, 3]
        cam.rotation_quaternion = Matrix(pose[:3, :3].tolist()).to_quaternion()
        cam.keyframe_insert(data_path="location", frame=n)
        cam.keyframe_insert(data_path="rotation_quaternion", frame=n)
    # Keep the sample count from setup even for the held platform. Changing
    # it after frame zero changes the Cycles noise pattern on a resumed run.
    for n in frames:
        file = args.output / f"{n:04}.exr"
        if file.exists():
            continue
        sc.frame_set(n)
        save(file)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--camera", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--width", type=int, required=True)
    p.add_argument("--samples", type=int, required=True)
    p.add_argument("--cpu", action="store_true")
    p.add_argument("frames", type=int, nargs="+")
    args = p.parse_args()
    if args.cpu:
        os.environ["RENDER_DEVICE"] = "CPU"
    args.output.mkdir(parents=True, exist_ok=True)
    sc, cam = setup(
        args.width,
        args.samples,
        alpha=True,
        dof=0.69 if args.camera else 0,
        focus=12,
        blur=0.5,
    )
    sc.render.fps = 48
    sc.frame_end = max(args.frames) + 2
    cam.data.lens = 36 * 0.801
    cam.data.shift_y = (0.417 - 0.5) * 9 / 16
    if args.camera:
        platform(sc, cam, args, args.frames)
    else:
        conductor(sc, cam, args, args.frames)


if __name__ == "__main__":
    main()
