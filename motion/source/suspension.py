"""The response of a carriage, a seated passenger and two wool curtains.

Times belong to the complete trip past the quay. The audio mix supplies wheel
impacts and the quiet secondary contacts of the brass. No render chunk or
camera sample starts an oscillation. Distances are metres unless noted.
"""

from math import tau

import numpy as np
from scipy.linalg import eigh
from scipy.signal import bilinear, butter, lfilter, sosfiltfilt

RATE = 480  # Ten integration steps per picture and a 48 kHz audio divisor.
G = 9.81
FOCAL = 1920 * 0.801


def mode(force, hz, damping):
    """A damped spring driven by acceleration, sampled at a fixed rate."""
    w = tau * hz
    b, a = bilinear([1.0], [1.0, 2.0 * damping * w, w * w], fs=RATE)
    return lfilter(b, a, force, axis=0)


def pendulum(drive, right):
    """Cord and fringe angles in two planes. Coupled, small-angle dynamics.

    The brass cap sits at the foot of the cord. The hanging yarn has mass
    along its entire length and a little bending stiffness at the binding.
    Solve the two normal modes so the loose ends can follow the heavier cap.
    """
    a, b = 0.074, 0.098
    c = 0.48 * b
    yarn = 0.47 if right else 0.53
    m = np.array([[a * a, yarn * a * c], [yarn * a * c, yarn * b * b / 3]])
    k = np.diag([G * a, G * yarn * c]) + 0.021 * np.array([[1.0, -1.0], [-1.0, 1.0]])
    values, vectors = eigh(k, m)
    angles = np.zeros((len(drive), 2, 2))
    lever = np.array([a, yarn * c])
    for i, w2 in enumerate(values):
        shape = vectors[:, i]
        gain = lever @ shape
        damping = (0.216 if right else 0.183) if not i else 0.29
        deflection = mode(drive, np.sqrt(w2) / tau, damping)
        angles += gain * shape[None, :, None] * deflection[:, None, :]
    return angles


def fabric(drive, right):
    """Return cord and fringe angles, hem travel in mm and pleat twist."""
    # The hems and cords feel the same impulse. The longer panel on the
    # right has more inertia. The twists are weakly driven by air and roll.
    axis = -0.17 if right else 0.11
    a, b = drive.T
    local = np.column_stack([a + axis * b, 0.44 * b - axis * a])
    cord, tail = np.moveaxis(pendulum(local, right), 1, 0)
    reach = 0.505 if right else 0.395
    w = np.sqrt(1.5 * G / reach)
    hem = mode(local, w / tau, 0.375 if right else 0.415)
    hem *= 318 if right else 340
    twist = mode(local[:, 1] + 0.36 * local[:, 0], 1.39, 0.27) * 1.9
    return np.column_stack([cord, tail, hem, twist])


def catch(times, joints):
    """Hinge angle. The flap lifts and meets its stop on each recorded tap."""
    angle = np.zeros_like(times, dtype=float)
    for joint in joints:
        start = joint.at
        for end, lift in zip(joint.latch, (0.144, 0.066, 0.029)):
            q = np.clip((times - start) / (end - start), 0.0, 1.0)
            # Ballistic arcs. The abrupt change of velocity is at the stop.
            angle += 4 * q * (1 - q) * lift
            start = end
    return angle


def responses(sound, joints, *, traction=None):
    """Build one continuous ride from the uncompressed stereo recording."""
    if sound.ndim != 2 or sound.shape[1] != 2 or len(sound) % 48000:
        raise ValueError("Expected whole seconds of 48 kHz stereo")
    t = np.arange(len(sound) // 100) / RATE

    def filtered(x, lo, hi):
        sos = butter(2, [lo, hi], btype="bandpass", fs=RATE, output="sos")
        y = sosfiltfilt(sos, x)
        return y / max(1e-6, np.std(y))

    # A band of rolling noise under the rail clacks excites the suspension.
    # Smooth out individual wheel pairs. A passenger feels their grouping.
    y = sound.mean(axis=1)
    energy = np.sqrt(np.mean(y.reshape(-1, 100) ** 2, axis=1))
    rough = filtered(energy, 0.63, 2.1)
    roll = filtered(energy, 0.28, 0.92)

    def bell(center, width):
        return np.exp(-(((t - center) / width) ** 2))

    # Short sections with a little hunting, interspersed with quiet running.
    sway = np.full_like(t, 0.12)
    stretches = [
        (3.1, 1.76),
        (9.18, 1.82),
        (13.28, 0.91),
        (16.34, 1.37),
        (20.71, 1.35),
        (27.3, 2.18),
        (32.2, 0.99),
        (39.8, 2.18),
        (47.7, 1.21),
        (54.61, 1.72),
    ]
    if len(t) > 60 * RATE:
        stretches.extend([(61.7, 1.8), (69.2, 1.1), (76.4, 2.1), (83.7, 1.46)])
    if len(t) > 90 * RATE:
        # Irregular runs of lateral travel with longer rests on smooth track.
        # Never restart the envelope or the pendulum at a scenery boundary.
        rng = np.random.default_rng(912178)
        start = 92.5
        while start < t[-1]:
            stretches.append((start, rng.uniform(1.1, 2.8)))
            start += rng.uniform(5.4, 12.9)
    for x, w in stretches:
        sway += 0.8 * bell(x, w)
    along = sway * (0.060 * roll + 0.025 * rough)
    across = sway * (0.11 * roll + 0.03 * rough)
    vertical = (0.33 + 0.67 * sway) * (0.11 * rough + 0.057 * roll)
    if traction is not None:
        # At the platform, start the springs only when the coupling draws
        # tight. The fringe trails the accelerating carriage down the line.
        moving, pull, lift = traction(t)
        along = moving * along + pull
        across *= moving
        vertical = moving * vertical + lift
    for joint in joints:
        time = joint.at
        strength = (joint.strength / 0.038) ** 2
        side = np.sign(joint.pan)
        # Small, finite impulses with a softer return. All the components
        # respond to the same wheel event, with different restoring forces.
        along += (
            side
            * strength
            * (1.22 * bell(time + 0.034, 0.035) - 0.343 * bell(time + 0.206, 0.102))
        )
        across += (
            side
            * strength
            * (0.73 * bell(time + 0.057, 0.06) - 0.53 * bell(time + 0.24, 0.114))
        )
        vertical += strength * (
            1.39 * bell(time + 0.015, 0.028) - 0.79 * bell(time + 0.091, 0.054)
        )

    # A sprung body and a seated observer have different rise and settling
    # times. The view through the pane changes with height and roll, while
    # the near sill also shows the very small displacement of the observer.
    bounce = mode(vertical, 1.24, 0.326)
    lean = mode(across, 0.96, 0.38)
    relative = mode(-vertical, 1.95, 0.47)
    height = 0.65 * bounce + 0.24 * relative
    pitch = 0.064 * lean + 0.026 * bounce
    roll_angle = 0.018 * mode(along, 0.917, 0.40)
    head = 0.27 * relative
    cabin_roll = 0.021 * mode(along, 1.5, 0.435)
    eye = np.column_stack([height, pitch, roll_angle, head, cabin_roll])
    drive = np.column_stack([along, across])
    return t, eye, np.stack([fabric(drive, i) for i in (False, True)], axis=1)


def rolling_ride(eyes, odometer, fps):
    """B26. Longitudinal undulations under the existing wheel impacts.

    Drive two different springs from the same lengths of track. First the
    carriage follows the rails, then the rider settles into the cushion.
    Keep the lateral acceleration driving both hanging fringes unchanged.
    """
    from scipy.interpolate import CubicSpline

    if RATE % fps:
        raise ValueError("Use an integral number of spring steps per frame")
    # Run in before the first frame so we are already on the move at the lake.
    t = np.arange(-5 * RATE, len(eyes) * (RATE // fps)) / RATE
    s = odometer(np.maximum(0, t)) + np.minimum(t, 0) * odometer(0, 1)
    rng = np.random.default_rng(53310)
    # A short test and the full film must consume the same noise tracks.
    end = odometer(odometer.x[-1])

    def variation(period):
        knots = np.arange(-64, end + 2 * period, period)
        return np.tanh(CubicSpline(knots, rng.standard_normal(len(knots)))(s))

    # The main rhythm is about a second at line speed. Irregular spacing,
    # the longer dips and the slower roll all have different phases.
    pitch = 6.31 + 0.53 * variation(21) + 0.28 * variation(7.2)
    phase = tau * np.cumsum(np.diff(s, prepend=s[0]) / pitch)
    envelope = 1 + 0.24 * variation(28) + 0.14 * variation(9.4)
    rail = 0.0052 * envelope * np.sin(phase)
    rail += 0.0026 * np.cos(0.34 * s + variation(19))
    rail += 0.0012 * variation(2.8) + 0.00086 * np.sin(1.36 * s + variation(8))
    body = mode(rail, 1.16, 0.382) * (tau * 1.16) ** 2
    acceleration = np.gradient(np.gradient(body)) * RATE**2
    cushion = mode(-acceleration, 1.54, 0.426)
    lean = 0.0011 * variation(4.3) + 0.00043 * np.cos(phase * 0.79)
    # The sill has a large relative excursion. The horizon stays much
    # steadier, and a nearby post and the far mountains separate in height.
    motion = np.column_stack(
        (body + cushion, body * 0.081, lean * 0.46, cushion, -lean * 0.89)
    )
    return eyes + motion[5 * RATE :: RATE // fps]


def projected_fabric(fabric_motion, width):
    """Estimate travel of the cap, fringe tip and hem in frame pixels."""
    a, b, c, d, x, z, twist = np.moveaxis(fabric_motion, -1, 0)
    measures = np.stack(
        [a * 76, b * 76, 76 * a + 109 * c, 76 * b + 109 * d, x, z, twist * 94], axis=-1
    )
    return measures.reshape(len(a), -1) * (width / 1672)


def poses_and_keys(fabric_motion, width):
    """Sample in screen space, keeping one pose per exposure near a bump.

    Between slow poses only the coverage of a fraction of a pixel changes.
    Limit both that distance and the interpolation error of the controller.
    """
    measures = projected_fabric(fabric_motion, width)
    keys = [0]
    while keys[-1] + 1 < len(measures):
        i = keys[-1]
        for k in range(min(i + 10, len(measures) - 1), i, -1):
            if k == i + 1:
                break
            line = measures[i : k + 1]
            if np.ptp(line, axis=0).max() > 0.47:
                continue
            linear = np.linspace(line[0], line[-1], len(line))
            if np.max(np.abs(line - linear)) < 0.036:
                break
        keys.append(k)
    return fabric_motion[keys], np.asarray(keys)
