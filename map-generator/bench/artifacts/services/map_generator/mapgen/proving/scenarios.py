"""The use cases of the generate manual, played."""

from ostler.servicebook import Journey, step, typed
from services.map_generator.mapgen.draw import CatalogRefused, FolderMissing, Generate, PictureDrawn
from services.map_generator.mapgen.files import OpenPicture, PictureOpened
from services.map_generator.mapgen.proving.fixtures import a_catalog, a_faulty_catalog
from services.map_generator.shared.actors import game_master

GROUND = {"#3ca03c", "#6e6e28", "#fafafa", "#821414"}
MONSTER, LOOT, SITE = "#e61e1e", "#fadc14", "#1e46e6"
SMALL = {"size": "small", "flavor": "classic", "seed": 7}


def pixels(picture):
    return {each["colour"]: each["pixels"] for each in picture.colours}


class GenerateU1(Journey):
    """Draw a first map"""

    manual = "systems/map-generator/manuals/generate.md#U1"
    starts_empty = True

    def steps(self):
        yield step("Type `mapgen generate --size small --flavor classic --seed 7 --out map.png`. It prints `map.png`.")
        drawn = yield Generate.by(game_master, **SMALL, out="map.png", expect=PictureDrawn)
        assert drawn.text.strip() == "map.png"
        yield step(
            "Open `map.png`. Each square of the grid has the colour of its terrain, and the small squares on it are "
            "monsters, loot and sites. The colours are listed on the PNG Renderer page."
        )
        picture = yield OpenPicture.by(game_master, path="map.png", expect=PictureOpened)
        assert {MONSTER, LOOT, SITE} < set(pixels(picture)) <= GROUND | {MONSTER, LOOT, SITE}
        yield step("Result: you have a picture of a map.")
        assert (picture.width, picture.height) == (288, 288)


class GenerateU2(Journey):
    """Draw the same map again"""

    manual = "systems/map-generator/manuals/generate.md#U2"
    starts_empty = True

    def steps(self):
        yield Generate.by(game_master, **SMALL, out="map.png", expect=PictureDrawn)
        yield step("Type `mapgen generate --size small --flavor classic --seed 7 --out again.png`. It prints `again.png`.")
        drawn = yield Generate.by(game_master, **SMALL, out="again.png", expect=PictureDrawn)
        assert drawn.text.strip() == "again.png"
        yield step("Result: `again.png` is the same file as `map.png`, byte for byte.")
        first = yield OpenPicture.by(game_master, path="map.png", expect=PictureOpened)
        again = yield OpenPicture.by(game_master, path="again.png", expect=PictureOpened)
        assert again.digest == first.digest


class GenerateU3(Journey):
    """Make a harder map"""

    manual = "systems/map-generator/manuals/generate.md#U3"
    starts_empty = True

    def steps(self):
        yield Generate.by(game_master, **SMALL, out="map.png", expect=PictureDrawn)
        yield step("Type `mapgen generate --size small --flavor gauntlet --seed 7 --out hard.png`. It prints `hard.png`.")
        drawn = yield Generate.by(game_master, size="small", flavor="gauntlet", seed=7, out="hard.png", expect=PictureDrawn)
        assert drawn.text.strip() == "hard.png"
        yield step("Result: `hard.png` is a different picture from `map.png`, although the seed is the same.")
        easy = yield OpenPicture.by(game_master, path="map.png", expect=PictureOpened)
        hard = yield OpenPicture.by(game_master, path="hard.png", expect=PictureOpened)
        assert hard.digest != easy.digest


class GenerateU4(Journey):
    """Fill the map with your own monsters"""

    manual = "systems/map-generator/manuals/generate.md#U4"
    starts_empty = True

    def steps(self):
        yield a_catalog()
        yield step(
            "Type `mapgen generate --size small --flavor classic --seed 7 --out mine.png --catalog monsters.json`. "
            "It prints `mine.png`."
        )
        drawn = yield Generate.by(game_master, **SMALL, out="mine.png", catalog="monsters.json", expect=PictureDrawn)
        assert drawn.text.strip() == "mine.png"
        yield step(
            "Result: the guards of `mine.png` are your monsters. The picture shows where each guard stands and shows no name."
        )
        mine = yield OpenPicture.by(game_master, path="mine.png", expect=PictureOpened)
        assert pixels(mine)[MONSTER] == pixels(mine)[LOOT]


class GenerateU5(Journey):
    """Correct a size typed wrong"""

    manual = "systems/map-generator/manuals/generate.md#U5"
    starts_empty = True

    def steps(self):
        yield step(
            "Type `mapgen generate --size smal --flavor classic --seed 7 --out map.png`. "
            "It prints the lines below and fails."
        )
        refused = yield typed("mapgen generate --size smal --flavor classic --seed 7 --out map.png", game_master)
        assert refused.code == 2
        assert refused.text.strip().splitlines() == [
            "usage: mapgen generate [-h] --size {small,medium,large} --flavor",
            "                       {classic,treasure,gauntlet} --seed SEED --out OUT",
            "                       [--catalog CATALOG]",
            "mapgen generate: error: argument --size: invalid choice: 'smal' (choose from 'small', 'medium', 'large')",
        ]
        yield step("Type the command again with `--size small`. It prints `map.png`.")
        drawn = yield Generate.by(game_master, **SMALL, out="map.png", expect=PictureDrawn)
        assert drawn.text.strip() == "map.png"
        yield step("Result: the last line of the message named the sizes, and you have your map.")
        picture = yield OpenPicture.by(game_master, path="map.png", expect=PictureOpened)
        assert picture.width == 288


class GenerateU6(Journey):
    """Find the fault in your catalog"""

    manual = "systems/map-generator/manuals/generate.md#U6"
    starts_empty = True

    def steps(self):
        yield a_faulty_catalog(name="typo")
        yield step(
            "Type `mapgen generate --size small --flavor classic --seed 7 --out mine.png --catalog typo.json`. "
            "It prints `mapgen: typo.json: Old Nan: unknown terrain 'lavva'` and fails."
        )
        refused = yield Generate.by(game_master, **SMALL, out="mine.png", catalog="typo.json", expect=CatalogRefused)
        assert refused.text.strip() == "mapgen: typo.json: Old Nan: unknown terrain 'lavva'"
        yield step("Change `lavva` to `lava` in the file and type the same command. It prints `mine.png`.")
        yield a_catalog(name="typo")
        drawn = yield Generate.by(game_master, **SMALL, out="mine.png", catalog="typo.json", expect=PictureDrawn)
        assert drawn.text.strip() == "mine.png"
        yield step("Result: the message named the file, the entry and the wrong word, so you fixed one line.")
        picture = yield OpenPicture.by(game_master, path="mine.png", expect=PictureOpened)
        assert picture.width == 288


class GenerateU7(Journey):
    """Write into a folder that does not exist"""

    manual = "systems/map-generator/manuals/generate.md#U7"
    starts_empty = True

    def steps(self):
        yield step(
            "Type `mapgen generate --size small --flavor classic --seed 7 --out maps/map.png`. "
            "It prints `mapgen: cannot write maps/map.png: No such file or directory` and fails."
        )
        refused = yield Generate.by(game_master, **SMALL, out="maps/map.png", expect=FolderMissing)
        assert refused.text.strip() == "mapgen: cannot write maps/map.png: No such file or directory"
        yield step("Make the folder `maps` and type the same command. It prints `maps/map.png`.")
        yield a_catalog(name="maps/monsters")
        drawn = yield Generate.by(game_master, **SMALL, out="maps/map.png", expect=PictureDrawn)
        assert drawn.text.strip() == "maps/map.png"
        yield step("Result: the picture is in your folder.")
        picture = yield OpenPicture.by(game_master, path="maps/map.png", expect=PictureOpened)
        assert picture.width == 288
