import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from mapgen.core.catalog import Catalog
from mapgen.core.flavor.classic import Classic
from mapgen.core.flavor.flavor import Flavor
from mapgen.core.flavor.gauntlet import Gauntlet
from mapgen.core.flavor.treasure import Treasure
from mapgen.core.generation import Generation
from mapgen.core.world_map import Size
from mapgen.io.json_catalog import CatalogError, JsonCatalog
from mapgen.io.png_renderer import PngRenderer

BUILTIN_CATALOG = Path(__file__).resolve().parent.parent / "builtin_catalog.json"

SIZES = {"small": Size(36), "medium": Size(72), "large": Size(108)}
FLAVORS: dict[str, Callable[[Catalog], Flavor]] = {
    "classic": Classic,
    "treasure": Treasure,
    "gauntlet": Gauntlet,
}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mapgen")
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("generate", help="draw one map as a PNG file")
    generate.add_argument("--size", required=True, choices=list(SIZES))
    generate.add_argument("--flavor", required=True, choices=list(FLAVORS))
    generate.add_argument("--seed", required=True, type=int)
    generate.add_argument("--out", required=True, type=Path)
    generate.add_argument("--catalog", type=Path, default=None)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        catalog = JsonCatalog(args.catalog or BUILTIN_CATALOG)
        flavor = FLAVORS[args.flavor](catalog)
        renderer = PngRenderer(args.out)
        Generation(flavor, renderer).generate(SIZES[args.size], args.seed)
    except CatalogError as error:
        print(f"mapgen: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"mapgen: cannot write {args.out}: {error.strerror}", file=sys.stderr)
        return 1
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
