"""Align the close Cycles models with the miniature railway and the glass."""

import subprocess
from hashlib import sha256

import numpy as np
from cabin import camera
from departure import PILOT, PLATFORM, START, distance
from miniatures import site
from onward import LibraryCabin
from window_seat import FPS, ROOT, SOURCE, SPEED, VX, VZ

ENGINE = SOURCE / "booking_hall.py"
YARD = ROOT / "pilot/source"
PUPPET = range(40, 485)
MOVING = range(int(START * FPS) + 1, FPS * 32)
SCALE = 1.13
EYE = np.array((2.31, -2.08, 2.27))
# Columns of the camera basis in station coordinates. The railway runs
# along the platform, just over seven degrees from the horizontal in plan.
BASIS = np.array([[VX / SPEED, 0, -VZ / SPEED], [VZ / SPEED, 0, VX / SPEED], [0, 1, 0]])


def location(xyz):
    """Transform a point in the station workshop to B32's world metres."""
    return site(PLATFORM, 0) + (np.asarray(xyz) - EYE) @ BASIS * SCALE


def cameras(eyes):
    """Camera-to-world transforms, including the adjacent shutter samples."""
    times = np.arange(MOVING.stop + 1) / FPS
    if len(eyes) < len(times):
        raise ValueError("Include a camera sample beyond the last platform exposure")
    poses = np.empty((len(times), 3, 4))
    for i, (pitch, roll) in enumerate(eyes[: len(times), 1:3]):
        axes = BASIS @ camera(0, pitch, roll)[:3, :3].T
        poses[i, :, :3] = axes * (1, 1, -1)
    poses[:, :, 3] = EYE
    poses[:, 0, 3] -= distance(times) / SCALE
    poses[:, 2, 3] += eyes[: len(times), 0] / SCALE
    return poses


def exposure_folder(args, cache, poses=None):
    """Reframing the station leaves the conductor's exposures available."""
    actor = poses is None
    kind = "conductor" if actor else "station"
    h = sha256(str((kind, args.width, args.samples, args.cpu)).encode())
    paths = [ENGINE, PILOT, YARD / "atelier.py"]
    if actor:
        paths.append(YARD / "conductor.py")
    else:
        h.update(poses.tobytes())
        paths.extend(
            YARD / f"{name}.py"
            for name in ("country", "woods", "town", "village", "platform_set")
        )
    for path in paths:
        h.update(path.read_bytes())
    return cache / f"{kind}-{h.hexdigest()[:20]}"


def exposures(args, cache, poses=None, *, frames=None):
    """Cache whole ungraded exposures independently of the river."""
    actor = poses is None
    folder = exposure_folder(args, cache, poses)
    folder.mkdir(exist_ok=True, parents=True)
    if frames is None:
        frames = PUPPET if actor else [0, *MOVING]
    info = folder / ("marks.npy" if actor else "chimney.npy")
    if info.exists() and all((folder / f"{n:04}.exr").exists() for n in frames):
        return folder
    if not args.engine:
        raise ValueError("Use --engine for the Python executable with bpy 5.2.5")
    cmd = [
        args.engine,
        str(ENGINE),
        "--output",
        str(folder),
        "--width",
        str(args.width),
        "--samples",
        str(args.samples),
    ]
    if args.cpu:
        cmd.append("--cpu")
    if not actor:
        table = folder / "poses.npy"
        np.save(table, poses)
        cmd.extend(["--camera", str(table)])
    subprocess.run([*cmd, *map(str, frames)], check=True)
    return folder


def stack(world, hall):
    """Let the station chimney use the village wind and the same shutter."""
    for x, y, z, width in np.load(hall / "chimney.npy"):
        world.smoke.append((*location((x, y, z)), width * SCALE, 4.76))


def projection(point):
    """Position in the still camera used for the conductor's poses."""
    x, y, z = point
    k = 1280 * 0.801 / y
    return 640 + k * x, 720 * 0.417 - k * (z - 1.75)


def load_exposure(tex, folder, number):
    import OpenEXR

    path = folder / f"{number:04}.exr"
    with OpenEXR.File(str(path)) as source:
        image = source.channels()["RGBA"].pixels
        if image.shape != (tex.height, tex.width, 4):
            raise ValueError(f"Unexpected station exposure dimensions at {path}")
        tex.write(np.ascontiguousarray(image, dtype="f2"))
    tex.build_mipmaps()


class WindowSeat(LibraryCabin):
    """The two independent, lit close models sit outside the cabin glass."""

    def install(self, ctx, view):
        from journey import texture

        super().install(ctx, view)
        self.loaded.clear()
        self.held = None
        self.marks = {int(row[0]): row[1:] for row in np.load(self.actor / "marks.npy")}
        size = tuple(map(int, view["size"].value))
        self.hall_light = texture(ctx, size)
        self.coat = texture(ctx, size)
        view["hall"].value = 16
        view["puppet"].value = 17
        view["tangent"].value = (VX / SPEED, VZ / SPEED)

    def expose(self, ride, n):
        super().expose(ride, n)
        p = ride.view
        t = n / FPS
        p["marks"].value = (-10000, -10000, 0, 0)
        p["station"].value = (
            t,
            EYE[0] - float(distance(t)) / SCALE,
            EYE[1],
            EYE[2] + self.eyes[n, 0] / SCALE,
        )
        if n >= MOVING.stop:
            return
        key = n if n in MOVING else 0
        if self.held != key:
            load_exposure(self.hall_light, self.hall, key)
            self.held = key
        self.hall_light.use(16)
        if n in PUPPET:
            load_exposure(self.coat, self.actor, n)
            self.coat.use(17)
            row = self.marks[n]
            p["marks"].value = (*projection(row[3:6]), *projection(row[:3]))
