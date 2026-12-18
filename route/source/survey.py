"""Build the offline route study and the ridges used for the window shots.

Run from the project root with the packages in route/source/requirements.txt.
    python route/source/survey.py --cache /tmp/npe-route

Bane NOR SF, Jernbane – Banenettverk (NLOD 1.0).
Terrain derived from DTM 50 – Historisk © Kartverket (CC BY 4.0).
Polar coastline adapted from Natural Earth 1:50m land (public domain).
The story schedule, silhouettes and simplified map are for art direction.
"""

import argparse
import base64
import json
import re
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import rasterio
import shapefile
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d, map_coordinates
from shapely import get_parts
from shapely.geometry import Polygon, box, shape

ROOT = Path(__file__).resolve().parents[2]
DOWNLOAD = "https://nedlasting.geonorge.no/geonorge/"
GRID = [7304, 7305, 7404, 7405]
SOURCES = {
    "bane": (
        DOWNLOAD
        + "Samferdsel/Banenettverk/GML/Samferdsel_18_Nordland_25833_Banenettverk_GML.zip",
        "4323ead38570c7ca90f2cb7573bb82bcee1b0debe07c7b90fc9ffcd792e424cf",
    ),
    "land": (
        "https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_land.zip",
        "0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162",
    ),
}
for cell, digest in zip(
    GRID,
    [
        "9e063a61f19291d6495c425c0a0ec2ca3992de7c69b85a43ef236664bc934107",
        "08814886b5b1a96f5c69eaef23ae9d27f3f5bde63412aa16665b61f0afc469a7",
        "bc93c3bb63c82793ea52de757d6df1e5bf138064a05ae8b367c6fca2df368438",
        "c32b236bdb22745ad08f739524510350e7917169b354611021a51562ded31a87",
    ],
    strict=True,
):
    SOURCES[str(cell)] = (
        DOWNLOAD + f"Basisdata/DTM50/TIFF/Basisdata_{cell}_Celle_25833_DTM50_TIFF.zip",
        digest,
    )

# Station nodes in the chosen edition. Values are linear references, not
# odometer distances, latitudes or an operating timetable.
START, END = 497.98, 728.75
HERE = 669.98
ANGLE = 1.445  # window_seat.py, radians clockwise from the train's heading
XY_TO_LONLAT = Transformer.from_crs(25833, 4326, always_xy=True)


def download(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, (url, digest) in SOURCES.items():
        path = folder / (name + ".zip")
        if not path.exists():
            with urlopen(url, timeout=90) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Review changed source before replacing {name}")
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected data in {path}")


class Railway:
    def __init__(self, path):
        with ZipFile(path) as z:
            tree = ElementTree.fromstring(z.read(z.namelist()[0]))
        links = {}
        stations = {}
        for feature in tree.findall("{*}featureMember"):
            kind = feature[0].tag.split("}")[-1]
            data = {
                a.tag.split("}")[-1]: a.text for a in feature[0].iter() if not len(a)
            }
            if data.get("banekortnavn") != "NORB":
                continue
            if kind == "Stasjonsnode":
                ref = float(data["sporkilometer"])
                if START <= ref <= END:
                    stations[ref] = data["stasjonsnavn"]
            if kind != "Banelenke" or data.get("banestatus") != "I":
                continue
            a, b = float(data["startposisjon"]), float(data["sluttposisjon"])
            if b <= START or a >= END:
                continue
            # This issue contains pairs of identical features. Never count
            # the same section twice, and reject conflicting geometries.
            pair = data.get("medium", ""), data["posList"]
            if links.setdefault((a, b), pair) != pair:
                raise ValueError(f"Conflicting geometry at {a}")
        self.stations = sorted(stations.items())
        refs, points = [], []
        self.cover = []
        self.raised = []
        for (start, end), (medium, raw) in sorted(links.items()):
            p = np.fromstring(raw, sep=" ").reshape(-1, 2)
            dist = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
            if refs and (
                abs(refs[-1] - start) > 0.001 or np.linalg.norm(points[-1] - p[0]) > 1
            ):
                raise ValueError(f"Disconnected track at {start}")
            refs.extend(start + (end - start) * dist / dist[-1])
            points.extend(p)
            if medium == "L":
                self.raised.append([start, end])
            if medium in ("U", "B"):
                if self.cover and self.cover[-1][1] == start:
                    self.cover[-1][1] = end
                else:
                    self.cover.append([start, end])
        self.refs = np.asarray(refs)
        self.points = np.array(points)

    def location(self, k):
        return np.stack(
            [np.interp(k, self.refs, axis) for axis in self.points.T], axis=-1
        )

    def direction(self, k):
        # Allow for curves by averaging the track direction over 200 metres.
        dx, dy = np.moveaxis(self.location(k + 0.1) - self.location(k - 0.1), -1, 0)
        return np.arctan2(dx, dy)


class Terrain:
    def __init__(self, directory):
        self.grid = np.full((4000, 4000), np.nan, dtype="f4")
        for cell in GRID:
            with (
                ZipFile(directory / f"{cell}.zip") as z,
                rasterio.open(z.open(z.namelist()[0])) as src,
            ):
                if src.crs.to_epsg() != 25833 or src.res != (50, 50):
                    raise ValueError("Expected ETRS89 / UTM 33N with 50 m spacing")
                i = round((7500000 - src.bounds.top) / 50)
                j = round((src.bounds.left - 400000) / 50)
                patch = src.read(1, masked=True).filled(np.nan)
            # At cell edges one file can have a no-data border where its
            # neighbour has a height. Never erase that neighbour's samples.
            target = self.grid[
                max(0, i) : min(i + len(patch), 4000),
                max(0, j) : min(j + patch.shape[1], 4000),
            ]
            valid = patch[max(0, -i) : 4000 - i, max(0, -j) : 4000 - j]
            np.copyto(target, valid, where=np.isfinite(valid))

    def sample(self, points):
        p = points.reshape(-1, 2)
        ij = [(7500000 - p[:, 1]) / 50 - 0.5, (p[:, 0] - 400000) / 50 - 0.5]
        return map_coordinates(self.grid, ij, order=1, cval=np.nan).reshape(
            points.shape[:-1]
        )


def nervatnet(track, terrain, reference=HERE, *, margin=0, panorama=False):
    """Trace silhouettes in five depth ranges from the right window.

    Sample the actual slopes before simplifying. A fixed bearing is held
    through the miniature scene. The renderer adds thickness, snow and yarn.
    """
    origin = track.location(reference)
    bearing = track.direction(reference) + ANGLE
    forward = np.array([np.sin(bearing), np.cos(bearing)])
    right = np.array([forward[1], -forward[0]])
    x = np.arange(-450 - margin, 1801 + margin, 5)
    lens = 1280 * 0.801
    if panorama:
        # B26 looks through more than a right angle on the first curve.
        # Sample equal increments of azimuth, including behind the original
        # picture plane, and let each layer wrap around the same rail point.
        x = np.arange(-1140 - margin, 3281 + margin, 5)
        angle = bearing + (x - 640) / lens
        rays = np.column_stack((np.sin(angle), np.cos(angle)))
    else:
        rays = forward + ((x[:, None] - 640) / lens) * right
    layers = []
    for low, high in [
        (11500, 25000),
        (7900, 11500),
        (4700, 7900),
        (2850, 4700),
        (1480, 2850),
    ]:
        d = np.arange(low, high, 50)
        pts = origin + rays[None, :, :] * d[:, None, None]
        z = terrain.sample(pts)
        projected = (z - 13.8) * lens / d[:, None]
        crown = np.nanmax(projected, axis=0)
        depth = d[np.nanargmax(projected, axis=0)]
        visible = (x >= 0) & (x <= 1280)
        layers.append(
            {
                "distance": int(np.median(depth[visible])),
                "range": [low, high],
                "crest": gaussian_filter1d(crown, 1.75).round(2).tolist(),
            }
        )
    return {
        "source": "Bane NOR SF Banenettverk (NLOD 1.0) and DTM 50 © Kartverket (CC BY 4.0), sampled and smoothed. See the route study for credits.",
        "reference": reference,
        "origin": origin.round(2).tolist(),
        "grid_bearing": round(float(np.rad2deg(bearing)), 3),
        "samples": [int(x[0]), int(x[-1]), 5],
        "layers": layers,
    }


def chainage(second):
    # Film seconds measured from the head of B25, 00:56:30 in the long cut.
    clock = [(90, 670.164), (150, 674.23), (375, 685.5), (600, 704.0)]
    return float(np.interp(second, *zip(*clock)).round(4))


def nordland(track, terrain):
    """Six sight lines after B24. Extend both sides for a turning camera."""
    profiles = {}
    for name, second in [
        ("fauske", 180),
        ("pass", 290),
        ("valnesfjord", 375),
        ("sound", 412),
        ("valley", 470),
        ("oteraaga", 571),
    ]:
        k = chainage(second)
        profiles[name] = dict(at=second, **nervatnet(track, terrain, k, margin=820))
    return profiles


def crossing(track, terrain):
    """B27 looks across the whole sound, then rejoins the line by the fox."""
    return {
        "sound": dict(
            at=429, **nervatnet(track, terrain, chainage(429), panorama=True)
        ),
        "valley": dict(at=490, **nervatnet(track, terrain, chainage(490), margin=820)),
    }


def bodo(track, terrain):
    """Keep the real station and approach tangent as the origin of the sea bend."""
    return nervatnet(track, terrain, END, panorama=True, margin=400)


def first_visit(track, terrain):
    """Hold the right-hand view at Pip's first tap for the glass performance."""
    # The first moving section of railClock in night.js, from 00:14 to 04:55.
    at = START + (512.65 - START) * (47 - 14) / (295 - 14)
    return nervatnet(track, terrain, round(at, 3))


def railway_data(track, terrain):
    """Locate the rail line every 50 m of chainage, preserving both termini."""
    k = np.r_[np.arange(0, round((END - START) * 1000), 50) / 1000 + START, END]
    pos = track.location(k)
    ground = terrain.sample(pos)
    if not np.isfinite(ground).all():
        raise ValueError("Incomplete DTM coverage of the railway")
    # Retain the actual ground under bridges. Mask heights where the grid
    # samples the hill above a roof or tunnel instead of the track vicinity.
    covered = np.zeros(len(k), bool)
    for a, b in track.cover:
        covered |= (a <= k) & (k <= b)
    ground[covered] = np.nan
    nodes = []
    for (x, y), h in zip(pos, ground, strict=True):
        nodes.append([round(x), round(y), None if np.isnan(h) else round(h)])
    summit = np.nanargmax(ground)
    lon, lat = XY_TO_LONLAT.transform(*pos[-1])
    overview = np.unique(np.r_[np.arange(0, len(k), 10), len(k) - 1])
    longs, lats = XY_TO_LONLAT.transform(*pos[overview].T)
    return {
        "start": START,
        "end": END,
        "step": 0.05,
        "points": nodes,
        "covered": track.cover,
        "raised": track.raised,
        "stations": track.stations,
        "angle": ANGLE,
        "peak": round(k[summit], 3),
        "bodo": [round(lon, 6), round(lat, 6)],
        "overview": np.column_stack((k[overview], longs, lats)).round(5).tolist(),
    }


def relief(terrain):
    """One 8-bit sample per 200 m. Keep unknown cells separate from sea level."""
    z = terrain.grid[::4, ::4]
    b = np.where(np.isfinite(z), np.clip(np.rint(z / 8), 0, 254), 255).astype("u1")
    return {
        "w": b.shape[1],
        "h": b.shape[0],
        "west": 400025,
        "north": 7499975,
        "step": 200,
        "unit": 8,
        "cells": base64.b64encode(b.tobytes()).decode("ascii"),
    }


def polar_land(path):
    """Small polar overview, azimuthal equidistant about 90°N, in kilometres."""
    # Simplify in the projection. Clipping to a small lat/lon rectangle first
    # would create spurious straight coastlines south of Bodø and off Greenland.
    clip = box(-120, 37, 150, 88)
    bounds = box(-3080, -500, 2570, 3600)
    rings = []
    with shapefile.Reader(str(path)) as sf:
        for feature in sf.iterShapes():
            if not clip.intersects(box(*feature.bbox)):
                continue
            fragment = shape(feature.__geo_interface__).intersection(clip)
            for polygon in get_parts(fragment):
                if polygon.geom_type != "Polygon" or polygon.area < 0.0009:
                    continue
                lon, lat = np.array(polygon.segmentize(0.6).exterior.xy)
                az = np.radians(lon - 15)
                distance = (90 - lat) * 111.195
                xy = np.column_stack((np.sin(az), np.cos(az))) * distance[:, None]
                region = Polygon(xy).buffer(0).intersection(bounds)
                for piece in get_parts(region):
                    if piece.geom_type == "Polygon" and piece.area > 4:
                        simple = piece.simplify(1.1)
                        rings.append(
                            np.asarray(simple.exterior.coords).round(1).tolist()
                        )
    return rings


def schedule():
    """The guide is the only source of chapter and performance times."""
    text = (ROOT / "North Pole Express.md").read_text()

    def seconds(value):
        h, m, s = (list(map(int, value.split(":"))) + [0])[:3]
        return h * 3600 + m * 60 + s

    def rows(title):
        section = text.split(title + "\n", 1)[1].split("\n#", 1)[0]
        return re.findall(
            r"^\| (\d[\d:–]+) \| ([^|]+) \| ([^|]+) \|$", section, re.MULTILINE
        )

    chapters = [
        [seconds(t), place, action] for t, place, action in rows("## The night run")
    ]
    visits = []
    for t, place, action in rows("### Pip’s five visits"):
        a, b = t.split("–")
        visits.append([seconds(a), seconds(b), place, action])
    if len(chapters) != 8 or len(visits) != 5:
        raise ValueError("Check the chapter and Pip tables in the production guide")
    return {"chapters": chapters, "visits": visits}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    download(args.cache)
    track = Railway(args.cache / "bane.zip")
    terrain = Terrain(args.cache)
    profile = nervatnet(track, terrain)
    survey = dict(
        **schedule(),
        rail=railway_data(track, terrain),
        coast=polar_land(args.cache / "land.zip"),
        relief=relief(terrain),
    )
    text = "// Generated by route/source/survey.py. Geographic credits and licences in index.html.\n"
    text += (
        "const SURVEY = "
        + json.dumps(survey, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
    (ROOT / "route/survey.js").write_text(text)
    (ROOT / "motion/source/sets/nervatnet.json").write_text(
        json.dumps(profile, ensure_ascii=False, allow_nan=False) + "\n"
    )
    profiles = nordland(track, terrain)
    (ROOT / "motion/source/sets/nordland.json").write_text(
        json.dumps(profiles, ensure_ascii=False, allow_nan=False) + "\n"
    )
    sweep = nervatnet(track, terrain, profiles["fauske"]["reference"], panorama=True)
    (ROOT / "motion/source/sets/horseshoe.json").write_text(
        json.dumps(sweep, ensure_ascii=False, allow_nan=False) + "\n"
    )
    (ROOT / "motion/source/sets/crossing.json").write_text(
        json.dumps(crossing(track, terrain), ensure_ascii=False, allow_nan=False) + "\n"
    )
    (ROOT / "motion/source/sets/bodo.json").write_text(
        json.dumps(bodo(track, terrain), ensure_ascii=False, allow_nan=False) + "\n"
    )
    (ROOT / "motion/source/sets/rana.json").write_text(
        json.dumps(first_visit(track, terrain), ensure_ascii=False, allow_nan=False)
        + "\n"
    )
    print(
        f"{len(survey['rail']['points'])} railway samples, {len(survey['coast'])} coast polygons, "
        f"{len(profile['layers'])} ridges. Peak ground near km {survey['rail']['peak']:.2f}."
    )


if __name__ == "__main__":
    main()
