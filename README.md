# HollyDelve

An original tile-based dungeon delve for [Hollywood](https://www.hollywood-mal.com/) 9 or better,
in the old tradition of a town on top, a mine underneath, and one life to get to the bottom of it.

The mine at Candlewick broke into something old, and now lamps go out by themselves.
Twenty levels down lies Ummoth, the Unlit.

## Running

Open `hollydelve.hws` in Hollywood, keeping `src/` and `gfx/` beside it. Only the
standard Hollywood commands are used; no plugins are needed. The tiles are linked
into the program when you compile it.

## What is in it

- 5 peoples and 5 callings, two schools of magic with 8 spells each
- A town with six shops, and 20 random mine levels in three styles
- 40 creatures, four of them named, plus packs, thieves, breeders, casters and drakes
- About 90 kinds of item, with unknown potions, scrolls and wands, curses and finer makes
- Light and food that run out, hidden doors, traps, vaults, digging and gold veins
- Mouse walking, running, automatic exploring and resting, a level map
- Saved games, permanent death and a hall of delvers

## Keys

Arrows or numeric pad to move, `Y U B N` for diagonals, Shift to run, or click the map.
`I` pack, `W` worn, `C` cast, `F` fire, `E` explore, `Z` rest, `S` search, `T` dig,
`L` look, `M` map, `P` person, `J` journal, `G` pick up, `Return` stairs, `H` help,
`Q` save and quit.

## Files

| File | Contents |
| --- | --- |
| `hollydelve.hws` | start-up, new characters, commands, title |
| `src/const.hws` | all constants: map codes, item categories, sizes, colours |
| `src/data.hws` | peoples, callings, spells, items, creatures: change the balance here |
| `src/map.hws` | town and level generation, line of sight, path finding |
| `src/items.hws` | item creation, names, pack, worn gear, derived numbers |
| `src/monsters.hws` | creature behaviour |
| `src/player.hws` | turns, fighting, magic, using items |
| `src/ui.hws` | drawing, input, menus, shops |
| `src/save.hws` | saved games and scores |
| `src/tiles.hws` | tile numbers, written by `tools/make_tiles.py` |
| `tools/make_tiles.py` | draws all the art (needs Python, cairocffi, pillow, numpy) |

Saves go to `$SNAP_USER_COMMON` in a snap, `%APPDATA%` on Windows, `$HOME` elsewhere,
or the current directory if none of those exist.

## Building the snap

Hollywood can't run inside the snap build, so compile the game first and let snapcraft pack the result:

```
./build-linux.sh
snapcraft
sudo snap install --dangerous ./hollydelve_*_amd64.snap
```

Set `HOLLYWOOD=/path/to/Hollywood` if Hollywood is not at `../Hollywood`.

## License

GNU General Public License v3. See [LICENSE](LICENSE).
