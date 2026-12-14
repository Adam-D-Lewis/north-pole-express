"""Compare shutter time and frame rate over seconds 27–32 of the 720p pilot.

Run with the Python environment from make.py. Pass the pilot work directory
and a separate scratch folder. Reuse that scratch folder to resume a render.
The input work directory contains cache/land.blend, cache/EBGaramond.ttf,
the two JSON files for the lights and smoke, and the carriage EXRs in check/.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

FPS = 48
START = 27 * FPS
STOP = 32 * FPS
PILOT = Path(__file__).resolve().parents[1] / "North Pole Express - Mo i Rana.mp4"


def exterior():
    import bpy
    from runway import lens, save, setup

    setup(1280, 24, z=True)
    bpy.ops.wm.open_mainfile(filepath=str(Path("cache/land.blend").resolve()))
    scene = bpy.context.scene
    cam = scene.camera
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.cycles.samples = 24
    scene.render.fps = FPS
    scene.frame_end = STOP + 4
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5
    for f in range(START - 4, STOP + 5):
        lens(cam, f / FPS)
        for prop in ("location", "rotation_euler"):
            cam.keyframe_insert(data_path=prop, frame=f)
        if f % 24 == 0 or f in (START - 4, STOP + 4):
            for prop in ("focus_distance", "aperture_fstop"):
                cam.data.keyframe_insert(data_path="dof." + prop, frame=f)
    for f in range(START, STOP):
        out = Path(f"renders/{f:04d}.exr")
        if not out.is_file():
            scene.frame_set(f)
            save(out)


def composite(first):
    import finish

    # This short section lies entirely between the conductor and Pip.
    finish.FPS = FPS
    finish.batch(range(first, first + 12))


def pack(ffmpeg, target):
    # Pass 2 uses even exposures from pass 3. Each 24 fps image is held twice.
    labels = [
        "Original    ·    24 fps    ·    30 ms",
        "Short exposure    ·    24 fps    ·    10.4 ms",
        "Short exposure    ·    48 fps    ·    10.4 ms",
    ]
    titles = ",".join(
        f"drawtext=fontfile=cache/EBGaramond.ttf:text='{i + 1}     {label}':"
        "fontcolor=0xFFE6BC:fontsize=26:x=105:y=694-ascent:shadowx=1:shadowy=2:"
        f"shadowcolor=black@0.89:enable='between(n,{i * 240},{i * 240 + 239})'"
        for i, label in enumerate(labels)
    )
    graph = f"""
[0:v]trim=end_frame=120,setpts=PTS-STARTPTS,fps=48,setsar=1,format=yuv420p,settb=1/48,setpts=N[a];
[1:v]trim=end_frame=240,setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+lanczos,
format=yuv420p,setsar=1,settb=1/48,setpts=N,split=2[short][c];
[short]select='not(mod(n,2))',fps=48:start_time=0:round=near,settb=1/48,setpts=N[b];
[a][b][c]concat=n=3:v=1:a=0,settb=1/48,setpts=N,{titles}[v];
[0:a:0]atrim=end_sample=240000,asetpts=N/SR/TB,afade=t=in:ss=0:ns=1680,afade=t=out:ss=237120:ns=2880,
aloop=loop=2:size=240000,atrim=end_sample=720000,asetpts=N/SR/TB[amb]
"""
    temp = target.with_suffix(".partial.mp4")
    subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-nostdin",
            "-v",
            "warning",
            "-y",
            "-ss",
            "27",
            "-t",
            "5",
            "-i",
            PILOT,
            "-framerate",
            "48",
            "-start_number",
            str(START),
            "-i",
            "frames/%04d.png",
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-map",
            "[amb]",
            *[
                "-fps_mode",
                "cfr",
                "-r",
                "48",
                "-c:v",
                "libx264",
                "-g",
                "240",
                "-keyint_min",
                "240",
                "-sc_threshold",
                "0",
                "-crf",
                "13",
            ],
            *[
                "-preset",
                "medium",
                "-profile:v",
                "high",
                "-color_range",
                "tv",
                "-colorspace",
                "bt709",
                "-color_trc",
                "bt709",
                "-color_primaries",
                "bt709",
            ],
            *["-c:a", "aac", "-ar", "48000", "-b:a", "224k", "-map_metadata", "-1"],
            "-metadata",
            "title=North Pole Express — Village motion comparison",
            "-metadata",
            "comment=Train recording by Ural-66 (CC0). Three passes over the same five seconds.",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    temp.replace(target)


def main():
    from concurrent.futures import ProcessPoolExecutor

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("--engine", default=sys.executable)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    source = args.work.resolve()
    dest = args.scratch.resolve()
    if dest == source:
        parser.error("Use a separate scratch directory to keep the pilot intact.")
    dest.mkdir(exist_ok=True, parents=True)
    os.chdir(dest)
    os.environ.update(NPE_WIDTH="1280", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    for name in ("check", "cache"):
        path = Path(name)
        if not path.exists():
            path.symlink_to(source / name, target_is_directory=True)
        if path.resolve() != (source / name).resolve():
            raise ValueError(f"Scratch directory refers to another pilot ({name}).")
    for name in ("frames", "renders"):
        Path(name).mkdir(exist_ok=True)
    output = dest / "Village-motion-comparison.mp4"
    if output.exists():
        raise FileExistsError(output)
    if not all(Path(f"frames/{f:04d}.png").is_file() for f in range(START, STOP)):
        subprocess.run([args.engine, Path(__file__).resolve(), "--exterior"], check=True)
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(composite, range(START, STOP, 12)))
    pack(args.ffmpeg, output)
    print(output)


if __name__ == "__main__":
    if sys.argv[1:] == ["--exterior"]:
        exterior()
    else:
        main()
