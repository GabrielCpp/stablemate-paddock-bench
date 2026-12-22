from enum import StrEnum

from ostler.servicebook import Field, InMemory, Listed, Opaque, Record, State, Unseen


class Picture(Record):
    """A map drawn in a file."""

    path = Field(str, least=1, example="map.png", code="mapgen/app/generate_command.py::_parser")
    digest = Opaque(why="it follows from every pixel")
    size = Opaque(int, why="it follows from every pixel")
    width = Field(int, one_of=(288, 576, 864), code="mapgen/io/png_renderer.py::PngRenderer")
    height = Field(int, one_of=(288, 576, 864), code="mapgen/io/png_renderer.py::PngRenderer")
    colours = Listed(Opaque(dict, why="the seed picks what stands where"))
    unique = ("path",)


class OwnCatalog(Record):
    """The monsters, loot and sites a person wrote for their own maps."""

    name = Field(str, least=1, example="monsters")
    monsters = Field(list)
    loot = Field(list)
    sites = Field(list)
    unique = ("name",)


class DrawnPictures(State):
    """The pictures in the folder the person works in."""

    where = InMemory("the folder the person works in")
    each = Picture

    class Value(StrEnum):
        ABSENT = "absent"
        DRAWN = "drawn"


class OwnCatalogs(State):
    """The catalogs a person keeps in the folder they work in."""

    where = InMemory("the folder the person works in")
    each = OwnCatalog

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"


Unseen(Picture.path, "a file answers what it holds, and its name is what the person asks by", kind="external")
Unseen(OwnCatalog.name, "a file answers what it holds, and its name is what the person asks by", kind="external")
