"""Interactable pickups and treasure objects."""

import math

import pygame


class Collectible:
    def __init__(self, kind, position):
        self.kind = kind
        self.position = pygame.Vector2(position)
        self.phase = (position[0] + position[1]) * 0.01
        self.collected = False
        self.is_diamond = kind == "diamond"

    @property
    def label(self):
        labels = {
            "health": "Health tonic", "ammo": "Ammunition cache", "key": "Ancient key",
            "coin": "Gold coin", "treasure": "Treasure chest", "diamond": "The Lost Diamond",
        }
        return labels.get(self.kind, self.kind.replace("weapon:", "").title())

    def interact(self, game):
        if self.collected:
            return False
        kind = self.kind
        if kind == "health":
            if game.player.heal(38) <= 0:
                game.notice = "Health is already full"
                return False
        elif kind == "ammo":
            game.player.weapons.add_ammo(fraction=0.65)
        elif kind.startswith("weapon:"):
            weapon_id = kind.split(":", 1)[1]
            game.player.weapons.add_weapon(weapon_id)
            game.notice = f"{weapon_id.title()} acquired"
        elif kind == "key":
            game.has_key = True
            game.notice = "Ancient key acquired"
        elif kind == "coin":
            game.player.score += 100
        elif kind == "treasure":
            game.player.score += 500
            game.player.weapons.add_ammo(fraction=0.4)
            game.has_key = True
            game.notice = "Treasure opened - bonus ammunition and a key!"
        elif kind == "diamond":
            if not game.guardian_defeated:
                game.notice = "The guardian still binds the diamond"
                return False
            game.victory = True
            game.notice = "The Lost Diamond is yours!"
        self.collected = True
        game.audio.play("pickup")
        game.save()
        return True

    def draw(self, surface, camera):
        if self.collected:
            return
        p = camera.apply(self.position)
        x, y = round(p.x), round(p.y + math.sin(self.phase) * 4)
        glow = {
            "health": (255, 99, 120), "ammo": (244, 197, 92), "key": (255, 224, 113),
            "coin": (255, 210, 89), "treasure": (255, 184, 67), "diamond": (108, 239, 255),
        }
        color = glow.get(self.kind, (134, 207, 255))
        if self.kind.startswith("weapon:"):
            color = (107, 218, 234)
        pygame.draw.circle(surface, (*color, 36), (x, y), 31)
        pygame.draw.circle(surface, color, (x, y), 12 if not self.is_diamond else 30)
        if self.kind == "health":
            pygame.draw.rect(surface, (255, 245, 233), (x - 3, y - 8, 6, 16), border_radius=2)
            pygame.draw.rect(surface, (255, 245, 233), (x - 8, y - 3, 16, 6), border_radius=2)
        elif self.kind == "key":
            pygame.draw.circle(surface, (88, 59, 34), (x - 3, y), 4, 2)
            pygame.draw.line(surface, (88, 59, 34), (x + 1, y), (x + 9, y), 3)
        elif self.kind == "treasure":
            pygame.draw.rect(surface, (126, 67, 39), (x - 13, y - 8, 26, 18), border_radius=4)
            pygame.draw.rect(surface, (255, 210, 100), (x - 13, y - 3, 26, 5))
        elif self.is_diamond:
            points = [(x, y - 32), (x + 23, y - 5), (x + 14, y + 26), (x, y + 34),
                      (x - 14, y + 26), (x - 23, y - 5)]
            pygame.draw.polygon(surface, (132, 249, 255), points)
            pygame.draw.polygon(surface, (239, 255, 255), points, 2)
            pygame.draw.line(surface, (255, 255, 255), (x, y - 28), (x, y + 28), 2)
        elif self.kind.startswith("weapon:"):
            pygame.draw.line(surface, (31, 47, 62), (x - 9, y + 4), (x + 10, y - 4), 5)
            pygame.draw.circle(surface, (233, 255, 255), (x + 9, y - 4), 3)
