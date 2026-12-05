# The Lost Diamond

A complete, single-player 2D dungeon action-adventure built with Python 3 and
Pygame-compatible pygame-ce. All environments, characters, effects, and audio are drawn or
synthesized by the game at runtime; no downloaded assets are required.

## Run

```powershell
py -m pip install -r requirements.txt
py main.py
```

Or, when the `py` launcher is not available:

```powershell
python -m pip install -r requirements.txt
python main.py
```

The game opens at **1280 × 720** and targets 60 FPS. The save file is written
to `lost_diamond_save.json` in the current working directory.

## Controls

| Input | Action |
| --- | --- |
| W, A, S, D (or arrows) | Move |
| Shift | Run |
| Mouse | Aim |
| Left mouse button | Fire |
| 1–5 | Select an owned weapon |
| R | Reload |
| E | Collect / interact |
| M | Dungeon map |
| Escape | Pause / return |

Pistol ammunition is limited too. Find caches, reload between encounters, and
use the room obstacles to break enemy lines of fire. The Ancient Key in the
Watcher's Hall opens the Gilded Treasury; defeat the Astral Guardian to unlock
the Diamond Reliquary.

## Included

- Eight interconnected rooms with individual procedural floor art, props,
  palettes, enemy rosters, and loot.
- Distinct animated human-like hero and soldier sprites, plus five individually
  drawn weapon designs with firing flashes.
- Patrol, guarding, hunter, heavy, and multi-pattern guardian AI.
- Five distinct projectile weapons, pickups, reloads, health, treasure, keys,
  scoring, and a final diamond objective.
- Persistent progress and a Continue option, minimap, pause, instructions,
  settings, victory, and game-over screens.
- Synthesized sound effects and looping ambient music with separate volume
  controls. Audio falls back silently if the system has no usable audio device.

## Smoke test

```powershell
python main.py --self-test
```
