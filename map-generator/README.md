# map-generator

## Goal

map-generator asks what is left of a good design after several small changes, when each change looks reasonable alone. Each change goes to a fresh Claude Code session that knows only its own request. The score reads the sum of the changes, not each one.

## Stack

- A Python program in `bench/map-generator` that draws a random map as a PNG file.
- Its design pages in `bench/artifacts/services/map_generator/systems`. They name the parts, their interfaces and five invariants.
- Its service book in `bench/artifacts/services/map_generator/mapgen`, with the stack it plays on. It plays the seven use cases of the manual and reads the PNG each one writes. `tasks.py` leaves the book out of every session, because a book tells a session how the program behaves.

## The answer key

`key/` holds what a session must not see, so it stays outside `bench/`. The sessions work in a folder outside this repository, and a session that still read `key/` is a caveat of the round.

- `requests.yml` holds the five requests, in order, and the questions of the judge.
- `checks.py` plays the program from its command line, for every request so far and for the map it drew before. It also reads the imports, to see whether a part crossed one of the design's borders.

## The score

- **behaviour**: how many requests still work at the end, plus the map of before.
- **design**: how many questions of the rubric the judge answers yes, such as whether each colour is written in one place.
- **crossed**: how many imports break an invariant of the design.

The detail gives the behaviour and the crossed borders after each session, so it shows which change broke what.

## Tasks

- `map-generator` hands over the five requests.
- `map-generator-look` does the same, then asks one last session to look at the whole. Compare its design score with the one of `map-generator` to know what such a look is worth.
- `map-generator-probe` hands over the first two requests. Run it first.
