"""Cycles exposures for the short film. Run in the B33 Blender environment."""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pilot/source"))

import bpy
from atelier import save, setup
from mathutils import Matrix


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("yard", "cast", "elves", "ticket"))
    p.add_argument("--camera", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--samples", type=int, default=96)
    p.add_argument(
        "--fresh",
        action="store_true",
        help="Rebuild the Cycles scene between exposures",
    )
    p.add_argument("--close", action="store_true")
    p.add_argument("--range", type=int, nargs=2, metavar=("FIRST", "END"))
    p.add_argument("frames", type=int, nargs="*")
    args = p.parse_intermixed_args()
    folder = args.output
    folder.mkdir(parents=True, exist_ok=True)
    frames = range(*args.range) if args.range else sorted(set(args.frames))
    sc, cam = setup(
        args.width,
        args.samples,
        alpha=True,
        dof=0.54 if args.part == "yard" else 0,
        focus=11,
        blur=0.302 if args.part == "elves" else 0.5,
    )
    sc.render.fps = 48
    if args.fresh:
        sc.render.use_persistent_data = False
    sc.frame_end = max(frames) + 3
    cam.data.lens = 36 * 0.801
    cam.data.shift_y = (0.417 - 0.5) * 9 / 16
    cam.rotation_mode = "QUATERNION"
    poses = np.load(args.camera)
    for n, pose in enumerate(poses):
        cam.location = pose[:, 3]
        cam.rotation_quaternion = Matrix(pose[:, :3].tolist()).to_quaternion()
        cam.keyframe_insert(data_path="location", frame=n)
        cam.keyframe_insert(data_path="rotation_quaternion", frame=n)
    if args.part == "ticket":
        from fare import souvenir

        cam.animation_data_clear()
        cam.rotation_mode = "XYZ"
        sc.render.film_transparent = False
        sc.render.use_motion_blur = False
        animate = souvenir(cam)
    elif args.part == "yard":
        from polar_yard import build

        np.save(folder / "chimneys.npy", build(args.close))
        animate = None
    elif args.part == "cast":
        from welcome import make_cast

        animate = make_cast()
    else:
        from parcel_post import helpers

        animate = helpers()
    for n in frames:
        file = folder / f"{n:04}.exr"
        if file.exists():
            continue
        sc.frame_set(n)
        if animate is not None:
            animate(n / sc.render.fps)
        save(file)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    main()
