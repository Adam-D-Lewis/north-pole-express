"""Export the actual B27 model track for the two moving diagrams.

Run python route/source/model.py from the root in the motion environment.
No terrain downloads, video decoding or GPU needed.
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "motion/source"))

from alignment import BRIDGES, CURVES, LINE, TUNNELS, when
from bends import BOGIES, SEAT, SHEDS
from engine import STACK
from rails import ODOMETER
from window_seat import ANGLE, FPS


def view(leg, first, last, glimpse, bore, landmark):
    layout = BRIDGES[leg.name]
    origin = leg.grid(leg.anchor)
    clock = np.arange(first, last + 0.25, 0.25)
    s = ODOMETER(clock) - leg.start
    margin = 150
    start = int(np.floor(s[0])) - margin
    end = int(np.ceil(s[-1] + leg.offsets[0])) + margin
    station = np.arange(start, end + 1)
    track = leg.grid(leg.line(leg.start + station)) - origin
    extent = track[margin:-margin]
    marker = leg.approach().site(*landmark)[[0, 2]]
    enter, leave = TUNNELS[bore]
    rejoin = next(section for section in LINE if section.first == leg.end)
    # Complete the off-camera coaches back to the viewer's seat.
    spacing = leg.offsets[-2] - leg.offsets[-1]
    offsets = np.r_[leg.offsets, np.arange(leg.offsets[-1] - spacing, -1, -spacing)]
    trucks = np.pad(BOGIES, (0, len(offsets) - len(BOGIES)), mode="edge")
    return {
        "first": first,
        "last": last,
        "heading": round(float(layout.incoming - np.degrees(ANGLE)), 6),
        "radius": layout.radius,
        "angle": layout.degrees,
        "target": round(float(np.degrees(rejoin.bearing - ANGLE)), 3),
        "trucks": np.column_stack((offsets, trucks)).tolist(),
        "bounds": [
            extent.min(axis=0).round(2).tolist(),
            extent.max(axis=0).round(2).tolist(),
        ],
        "landmark": (leg.grid(marker) - origin).round(3).tolist(),
        "deck": leg.span,
        "shelters": [] if bore != 2 else (SHEDS - leg.start).round(3).tolist(),
        "bore": (ODOMETER([enter, leave]) - leg.start).round(3).tolist(),
        "turn": [
            round(when(layout.first), 3),
            round(when(layout.last), 3),
        ],
        "cues": [
            glimpse,
            round(when(leg.mouth - leg.offsets[0] - STACK), 3),
            round(when(leg.start + leg.span[0]), 3),
            enter,
            rejoin.at,
        ],
        "distance": s.round(4).tolist(),
        "start": start,
        "points": track.round(3).tolist(),
    }


def export():
    # Use the same anchor rays as barn() in countryside and beacon() in coastal.
    data = {
        "fps": FPS,
        "angle": ANGLE,
        "seat": SEAT,
        "trestle": view(CURVES[0], 208, 291, 221, 2, (210.4, 74)),
        "viaduct": view(CURVES[1], 417, 491, 430, 5, (421, 101.21)),
    }
    return (
        "// Sampled from the B27 miniature. Rebuild with route/source/model.py.\n"
        "const MODEL_TRACK = " + json.dumps(data, separators=(",", ":")) + ";\n"
    )


if __name__ == "__main__":
    (ROOT / "route/alignment.js").write_text(export())
