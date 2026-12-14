"""Render the route looking out from the same seat throughout."""

from country import *
from story import START
import argparse


def lens(cam, t):
    cam.location, cam.rotation_euler = seat(t)
    cam.data.dof.focus_distance = keyed(
        t,
        [
            (0, 10.0),
            (14, 10.0),
            (22, 11.0),
            (27.0, 25.0),
            (33.0, 37.0),
            (40, 62.0),
            (48, 69.0),
            (54, 75.0),
            (60, 74.0),
        ],
    )
    cam.data.dof.aperture_fstop = keyed(
        t, [(0, 0.71), (14, 0.71), (22.0, 0.66), (33.0, 0.37), (40, 0.42), (60, 0.38)]
    )


def run():
    a = argparse.ArgumentParser()
    a.add_argument("times", type=float, nargs="*")
    a.add_argument("-W", "--width", type=int, default=1280)
    a.add_argument("-s", "--samples", type=int, default=24)
    a.add_argument("--out", default="check")
    a.add_argument("--save", default="")
    a.add_argument("--load", default="")
    a.add_argument("--test", action="store_true")
    a.add_argument("--shutter", type=float, default=0)
    opts = a.parse_args()
    ts = time.time()
    sc, cam = setup(opts.width, opts.samples, alpha=True, dof=0.34, focus=14, blur=opts.shutter, z=True)
    if opts.load:
        bpy.ops.wm.open_mainfile(filepath=str(Path(opts.load).resolve()))
        sc = bpy.context.scene
        cam = sc.camera
        sc.render.resolution_x = opts.width
        sc.render.resolution_y = round(opts.width * 9 / 16)
        sc.cycles.samples = opts.samples
    else:
        lighting()
        forest = scenery()
        if not opts.test:
            from town import build

            build(forest)
    print(
        "Built",
        len(bpy.data.objects),
        "objects,",
        sum(len(m.vertices) for m in bpy.data.meshes),
        "vertices in",
        round(time.time() - ts, 2),
        "s",
        flush=True,
    )
    if opts.save:
        sc.render.filepath = "//preview"
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(opts.save).resolve()), compress=False)
    for t in opts.times:
        lens(cam, t)
        save(Path(opts.out) / f"T{t:.2f}.exr")


if __name__ == "__main__":
    run()
