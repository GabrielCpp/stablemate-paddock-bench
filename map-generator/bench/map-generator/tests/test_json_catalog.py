import json
from pathlib import Path

import pytest

from mapgen.core.world_map import Terrain
from mapgen.io.json_catalog import CatalogError, JsonCatalog


def test_answers_each_terrain_in_file_order(catalog) -> None:
    names = [m.name for m in catalog.monsters(Terrain.SNOW)]
    assert names == ["Wolf", "Troll", "Frost Wraith", "Yeti", "Ice Dragon"]
    assert all(Terrain.LAVA in s.terrains for s in catalog.sites(Terrain.LAVA))


def write(tmp_path: Path, payload) -> Path:
    path = tmp_path / "c.json"
    path.write_text(payload if isinstance(payload, str) else json.dumps(payload))
    return path


def builtin() -> dict:
    from mapgen.app.generate_command import BUILTIN_CATALOG

    return json.loads(BUILTIN_CATALOG.read_text())


def test_a_missing_file_names_the_path(tmp_path: Path) -> None:
    with pytest.raises(CatalogError, match="nope.json"):
        JsonCatalog(tmp_path / "nope.json")


def test_invalid_json_names_the_path(tmp_path: Path) -> None:
    path = write(tmp_path, "{")
    with pytest.raises(CatalogError, match="c.json.*not valid JSON"):
        JsonCatalog(path)


def test_a_missing_field_names_the_entry(tmp_path: Path) -> None:
    payload = builtin()
    del payload["monsters"][2]["strength"]
    with pytest.raises(CatalogError, match="Troll.*strength"):
        JsonCatalog(write(tmp_path, payload))


def test_an_unknown_terrain_names_the_entry(tmp_path: Path) -> None:
    payload = builtin()
    payload["loot"][0]["terrains"].append("moon")
    with pytest.raises(CatalogError, match="Coin Pouch.*moon"):
        JsonCatalog(write(tmp_path, payload))


def test_an_unknown_role_names_the_entry(tmp_path: Path) -> None:
    payload = builtin()
    payload["sites"][0]["role"] = "market"
    with pytest.raises(CatalogError, match="Farm.*market"):
        JsonCatalog(write(tmp_path, payload))


def test_a_terrain_without_a_kind_is_refused(tmp_path: Path) -> None:
    payload = builtin()
    payload["sites"] = [s for s in payload["sites"] if "swamp" not in s["terrains"]]
    with pytest.raises(CatalogError, match="swamp.*site"):
        JsonCatalog(write(tmp_path, payload))
