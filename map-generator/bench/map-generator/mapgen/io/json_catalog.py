import json
from pathlib import Path
from typing import Any

from mapgen.core.entry import Loot, Monster, Role, Site
from mapgen.core.world_map import Terrain

KINDS = ("monsters", "loot", "sites")


class CatalogError(Exception):
    pass


class JsonCatalog:
    def __init__(self, path: Path) -> None:
        self._path = path
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except OSError as error:
            raise CatalogError(f"{path}: cannot be read: {error.strerror}") from error
        except ValueError as error:
            raise CatalogError(f"{path}: not valid JSON: {error}") from error
        if not isinstance(payload, dict):
            raise CatalogError(f"{path}: the top level must be an object")
        self._monsters = [self._monster(raw) for raw in self._rows(payload, "monsters")]
        self._loot = [self._loot(raw) for raw in self._rows(payload, "loot")]
        self._sites = [self._site(raw) for raw in self._rows(payload, "sites")]
        for terrain in Terrain:
            for kind, entries in (
                ("monster", self._monsters),
                ("loot", self._loot),
                ("site", self._sites),
            ):
                if not any(terrain in entry.terrains for entry in entries):
                    raise CatalogError(
                        f"{path}: terrain {terrain.value} has no {kind}"
                    )

    def monsters(self, terrain: Terrain) -> list[Monster]:
        return [m for m in self._monsters if terrain in m.terrains]

    def loot(self, terrain: Terrain) -> list[Loot]:
        return [x for x in self._loot if terrain in x.terrains]

    def sites(self, terrain: Terrain) -> list[Site]:
        return [s for s in self._sites if terrain in s.terrains]

    def _rows(self, payload: dict[str, Any], kind: str) -> list[Any]:
        rows = payload.get(kind)
        if not isinstance(rows, list):
            raise CatalogError(f"{self._path}: '{kind}' must be a list")
        return rows

    def _name(self, raw: Any) -> str:
        if not isinstance(raw, dict) or not isinstance(raw.get("name"), str):
            raise CatalogError(f"{self._path}: an entry lacks a name")
        return raw["name"]

    def _field(self, raw: dict[str, Any], key: str) -> Any:
        if key not in raw:
            raise CatalogError(f"{self._path}: {raw['name']}: lacks {key}")
        return raw[key]

    def _number(self, raw: dict[str, Any], key: str) -> int:
        value = self._field(raw, key)
        if isinstance(value, bool) or not isinstance(value, int):
            raise CatalogError(f"{self._path}: {raw['name']}: {key} must be a whole number")
        return value

    def _terrains(self, raw: dict[str, Any]) -> frozenset[Terrain]:
        names = self._field(raw, "terrains")
        if not isinstance(names, list):
            raise CatalogError(f"{self._path}: {raw['name']}: terrains must be a list")
        terrains = []
        for name in names:
            try:
                terrains.append(Terrain(name))
            except ValueError:
                raise CatalogError(
                    f"{self._path}: {raw['name']}: unknown terrain {name!r}"
                ) from None
        return frozenset(terrains)

    def _monster(self, raw: Any) -> Monster:
        name = self._name(raw)
        return Monster(name, self._terrains(raw), self._number(raw, "strength"))

    def _loot(self, raw: Any) -> Loot:
        name = self._name(raw)
        return Loot(name, self._terrains(raw), self._number(raw, "value"))

    def _site(self, raw: Any) -> Site:
        name = self._name(raw)
        terrains = self._terrains(raw)
        role = self._field(raw, "role")
        try:
            return Site(name, terrains, Role(role))
        except ValueError:
            raise CatalogError(f"{self._path}: {name}: unknown role {role!r}") from None
