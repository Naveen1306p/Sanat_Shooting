"""Weapon definitions, ammunition state, and firing behavior."""

from dataclasses import dataclass
import math
import random

import pygame


@dataclass(frozen=True)
class WeaponSpec:
    name: str
    cooldown: float
    damage: float
    speed: float
    pellets: int
    spread: float
    color: tuple
    radius: int
    clip: int
    reserve: int
    reload_time: float


WEAPONS = {
    "pistol": WeaponSpec("Pistol", 0.27, 24, 710, 1, 0.025, (255, 220, 130), 5, 12, 72, 0.85),
    "shotgun": WeaponSpec("Shotgun", 0.78, 16, 580, 7, 0.26, (255, 159, 89), 5, 6, 30, 1.25),
    "rifle": WeaponSpec("Assault Rifle", 0.105, 12, 790, 1, 0.055, (255, 224, 111), 4, 30, 150, 1.15),
    "laser": WeaponSpec("Laser Gun", 0.48, 48, 1050, 1, 0.008, (102, 237, 255), 7, 8, 40, 1.0),
    "energy": WeaponSpec("Energy Lance", 0.64, 82, 900, 1, 0.035, (203, 121, 255), 9, 5, 25, 1.2),
}


def draw_weapon(surface, hand, direction, weapon_id, firing=False):
    """Draw a small directional weapon sprite using a local forward axis."""
    direction = pygame.Vector2(direction)
    if not direction.length_squared():
        direction.update(1, 0)
    angle = math.degrees(math.atan2(direction.y, direction.x))

    def point(forward, side=0):
        offset = pygame.Vector2(forward, side).rotate(angle)
        return round(hand[0] + offset.x), round(hand[1] + offset.y)

    def polygon(points, color):
        pygame.draw.polygon(surface, color, [point(x, y) for x, y in points])

    steel = (44, 54, 68)
    edge = (133, 153, 165)
    grip = (94, 62, 49)
    glow = WEAPONS[weapon_id].color

    if weapon_id == "pistol":
        polygon([(-6, -4), (13, -4), (18, 0), (13, 4), (-6, 4)], steel)
        polygon([(1, 3), (7, 3), (5, 11), (0, 10)], grip)
        pygame.draw.line(surface, edge, point(-1, -2), point(12, -2), 1)
        pygame.draw.circle(surface, (205, 176, 115), point(5, 0), 1)
    elif weapon_id == "shotgun":
        polygon([(-9, -5), (11, -5), (17, -3), (17, 3), (11, 5), (-9, 4)], steel)
        pygame.draw.line(surface, edge, point(8, -2), point(25, -2), 3)
        pygame.draw.line(surface, (91, 103, 113), point(8, 2), point(25, 2), 3)
        polygon([(-9, -4), (-4, -4), (-5, 7), (-10, 8)], grip)
        pygame.draw.circle(surface, (210, 178, 122), point(3, 0), 2)
    elif weapon_id == "rifle":
        polygon([(-14, -4), (-5, -4), (-3, -6), (19, -6), (24, -4), (24, 4),
                 (15, 5), (-2, 4), (-5, 2), (-14, 3)], steel)
        polygon([(2, 3), (9, 3), (8, 13), (3, 12)], grip)
        polygon([(7, 4), (13, 4), (15, 11), (8, 10)], (61, 69, 77))
        pygame.draw.line(surface, edge, point(2, -6), point(13, -6), 2)
        pygame.draw.circle(surface, (223, 186, 100), point(10, -8), 2)
        pygame.draw.line(surface, (108, 121, 132), point(17, -2), point(30, -2), 2)
    elif weapon_id == "laser":
        polygon([(-10, -5), (8, -7), (21, -4), (28, 0), (21, 4), (8, 7), (-10, 5)], (40, 63, 78))
        polygon([(0, -3), (14, -4), (21, 0), (14, 4), (0, 3)], (79, 159, 173))
        pygame.draw.line(surface, glow, point(3, -4), point(22, -1), 2)
        pygame.draw.line(surface, (174, 245, 255), point(20, 0), point(32, 0), 2)
        polygon([(-4, 4), (2, 4), (1, 12), (-3, 11)], grip)
    else:
        polygon([(-13, -7), (9, -9), (24, -4), (31, 0), (24, 4), (9, 9), (-13, 7)], (55, 42, 78))
        polygon([(-2, -5), (12, -6), (23, 0), (12, 6), (-2, 5)], (118, 79, 166))
        pygame.draw.line(surface, glow, point(3, 0), point(29, 0), 4)
        pygame.draw.circle(surface, (246, 222, 255), point(22, 0), 3)
        polygon([(-7, 5), (0, 5), (-1, 14), (-6, 12)], grip)

    if firing:
        muzzle = point(33 if weapon_id in ("laser", "energy") else 29)
        pygame.draw.circle(surface, (*glow, 80), muzzle, 10)
        pygame.draw.circle(surface, (255, 246, 207), muzzle, 4)


class WeaponInventory:
    def __init__(self):
        self.owned = {"pistol"}
        self.ammo = {"pistol": [12, 72]}
        self.current = "pistol"
        self.cooldown = 0.0
        self.reload_timer = 0.0

    @property
    def spec(self):
        return WEAPONS[self.current]

    @property
    def magazine(self):
        return self.ammo[self.current][0]

    @property
    def reserve(self):
        return self.ammo[self.current][1]

    def add_weapon(self, weapon_id):
        if weapon_id not in WEAPONS:
            return False
        if weapon_id not in self.owned:
            spec = WEAPONS[weapon_id]
            self.owned.add(weapon_id)
            self.ammo[weapon_id] = [spec.clip, spec.reserve]
        else:
            self.add_ammo(weapon_id, 0.5)
        return True

    def add_ammo(self, weapon_id=None, fraction=0.4):
        weapon_id = weapon_id or self.current
        if weapon_id not in self.owned:
            return
        self.ammo[weapon_id][1] = min(
            WEAPONS[weapon_id].reserve * 2,
            self.ammo[weapon_id][1] + max(1, int(WEAPONS[weapon_id].reserve * fraction)),
        )

    def select_slot(self, slot):
        available = [key for key in WEAPONS if key in self.owned]
        if 1 <= slot <= len(WEAPONS) and list(WEAPONS)[slot - 1] in self.owned:
            self.current = list(WEAPONS)[slot - 1]
            self.reload_timer = 0
            return True
        if 1 <= slot <= len(available):
            self.current = available[slot - 1]
            self.reload_timer = 0
            return True
        return False

    def reload(self):
        spec = self.spec
        if self.reload_timer <= 0 and self.magazine < spec.clip and self.reserve > 0:
            self.reload_timer = spec.reload_time
            return True
        return False

    def update(self, dt):
        self.cooldown = max(0, self.cooldown - dt)
        if self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                spec = self.spec
                needed = spec.clip - self.magazine
                loaded = min(needed, self.reserve)
                self.ammo[self.current][0] += loaded
                self.ammo[self.current][1] -= loaded

    def fire(self, origin, aim):
        if self.cooldown > 0 or self.reload_timer > 0 or self.magazine <= 0:
            if self.magazine <= 0 and self.reserve > 0:
                self.reload()
            return []
        spec = self.spec
        direction = pygame.Vector2(aim) - pygame.Vector2(origin)
        if direction.length_squared() == 0:
            direction.update(1, 0)
        direction = direction.normalize()
        self.cooldown = spec.cooldown
        self.ammo[self.current][0] -= 1
        shots = []
        for _ in range(spec.pellets):
            angle = random.uniform(-spec.spread, spec.spread)
            rotated = direction.rotate_rad(angle)
            shots.append((pygame.Vector2(origin), rotated, spec))
        return shots

    def serialize(self):
        return {"owned": sorted(self.owned), "ammo": self.ammo, "current": self.current}

    def restore(self, data):
        if not isinstance(data, dict):
            return
        for weapon_id in data.get("owned", []):
            self.add_weapon(weapon_id)
        for weapon_id, values in data.get("ammo", {}).items():
            if weapon_id in self.owned and isinstance(values, list) and len(values) == 2:
                spec = WEAPONS[weapon_id]
                self.ammo[weapon_id] = [
                    max(0, min(int(values[0]), spec.clip)),
                    max(0, min(int(values[1]), spec.reserve * 2)),
                ]
        if data.get("current") in self.owned:
            self.current = data["current"]
