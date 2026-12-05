"""The Lost Diamond - a complete, asset-free Pygame dungeon adventure."""

import os
import random
import sys

import pygame

from audio import Audio
from camera import Camera
from entities import Particle, Player, Projectile
from rooms import Dungeon
from save_system import load_game, save_exists, save_game
from settings import FPS, HEIGHT, TITLE, WIDTH, WORLD_HEIGHT, WORLD_WIDTH
from ui import UI
from weapons import WeaponInventory


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.audio = Audio()
        self.camera = Camera()
        self.dungeon = Dungeon()
        self.current_room = "entrance"
        self.player = Player((800, 500))
        self.player.weapons = WeaponInventory()
        self.dungeon.rooms["entrance"].visited = True
        self.projectiles = []
        self.particles = []
        self.mode = "menu"
        self.menu_selection = 0
        self.pause_selection = 0
        self.instruction_return = "menu"
        self.show_map = False
        self.has_key = False
        self.guardian_defeated = False
        self.victory = False
        self.running = True
        self.notice = ""
        self.notice_timer = 0
        self.nearby_item = None
        self.nearby_item_distance = 0
        self.firing = False
        self.time = 0
        self.shake = 0
        self.trap_hit_timer = 0
        self.footstep_timer = 0
        self.settings_selection = 0
        self._menu_rects = []
        self._pause_rects = []

    @property
    def room(self):
        return self.dungeon.rooms[self.current_room]

    @property
    def weapon_infinite(self):
        return False

    def new_game(self):
        self.dungeon = Dungeon()
        self.current_room = "entrance"
        self.player = Player((800, 500))
        self.player.weapons = WeaponInventory()
        self.room.visited = True
        self.projectiles.clear()
        self.particles.clear()
        self.has_key = False
        self.guardian_defeated = False
        self.victory = False
        self.trap_hit_timer = 0
        self.footstep_timer = 0
        self.notice = "The Sunken Gate awaits. Find the key and recover the diamond."
        self.notice_timer = 4
        self.camera.offset.update(160, 140)
        self.mode = "playing"
        self.save()

    def save(self):
        try:
            save_game(self)
        except OSError as error:
            self.notice = f"Could not save progress: {error}"
            self.notice_timer = 4

    def continue_game(self):
        if load_game(self):
            self.mode = "playing"
            self.notice = "Progress restored"
            self.notice_timer = 2.5
            self.camera.offset.update(self.player.position.x - WIDTH / 2, self.player.position.y - HEIGHT / 2)
            self.camera.offset.x = max(0, min(WORLD_WIDTH - WIDTH, self.camera.offset.x))
            self.camera.offset.y = max(0, min(WORLD_HEIGHT - HEIGHT, self.camera.offset.y))
            self.audio.set_boss_mode(self.current_room == "guardian")
            return True
        return False

    def announce(self, message, duration=2.3):
        self.notice = message
        self.notice_timer = duration

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(event.pos)

    def _handle_key(self, key):
        if self.mode == "menu":
            if key in (pygame.K_UP, pygame.K_w):
                self.menu_selection = (self.menu_selection - 1) % 5
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_selection = (self.menu_selection + 1) % 5
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._choose_menu(self.menu_selection)
            elif key == pygame.K_ESCAPE:
                self.running = False
        elif self.mode == "instructions":
            if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.mode = self.instruction_return
        elif self.mode == "settings":
            if key == pygame.K_ESCAPE:
                self.mode = "menu"
            elif key in (pygame.K_UP, pygame.K_w):
                self.settings_selection = 0
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.settings_selection = 1
            elif key in (pygame.K_LEFT, pygame.K_RIGHT):
                delta = 0.05 if key == pygame.K_RIGHT else -0.05
                if self.settings_selection == 0:
                    self.audio.set_music_volume(self.audio.music_volume + delta)
                else:
                    self.audio.set_sfx_volume(self.audio.sfx_volume + delta)
        elif self.mode == "playing":
            if key == pygame.K_ESCAPE:
                self.mode = "paused"
                self.pause_selection = 0
            elif key == pygame.K_m:
                self.show_map = not self.show_map
            elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                self.player.weapons.select_slot(key - pygame.K_0)
            elif key == pygame.K_r:
                if self.player.weapons.reload():
                    self.audio.play("rifle")
            elif key == pygame.K_e:
                self._interact()
        elif self.mode == "paused":
            if key == pygame.K_ESCAPE:
                self.mode = "playing"
            elif key in (pygame.K_UP, pygame.K_w):
                self.pause_selection = (self.pause_selection - 1) % 3
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.pause_selection = (self.pause_selection + 1) % 3
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._choose_pause(self.pause_selection)
        elif self.mode in ("gameover", "victory"):
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.mode = "menu"
                self.menu_selection = 0
            elif key == pygame.K_ESCAPE:
                self.running = False

    def _choose_menu(self, index):
        if index == 0:
            self.new_game()
        elif index == 1 and save_exists():
            if not self.continue_game():
                self.announce("The save file could not be loaded")
        elif index == 2:
            self.instruction_return = "menu"
            self.mode = "instructions"
        elif index == 3:
            self.mode = "settings"
        elif index == 4:
            self.running = False

    def _handle_click(self, position):
        if self.mode == "menu":
            for index, rect in enumerate(self._menu_rects):
                if rect.collidepoint(position):
                    self.menu_selection = index
                    self._choose_menu(index)
                    return
        elif self.mode == "paused":
            for index, rect in enumerate(self._pause_rects):
                if rect.collidepoint(position):
                    self._choose_pause(index)

    def _choose_pause(self, index):
        if index == 0:
            self.mode = "playing"
        elif index == 1:
            self.save()
            self.mode = "menu"
        else:
            self.save()
            self.mode = "menu"

    def _interact(self):
        if self.nearby_item is None:
            self.announce("Nothing nearby to interact with")
            return
        if self.nearby_item.interact(self) and self.nearby_item.kind == "diamond":
            self.audio.play("victory")
            self.mode = "victory"

    def update(self, dt):
        self.time += dt
        self.notice_timer = max(0, self.notice_timer - dt)
        self.shake = max(0, self.shake - dt * 18)
        if self.mode != "playing" or self.show_map:
            return
        keys = pygame.key.get_pressed()
        self.player.update(dt, keys, self.room.obstacles)
        self.player.weapons.update(dt)
        self.room.trap_clock += dt
        self.trap_hit_timer = max(0, self.trap_hit_timer - dt)
        self.footstep_timer = max(0, self.footstep_timer - dt)
        if self.player.velocity.length_squared() > 45 ** 2 and self.footstep_timer <= 0:
            self.audio.play("step")
            self.footstep_timer = 0.27 if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else 0.37
        self.camera.update(self.player.position)
        mouse_world = self.camera.screen_to_world(pygame.mouse.get_pos())
        self.player.aim_at(mouse_world)
        self.firing = pygame.mouse.get_pressed()[0]
        if self.firing:
            shots = self.player.weapons.fire(self.player.position, mouse_world)
            if shots:
                sound = self.player.weapons.current
                self.audio.play(sound if sound in ("pistol", "shotgun", "rifle", "laser", "energy") else "pistol")
                for origin, direction, spec in shots:
                    self.projectiles.append(Projectile(origin, direction, spec.speed, spec.damage,
                                                       spec.color, spec.radius, "player"))
                self.particles.extend(Particle(self.player.position + self.player.facing * 28,
                                              self.player.weapons.spec.color) for _ in range(3))

        for enemy in self.room.enemies:
            if (enemy.alive and not enemy.alerted
                    and enemy.position.distance_squared_to(self.player.position) < enemy.detection ** 2):
                enemy.alerted = True
                self.audio.play("enemy")
            was_alive = enemy.alive
            projectile_count = len(self.projectiles)
            enemy.update(dt, self.player, self.room.obstacles, self.projectiles)
            if len(self.projectiles) > projectile_count:
                self.audio.play("enemy_fire")
            if was_alive and not enemy.alive:
                self._enemy_defeated(enemy)

        for projectile in self.projectiles:
            result = projectile.update(dt, self.room.obstacles, self.player, self.room.enemies)
            if result and result[0] == "player":
                self.audio.play("hurt")
                self.shake = 0.3
        for enemy in self.room.enemies:
            if enemy.health <= 0 and not getattr(enemy, "rewarded", False):
                self._enemy_defeated(enemy)
        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]

        for enemy in self.room.enemies:
            if enemy.alive and enemy.position.distance_to(self.player.position) < enemy.radius + self.player.radius + 3:
                if self.player.take_damage(enemy.damage * 0.55):
                    self.audio.play("hurt")
                    self.shake = 0.25
        if self.room.traps and self.trap_hit_timer <= 0:
            traps_active = int(self.room.trap_clock / 1.8) % 2 == 0
            if traps_active and any(trap.collidepoint(self.player.position) for trap in self.room.traps):
                if self.player.take_damage(9):
                    self.audio.play("hurt")
                    self.shake = 0.2
                self.trap_hit_timer = 0.7

        for particle in self.particles:
            particle.update(dt)
        self.particles = [particle for particle in self.particles if particle.life > 0]
        self._find_nearby_item()
        self._check_room_transition()
        if self.player.health <= 0:
            self.mode = "gameover"

    def _enemy_defeated(self, enemy):
        if getattr(enemy, "rewarded", False):
            return
        enemy.rewarded = True
        self.player.score += enemy.score_value
        self.player.defeated += 1
        self.particles.extend(Particle(enemy.position, enemy.color) for _ in range(14 if enemy.kind == "guardian" else 7))
        self.audio.play("boss" if enemy.kind == "guardian" else "enemy")
        if enemy.kind == "guardian":
            self.guardian_defeated = True
            self.announce("The Astral Guardian has fallen. The diamond chamber is open!", 4)
        else:
            self.announce(f"{enemy.kind.title()} defeated  +{enemy.score_value} points", 1.4)
        self.save()

    def _find_nearby_item(self):
        self.nearby_item = None
        self.nearby_item_distance = 82
        for item in self.room.loot:
            if item.collected:
                continue
            distance = self.player.position.distance_to(item.position)
            if distance < self.nearby_item_distance:
                self.nearby_item = item
                self.nearby_item_distance = distance

    def _check_room_transition(self):
        x, y = self.player.position
        direction_attempt = x < 58 or x > WORLD_WIDTH - 58 or y < 58 or y > WORLD_HEIGHT - 58
        if not direction_attempt:
            return
        # Doorways occupy only the midpoint of each wall.
        if x < 58 or x > WORLD_WIDTH - 58:
            if abs(y - WORLD_HEIGHT / 2) > 91:
                return
        elif abs(x - WORLD_WIDTH / 2) > 91:
            return
        target, destination, message = self.dungeon.transition(
            self.current_room, self.player.position, self.has_key, self.guardian_defeated
        )
        if message:
            self.announce(message, 1.6)
            self.player.position.x = max(58, min(WORLD_WIDTH - 58, self.player.position.x))
            self.player.position.y = max(58, min(WORLD_HEIGHT - 58, self.player.position.y))
        elif target:
            self.current_room = target
            self.player.position.update(destination)
            self.room.visited = True
            self.audio.set_boss_mode(target == "guardian")
            self.projectiles.clear()
            self.audio.play("door")
            self.announce(self.room.name, 2)
            self.save()

    def render(self):
        self.screen.fill((8, 11, 20))
        if self.mode == "menu":
            self.ui.menu(self.screen, self.time, self.menu_selection, save_exists())
            self._menu_rects = self.ui.menu_rects
            return
        if self.mode == "instructions":
            self._draw_instructions()
            return
        if self.mode == "settings":
            self._draw_settings()
            return
        if self.mode in ("playing", "paused", "gameover", "victory"):
            self._draw_world()
            if self.mode == "paused":
                self._draw_pause()
            elif self.mode == "gameover":
                self._draw_end_screen(False)
            elif self.mode == "victory":
                self._draw_end_screen(True)

    def _draw_world(self):
        self.room.draw_floor(self.screen, self.camera)
        self.room.draw_traps(self.screen, self.camera)
        self.dungeon.draw_doors(self.screen, self.camera, self.current_room, self.has_key, self.guardian_defeated)
        for item in self.room.loot:
            item.phase += 0.06
            item.draw(self.screen, self.camera)
        self.room.draw_obstacles(self.screen, self.camera)
        for projectile in self.projectiles:
            projectile.draw(self.screen, self.camera)
        for enemy in self.room.enemies:
            enemy.draw(self.screen, self.camera)
        for particle in self.particles:
            particle.draw(self.screen, self.camera)
        self.player.draw(self.screen, self.camera, self.firing)
        self._draw_lighting()
        self.ui.hud(self.screen, self)
        if self.show_map:
            self.ui.dungeon_map(self.screen, self)
        if self.shake > 0:
            offset = random.randint(-int(self.shake * 7), int(self.shake * 7))
            canvas = self.screen.copy()
            self.screen.fill((8, 11, 20))
            self.screen.blit(canvas, (offset, -offset // 2))

    def _draw_lighting(self):
        layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        layer.fill((5, 8, 18, 30))
        lights = [(self.camera.apply(self.player.position), 120, (116, 188, 206))]
        for item in self.room.loot:
            if not item.collected:
                radius = 150 if item.kind == "diamond" else 68
                color = (72, 196, 224) if item.kind == "diamond" else (196, 154, 95)
                lights.append((self.camera.apply(item.position), radius, color))
        if self.current_room == "guardian":
            for enemy in self.room.enemies:
                if enemy.alive and enemy.kind == "guardian":
                    lights.append((self.camera.apply(enemy.position), 130, (65, 156, 207)))
        for point, radius, color in lights:
            x, y = round(point.x), round(point.y)
            for step in range(5, 0, -1):
                r = radius * step // 5
                alpha = max(1, 7 - step)
                pygame.draw.circle(layer, (*color, alpha), (x, y), r)
        self.screen.blit(layer, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

    def _draw_pause(self):
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((5, 8, 18, 180))
        self.screen.blit(shade, (0, 0))
        self.ui.text(self.screen, "PAUSED", (WIDTH // 2, 222), self.ui.large, (239, 225, 194), center=True)
        entries = ["Resume", "Save & Main Menu", "Return to Main Menu"]
        self._pause_rects = []
        for i, label in enumerate(entries):
            rect = pygame.Rect(WIDTH // 2 - 150, 325 + i * 65, 300, 50)
            self.ui.button(self.screen, label, rect, self.pause_selection == i)
            self._pause_rects.append(rect)
        self.ui.text(self.screen, "ESC resumes  |  Save is automatic at checkpoints", (WIDTH // 2, 554),
                     self.ui.small, (177, 190, 205), center=True)

    def _draw_end_screen(self, won):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 18, 218))
        self.screen.blit(overlay, (0, 0))
        if won:
            self.ui.text(self.screen, "MISSION COMPLETED", (WIDTH // 2, 210), self.ui.large,
                         (255, 222, 133), center=True)
            self.ui.text(self.screen, "THE LOST DIAMOND HAS BEEN RECOVERED!", (WIDTH // 2, 292),
                         self.ui.medium, (182, 238, 241), center=True)
            self.ui.text(self.screen, f"Final score  {self.player.score:06d}", (WIDTH // 2, 383),
                         self.ui.font, center=True)
            self.ui.text(self.screen, f"Enemies defeated  {self.player.defeated}", (WIDTH // 2, 418),
                         self.ui.font, center=True)
        else:
            self.ui.text(self.screen, "THE DUNGEON CLAIMS ANOTHER", (WIDTH // 2, 235),
                         self.ui.large, (239, 133, 129), center=True)
            self.ui.text(self.screen, f"Final score  {self.player.score:06d}", (WIDTH // 2, 335),
                         self.ui.font, center=True)
        self.ui.text(self.screen, "ENTER  Return to title     ESC  Exit", (WIDTH // 2, 516),
                     self.ui.font, (210, 216, 224), center=True)

    def _draw_instructions(self):
        self.ui.menu_background(self.screen, self.time)
        self.ui.panel(self.screen, pygame.Rect(245, 72, 790, 585), color=(10, 15, 27, 235))
        self.ui.text(self.screen, "FIELD GUIDE", (640, 122), self.ui.large, (242, 223, 180), center=True)
        lines = [
            ("W A S D", "Move through the dungeon (arrow keys also work)"),
            ("SHIFT", "Run"),
            ("MOUSE", "Aim and fire with the left button"),
            ("1 - 5", "Switch to an owned weapon"),
            ("R", "Reload the current weapon"),
            ("E", "Collect nearby loot, keys, and treasure"),
            ("M", "Open the dungeon chart"),
            ("ESC", "Pause the adventure"),
        ]
        y = 206
        for key, desc in lines:
            self.ui.text(self.screen, key, (325, y), self.ui.font, (135, 223, 226))
            self.ui.text(self.screen, desc, (470, y), self.ui.font, (222, 226, 232))
            y += 43
        self.ui.text(self.screen, "Find the key in the Watcher's Hall. Defeat the Astral Guardian",
                     (640, 570), self.ui.small, (255, 219, 148), center=True)
        self.ui.text(self.screen, "to reach the Diamond Reliquary.  Press ESC to return.",
                     (640, 596), self.ui.small, (255, 219, 148), center=True)

    def _draw_settings(self):
        self.ui.menu_background(self.screen, self.time)
        self.ui.text(self.screen, "SETTINGS", (WIDTH // 2, 190), self.ui.large,
                     (244, 224, 185), center=True)
        options = [("Music volume", self.audio.music_volume), ("Sound effects", self.audio.sfx_volume)]
        for index, (label, value) in enumerate(options):
            y = 320 + index * 90
            selected = index == self.settings_selection
            self.ui.text(self.screen, label, (385, y), self.ui.medium,
                         (140, 222, 227) if selected else (220, 224, 231), center=True)
            bar = pygame.Rect(600, y - 10, 290, 20)
            pygame.draw.rect(self.screen, (48, 56, 70), bar, border_radius=10)
            fill = bar.copy()
            fill.width = int(bar.width * value)
            pygame.draw.rect(self.screen, (94, 195, 205), fill, border_radius=10)
            self.ui.text(self.screen, f"{int(value * 100)}%", (930, y), self.ui.font, center=True)
        self.ui.text(self.screen, "UP / DOWN select   LEFT / RIGHT adjust   ESC return",
                     (WIDTH // 2, 530), self.ui.font, (185, 196, 210), center=True)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.04)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.render()
            pygame.display.flip()
        pygame.quit()


def self_test():
    """Run a fast headless smoke test for progression, collision, and weapon state."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    game = Game()
    game.new_game()
    assert game.player.health == 100
    assert game.dungeon.rooms["entrance"].visited
    game.player.position.update(47, 500)
    game._check_room_transition()
    assert game.current_room == "patrol"
    game.current_room = "armory"
    game.has_key = False
    game.player.position.update(WORLD_WIDTH - 47, 500)
    game._check_room_transition()
    assert game.current_room == "armory"
    game.has_key = True
    game.player.position.update(WORLD_WIDTH - 47, 500)
    game._check_room_transition()
    assert game.current_room == "treasure"
    game.current_room = "patrol"
    target, _, _ = game.dungeon.transition("patrol", (1580, 500), False, False)
    assert target == "entrance"
    target, _, message = game.dungeon.transition("armory", (1580, 500), False, False)
    assert target is None and message
    game.has_key = True
    target, _, _ = game.dungeon.transition("armory", (1580, 500), True, False)
    assert target == "treasure"
    game.guardian_defeated = False
    target, _, message = game.dungeon.transition("guardian", (1580, 500), True, False)
    assert target is None and message
    game.guardian_defeated = True
    target, _, _ = game.dungeon.transition("guardian", (1580, 500), True, True)
    assert target == "diamond"
    inventory = game.player.weapons
    for weapon_id in ("shotgun", "rifle", "laser", "energy"):
        inventory.add_weapon(weapon_id)
    for weapon_id in inventory.owned:
        inventory.current = weapon_id
        game.player.draw(game.screen, game.camera, firing=True)
    for room in game.dungeon.rooms.values():
        for enemy in room.enemies:
            enemy.draw(game.screen, game.camera)
    inventory.current = "shotgun"
    shots = inventory.fire((200, 200), (400, 200))
    assert len(shots) == 7 and inventory.magazine == 5
    game.player.health = 50
    game.player.heal(25)
    assert game.player.health == 75
    game.current_room = "entrance"
    game.save()
    game.mode = "menu"
    game.render()
    game.new_game()
    game.render()
    game.player.health = 91.25
    game.ui.hud(game.screen, game)
    game.player.health = 100
    game.show_map = True
    game.render()
    game.show_map = False
    for mode in ("paused", "instructions", "settings", "gameover", "victory"):
        game.mode = mode
        game.render()
    assert load_game(game)
    try:
        os.remove("lost_diamond_save.json")
    except OSError:
        pass
    pygame.quit()
    print("Self-test passed: movement model, weapons, key gates, boss gate, health, save/load.")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        Game().run()
