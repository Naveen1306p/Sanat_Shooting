"""Defensive JSON save/load for campaign progress."""

import json
import os

from settings import ROOMS, SAVE_PATH


def save_game(game, path=SAVE_PATH):
    payload = {
        "version": 1,
        "room": game.current_room,
        "position": [round(game.player.position.x), round(game.player.position.y)],
        "health": game.player.health,
        "score": game.player.score,
        "defeated": game.player.defeated,
        "weapons": game.player.weapons.serialize(),
        "has_key": game.has_key,
        "guardian_defeated": game.guardian_defeated,
        "visited": [room_id for room_id, room in game.dungeon.rooms.items() if room.visited],
        "collected": {room_id: [i for i, item in enumerate(room.loot) if item.collected]
                      for room_id, room in game.dungeon.rooms.items()},
        "enemies": {room_id: [i for i, enemy in enumerate(room.enemies) if not enemy.alive]
                    for room_id, room in game.dungeon.rooms.items()},
    }
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)
    os.replace(temporary, path)


def load_game(game, path=SAVE_PATH):
    try:
        with open(path, "r", encoding="utf-8") as file:
            payload = json.load(file)
    except (OSError, json.JSONDecodeError):
        return False
    room_id = payload.get("room")
    if room_id not in ROOMS:
        return False
    game.current_room = room_id
    position = payload.get("position", [800, 500])
    if isinstance(position, list) and len(position) == 2:
        game.player.position.update(max(55, min(1545, float(position[0]))),
                                    max(55, min(945, float(position[1]))))
    game.player.health = max(1, min(game.player.max_health, int(payload.get("health", 100))))
    game.player.score = max(0, int(payload.get("score", 0)))
    game.player.defeated = max(0, int(payload.get("defeated", 0)))
    game.player.weapons.restore(payload.get("weapons", {}))
    game.has_key = bool(payload.get("has_key", False))
    game.guardian_defeated = bool(payload.get("guardian_defeated", False))
    for visited_id in payload.get("visited", []):
        if visited_id in game.dungeon.rooms:
            game.dungeon.rooms[visited_id].visited = True
    for room_id, indices in payload.get("collected", {}).items():
        if room_id in game.dungeon.rooms:
            for index in indices:
                if isinstance(index, int) and 0 <= index < len(game.dungeon.rooms[room_id].loot):
                    game.dungeon.rooms[room_id].loot[index].collected = True
    for room_id, indices in payload.get("enemies", {}).items():
        if room_id in game.dungeon.rooms:
            for index in indices:
                if isinstance(index, int) and 0 <= index < len(game.dungeon.rooms[room_id].enemies):
                    enemy = game.dungeon.rooms[room_id].enemies[index]
                    enemy.alive = False
                    enemy.health = 0
    game.dungeon.rooms[game.current_room].visited = True
    return True


def save_exists(path=SAVE_PATH):
    return os.path.isfile(path)
