"""Set changes under cover along the ten-minute line."""

from functools import partial

from alignment import Viaduct
from bends import Bend
from coastal import headland, inlet, lake
from countryside import overland, pass_woods
from engine import Locomotive, aboard
from fox import KIT, KIT_DEPTH, WHEN, Fox
from herd import Herd
from miniatures import berry_bush, spruce
from rails import Landscape
from ravine import Approach
from valley import clearing, millstream

SETS = {
    "nervatnet": (lake, Herd),
    "fauske": (overland, None),
    "pass": (pass_woods, None),
    "valnesfjord": (inlet, None),
    "sound": (headland, None),
    "valley": (clearing, Fox),
    "oteraaga": (millstream, None),
}


def scenery(leg, edition="B25"):
    world = Approach(leg) if isinstance(leg, (Bend, Viaduct)) else Landscape(leg)
    design, cast = SETS[leg.name]
    if edition in ("B26", "B27") and cast is Fox:
        clearing(world, depth=KIT_DEPTH)
        cast = partial(Fox, unit=KIT, depth=KIT_DEPTH, leg=leg)
        # A low fir at the lip of the hollow and two berry stems help to
        # judge the size of the ears while leaving their silhouette clear.
        spruce(world, world.stand(WHEN + 0.56, KIT_DEPTH + 2.2), 2.76, 0.96, 254, 0.78)
        for i, (offset, height) in enumerate(((0.39, 0.83), (-0.51, 0.56))):
            berry_bush(
                world, world.stand(WHEN + offset, KIT_DEPTH + 0.81), height, i + 233
            )
    else:
        design(world)
    if isinstance(leg, (Bend, Viaduct)):
        world.crossing()
    world.finish()
    if isinstance(leg, (Bend, Viaduct)):
        aboard(world)
        cast = partial(Locomotive, leg=leg)
    return world, cast
