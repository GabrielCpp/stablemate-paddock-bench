from pathlib import Path

import pytest

from mapgen.app.generate_command import BUILTIN_CATALOG
from mapgen.io.json_catalog import JsonCatalog


@pytest.fixture(scope="session")
def catalog() -> JsonCatalog:
    return JsonCatalog(BUILTIN_CATALOG)


@pytest.fixture
def out(tmp_path: Path) -> Path:
    return tmp_path / "map.png"
