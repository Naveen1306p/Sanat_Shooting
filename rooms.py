"""Dungeon room layouts, connected doors, and procedural room art."""

import random

import pygame

from collectibles import Collectible
from entities import Enemy
from settings import ROOMS, WALL, WORLD_HEIGHT, WORLD_WIDTH


PALETTES = {
    "slate": ((27, 34, 49), (49, 57, 75), (73, 82, 102)),
    "moss": ((24, 42, 42), (42, 70, 60), (73, 100, 75)),
    "bronze": ((46, 38, 35), (77, 59, 45), (116, 87, 57)),
    "violet": ((35, 30, 54), (56, 44, 80), (91, 67, 121)),
    "gold": ((49, 39, 30), (82, 63, 42), (132, 97, 52)),
    "ember": ((47, 31, 31), (82, 47, 38), (138, 69, 45)),
    "astral": ((17, 31, 57), (27, 52, 83), (52, 96, 123)),
    "crystal": ((19, 43, 62), (29, 68, 87), (58, 122, 138)),
}


class Room:
    def __init__(self, room_id):
        self.id = room_id
        self.data = ROOMS[room_id]
        self.name = self.data["name"]
        self.grid = self.data["grid"]
        self.theme = self.data["theme"]
        self.palette = PALETTES[self.theme]
        self.obstacles = self._build_obstacles()
        self.traps = ([pygame.Rect(510, 420, 88, 88), pygame.Rect(985, 610, 88, 88),
                       pygame.Rect(1260, 390, 88, 88)] if room_id == "trap" else [])
        self.trap_clock = 0.0
        self.enemies = []
        self.loot = []
        self.visited = False
        self._surface = self._build_surface()
        for enemy_index, (kind, count) in enumerate(self.data["enemies"]):
            for i in range(count):
                position = self._spawn_position(enemy_index * 7 + i)
                self.enemies.append(Enemy(kind, position, i + enemy_index))
        self.loot = [Collectible(kind, (x, y)) for kind, x, y in self.data["loot"]]

    def _spawn_position(self, index):
        candidates = [
            (360, 320), (790, 270), (1240, 360), (470, 700), (1050, 720),
            (810, 520), (300, 520), (1320, 530),
        ]
        return candidates[index % len(candidates)]

    def _build_obstacles(self):
        rng = random.Random(self.id)
        choices = [
            pygame.Rect(300, 240, 145, 90), pygame.Rect(600, 650, 190, 92),
            pygame.Rect(1080, 260, 115, 155), pygame.Rect(1190, 660, 150, 85),
            pygame.Rect(720, 410, 110, 82), pygame.Rect(350, 720, 115, 80),
        ]
        rng.shuffle(choices)
        count = 2 if self.id in ("entrance", "diamond") else 3
        return choices[:count]

    def _build_surface(self):
        surface = pygame.Surface((WORLD_WIDTH, WORLD_HEIGHT))
        floor, tile, accent = self.palette
        surface.fill(floor)
        rng = random.Random(self.id + "-tiles")
        for y in range(WALL, WORLD_HEIGHT - WALL, 82):
            for x in range(WALL, WORLD_WIDTH - WALL, 96):
                shade = rng.choice((tile, floor, tile))
                rect = pygame.Rect(x + 2, y + 2, 91, 77)
                pygame.draw.rect(surface, shade, rect, border_radius=9)
                pygame.draw.rect(surface, (*accent, 35), rect, 1, border_radius=9)
                if rng.random() < 0.22:
                    pygame.draw.circle(surface, accent, (x + rng.randint(8, 86), y + rng.randint(8, 68)), 2)
        pygame.draw.rect(surface, (19, 21, 33), (0, 0, WORLD_WIDTH, WALL))
        pygame.draw.rect(surface, (19, 21, 33), (0, WORLD_HEIGHT - WALL, WORLD_WIDTH, WALL))
        pygame.draw.rect(surface, (19, 21, 33), (0, WALL, WALL, WORLD_HEIGHT - 2 * WALL))
        pygame.draw.rect(surface, (19, 21, 33), (WORLD_WIDTH - WALL, WALL, WALL, WORLD_HEIGHT - 2 * WALL))
        # Carved border stones and glimmering wall seams.
        for x in range(0, WORLD_WIDTH, 62):
            pygame.draw.line(surface, (*accent, 70), (x, 7), (x + 38, 7), 2)
            pygame.draw.line(surface, (*accent, 70), (x, WORLD_HEIGHT - 8), (x + 38, WORLD_HEIGHT - 8), 2)
        for rect in self.obstacles:
            shadow = rect.move(7, 10)
            pygame.draw.rect(surface, (15, 17, 28), shadow, border_radius=18)
            pygame.draw.rect(surface, accent, rect, border_radius=17)
            pygame.draw.rect(surface, tuple(min(255, c + 25) for c in accent), rect.inflate(-12, -12), 2, border_radius=12)
        # Each room gets a distinct central sigil and decorative pillars.
        center = (WORLD_WIDTH // 2, WORLD_HEIGHT // 2)
        pygame.draw.circle(surface, (*accent, 100), center, 120, 3)
        pygame.draw.circle(surface, (*accent, 70), center, 90, 2)
        pygame.draw.polygon(surface, (*accent, 70),
                            [(center[0], center[1] - 50), (center[0] + 42, center[1]),
                             (center[0], center[1] + 50), (center[0] - 42, center[1])], 2)
        for x, y in ((110, 110), (1490, 110), (110, 890), (1490, 890)):
            pygame.draw.circle(surface, (15, 17, 28), (x, y + 8), 25)
            pygame.draw.circle(surface, accent, (x, y), 19)
            pygame.draw.circle(surface, (255, 204, 127), (x, y - 5), 6)
        return surface

    def draw_floor(self, surface, camera):
        surface.blit(self._surface, (-round(camera.offset.x), -round(camera.offset.y)))

    def draw_traps(self, surface, camera):
        if not self.traps:
            return
        active = int(self.trap_clock / 1.8) % 2 == 0
        color = (238, 92, 63) if active else (117, 115, 91)
        for rect in self.traps:
            r = rect.move(-round(camera.offset.x), -round(camera.offset.y))
            pygame.draw.ellipse(surface, (20, 20, 27), r.inflate(12, 12))
            pygame.draw.ellipse(surface, color, r, 3)
            pygame.draw.line(surface, color, r.midleft, r.midright, 2)
            pygame.draw.line(surface, color, r.midtop, r.midbottom, 2)
            if active:
                pygame.draw.circle(surface, (255, 164, 87), r.center, 7)

    def draw_obstacles(self, surface, camera):
        # Environmental props are drawn above pickups and projectiles for depth.
        for rect in self.obstacles:
            shadow = rect.move(-round(camera.offset.x) + 6, -round(camera.offset.y) + 9)
            pygame.draw.rect(surface, (14, 17, 26), shadow, border_radius=16)
            r = rect.move(-round(camera.offset.x), -round(camera.offset.y))
            pygame.draw.rect(surface, self.palette[2], r, border_radius=16)
            pygame.draw.rect(surface, self.palette[1], r.inflate(-12, -12), 3, border_radius=12)


class Dungeon:
    def __init__(self):
        self.rooms = {room_id: Room(room_id) for room_id in ROOMS}
        self.by_grid = {room.grid: room_id for room_id, room in self.rooms.items()}
        self.connections = {}
        for room_id, room in self.rooms.items():
            x, y = room.grid
            self.connections[room_id] = {
                "left": self.by_grid.get((x - 1, y)),
                "right": self.by_grid.get((x + 1, y)),
                "up": self.by_grid.get((x, y - 1)),
                "down": self.by_grid.get((x, y + 1)),
            }

    def transition(self, room_id, position, has_key, guardian_defeated):
        x, y = position
        direction = None
        if x < 58:
            direction = "left"
        elif x > WORLD_WIDTH - 58:
            direction = "right"
        elif y < 58:
            direction = "up"
        elif y > WORLD_HEIGHT - 58:
            direction = "down"
        if direction is None:
            return None, None, None
        target = self.connections[room_id].get(direction)
        if not target:
            return None, None, "A sealed stone wall blocks the way"
        if target == "treasure" and not has_key:
            return None, None, "The Treasury is locked - find the ancient key"
        if target == "diamond" and not guardian_defeated:
            return None, None, "The diamond chamber remains sealed"
        if direction == "left":
            destination = (WORLD_WIDTH - 82, WORLD_HEIGHT / 2)
        elif direction == "right":
            destination = (82, WORLD_HEIGHT / 2)
        elif direction == "up":
            destination = (WORLD_WIDTH / 2, WORLD_HEIGHT - 82)
        else:
            destination = (WORLD_WIDTH / 2, 82)
        return target, destination, None

    def draw_doors(self, surface, camera, room_id, has_key, guardian_defeated):
        directions = self.connections[room_id]
        for direction, target in directions.items():
            if not target:
                continue
            locked = (target == "treasure" and not has_key) or (target == "diamond" and not guardian_defeated)
            color = (123, 80, 57) if locked else (104, 180, 153)
            if direction in ("left", "right"):
                x = 0 if direction == "left" else WORLD_WIDTH - 23
                rect = pygame.Rect(x, WORLD_HEIGHT // 2 - 78, 24, 156)
            else:
                y = 0 if direction == "up" else WORLD_HEIGHT - 23
                rect = pygame.Rect(WORLD_WIDTH // 2 - 78, y, 156, 24)
            rect.move_ip(-round(camera.offset.x), -round(camera.offset.y))
            pygame.draw.rect(surface, color, rect, border_radius=8)
            pygame.draw.rect(surface, (223, 199, 144), rect, 2, border_radius=8)
