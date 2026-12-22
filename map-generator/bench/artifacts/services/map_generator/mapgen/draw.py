from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Carries, Command, Condition, Field, From, Gives, OneOf, Writes
from services.map_generator.mapgen.model.files import DrawnPictures
from services.map_generator.mapgen.proving.fixtures import a_catalog, a_faulty_catalog
from services.map_generator.shared.actors import game_master

MAIN = "mapgen/app/generate_command.py::main"
PARSER = "mapgen/app/generate_command.py::_parser"


class Drawn(Gives):
    pass


class NoFolder(Gives):
    pass


class FaultInCatalog(Gives):
    pass


class DrawMap(Action):
    """Lays out zones of terrain from the seed, fills them from the catalog and draws the picture."""

    type Outcome = Drawn | NoFolder | FaultInCatalog
    catalog: str = Field(str, required=False, example="monsters.json", code="mapgen/builtin_catalog.json")
    named: Literal["sound", "with a fault", "not there"] = Condition(
        {
            "sound": a_catalog,
            "with a fault": a_faulty_catalog,
            "not there": Carries(catalog="gone.json"),
        },
        code=("mapgen/io/json_catalog.py::JsonCatalog", "mapgen/core/catalog.py::Catalog"),
    )
    folder: Literal["there", "not there"] = Condition(
        {"there": Carries(out="map.png"), "not there": Carries(out="gone/map.png")},
        code=("mapgen/io/png_renderer.py::PngRenderer", "mapgen/core/renderer.py::Renderer"),
    )
    source = "mapgen/core/generation.py::Generation"

    def result(self) -> FaultInCatalog | NoFolder | tuple[Drawn, Writes]:
        if self.catalog == "given" and self.named != "sound":
            return FaultInCatalog()
        if self.folder == "not there":
            return NoFolder()
        return Drawn(), Writes(DrawnPictures, "drawn")


class PictureDrawn(Answer, code=0, shape="<out>"):
    pass


class CatalogRefused(Answer, code=1, shape="mapgen: <catalog>: <why>"):
    pass


class FolderMissing(Answer, code=1, shape="mapgen: cannot write <out>: No such file or directory"):
    pass


class Usage(Answer, code=2, shape="usage: mapgen generate"):
    pass


class Generate(Command):
    """Draws one map as a picture."""

    type Outcome = PictureDrawn | CatalogRefused | FolderMissing | Usage
    typed = "mapgen generate"
    by = game_master
    takes = {
        "--size": Field(str, one_of=("small", "medium", "large"), code=(MAIN, "mapgen/core/world_map.py::Size")),
        "--flavor": Field(
            str,
            one_of=("classic", "treasure", "gauntlet"),
            code=(
                "mapgen/core/flavor/flavor.py::Flavor",
                "mapgen/core/flavor/classic.py::Classic",
                "mapgen/core/flavor/treasure.py::Treasure",
                "mapgen/core/flavor/gauntlet.py::Gauntlet",
            ),
        ),
        "--seed": Field(int, example=7, code="mapgen/core/layout.py::layout"),
        "--out": Field(str, example="map.png", code=PARSER),
        "--catalog": DrawMap.catalog,
    }
    options: Literal["understood", "not understood"] = OneOf(
        "understood", "not understood", alone="the person types them", code=PARSER
    )
    drawn: DrawMap.Outcome = From(DrawMap)
    source = MAIN

    def result(self) -> Generate.Outcome:
        if self.options == "not understood":
            return Usage()
        match self.drawn:
            case Drawn():
                return PictureDrawn()
            case FaultInCatalog():
                return CatalogRefused()
            case NoFolder():
                return FolderMissing()
            case _:
                assert_never(self.drawn)
