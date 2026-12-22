# generate

Draw a random adventure map as a picture, and draw it again when you want it back.

## Use cases

- [U1. Draw a first map](#u1-draw-a-first-map)
- [U2. Draw the same map again](#u2-draw-the-same-map-again)
- [U3. Make a harder map](#u3-make-a-harder-map)
- [U4. Fill the map with your own monsters](#u4-fill-the-map-with-your-own-monsters)
- [U5. Correct a size typed wrong](#u5-correct-a-size-typed-wrong)
- [U6. Find the fault in your catalog](#u6-find-the-fault-in-your-catalog)
- [U7. Write into a folder that does not exist](#u7-write-into-a-folder-that-does-not-exist)

The example: you prepare a game night and want a small map. You pick the seed 7 and the file name `map.png`.

## U1. Draw a first map

Start: a terminal, in the folder where you want the picture.

1. Type `mapgen generate --size small --flavor classic --seed 7 --out map.png`. It prints `map.png`. ([mapgen](../generating/generate-command.md#mapgen))
2. Open `map.png`. Each square of the grid has the colour of its terrain, and the small squares on it are monsters, loot and sites. The colours are listed on the [PNG Renderer](../picture/png-renderer.md) page. ([render](../picture/png-renderer.md#render))

Result: you have a picture of a map.

## U2. Draw the same map again

Start: another day, and you want the map of last time. You still know its size, flavor and seed.

1. Type `mapgen generate --size small --flavor classic --seed 7 --out again.png`. It prints `again.png`. ([mapgen](../generating/generate-command.md#mapgen))

Result: `again.png` is the same file as `map.png`, byte for byte.

## U3. Make a harder map

Start: your players found the first map too easy.

1. Type `mapgen generate --size small --flavor gauntlet --seed 7 --out hard.png`. It prints `hard.png`. ([mapgen](../generating/generate-command.md#mapgen), [monsters](../flavor/flavor.md#monsters))

Result: `hard.png` is a different picture from `map.png`, although the seed is the same.

## U4. Fill the map with your own monsters

Start: you have a copy of the built-in catalog named `monsters.json`, with its monsters replaced by yours. Its loot and its sites are unchanged.

```json
"monsters": [
  {"name": "Grumble", "terrains": ["grass", "swamp", "snow", "lava"], "strength": 40},
  {"name": "Old Nan", "terrains": ["grass", "swamp", "snow", "lava"], "strength": 180}
]
```

1. Type `mapgen generate --size small --flavor classic --seed 7 --out mine.png --catalog monsters.json`. It prints `mine.png`. ([mapgen](../generating/generate-command.md#mapgen), [JsonCatalog](../catalog/json-catalog.md#jsoncatalog))

Result: the guards of `mine.png` are your monsters. The picture shows where each guard stands and shows no name.

## U5. Correct a size typed wrong

Start: a terminal, and a command typed from memory.

1. Type `mapgen generate --size smal --flavor classic --seed 7 --out map.png`. It prints the lines below and fails. ([mapgen](../generating/generate-command.md#mapgen))

```text
usage: mapgen generate [-h] --size {small,medium,large} --flavor
                       {classic,treasure,gauntlet} --seed SEED --out OUT
                       [--catalog CATALOG]
mapgen generate: error: argument --size: invalid choice: 'smal' (choose from 'small', 'medium', 'large')
```

2. Type the command again with `--size small`. It prints `map.png`. ([mapgen](../generating/generate-command.md#mapgen))

Result: the last line of the message named the sizes, and you have your map.

## U6. Find the fault in your catalog

Start: you edited your catalog, and one terrain of `Old Nan` is typed wrong. The file is named `typo.json`.

1. Type `mapgen generate --size small --flavor classic --seed 7 --out mine.png --catalog typo.json`. It prints `mapgen: typo.json: Old Nan: unknown terrain 'lavva'` and fails. ([JsonCatalog](../catalog/json-catalog.md#jsoncatalog))
2. Change `lavva` to `lava` in the file and type the same command. It prints `mine.png`. ([mapgen](../generating/generate-command.md#mapgen))

Result: the message named the file, the entry and the wrong word, so you fixed one line.

## U7. Write into a folder that does not exist

Start: you want your maps in a folder named `maps`, and you have not made it.

1. Type `mapgen generate --size small --flavor classic --seed 7 --out maps/map.png`. It prints `mapgen: cannot write maps/map.png: No such file or directory` and fails. ([render](../picture/png-renderer.md#render))
2. Make the folder `maps` and type the same command. It prints `maps/map.png`. ([mapgen](../generating/generate-command.md#mapgen))

Result: the picture is in your folder.
