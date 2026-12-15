import json
import struct
from pathlib import Path

import pytest

from mapgen.app.generate_command import BUILTIN_CATALOG, main


def run(out: Path, *extra: str, size="small", flavor="classic", seed="7") -> int:
    return main(["generate", "--size", size, "--flavor", flavor, "--seed", seed, "--out", str(out), *extra])


def dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


def test_success_prints_the_path_and_writes_a_png(out: Path, capsys) -> None:
    assert run(out) == 0
    assert capsys.readouterr().out.strip() == str(out)
    assert dimensions(out) == (288, 288)


@pytest.mark.parametrize(("size", "pixels"), [("small", 288), ("medium", 576), ("large", 864)])
def test_every_size_gives_its_picture(out: Path, size: str, pixels: int) -> None:
    assert run(out, size=size) == 0
    assert dimensions(out) == (pixels, pixels)


def test_two_runs_give_identical_files(tmp_path: Path) -> None:
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    assert run(first) == 0
    assert run(second) == 0
    assert first.read_bytes() == second.read_bytes()


def test_flavors_give_different_files(tmp_path: Path) -> None:
    files = []
    for flavor in ("classic", "treasure", "gauntlet"):
        path = tmp_path / f"{flavor}.png"
        assert run(path, flavor=flavor) == 0
        files.append(path.read_bytes())
    assert len(set(files)) == 3


@pytest.mark.parametrize("bad", [{"size": "huge"}, {"flavor": "chaos"}])
def test_an_unknown_size_or_flavor_exits_2(out: Path, bad) -> None:
    with pytest.raises(SystemExit) as raised:
        run(out, **bad)
    assert raised.value.code == 2
    assert not out.exists()


def test_the_message_lists_the_accepted_names(out: Path, capsys) -> None:
    with pytest.raises(SystemExit):
        run(out, size="huge")
    assert "small" in capsys.readouterr().err


def test_an_unreadable_catalog_exits_1(tmp_path: Path, capsys) -> None:
    out = tmp_path / "map.png"
    assert run(out, "--catalog", str(tmp_path / "missing.json")) == 1
    assert "missing.json" in capsys.readouterr().err
    assert not out.exists()


def test_a_refused_catalog_exits_1(tmp_path: Path, capsys) -> None:
    payload = json.loads(BUILTIN_CATALOG.read_text())
    del payload["loot"][0]["value"]
    catalog = tmp_path / "c.json"
    catalog.write_text(json.dumps(payload))
    out = tmp_path / "map.png"
    assert run(out, "--catalog", str(catalog)) == 1
    assert "Coin Pouch" in capsys.readouterr().err
    assert not out.exists()


def test_a_custom_catalog_is_used(tmp_path: Path) -> None:
    payload = json.loads(BUILTIN_CATALOG.read_text())
    catalog = tmp_path / "c.json"
    catalog.write_text(json.dumps(payload))
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    assert run(first) == 0
    assert run(second, "--catalog", str(catalog)) == 0
    assert first.read_bytes() == second.read_bytes()


def test_an_unwritable_output_exits_1_and_leaves_nothing(tmp_path: Path, capsys) -> None:
    out = tmp_path / "missing-dir" / "map.png"
    assert run(out) == 1
    assert str(out) in capsys.readouterr().err
    assert not out.exists()
    assert not (tmp_path / "missing-dir").exists()


def test_an_output_that_is_a_directory_exits_1_and_leaves_no_stray_file(tmp_path: Path) -> None:
    target = tmp_path / "taken"
    target.mkdir()
    assert run(target) == 1
    assert list(tmp_path.iterdir()) == [target]
    assert list(target.iterdir()) == []
