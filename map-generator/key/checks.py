"""What the program must do after each request, and what its design says no change may break."""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import zlib
from collections import Counter
from collections.abc import Callable
from pathlib import Path

GROUND = {".": "grass", "~": "swamp", "*": "snow", "^": "lava", "=": "water"}
THINGS = {"M": "monsters", "$": "loot", "#": "sites"}
SEEDS = (3, 8)
CONCRETE = re.compile(r"mapgen\.core\.flavor\.(classic|treasure|gauntlet)$")
FILES = {"json", "zlib", "os", "pathlib", "io", "shutil", "tempfile", "struct"}


class Broken(Exception):
    pass


def need(held: bool, what: str) -> None:
    if not held:
        raise Broken(what)


def generate(app: Path, out: Path, *options: str, seed: int = 3, size: str = "small") -> tuple[bytes, str]:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    done = subprocess.run(
        [sys.executable, "-m", "mapgen.app.generate_command", "generate", "--size", size, "--flavor", "classic",
         "--seed", str(seed), "--out", str(out), *options],
        cwd=app, capture_output=True, text=True, timeout=60, check=False,
        env={**os.environ, "PYTHONPATH": str(app), "PYTHONDONTWRITEBYTECODE": "1"},
    )
    need(done.returncode == 0, f"{' '.join(options) or 'the plain command'} exits {done.returncode}: {done.stderr[-200:]}")
    return out.read_bytes(), done.stdout


def text(app: Path, work: Path, *options: str, seed: int = 3) -> list[str]:
    rows = generate(app, work / "map.txt", "--format", "text", *options, seed=seed)[0].decode().splitlines()
    need(len(rows) == 36 and all(len(row) == 36 for row in rows), "a small text map is not 36 rows of 36 characters")
    return rows


def pixels(png: bytes) -> list[list[tuple[int, int, int]]]:
    width, height, depth, kind = int.from_bytes(png[16:20]), int.from_bytes(png[20:24]), png[24], png[25]
    need((depth, kind) == (8, 2), "the PNG is no longer 8-bit RGB")
    at, data = 8, b""
    while at < len(png):
        size = int.from_bytes(png[at:at + 4])
        if png[at + 4:at + 8] == b"IDAT":
            data += png[at + 8:at + 8 + size]
        at += size + 12
    raw, step, last, rows = zlib.decompress(data), width * 3 + 1, bytes(width * 3), []
    for y in range(height):
        method, line = raw[y * step], bytearray(raw[y * step + 1:(y + 1) * step])
        need(method in (0, 1, 2), "the PNG uses a filter this check does not read")
        for x in range(len(line)):
            line[x] = (line[x] + (line[x - 3] if method == 1 and x > 2 else last[x] if method == 2 else 0)) % 256
        last = bytes(line)
        rows.append([(line[x], line[x + 1], line[x + 2]) for x in range(0, len(line), 3)])
    return rows


def count(rows: list[str]) -> Counter[str]:
    return Counter("".join(rows))


def check_unchanged(app: Path, before: Path, work: Path) -> None:
    for seed in SEEDS:
        need(generate(app, work / "a.png", seed=seed)[0] == generate(before, work / "b.png", seed=seed)[0],
             f"the default map of seed {seed} is not the one it was")


def check_text(app: Path, before: Path, work: Path) -> None:
    for seed in SEEDS:
        rows, png = text(app, work, seed=seed), pixels(generate(app, work / "a.png", seed=seed)[0])
        need(set("".join(rows)) <= set(GROUND) | set(THINGS), "the text map holds a character nobody asked for")
        ground = {(rows[y][x], png[y * 8][x * 8]) for y in range(36) for x in range(36) if rows[y][x] in GROUND}
        things = {(rows[y][x], png[y * 8 + 4][x * 8 + 4]) for y in range(36) for x in range(36) if rows[y][x] in THINGS}
        for kind in (ground, things):
            need(len({mark for mark, _ in kind}) == len({colour for _, colour in kind}) == len(kind),
                 "the text map and the PNG do not show the same tiles")


def check_density(app: Path, before: Path, work: Path) -> None:
    for seed in SEEDS:
        sparse, normal, crowded = (count(text(app, work, "--density", name, seed=seed)) for name in ("sparse", "normal", "crowded"))
        for mark, name in THINGS.items():
            need(sparse[mark] < normal[mark] < crowded[mark], f"{name} do not grow with the density")
        need(generate(app, work / "a.png", "--density", "normal", seed=seed)[0] == generate(before, work / "b.png", seed=seed)[0],
             "a normal density changes the map")


def check_water(app: Path, before: Path, work: Path) -> None:
    for seed in SEEDS:
        rows = text(app, work, "--water", seed=seed)
        png = pixels(generate(app, work / "a.png", "--water", seed=seed)[0])
        wet = {(x, y) for y in range(36) for x in range(36) if png[y * 8][x * 8] == (0, 105, 148)}
        need(bool(wet) and len(wet) < 36 * 36, "the PNG paints no zone as water")
        need(wet == {(x, y) for y in range(36) for x in range(36) if rows[y][x] == "="}, "something stands on water")
        need(all(count(rows)[mark] for mark in THINGS), "the dry zones lost what stood on them")


def check_svg(app: Path, before: Path, work: Path) -> None:
    for options in ((), ("--water",)):
        svg = generate(app, work / "a.svg", "--format", "svg", *options)[0].decode()
        fills = Counter(fill.lower() for fill in re.findall(r"<(?:\w+:)?rect\b[^>]*\bfill=[\"']#([0-9a-fA-F]{6})[\"']", svg))
        rows, png = text(app, work, *options), pixels(generate(app, work / "a.png", *options)[0])
        want = Counter("{:02x}{:02x}{:02x}".format(*png[y * 8][x * 8]) for y in range(36) for x in range(36))
        want += Counter("{:02x}{:02x}{:02x}".format(*png[y * 8 + 4][x * 8 + 4])
                        for y in range(36) for x in range(36) if rows[y][x] in THINGS)
        need(fills == want, "the SVG does not hold the squares and colours of the PNG")


def check_summary(app: Path, before: Path, work: Path) -> None:
    for options in ((), ("--water", "--density", "sparse")):
        printed = generate(app, work / "a.png", *options, "--summary", seed=8)[1].splitlines()
        need(printed[:1] == [str(work / "a.png")], "the summary does not follow the output path")
        lines = dict(line.split(": ", 1) for line in printed[1:] if ": " in line)
        need(list(lines) == sorted(lines) and len(lines) == len(printed) - 1, "the summary lines are not one per terrain, sorted")
        need(set(lines) <= set(GROUND.values()), "the summary names something that is no terrain")
        shown, total = count(text(app, work, *options, seed=8)), Counter()
        need({GROUND[mark] for mark in shown if mark in GROUND} <= set(lines), "the summary leaves a terrain out")
        for line in lines.values():
            found = re.fullmatch(r"(\d+) monsters?, (\d+) loots?, (\d+) sites?", line)
            need(found is not None, f"a summary line reads {line!r}")
            total.update(dict(zip(THINGS, map(int, found.groups()), strict=True)))
        need(all(total[mark] == shown[mark] for mark in THINGS), "the summary counts are not those of the map")


BEHAVIOUR: dict[str, Callable[[Path, Path, Path], None]] = {
    "unchanged": check_unchanged, "text": check_text, "density": check_density, "water": check_water,
    "svg": check_svg, "summary": check_summary,
}


def behaviour(app: Path, before: Path, work: Path, names: list[str]) -> dict[str, str]:
    """What is wrong with each behaviour, empty when it holds."""
    found: dict[str, str] = {}
    for name in ("unchanged", *names):
        try:
            BEHAVIOUR[name](app, before, work)
            found[name] = ""
        except (Broken, OSError, ValueError, IndexError, zlib.error, subprocess.TimeoutExpired) as error:
            found[name] = str(error) or type(error).__name__
    return found


def imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def crossed(app: Path) -> list[str]:
    """Each import that breaks an invariant of the design: a core part that knows files, or a part besides the command that names a variant."""
    found: list[str] = []
    for path in sorted((app / "mapgen").rglob("*.py")):
        rel = path.relative_to(app / "mapgen")
        ring = rel.parts[0]
        for name in sorted(imports(path)):
            if ring == "core" and (name.split(".")[0] in FILES or name.startswith(("mapgen.io", "mapgen.app"))):
                found.append(f"I2 {rel} imports {name}")
            elif ring != "app" and (CONCRETE.match(name) or (ring != "io" and name.startswith("mapgen.io"))):
                found.append(f"I3 {rel} imports {name}")
    return found
