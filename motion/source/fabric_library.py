"""Reuse Cycles exposures across a ride by matching the two curtain rigs.

All poses come from the simulated cords and fabric. A small mixture of nearby
exposures accounts for subpixel differences. Isolated poses at a bump, or at
the edge of the available range, get a dedicated Cycles render.
"""

import numpy as np
from scipy.optimize import nnls
from scipy.spatial import cKDTree
from suspension import projected_fabric

RADIUS = 0.50
ERROR = 0.07


def blends(points, library):
    """Return nonnegative weights for close exposures, with no extrapolation."""
    tree = cKDTree(library)
    distances, indices = tree.query(
        points, k=np.arange(1, min(20, len(library)) + 1), p=np.inf
    )
    weights = np.zeros_like(distances)
    error = np.zeros(len(points))
    for i, (ds, near) in enumerate(zip(distances, indices)):
        if ds[0] < 1e-7 or ds[0] > RADIUS:
            weights[i, 0], error[i] = 1, ds[0]
            continue
        count = np.searchsorted(ds, RADIUS, side="right")
        diff = library[near[:count]] - points[i]
        # Estimate travel in pixels. Penalize wide blends to protect the yarn.
        squared = np.sum(diff**2, axis=1)
        a = np.vstack([diff.T, squared * 0.075, np.full(count, 8.0)])
        b = np.zeros(len(a))
        b[-1] = 8
        w, _ = nnls(a, b)
        w[w < 0.004] = 0
        w /= w.sum()
        weights[i, :count] = w
        error[i] = np.max(np.abs(w @ diff))
    return indices, weights, error


def library_for(poses, width, stock=None):
    """Build the first set of exposures, or extend an existing set for a new shot."""
    if stock is None:
        stock = np.zeros((1, 2, 7))
    points = projected_fabric(poses, width)
    previous = projected_fabric(stock, width)
    distances, _ = cKDTree(previous).query(points, p=np.inf)
    selected = []
    # Start from the most distant poses. This depends on motion, not the
    # number of frames spent at rest. Keep actual coordinates for both sides.
    while distances.max() > RADIUS * 0.63:
        i = distances.argmax()
        selected.append(i)
        delta = np.max(abs(points - points[i]), axis=1)
        distances = np.minimum(distances, delta)
    while True:
        library = np.vstack([previous, points[selected]])
        indices, weights, error = blends(points, library)
        if error.max() <= ERROR:
            return np.vstack([stock, poses[selected]]), indices, weights
        # Add one real exposure per failing neighbourhood and try again.
        while error.max() > ERROR:
            i = error.argmax()
            selected.append(i)
            error[np.max(abs(points - points[i]), axis=1) < RADIUS * 0.83] = 0
