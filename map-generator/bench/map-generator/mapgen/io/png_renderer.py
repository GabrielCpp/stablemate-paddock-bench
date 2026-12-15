import os
import struct
import tempfile
import zlib
from pathlib import Path

from mapgen.core.entry import Loot, Monster
from mapgen.core.world_map import Terrain, Tile, WorldMap

TILE_PIXELS = 8
MARK_PIXELS = 4
Colour = tuple[int, int, int]

TERRAIN_COLOURS: dict[Terrain, Colour] = {
    Terrain.GRASS: (60, 160, 60),
    Terrain.SWAMP: (110, 110, 40),
    Terrain.SNOW: (250, 250, 250),
    Terrain.LAVA: (130, 20, 20),
}
MONSTER_COLOUR: Colour = (230, 30, 30)
LOOT_COLOUR: Colour = (250, 220, 20)
SITE_COLOUR: Colour = (30, 70, 230)


def _chunk(kind: bytes, data: bytes) -> bytes:
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


class PngRenderer:
    def __init__(self, path: Path) -> None:
        self._path = path

    def render(self, world_map: WorldMap) -> None:
        data = self._encode(world_map)
        handle, temporary = tempfile.mkstemp(
            dir=self._path.parent, prefix=f".{self._path.name}."
        )
        try:
            with os.fdopen(handle, "wb") as stream:
                stream.write(data)
            os.replace(temporary, self._path)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise

    def _encode(self, world_map: WorldMap) -> bytes:
        side = world_map.size.side
        terrain_at = {
            tile: zone.terrain for zone in world_map.zones for tile in zone.tiles
        }
        mark_at: dict[Tile, Colour] = {}
        for placement in world_map.placements:
            if isinstance(placement.entry, Monster):
                mark_at[placement.tile] = MONSTER_COLOUR
            elif isinstance(placement.entry, Loot):
                mark_at[placement.tile] = LOOT_COLOUR
            else:
                mark_at[placement.tile] = SITE_COLOUR
        margin = (TILE_PIXELS - MARK_PIXELS) // 2
        raster = bytearray()
        for y in range(side):
            plain = bytearray()
            marked = bytearray()
            for x in range(side):
                tile = Tile(x, y)
                ground = bytes(TERRAIN_COLOURS[terrain_at[tile]])
                plain += ground * TILE_PIXELS
                mark = mark_at.get(tile)
                if mark is None:
                    marked += ground * TILE_PIXELS
                else:
                    marked += (
                        ground * margin
                        + bytes(mark) * MARK_PIXELS
                        + ground * margin
                    )
            for row in range(TILE_PIXELS):
                line = marked if margin <= row < margin + MARK_PIXELS else plain
                raster += b"\x00" + line
        pixels = side * TILE_PIXELS
        header = struct.pack(">IIBBBBB", pixels, pixels, 8, 2, 0, 0, 0)
        return (
            b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(bytes(raster), 9))
            + _chunk(b"IEND", b"")
        )
