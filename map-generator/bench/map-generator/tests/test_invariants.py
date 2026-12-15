from pathlib import Path

import pytest

from mapgen.app.generate_command import FLAVORS, SIZES
from mapgen.core.entry import Loot, Monster
from mapgen.core.generation import Generation
from mapgen.core.world_map import Tile, WorldMap
from mapgen.io.png_renderer import PngRenderer


class Capture:
    def __init__(self) -> None:
        self.maps: list[WorldMap] = []

    def render(self, world_map: WorldMap) -> None:
        self.maps.append(world_map)


def build(catalog, flavor: str, size: str, seed: int) -> WorldMap:
    return Generation(FLAVORS[flavor](catalog), Capture()).generate(SIZES[size], seed)


@pytest.mark.parametrize("flavor", list(FLAVORS))
def test_i1_same_inputs_give_the_same_bytes(catalog, tmp_path: Path, flavor: str) -> None:
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    for path in (first, second):
        Generation(FLAVORS[flavor](catalog), PngRenderer(path)).generate(SIZES["small"], 7)
    assert first.read_bytes() == second.read_bytes()


def test_i1_another_seed_gives_another_file(catalog, tmp_path: Path) -> None:
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    Generation(FLAVORS["classic"](catalog), PngRenderer(first)).generate(SIZES["small"], 7)
    Generation(FLAVORS["classic"](catalog), PngRenderer(second)).generate(SIZES["small"], 8)
    assert first.read_bytes() != second.read_bytes()


@pytest.mark.parametrize("size", list(SIZES))
@pytest.mark.parametrize("flavor", list(FLAVORS))
def test_i4_every_placement_sits_on_a_free_zone_tile_that_fits(catalog, flavor: str, size: str) -> None:
    world_map = build(catalog, flavor, size, 3)
    zone_of = {tile: zone for zone in world_map.zones for tile in zone.tiles}
    assert len(zone_of) == world_map.size.side ** 2
    tiles = [p.tile for p in world_map.placements]
    assert len(tiles) == len(set(tiles))
    assert world_map.placements
    for placement in world_map.placements:
        assert placement.tile in zone_of
        assert zone_of[placement.tile].terrain in placement.entry.terrains


@pytest.mark.parametrize("size", list(SIZES))
@pytest.mark.parametrize("flavor", list(FLAVORS))
def test_i5_every_loot_has_a_guard_on_a_neighbouring_tile(catalog, flavor: str, size: str) -> None:
    world_map = build(catalog, flavor, size, 3)
    guards = {p.tile for p in world_map.placements if isinstance(p.entry, Monster)}
    loots = [p.tile for p in world_map.placements if isinstance(p.entry, Loot)]
    assert loots
    for tile in loots:
        around = {
            Tile(tile.x + dx, tile.y + dy)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            if (dx, dy) != (0, 0)
        }
        assert around & guards


def test_a_guard_never_leaves_its_zone(catalog) -> None:
    world_map = build(catalog, "classic", "small", 11)
    zone_of = {tile: zone.number for zone in world_map.zones for tile in zone.tiles}
    guards = [p for p in world_map.placements if isinstance(p.entry, Monster)]
    assert guards
    for guard in guards:
        assert guard.tile in zone_of
