from ostler.servicebook import fixture, until
from services.map_generator.mapgen.files import WriteCatalog
from services.map_generator.mapgen.model.files import OwnCatalog
from services.map_generator.mapgen.proving.catalogs import loot, mistyped_monsters, own_monsters, sites
from services.map_generator.shared.actors import game_master


@fixture(OwnCatalog)
def a_catalog(name: str = "monsters"):
    """A copy of the built-in catalog with the person's own monsters."""
    write = WriteCatalog.by(game_master, name=name, monsters=own_monsters, loot=loot, sites=sites)
    return (yield until(write, lambda kept: kept.made, within="5 seconds"))


@fixture(OwnCatalog)
def a_faulty_catalog(name: str = "monsters"):
    """The person's catalog with one terrain typed wrong."""
    write = WriteCatalog.by(game_master, name=name, monsters=mistyped_monsters, loot=loot, sites=sites)
    return (yield until(write, lambda kept: kept.made, within="5 seconds"))
