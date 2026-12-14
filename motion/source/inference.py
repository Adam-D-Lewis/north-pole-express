"""Local inference only. Cache each stage so the GPU never has to hold two experts at once."""

import gc
import hashlib
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

from render import BASE, FFMPEG, get_shot

# The host parses its flags on import. Take our arguments first.
stage, code = sys.argv[1:]
sys.argv = [
    "inference.py",
    "--disable-dynamic-vram",
    "--offline",
    "--disable-comfy-compiler",
    "--use-pytorch-cross-attention",
    "--disable-async-offload",
    "--reserve-vram",
    os.getenv("RESERVE", "1.4"),
    "--bf16-vae",
    "--disable-pinned-memory",
    "--bf16-unet",
]
sys.path.insert(0, str(BASE / "ComfyUI"))
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTORCH_ALLOC_CONF"] = "expandable_segments:True"
logging.basicConfig(
    format="%(asctime)s %(message)s", datefmt="%H:%M:%S", level=logging.INFO
)
import comfy.options

comfy.options.enable_args_parsing()
import numpy as np
import torch

torch.set_num_threads(10)
import comfy.model_management as mm
import comfy.utils
import folder_paths
import nodes
from comfy_extras.nodes_model_advanced import ModelSamplingSD3
from comfy_extras.nodes_wan import WanImageToVideo
from PIL import Image

for component in ("diffusion_models", "text_encoders", "vae", "loras"):
    folder_paths.add_model_folder_path(component, str(BASE / "models"))


def say(*s):
    print(
        time.strftime("%H:%M:%S"),
        *s,
        f"VRAM {torch.cuda.memory_allocated() / 1e9:.1f}/{torch.cuda.max_memory_allocated() / 1e9:.1f} GB",
        flush=True,
    )


def release():
    mm.unload_all_models()
    gc.collect()
    torch.cuda.empty_cache()
    mm.soft_empty_cache()
    say("released")


def loadvae():
    return nodes.VAELoader().load_vae("wan_2.1_vae.safetensors")[0]


def key(prompt):
    return (
        BASE
        / "cached"
        / ("t5_" + hashlib.sha256(prompt.encode()).hexdigest()[:16] + ".pt")
    )


def cpath(s):
    return BASE / "cached" / ("i2v_" + s["id"] + ".pt")


def save(x, name):
    name = Path(name)
    tf = name.with_suffix(".part")
    torch.save(x, tf)
    tf.replace(name)


def encode_text(prompt):
    path = key(prompt)
    if path.exists():
        return
    clip = nodes.CLIPLoader().load_clip(
        "umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan"
    )[0]
    say("Encoding", prompt[:70])
    out = clip.encode_from_tokens_scheduled(clip.tokenize(prompt))
    if any(not t.isfinite().all() for t, _ in out):
        raise ValueError("Invalid text features")
    save(out, path)
    del clip
    release()


def source(s):
    frame = s["image"]
    # Input rasterization only, before the motion model's own temporal encoder.
    with Image.open(frame) as f:
        return torch.from_numpy(np.array(f.convert("RGB")))[None].float() / 255.0


def encode_frame(s):
    dst = cpath(s)
    if dst.exists():
        return
    vae = loadvae()
    # Extract the visual conditioning once. The text embedding is added at sampling.
    empty = [[torch.zeros((1, 1, 4096)), {}]]
    cond, _, latent = WanImageToVideo.execute(
        empty,
        empty,
        vae,
        s["width"],
        s["height"],
        s["length"],
        1,
        start_image=source(s),
    )
    data = cond[0][1]
    if not torch.isfinite(data["concat_latent_image"]).all():
        raise ValueError("Invalid image features")
    save((data, latent), dst)
    say("VAE encoding ok", data["concat_latent_image"].shape)


def model(stage, weight):
    name = f"wan2.2_i2v_{stage}_noise_14B_fp8_scaled.safetensors"
    say("Loading", name)
    m = nodes.UNETLoader().load_unet(name, "default")[0]
    if weight != 0:
        m = nodes.LoraLoaderModelOnly().load_lora_model_only(
            m, f"wan2.2_i2v_lightx2v_4steps_lora_v1_{stage}_noise.safetensors", weight
        )[0]
    return m


def latent(s, st):
    return BASE / "out" / (s["id"] + "_" + st + ".pt")


def read_cache(name):
    return torch.load(name, map_location="cpu", weights_only=True)


def sample(s, stage):
    """Two steps with each expert. Retain the noise at the handoff."""
    dest = latent(s, stage)
    if dest.exists():
        return
    high = stage == "high"
    net = model(stage, 1.0)
    net = ModelSamplingSD3().patch(net, 5.0)[0]
    data, start = read_cache(cpath(s))
    if not high:
        start = read_cache(latent(s, "high"))
    condition = [[t, {**meta, **data}] for t, meta in read_cache(key(s["prompt"]))]
    noise = "enable" if high else "disable"
    # CFG is 1.0, so no negative prompt is evaluated.
    result = nodes.KSamplerAdvanced().sample(
        net,
        noise,
        s["seed"],
        4,
        1.0,
        "euler",
        "simple",
        condition,
        condition,
        start,
        0 if high else 2,
        2 if high else 4,
        noise,
    )[0]["samples"]
    if not torch.isfinite(result).all():
        raise ValueError(f"Invalid {stage} result")
    save({"samples": result.cpu()}, dest)
    say("Saved", s["id"], stage)


def decode(s):
    base = BASE / "out" / s["id"]
    if base.with_suffix(".mkv").exists():
        return
    vae = loadvae()
    say("Decoding", s["id"])
    lat = read_cache(latent(s, "low"))
    images = vae.decode(lat["samples"])[0]
    assert images.shape[0] == s["length"] and torch.isfinite(images).all()
    say("Decoded", images.shape, "mean", images.mean().item())
    with subprocess.Popen(
        [
            str(FFMPEG),
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-framerate",
            "16",
            "-s",
            str(s["width"]) + "x" + str(s["height"]),
            "-pix_fmt",
            "rgb48le",
            "-i",
            "-",
            "-pix_fmt",
            "gbrp10le",
            "-c:v",
            "ffv1",
            "-level",
            "3",
            "-threads",
            "6",
            "-slicecrc",
            "1",
            str(base.with_suffix(".tmp.mkv")),
        ],
        stdin=subprocess.PIPE,
    ) as f:
        for im in images:
            f.stdin.write(
                np.ascontiguousarray(
                    im.clamp(0, 1).mul(65535).round().numpy().astype("<u2")
                ).tobytes()
            )
        f.stdin.close()
        if f.wait():
            raise RuntimeError("Could not encode the lossless render")
    base.with_suffix(".tmp.mkv").rename(base.with_suffix(".mkv"))
    del images
    say("Saved", s["id"])


if __name__ == "__main__":
    shot = get_shot(code)
    with torch.inference_mode():
        if stage == "prepare":
            encode_text(shot["prompt"])
            encode_frame(shot)
        elif stage in ("high", "low"):
            sample(shot, stage)
        elif stage == "decode":
            decode(shot)
        else:
            raise KeyError(stage)
