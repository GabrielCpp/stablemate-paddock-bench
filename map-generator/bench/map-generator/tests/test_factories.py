from random import Random

import pytest

from mapgen.core.entry import Loot, Monster, Role, Site
from mapgen.core.flavor.classic import Classic
from mapgen.core.flavor.gauntlet import Gauntlet
from mapgen.core.flavor.treasure import Treasure
from mapgen.core.layout import layout
from mapgen.core.loot_factory.modest import Modest
from mapgen.core.loot_factory.rich import Rich
from mapgen.core.monster_factory.fierce import Fierce
from mapgen.core.monster_factory.matched import Matched
from mapgen.core.site_factory.settled import Settled
from mapgen.core.site_factory.wild import Wild
from mapgen.core.world_map import Size, Terrain

GRASS = frozenset({Terrain.GRASS})


class Listing:
    def __init__(self, monsters=(), loot=(), sites=()) -> None:
        self._monsters, self._loot, self._sites = list(monsters), list(loot), list(sites)

    def monsters(self, terrain):
        return [m for m in self._monsters if terrain in m.terrains]

    def loot(self, terrain):
        return [x for x in self._loot if terrain in x.terrains]

    def sites(self, terrain):
        return [s for s in self._sites if terrain in s.terrains]


def loots(*values: int):
    return [Loot(f"l{v}", GRASS, v) for v in values]


def test_modest_picks_any_affordable_loot() -> None:
    factory = Modest(Listing(loot=loots(10, 20, 30, 40)))
    seen = {factory.loot(Terrain.GRASS, 30, Random(n)).value for n in range(60)}
    assert seen == {10, 20, 30}


def test_rich_picks_from_the_more_valuable_half() -> None:
    factory = Rich(Listing(loot=loots(40, 10, 30, 20, 50)))
    seen = {factory.loot(Terrain.GRASS, 40, Random(n)).value for n in range(60)}
    assert seen == {30, 40}


@pytest.mark.parametrize("factory", [Modest, Rich])
def test_loot_factories_return_nothing_when_none_fits(factory) -> None:
    assert factory(Listing(loot=loots(50))).loot(Terrain.GRASS, 49, Random(0)) is None
    assert factory(Listing(loot=loots(50))).loot(Terrain.LAVA, 500, Random(0)) is None


def monsters(*strengths: int):
    return [Monster(f"m{s}", GRASS, s) for s in strengths]


def test_matched_picks_the_strength_nearest_the_value() -> None:
    factory = Matched(Listing(monsters=monsters(10, 45, 100)))
    assert factory.monster(Terrain.GRASS, 40, Random(0)).strength == 45


def test_fierce_picks_the_strength_nearest_twice_the_value() -> None:
    factory = Fierce(Listing(monsters=monsters(10, 45, 100)))
    assert factory.monster(Terrain.GRASS, 40, Random(0)).strength == 100


@pytest.mark.parametrize("factory", [Matched, Fierce])
def test_a_tie_is_drawn_from_the_random_source(factory) -> None:
    value = 30 if factory is Matched else 15
    chosen = factory(Listing(monsters=monsters(20, 40)))
    seen = {chosen.monster(Terrain.GRASS, value, Random(n)).strength for n in range(40)}
    assert seen == {20, 40}


def sites():
    return [
        Site("farm", GRASS, Role.ECONOMY),
        Site("altar", GRASS, Role.SHRINE),
        Site("nest", GRASS, Role.LAIR),
    ]


def share(factory, role: Role) -> float:
    rng = Random(5)
    drawn = [factory.site(Terrain.GRASS, rng) for _ in range(4000)]
    return sum(s.role is role for s in drawn) / len(drawn)


def test_settled_prefers_economy_sites_two_to_one() -> None:
    factory = Settled(Listing(sites=sites()))
    assert share(factory, Role.ECONOMY) == pytest.approx(0.5, abs=0.04)
    assert share(factory, Role.LAIR) == pytest.approx(0.25, abs=0.04)


def test_wild_prefers_shrines_and_lairs_two_to_one() -> None:
    factory = Wild(Listing(sites=sites()))
    assert share(factory, Role.ECONOMY) == pytest.approx(0.2, abs=0.04)
    assert share(factory, Role.SHRINE) == pytest.approx(0.4, abs=0.04)


@pytest.mark.parametrize(
    ("variant", "monster", "loot", "site"),
    [
        (Classic, Matched, Modest, Settled),
        (Treasure, Matched, Rich, Settled),
        (Gauntlet, Fierce, Modest, Wild),
    ],
)
def test_each_flavor_gives_its_three_factories(catalog, variant, monster, loot, site) -> None:
    flavor = variant(catalog)
    assert type(flavor.monsters()) is monster
    assert type(flavor.loot()) is loot
    assert type(flavor.sites()) is site


@pytest.mark.parametrize(("side", "zones"), [(36, 4), (72, 9), (108, 16)])
def test_layout_cuts_the_grid_into_the_stated_zone_count(side: int, zones: int) -> None:
    world_map = layout(Size(side), Random(1))
    assert len(world_map.zones) == zones
    assert world_map.placements == ()
    assert sum(len(z.tiles) for z in world_map.zones) == side * side
