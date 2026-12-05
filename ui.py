"""Reusable typography, HUD, minimap, and screen panels."""

import math

import pygame

from settings import HEIGHT, ROOMS, WIDTH


class UI:
    def __init__(self):
        self.font = pygame.font.SysFont("segoeui", 20)
        self.small = pygame.font.SysFont("segoeui", 15)
        self.medium = pygame.font.SysFont("segoeui", 30, bold=True)
        self.large = pygame.font.SysFont("segoeui", 62, bold=True)

    def text(self, surface, content, position, font=None, color=(235, 238, 246), center=False):
        rendered = (font or self.font).render(str(content), True, color)
        rect = rendered.get_rect()
        if center:
            rect.center = position
        else:
            rect.topleft = position
        surface.blit(rendered, rect)
        return rect

    def panel(self, surface, rect, color=(12, 16, 29, 215), border=(130, 157, 181)):
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, color, panel.get_rect(), border_radius=14)
        pygame.draw.rect(panel, (*border, 165), panel.get_rect(), 1, border_radius=14)
        surface.blit(panel, rect.topleft)

    def hud(self, surface, game):
        player = game.player
        self.panel(surface, pygame.Rect(22, 18, 355, 93))
        self.text(surface, "VITALITY", (38, 28), self.small, (185, 204, 220))
        bar = pygame.Rect(38, 52, 210, 15)
        pygame.draw.rect(surface, (52, 45, 55), bar, border_radius=8)
        fill = bar.copy()
        fill.width = int(bar.width * player.health / player.max_health)
        health_color = (96, 216, 153) if player.health > 40 else (244, 99, 109)
        pygame.draw.rect(surface, health_color, fill, border_radius=8)
        self.text(surface, f"{player.health:03.0f} / 100", (260, 47), self.small)
        self.text(surface, f"SCORE  {player.score:06d}", (38, 76), self.small, (255, 218, 138))
        self.text(surface, f"DEFEATED  {player.defeated}", (203, 76), self.small)

        self.panel(surface, pygame.Rect(WIDTH - 322, 18, 300, 93))
        spec = player.weapons.spec
        self.text(surface, spec.name.upper(), (WIDTH - 303, 30), self.medium, (238, 224, 183))
        ammo = "∞" if game.weapon_infinite else f"{player.weapons.magazine:02d} / {player.weapons.reserve:03d}"
        self.text(surface, ammo, (WIDTH - 303, 67), self.font, (197, 223, 238))
        if player.weapons.reload_timer:
            self.text(surface, "RELOADING", (WIDTH - 188, 70), self.small, (255, 200, 125))

        self.panel(surface, pygame.Rect(WIDTH // 2 - 165, 18, 330, 49))
        room_name = game.dungeon.rooms[game.current_room].name
        self.text(surface, room_name, (WIDTH // 2, 42), self.font, (239, 229, 207), center=True)
        self.minimap(surface, game)
        if game.notice and game.notice_timer > 0:
            self.panel(surface, pygame.Rect(WIDTH // 2 - 260, HEIGHT - 88, 520, 42))
            self.text(surface, game.notice, (WIDTH // 2, HEIGHT - 67), self.small, (255, 230, 177), center=True)
        if game.nearby_item:
            self.text(surface, f"E  {game.nearby_item.label}", (WIDTH // 2, HEIGHT - 123),
                      self.font, (255, 241, 190), center=True)

    def minimap(self, surface, game):
        rect = pygame.Rect(WIDTH - 194, HEIGHT - 128, 172, 106)
        self.panel(surface, rect, color=(10, 15, 27, 190))
        scale = 23
        cx, cy = rect.x + rect.width // 2, rect.y + rect.height // 2
        positions = {}
        for room_id, room in game.dungeon.rooms.items():
            gx, gy = room.grid
            px, py = cx + (gx - 2) * scale, cy + (gy - 2) * scale
            positions[room_id] = (px, py)
        for room_id, connected in game.dungeon.connections.items():
            for other in connected.values():
                if other and game.dungeon.rooms[other].visited:
                    pygame.draw.line(surface, (87, 111, 130), positions[room_id], positions[other], 3)
        for room_id, (px, py) in positions.items():
            room = game.dungeon.rooms[room_id]
            if not room.visited and room_id != game.current_room:
                continue
            color = (255, 214, 126) if room_id == game.current_room else (128, 190, 200)
            pygame.draw.rect(surface, color, (px - 5, py - 5, 10, 10), border_radius=2)

    def menu_background(self, surface, t):
        surface.fill((12, 17, 31))
        for y in range(0, HEIGHT, 5):
            shade = 14 + int(22 * y / HEIGHT)
            pygame.draw.line(surface, (shade, shade + 5, shade + 19), (0, y), (WIDTH, y))
        for i in range(30):
            x = int((i * 179 + t * (8 + i % 4)) % WIDTH)
            y = int((i * 83 + math.sin(t * 0.5 + i) * 15) % HEIGHT)
            pygame.draw.circle(surface, (84, 139, 165), (x, y), 1 + i % 2)
        pygame.draw.circle(surface, (27, 81, 98), (1010, 385), 178, 2)
        pygame.draw.circle(surface, (31, 109, 124), (1010, 385), 148, 1)
        diamond = [(1010, 245), (1110, 365), (1070, 510), (1010, 545), (950, 510), (910, 365)]
        pygame.draw.polygon(surface, (38, 147, 164), diamond)
        pygame.draw.polygon(surface, (121, 226, 232), diamond, 2)
        pygame.draw.line(surface, (195, 247, 248), (1010, 252), (1010, 535), 2)
        pygame.draw.polygon(surface, (93, 186, 194), [(1010, 252), (1010, 535), (1070, 505), (1110, 365)])
        pygame.draw.polygon(surface, (57, 136, 155), [(1010, 252), (910, 365), (950, 505), (1010, 535)])

    def dungeon_map(self, surface, game):
        self.panel(surface, pygame.Rect(350, 110, 580, 500))
        self.text(surface, "DUNGEON CHART", (640, 153), self.medium, (255, 225, 160), center=True)
        origin = (640, 365)
        for room_id, connected in game.dungeon.connections.items():
            room = game.dungeon.rooms[room_id]
            x = origin[0] + (room.grid[0] - 2) * 110
            y = origin[1] + (room.grid[1] - 2) * 90
            for other in connected.values():
                if other and game.dungeon.rooms[other].visited:
                    dest = game.dungeon.rooms[other].grid
                    pygame.draw.line(surface, (83, 110, 132), (x, y),
                                     (origin[0] + (dest[0] - 2) * 110, origin[1] + (dest[1] - 2) * 90), 5)
        for room_id, room in game.dungeon.rooms.items():
            if not room.visited and room_id != game.current_room:
                continue
            x = origin[0] + (room.grid[0] - 2) * 110
            y = origin[1] + (room.grid[1] - 2) * 90
            rect = pygame.Rect(x - 43, y - 24, 86, 48)
            active = room_id == game.current_room
            pygame.draw.rect(surface, (97, 148, 166) if active else (41, 58, 76), rect, border_radius=8)
            pygame.draw.rect(surface, (255, 218, 130) if active else (114, 139, 157), rect, 2, border_radius=8)
            self.text(surface, room.name.split(" ")[-1], (x, y), self.small, center=True)
        self.text(surface, "M or ESC to close", (640, 565), self.small, (178, 190, 204), center=True)

    def button(self, surface, label, rect, selected=False, enabled=True):
        base = (54, 91, 111) if selected else (29, 43, 63)
        if not enabled:
            base = (35, 39, 48)
        pygame.draw.rect(surface, base, rect, border_radius=10)
        pygame.draw.rect(surface, (204, 176, 115) if selected else (91, 118, 142), rect, 2, border_radius=10)
        self.text(surface, label, rect.center, self.font, (239, 230, 210) if enabled else (117, 121, 131), center=True)

    def menu(self, surface, t, selected, can_continue=False):
        self.menu_background(surface, t)
        self.text(surface, "THE LOST", (103, 118), self.large, (240, 231, 210))
        self.text(surface, "DIAMOND", (103, 181), self.large, (117, 221, 229))
        self.text(surface, "A DUNGEON ADVENTURE", (110, 268), self.small, (164, 186, 203))
        entries = ["Start Game", "Continue Game", "Instructions", "Settings", "Exit Game"]
        self.menu_rects = []
        for i, entry in enumerate(entries):
            rect = pygame.Rect(106, 344 + i * 57, 270, 46)
            enabled = entry != "Continue Game" or can_continue
            self.button(surface, entry, rect, selected == i, enabled)
            self.menu_rects.append(rect)
        self.text(surface, "WASD move  |  Mouse aim & fire  |  E interact", (108, 665), self.small, (165, 181, 197))
        self.text(surface, "A procedurally illustrated Pygame adventure", (108, 691), self.small, (113, 132, 151))
