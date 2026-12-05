"""Shared configuration for The Lost Diamond."""

WIDTH = 1280
HEIGHT = 720
FPS = 60
TITLE = "The Lost Diamond"

WORLD_WIDTH = 1600
WORLD_HEIGHT = 1000
WALL = 34
PLAYER_RADIUS = 19
SAVE_PATH = "lost_diamond_save.json"

ROOMS = {
    "entrance": {
        "name": "The Sunken Gate",
        "grid": (2, 2),
        "theme": "slate",
        "enemies": [("patrol", 2), ("guard", 1)],
        "loot": [("health", 1200, 300), ("ammo", 1320, 700)],
    },
    "patrol": {
        "name": "The Watcher's Hall",
        "grid": (1, 2),
        "theme": "moss",
        "enemies": [("patrol", 3), ("hunter", 1)],
        "loot": [("coin", 1270, 420), ("key", 330, 530)],
    },
    "armory": {
        "name": "The Forgotten Armory",
        "grid": (2, 1),
        "theme": "bronze",
        "enemies": [("guard", 2)],
        "loot": [("weapon:shotgun", 420, 350), ("weapon:rifle", 1160, 650)],
    },
    "secret": {
        "name": "The Whispering Vault",
        "grid": (1, 1),
        "theme": "violet",
        "enemies": [("hunter", 2)],
        "loot": [("weapon:energy", 1170, 420), ("treasure", 460, 690)],
    },
    "treasure": {
        "name": "The Gilded Treasury",
        "grid": (3, 1),
        "theme": "gold",
        "enemies": [("heavy", 2), ("guard", 1)],
        "loot": [("weapon:laser", 430, 390), ("treasure", 1190, 660), ("health", 1240, 320)],
    },
    "trap": {
        "name": "The Shifting Crucible",
        "grid": (3, 2),
        "theme": "ember",
        "enemies": [("hunter", 3), ("heavy", 1)],
        "loot": [("ammo", 380, 650), ("health", 1230, 350)],
    },
    "guardian": {
        "name": "The Astral Sanctum",
        "grid": (4, 2),
        "theme": "astral",
        "enemies": [("guardian", 1)],
        "loot": [("health", 300, 300), ("ammo", 1300, 700)],
    },
    "diamond": {
        "name": "The Diamond Reliquary",
        "grid": (5, 2),
        "theme": "crystal",
        "enemies": [],
        "loot": [("diamond", 800, 490)],
    },
}

ENEMY_STATS = {
    "patrol": {"health": 64, "speed": 112, "damage": 8, "range": 360, "color": (207, 107, 86), "score": 90},
    "guard": {"health": 86, "speed": 82, "damage": 10, "range": 420, "color": (224, 161, 75), "score": 125},
    "hunter": {"health": 58, "speed": 160, "damage": 7, "range": 320, "color": (174, 104, 209), "score": 115},
    "heavy": {"health": 190, "speed": 56, "damage": 17, "range": 340, "color": (180, 77, 74), "score": 260},
    "guardian": {"health": 760, "speed": 82, "damage": 18, "range": 520, "color": (81, 197, 226), "score": 1800},
}
