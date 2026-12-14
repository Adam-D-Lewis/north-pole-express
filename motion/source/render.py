"""Rebuild the five-second North Pole Express studies locally.

Run with a CUDA-enabled Python 3.12 environment and an EGL OpenGL 4.3 driver.
Use the project root as your working directory. The first step installs Python
packages. The fetch step downloads the pinned ComfyUI checkout, RIFE and Wan
model files (about 38 GB). No custom nodes or UI server are needed.

  python -m pip install -r motion/source/requirements.txt
  python motion/source/render.py --fetch
  python motion/source/render.py A1 B1 C1
  python motion/source/render.py --finish-only B1
  python motion/source/render.py Calf17 Pip17

The cache defaults to ~/.cache/north-pole-express. Set NPE_CACHE to move it.
Finished files go into its masters folder and leave the delivered clips alone.
Isolated motion references stop after decoding and stay in the out folder.
Edit the seed or prompt in shots.json to create a new take. Edits to finish
parameters reuse the take and cost only the last pass. The effects and model
were tested on a 12 GB RTX 3060. Results can vary by driver and device.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("NPE_PROJECT", HERE.parents[1])).expanduser().resolve()
BASE = (
    Path(os.environ.get("NPE_CACHE", Path.home() / ".cache/north-pole-express"))
    .expanduser()
    .resolve()
)
SPECS = json.loads((HERE / "shots.json").read_text())
DEPS = json.loads((HERE / "dependencies.json").read_text())
FFMPEG = BASE / "ffmpeg"
if not FFMPEG.is_file():
    try:
        from imageio_ffmpeg import get_ffmpeg_exe

        FFMPEG = Path(get_ffmpeg_exe()).resolve()
    except (ImportError, RuntimeError):
        FFMPEG = Path(shutil.which("ffmpeg") or BASE / "ffmpeg")


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def get_shot(code):
    shot = SPECS[code]
    if "puppet" in shot:
        frame = BASE / "cached" / f"{code}.png"
    else:
        (frame,) = (ROOT / "mockups").glob(code + "-*.png")
    config = shot["generation"]
    key = (digest(frame) + json.dumps(config, sort_keys=True)).encode()
    label = code + "-" + hashlib.sha256(key).hexdigest()[:16]
    return dict(config, src=code, image=frame, id=label, finish=shot.get("finish"))


def draw_reference(code):
    """Render the articulated puppet on a black field without the carriage."""
    import skia as sk
    from frost_calf import draw
    from pip_coat import beanie, draw_pip

    ref = SPECS[code]["puppet"]
    cfg = SPECS[code]["generation"]
    if ref["name"] == "calf":
        drawing = draw(ref["time"])
    elif ref["name"] == "pip":
        drawing = draw_pip(ref["time"], hat=beanie)
    else:
        raise KeyError(ref["name"])
    x, y, w, h = drawing.box
    image = sk.Image.fromarray(
        drawing.data, colorType=sk.kRGBA_8888_ColorType, alphaType=sk.kPremul_AlphaType
    )
    surface = sk.Surface(cfg["width"], cfg["height"])
    c = surface.getCanvas()
    c.clear(sk.ColorBLACK)
    c.scale(ref["scale"], ref["scale"])
    c.translate(x - ref["left"], y - ref["top"])
    c.drawImageRect(
        image, sk.Rect.MakeWH(w, h), sk.SamplingOptions(sk.CubicResampler.Mitchell())
    )
    frame = BASE / "cached" / f"{code}.png"
    surface.makeImageSnapshot().save(str(frame), sk.kPNG)


def get_file(name, spec):
    dest = BASE / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file():
        if digest(dest) != spec["sha256"]:
            raise ValueError(f"Existing file does not match its checksum. Check {dest}")
        return
    part = dest.with_name(dest.name + ".part")
    offset = part.stat().st_size if part.exists() else 0
    print(f"Fetching {name}, {offset:,} of {spec['bytes']:,} bytes on disk", flush=True)
    if offset < spec["bytes"]:
        headers = {"Range": f"bytes={offset}-"} if offset else {}
        with urlopen(Request(spec["url"], headers=headers), timeout=120) as response:
            append = response.status == 206 and response.headers.get(
                "Content-Range", ""
            ).startswith(f"bytes {offset}-")
            with part.open("ab" if append else "wb") as out:
                shutil.copyfileobj(response, out, 4 * 1024 * 1024)
    if part.stat().st_size != spec["bytes"]:
        raise OSError(f"Incomplete download. Run --fetch again to resume {part}")
    if digest(part) != spec["sha256"]:
        raise ValueError(f"Checksum error. Check and remove {part} before retrying.")
    part.replace(dest)


def fetch():
    engine = BASE / "ComfyUI"
    meta = DEPS["runtime"]
    pin = meta["revision"]
    if not engine.exists():
        tmp = BASE / "ComfyUI.partial"
        subprocess.run(["git", "init", "-q", str(tmp)], check=True)
        subprocess.run(
            ["git", "fetch", "--depth=1", meta["engine"] + ".git", pin],
            cwd=tmp,
            check=True,
        )
        subprocess.run(["git", "checkout", "--detach", pin], cwd=tmp, check=True)
        tmp.rename(engine)
    if (
        subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=engine, text=True
        ).strip()
        != pin
    ):
        raise ValueError(f"ComfyUI revision differs from {pin}. Use a fresh NPE_CACHE.")
    for name, spec in DEPS["files"].items():
        get_file(name, spec)


def run_script(script, *args):
    subprocess.run(
        [sys.executable, "-u", str(HERE / script), *args], cwd=BASE, check=True
    )


def prepare_audio():
    if (BASE / "travel.wav").exists():
        return
    import runpy

    mix = runpy.run_path(str(ROOT / "sound" / "source" / "mix.py"))
    mix["release"](True, BASE)


def render(code, finish_only):
    if "puppet" in SPECS[code]:
        draw_reference(code)
    take = BASE / "out" / get_shot(code)["id"]
    if not take.with_suffix(".mkv").exists():
        if finish_only:
            raise FileNotFoundError(f"Render {code} first to create {take}.mkv")
        # Closing each process keeps just one expert resident at a time.
        if not take.with_name(take.name + "_low.pt").exists():
            run_script("inference.py", "prepare", code)
            if not take.with_name(take.name + "_high.pt").exists():
                run_script("inference.py", "high", code)
            run_script("inference.py", "low", code)
        run_script("inference.py", "decode", code)
    if "finish" in SPECS[code]:
        run_script("finish.py", code)
    else:
        print("Motion reference", take.with_suffix(".mkv"))


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument(
        "--fetch",
        action="store_true",
        help="Download and verify the engine and model files",
    )
    p.add_argument(
        "--finish-only", action="store_true", help="Require an existing lossless take"
    )
    p.add_argument("codes", nargs="*", metavar="SHOT", help=", ".join(SPECS))
    args = p.parse_args()
    for code in args.codes:
        if code not in SPECS:
            p.error(f"Unknown shot {code}. Choose from {', '.join(SPECS)}")
    if not args.fetch and not args.codes:
        p.print_help()
        return
    for name in ("cached", "out", "masters"):
        (BASE / name).mkdir(parents=True, exist_ok=True)
    if args.fetch:
        fetch()
    if args.codes:
        if not FFMPEG.is_file():
            p.error("Install imageio-ffmpeg or put ffmpeg on PATH")
        if not (BASE / "ComfyUI" / "nodes.py").exists():
            p.error("Run with --fetch to prepare the cache")
        if any("finish" in SPECS[code] for code in args.codes):
            prepare_audio()
        for code in args.codes:
            render(code, args.finish_only)
        if any("finish" in SPECS[code] for code in args.codes):
            print("Finished in", BASE / "masters")


if __name__ == "__main__":
    main()
