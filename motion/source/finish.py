"""Combine the sampled motion with time- and aperture-sampled 3D effects."""

import argparse
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
from render import BASE, FFMPEG, get_shot

sys.path[:0] = [str(BASE / "ComfyUI"), str(BASE / "inter/vfi_models/rife")]
import av
from rife_arch import IFNet

torch.set_num_threads(6)
from bank import Grove, Pass
from firs import Firs
from weather import Snow


def readrender(filename):
    with av.open(filename) as src:
        v = src.streams.video[0]
        v.cctx.thread_type = "AUTO"
        frames = [f.to_ndarray(format="rgb48le") for f in src.decode(video=0)]
        return torch.from_numpy(np.stack(frames)).permute(0, 3, 1, 2).float() / 65535


def savevideo(frames, filename, fps, crf=14):
    n, _c, h, w = frames.shape
    dest = Path(filename)
    flags = [
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-profile:v",
        "high",
        "-crf",
        str(crf),
        "-g",
        str(round(fps)),
        "-movflags",
        "+faststart",
        "-threads",
        "10",
    ]
    temp = dest.with_suffix(".temp" + dest.suffix)
    cmd = [
        str(FFMPEG),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-framerate",
        str(fps),
        "-s",
        str(w) + "x" + str(h),
        "-pix_fmt",
        "rgb48le",
        "-i",
        "-",
        "-an",
        *flags,
        str(temp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff:
        for t in frames:
            b = (
                t.cpu()
                .clamp(0, 1)
                .mul(65535)
                .round()
                .numpy()
                .astype("<u2")
                .transpose(1, 2, 0)
            )
            ff.stdin.write(np.ascontiguousarray(b).tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError(cmd)
    temp.replace(dest)
    with av.open(str(dest)) as check:
        v = check.streams.video[0]
        v.cctx.thread_type = "AUTO"
        stamps = [f.time for f in check.decode(video=0)]
        print(
            f"{dest}: {v.cctx.width}x{v.cctx.height}, {len(stamps)} frames @ {v.average_rate}, {check.duration / av.time_base:.3f}s, {dest.stat().st_size / 1e6:.2f} MB"
        )
        assert (
            abs(check.duration / av.time_base - len(frames) / fps) < 0.003
            and len(stamps) == n
            and all(abs(stamps[i] - i / fps) < 0.001 for i in range(n))
        )


def loadmodel():
    model = IFNet(arch_ver="4.26")
    model.load_state_dict(
        {
            k: v
            for k, v in torch.load(
                BASE / "models/rife426.pth", map_location="cpu", weights_only=True
            ).items()
            if not k.startswith(("teacher.", "caltime."))
        }
    )
    model.eval().cuda()
    return model


def retime(video, model, fps=32, start=0.0, finish=80.0):
    # End is exclusive. Use optical flow for fractional times between the rendered frames.
    frames = (
        torch.arange(int(fps * 5), dtype=torch.float32) * (finish - start) / (5 * fps)
        + start
    )
    return interpolate(video, model, frames)


def interpolate(video, model, frames):
    """Sample arbitrary source frame numbers with the B1 RIFE model."""
    if frames.min() < 0 or frames.max() > len(video) - 1:
        raise ValueError("Interpolation falls outside the source take")
    out = torch.empty((len(frames), *video.shape[1:]), dtype=torch.float32)
    i = frames.floor().long()
    frac = frames - i
    direct = frac == 0
    out[direct] = video[i[direct]]
    for batch in (~direct).nonzero().flatten().split(1):
        if batch.numel() == 0:
            continue
        k = i[batch]
        m = model(
            video[k].cuda(),
            video[k + 1].cuda(),
            frac[batch].to(device="cuda").view(-1, 1, 1, 1),
            [16, 8, 4, 2, 1],
            fastmode=True,
            ensemble=False,
        )
        out[batch] = m.clamp(0, 1).cpu()
    return out


cv2.setNumThreads(6)


def cropmatte(w, h, shot):
    x, y = np.meshgrid(np.arange(w) * 1672 / w, np.arange(h) * 941 / h)
    left = np.interp(
        y,
        [0, 300, 413, 498, 584, 640, 744, 841, 941],
        [76, 74, 77, 79, 86, 95, 113, 138, 183],
    )
    if shot[0] == "C":
        left -= np.interp(y, [0, 400, 660, 800, 941], [4, 9, 9, 22, 18])

    # The moving scenery lies behind the frost on the lip of the exterior sill.
    def ease(a, b, t):
        u = ((t - a) / (b - a)).clip(0.0, 1.0)
        return u * u * (3.0 - 2.0 * u)

    edge = np.minimum.reduce([x - left, 1627 - x, y - 10, 854 - y])
    dl = 112.0 - np.hypot(np.minimum(x - left - 112.0, 0.0), np.minimum(740.0 - y, 0.0))
    dr = 119.0 - np.hypot(np.maximum(x - 1507.0, 0.0), np.maximum(y - 730.0, 0.0))
    edge = np.minimum.reduce([edge, dl, dr])
    interior = ease(1.0, 17.0, edge)
    interior *= 1.0 - ease(830, 852, y)
    interior *= ease(1576, 1430, x) if shot[1] == "1" else 1.0
    return interior.astype("f4")


def behind_elf(frame, mask):
    # At this depth Pip and the sill must occlude the near bank. The warm wool and
    # dark boots sit against a cold, bright bank. Matte only that corner of the film.
    h, w = frame.shape[:2]
    x0 = round(0.795 * w)
    y0 = round(0.565 * h)
    area = frame[y0:, x0:, :]
    r, g, b = area[..., 0], area[..., 1], area[..., 2]
    matte = np.maximum((np.maximum(r, g) - b - 0.014) * 19.0, (0.415 - b) * 24.0).clip(
        0.0, 1.0
    )
    matte[:, :15] *= np.linspace(0, 1, 15, dtype="f4")
    matte = cv2.dilate(matte, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    matte = cv2.GaussianBlur(matte, (7, 7), 1.14)
    mm = mask.copy()
    mm[y0:, x0:] *= 1.0 - matte
    return mm


def behind_frost(frame, mask):
    # The icy ferns on the two lower corners catch the amber light in the carriage.
    # Let their bright, warm veins occlude the train-side fir, even as the car sways.
    h, w = mask.shape
    mm = mask.copy()
    y0 = round(0.663 * h)
    for a, b in ((0, round(0.16 * w)), (round(0.86 * w), w)):
        rgb = frame[y0:, a:b]
        r, b0 = rgb[..., 0], rgb[..., 2]
        amber = ((r - b0 + 0.041) * 9.0).clip(0.0, 1.0)
        ice = amber * ((r - 0.35) * 5.6).clip(0.0, 1.0)
        ice = cv2.GaussianBlur(ice, (3, 3), 0.53)
        distance = np.minimum(np.arange(a, b), w - 1 - np.arange(a, b))[None, :] / w
        reach = np.interp(
            np.arange(y0, h) / h,
            [0.663, 0.72, 0.84, 0.88, 0.9],
            [0.046, 0.059, 0.095, 0.123, 0.130],
        )[:, None]
        mm[y0:, a:b] *= 1.0 - ice * ((reach - distance) / 0.011).clip(0.0, 1.0)
    return mm


def over(dst, layer, mask=1.0, strength=1.0):
    alpha = layer[..., 3]
    if not np.any(alpha > 0.001):
        return
    # The shader renderer supplies premultiplied colour.
    frac = mask * strength
    a = alpha * frac
    dst *= 1.0 - a[:, :, None]
    dst += (
        layer[:, :, :3] * np.expand_dims(frac, -1)
        if isinstance(frac, np.ndarray)
        else layer[:, :, :3] * frac
    )


def effects(seq, args, shot):
    n, _, h, w = seq.shape
    grove = None
    if args.branch:
        tree = (Grove if shot[1] == "1" else Firs)(
            shot,
            seed=args.seed,
            train=args.speed,
            direction=args.direction,
            angle=args.angle,
        )
        grove = Pass(tree, w, h)
    snow = (
        Snow(
            w,
            h,
            shot,
            train=args.direction * args.speed,
            density=args.snow,
            amt=args.flakes,
            angle=1.571 - args.angle,
            existing=(grove.c if grove else None),
        )
        if args.snow > 0
        else None
    )
    mask = cropmatte(w, h, shot)
    for i in range(n):
        t = i / args.fps
        ar = seq[i].permute(1, 2, 0).numpy()
        if grove:
            layer = grove.image(
                t, count=args.samples, expose=args.expose, dof=args.dof
            ).astype("f4")
            over(
                ar,
                layer,
                (behind_elf(ar, mask) if shot[1] == "1" else behind_frost(ar, mask)),
                args.branch,
            )
        if snow:
            over(ar, snow.render(t).astype("f4"))
        if i % 40 == 0:
            print("Effects frame", i, "of", n)
    if snow:
        snow.close()


def mux(file, clip, shot):
    title = (
        "North Pole Express | "
        + {
            "A": "Painted Storybook",
            "B": "Handcrafted Miniature",
            "C": "Cinematic Winter",
        }[shot[0]]
        + " | "
        + ("River Bend" if shot[1] == "1" else "Moonlit Fjord")
    )
    command = [
        str(FFMPEG),
        "-v",
        "error",
        "-y",
        "-i",
        str(file),
        "-ss",
        "9" if shot[1] == "1" else "30.5",
        "-i",
        str(BASE / "travel.wav"),
        "-t",
        "5",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-af",
        "afade=t=in:d=0.14,afade=t=out:st=4.7:d=0.3",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-metadata",
        "title=" + title,
        "-metadata",
        "comment=Quiet train wheels from Ural-66, Wikimedia Commons, CC0. Edited and mixed for North Pole Express.",
        "-movflags",
        "+faststart",
        str(clip),
    ]
    subprocess.run(command, check=True)


def main():
    code = sys.argv[1]
    recipe = get_shot(code)
    shot = recipe["src"]
    dest = BASE / "masters" / (code + ".mp4")
    args = argparse.Namespace(
        src=str(BASE / "out" / (recipe["id"] + ".mkv")), **recipe["finish"]
    )
    torch.cuda.set_per_process_memory_fraction(0.28)
    t0 = time.monotonic()
    with torch.inference_mode():
        frames = readrender(args.src)
        print(args.src, "source", frames.shape)
        if 16 % args.fps == 0 and args.start == 0 and args.end == 80:
            seq = frames[: 80 : 16 // args.fps].contiguous()
        else:
            model = loadmodel()
            seq = retime(frames, model, args.fps, args.start, args.end)
            print(
                "Inbetweens",
                round(time.monotonic() - t0, 2),
                "s. Peak GPU",
                round(torch.cuda.max_memory_allocated() / 2**30, 2),
                "GiB",
            )
            del model
        del frames
        torch.cuda.empty_cache()
        seq = seq.permute(0, 2, 3, 1).contiguous().permute(0, 3, 1, 2)
        if args.branch or args.snow:
            effects(seq, args, shot)
        tmp = dest.with_suffix(".silent.mp4")
        savevideo(seq, tmp, args.fps, args.crf)
        pending = dest.with_suffix(".partial.mp4")
        mux(tmp, pending, shot)
        pending.replace(dest)
        tmp.unlink()
    print("Finished", dest, round(time.monotonic() - t0, 2), "s")


if __name__ == "__main__":
    main()
