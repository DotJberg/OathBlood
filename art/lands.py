"""The lands: what their ground is, what grows there and how their people build."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from types import SimpleNamespace
from kit import *
import earth, plants, walls, homes, big, clutter, breach, land_humans, land_orcs, land_dwarves, land_wood_elves, land_gnawers, land_hive, land_tidefolk, land_ryole, land_saurians, land_mountain_elves, land_water_elves, land_ryole_beasts, land_undead, land_giants, land_vampires, land_sporelings, land_avians, land_clockmakers

JOINS = {"wall": (walls.WALK, 0.42 + walls.SIDE), "low-wall": (walls.LOW, 0.20), "hedge": (walls.HIGH, 0.25), "bridge": (0, 0)}


def set_of(name, build): return {f"{name}-{n}": (lambda n=n: build(n)) for n in range(16)}


def joins(land, name):
    kind, _, n = name.rpartition("-")
    if name.startswith("trench") and name not in clutter.ENDS: return 10, 0, 0
    return (int(n), *JOINS[kind]) if kind in JOINS and n.isdigit() else None


LANDS = {"": SimpleNamespace(grass=earth.GRASS, grounds={"plain": earth.plain, "road": earth.road, "water": earth.water, "marsh": earth.marsh, "hill": earth.highland, "ford": earth.ford, "forest": earth.forest_floor}, things={"forest": plants.forest, "forest-2": plants.forest_2, "forest-3": plants.forest_3, **set_of("wall", walls.wall), **set_of("low-wall", walls.low_wall), **set_of("hedge", walls.hedge),
    **homes.HOUSES, **big.BIG, **breach.THINGS,
    "rubble": clutter.rubble, "stumps": clutter.stumps, "shrine": clutter.shrine, "base": clutter.base, "keep": clutter.keep, **{f"bridge-{n}": lambda n=n: clutter.bridge(n) for n in clutter.BRIDGES},
    **{f"detail-{i + 1}": f for i, f in enumerate((clutter.flowers, clutter.puddle, clutter.bare_earth, clutter.pebbles, clutter.fallen_branch, clutter.dry_grass, clutter.ruts, clutter.old_bones))},
    "rocks": clutter.rocks_group, "rocks-2": clutter.standing_stones, "rocks-3": clutter.broken_pillar, "crates": clutter.cart, "crates-2": clutter.crates, "crates-3": clutter.sacks, "crates-4": clutter.handcart, "crates-5": clutter.timber_stack, "crates-6": clutter.tuns, "low-wall-0-2": walls.low_wall_bend, "low-wall-0-3": walls.low_wall_gap, "powder": clutter.powder, "powder-2": lambda: clutter.powder(2), "powder-3": lambda: clutter.powder(3),
    **{f"spores-{n}": lambda n=n: clutter.spore_bed(n) for n in range(1, 5)}, "crops": clutter.wheat, "crops-front": lambda: clutter.wheat(True), "crops-cut": clutter.stubble, "trench": clutter.trench, "trench-front": lambda: clutter.trench(True)}),
    "humans": SimpleNamespace(grass=(0x55742f, 0x658437, 0x769044), grounds=land_humans.GROUNDS, things=land_humans.THINGS),
    "orcs": SimpleNamespace(grass=land_orcs.DRY, grounds=land_orcs.GROUNDS, things=land_orcs.THINGS),
    "dwarves": SimpleNamespace(grass=land_dwarves.THIN, grounds=land_dwarves.GROUNDS, things=land_dwarves.THINGS),
    "wood-elves": SimpleNamespace(grass=land_wood_elves.MOSSY_, grounds=land_wood_elves.GROUNDS, things=land_wood_elves.THINGS),
    "gnawers": SimpleNamespace(grass=land_gnawers.WEEDS, grounds=land_gnawers.GROUNDS, things=land_gnawers.THINGS),
    "hive": SimpleNamespace(grass=land_hive.SEDGE, grounds=land_hive.GROUNDS, things=land_hive.THINGS),
    "tidefolk": SimpleNamespace(grass=land_tidefolk.MARRAM, grounds=land_tidefolk.GROUNDS, things=land_tidefolk.THINGS),
    "ryole": SimpleNamespace(grass=land_ryole.STEPPE, grounds=land_ryole.GROUNDS, things=land_ryole.THINGS),
    "saurians": SimpleNamespace(grass=land_saurians.JUNGLE, grounds=land_saurians.GROUNDS, things=land_saurians.THINGS),
    "mountain-elves": SimpleNamespace(grass=land_mountain_elves.ALPINE, grounds=land_mountain_elves.GROUNDS, things=land_mountain_elves.THINGS),
    "water-elves": SimpleNamespace(grass=land_water_elves.SILVER_, grounds=land_water_elves.GROUNDS, things=land_water_elves.THINGS),
    "ryole-beasts": SimpleNamespace(grass=land_ryole_beasts.WILD, grounds=land_ryole_beasts.GROUNDS, things=land_ryole_beasts.THINGS),
    "undead": SimpleNamespace(grass=land_undead.ASHEN, grounds=land_undead.GROUNDS, things=land_undead.THINGS),
    "giants": SimpleNamespace(grass=land_giants.HEATH, grounds=land_giants.GROUNDS, things=land_giants.THINGS),
    "vampires": SimpleNamespace(grass=land_vampires.PARK, grounds=land_vampires.GROUNDS, things=land_vampires.THINGS),
    "sporelings": SimpleNamespace(grass=land_sporelings.MOSSES, grounds=land_sporelings.GROUNDS, things=land_sporelings.THINGS),
    "avians": SimpleNamespace(grass=land_avians.THIN, grounds=land_avians.GROUNDS, things=land_avians.THINGS),
    "clockmakers": SimpleNamespace(grass=land_clockmakers.CLIPPED, grounds=land_clockmakers.GROUNDS, things=land_clockmakers.THINGS)}
for there in LANDS.values():  # each in the earth of its own trench
    if "trench" in there.things: there.things.update({name: lambda name=name, dig=there.things["trench"]: (earth.own.update(end=name), dig()) for name in clutter.ENDS})
