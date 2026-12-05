"""Room camera with smooth follow and world-to-screen conversion."""

import pygame

from settings import HEIGHT, WIDTH, WORLD_HEIGHT, WORLD_WIDTH


class Camera:
    def __init__(self):
        self.offset = pygame.Vector2()

    def update(self, target):
        desired = pygame.Vector2(target.x - WIDTH / 2, target.y - HEIGHT / 2)
        desired.x = max(0, min(WORLD_WIDTH - WIDTH, desired.x))
        desired.y = max(0, min(WORLD_HEIGHT - HEIGHT, desired.y))
        self.offset += (desired - self.offset) * 0.12

    def apply(self, position):
        return pygame.Vector2(position) - self.offset

    def screen_to_world(self, position):
        return pygame.Vector2(position) + self.offset
