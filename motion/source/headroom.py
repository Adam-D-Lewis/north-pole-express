"""B26. Extend the top of the B21 knit for the high point of each sway.

The yarn in the original model runs above the camera gate. Render it once
with the same lamp positions, pixel scale and seed. Only the lower curtain
moves, so no further Cycles poses are needed for this strip.
"""

import argparse
from pathlib import Path

import bpy
import drapery as d
from curtain_rig import Rig


def render(output, cpu):
    if output.exists():
        raise FileExistsError(output)
    d.setup(128, 3, cpu)
    materials = d.materials()
    for right in (False, True):
        Rig(right, materials)
    d.lights()
    scene = d.scene
    scene.camera.location.y = 0.16
    crop = scene.render
    crop.use_border = crop.use_crop_to_border = True
    # Re-render four rows inside the original frame for a feathered join.
    crop.border_min_y = (d.H - 20) / d.H
    crop.filepath = str(output.absolute())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()
    render(args.output, args.cpu)
