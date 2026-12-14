"""Continuous optical exposure while the carriage is in motion."""

from exterior import *


def animate(cam, sc):
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.72
    for i in range(280, 1442):
        t = i / FPS
        lens(cam, t)
        for prop in ("location", "rotation_euler"):
            cam.keyframe_insert(data_path=prop, frame=i)
        if i % 12 == 0:
            for prop in ("focus_distance", "aperture_fstop"):
                cam.data.keyframe_insert(data_path="dof." + prop, frame=i)


def render(blend, start, end, spp, width, directory):
    sc, cam = setup(width, spp, z=True)
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()))
    sc = bpy.context.scene
    cam = sc.camera
    sc.render.resolution_x = width
    sc.render.resolution_y = width * 9 // 16
    sc.cycles.samples = spp
    out = Path(directory)
    out.mkdir(exist_ok=True, parents=True)
    if start == 0:
        lens(cam, 0.0)
        sc.cycles.samples = 112
        sc.render.use_motion_blur = False
        save(out / "0000.exr")
        start = 297
        sc.cycles.samples = spp
    animate(cam, sc)
    for n in range(start, end):
        path = out / f"{n:04d}.exr"
        if path.exists():
            continue
        sc.frame_set(n)
        if n % 120 == 0:
            print(n, list(cam.location), cam.data.dof.focus_distance, flush=True)
        save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("blend")
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    parser.add_argument("-s", type=int, default=24)
    parser.add_argument("-W", type=int, default=1280)
    parser.add_argument("--dir", default="renders")
    a = parser.parse_args()
    render(a.blend, a.start, a.end, a.s, a.W, a.dir)
