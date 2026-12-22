from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, From, Gives, Writes
from services.map_generator.mapgen.model.files import DrawnPictures, OwnCatalog, OwnCatalogs, Picture
from services.map_generator.mapgen.service import work_entry
from services.map_generator.shared.actors import game_master


class Shown(Gives):
    pass


class NothingThere(Gives):
    pass


class FindPicture(Action):
    """Finds a picture in the folder."""

    type Outcome = Shown | NothingThere
    drawn: DrawnPictures.Value = From(DrawnPictures, code="mapgen/io/png_renderer.py::PngRenderer")
    source = "mapgen/io/png_renderer.py::PngRenderer"

    def result(self) -> FindPicture.Outcome:
        return NothingThere() if self.drawn == DrawnPictures.Value.ABSENT else Shown()


class PictureOpened(
    Answer,
    code=200,
    shape={
        "digest": Picture.digest,
        "size": Picture.size,
        "width": Picture.width,
        "height": Picture.height,
        "colours": Picture.colours,
    },
):
    pass


class NoSuchFile(Answer, code=404):
    pass


class OpenPicture(Endpoint):
    """Opens a picture of the folder."""

    entry = work_entry
    route = "GET /{path}"
    by = game_master
    takes = {"path": Picture.path}
    found: FindPicture.Outcome = From(FindPicture)
    source = "mapgen/io/png_renderer.py::PngRenderer"

    def result(self) -> PictureOpened | NoSuchFile:
        match self.found:
            case Shown():
                return PictureOpened()
            case NothingThere():
                return NoSuchFile()
            case _:
                assert_never(self.found)


class FindCatalog(Action):
    """Finds a catalog in the folder."""

    type Outcome = Shown | NothingThere
    kept: OwnCatalogs.Value = From(OwnCatalogs, code="mapgen/io/json_catalog.py::JsonCatalog")
    source = "mapgen/io/json_catalog.py::JsonCatalog"

    def result(self) -> FindCatalog.Outcome:
        return NothingThere() if self.kept == OwnCatalogs.Value.ABSENT else Shown()


class CatalogOpened(
    Answer, code=200, shape={"monsters": OwnCatalog.monsters, "loot": OwnCatalog.loot, "sites": OwnCatalog.sites}
):
    pass


class OpenCatalog(Endpoint):
    """Opens a catalog the person wrote."""

    entry = work_entry
    route = "GET /{name}.json"
    by = game_master
    takes = {"name": OwnCatalog.name}
    found: FindCatalog.Outcome = From(FindCatalog)
    source = "mapgen/io/json_catalog.py::JsonCatalog"

    def result(self) -> CatalogOpened | NoSuchFile:
        match self.found:
            case Shown():
                return CatalogOpened()
            case NothingThere():
                return NoSuchFile()
            case _:
                assert_never(self.found)


class NewFile(Gives):
    pass


class SameFile(Gives):
    pass


class KeepCatalog(Action):
    """Keeps a catalog, over the one of that name if there is one."""

    type Outcome = NewFile | SameFile
    kept: OwnCatalogs.Value = From(OwnCatalogs, code="mapgen/io/json_catalog.py::JsonCatalog")
    source = "mapgen/io/json_catalog.py::JsonCatalog"

    def result(self) -> tuple[NewFile | SameFile, Writes]:
        return (NewFile() if self.kept == OwnCatalogs.Value.ABSENT else SameFile()), Writes(OwnCatalogs, "kept")


class CatalogWritten(Answer, code=201):
    pass


class CatalogChanged(Answer, code=204):
    pass


class WriteCatalog(Endpoint):
    """Writes a catalog in the folder, and makes the folder it names."""

    entry = work_entry
    route = "PUT /{name}.json"
    by = game_master
    takes = {
        "name": OwnCatalog.name,
        "monsters": OwnCatalog.monsters,
        "loot": OwnCatalog.loot,
        "sites": OwnCatalog.sites,
    }
    kept: KeepCatalog.Outcome = From(KeepCatalog)
    source = "mapgen/io/json_catalog.py::JsonCatalog"

    def result(self) -> CatalogWritten | CatalogChanged:
        match self.kept:
            case NewFile():
                return CatalogWritten()
            case SameFile():
                return CatalogChanged()
            case _:
                assert_never(self.kept)
