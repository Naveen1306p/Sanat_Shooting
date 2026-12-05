"""Player, enemy, projectile, and particle entities."""

import math
import random

import pygame

from settings import ENEMY_STATS, PLAYER_RADIUS, WORLD_HEIGHT, WORLD_WIDTH
from weapons import draw_weapon


def _draw_humanoid(surface, position, facing, palette, kind, phase, weapon_id, firing=False):
    """Draw a detailed top-down human silhouette oriented toward its weapon."""
    direction = pygame.Vector2(facing)
    if not direction.length_squared():
        direction.update(1, 0)
    angle = math.degrees(math.atan2(direction.y, direction.x))
    center = pygame.Vector2(position)

    def point(forward, side=0):
        offset = pygame.Vector2(forward, side).rotate(angle)
        return round(center.x + offset.x), round(center.y + offset.y)

    def polygon(points, color):
        pygame.draw.polygon(surface, color, [point(x, y) for x, y in points])

    armor, armor_light, skin, cloth = palette
    bob = math.sin(phase) * 1.4
    stride = math.sin(phase) * 3
    x, y = round(center.x), round(center.y)
    pygame.draw.ellipse(surface, (12, 14, 23), (x - 23, y + 9, 46, 16))

    for side in (-1, 1):
        leg_stride = stride if side < 0 else -stride
        hip = point(-8 + bob, side * 5)
        knee = point(-15 + leg_stride, side * 7)
        boot = point(-18 + leg_stride, side * 7)
        pygame.draw.line(surface, cloth, hip, knee, 7)
        pygame.draw.line(surface, (30, 34, 43), knee, boot, 7)
        pygame.draw.circle(surface, (44, 47, 54), boot, 4)

    polygon([(-12, -9), (-2, -11), (1, 11), (-12, 9)], (48, 52, 61))
    polygon([(-10, -10), (5, -12), (13, -7), (16, 0), (13, 7), (5, 12), (-10, 10)], armor)
    polygon([(-4, -7), (6, -8), (12, -4), (12, 4), (6, 8), (-4, 7)], armor_light)
    pygame.draw.line(surface, (238, 203, 140), point(-2, 0), point(9, 0), 2)
    for side in (-1, 1):
        pygame.draw.circle(surface, armor_light, point(7, side * 9), 4)

    pygame.draw.circle(surface, skin, point(15, 0), 8)
    pygame.draw.circle(surface, (49, 39, 38), point(18, -5), 4)
    pygame.draw.circle(surface, (49, 39, 38), point(18, 5), 4)
    pygame.draw.circle(surface, (247, 224, 187), point(17, -3), 1)
    pygame.draw.circle(surface, (247, 224, 187), point(17, 3), 1)
    pygame.draw.circle(surface, (235, 190, 145), point(22, 0), 2)
    if kind == "hunter":
        polygon([(8, -7), (18, -9), (25, -5), (21, 0), (11, 0)], (61, 47, 80))
    elif kind in ("patrol", "guard", "heavy"):
        pygame.draw.line(surface, (212, 184, 127), point(12, -6), point(18, -7), 3)
        pygame.draw.line(surface, (212, 184, 127), point(18, -7), point(22, 0), 3)
        pygame.draw.line(surface, (212, 184, 127), point(22, 0), point(18, 7), 3)
        pygame.draw.line(surface, (212, 184, 127), point(18, 7), point(12, 6), 3)
        pygame.draw.circle(surface, (213, 183, 128), point(15, 0), 9, 2)
    if kind == "heavy":
        polygon([(-7, -13), (5, -15), (10, -10), (4, -7), (-7, -8)], (122, 80, 70))
        polygon([(-7, 13), (5, 15), (10, 10), (4, 7), (-7, 8)], (122, 80, 70))

    shoulder = point(5, -9)
    elbow = point(11, -7 + stride * 0.25)
    hand = point(15, -1 + stride * 0.18)
    pygame.draw.line(surface, armor, shoulder, elbow, 6)
    pygame.draw.line(surface, skin, elbow, hand, 4)
    pygame.draw.circle(surface, skin, hand, 3)
    draw_weapon(surface, hand, direction, weapon_id, firing)


def move_with_obstacles(position, velocity, dt, radius, obstacles):
    proposed_x = pygame.Vector2(position.x + velocity.x * dt, position.y)
    if not any(rect.inflate(radius * 2, radius * 2).collidepoint(proposed_x) for rect in obstacles):
        position.x = max(radius + 28, min(WORLD_WIDTH - radius - 28, proposed_x.x))
    proposed_y = pygame.Vector2(position.x, position.y + velocity.y * dt)
    if not any(rect.inflate(radius * 2, radius * 2).collidepoint(proposed_y) for rect in obstacles):
        position.y = max(radius + 28, min(WORLD_HEIGHT - radius - 28, proposed_y.y))


class Projectile:
    def __init__(self, position, direction, speed, damage, color, radius, owner, life=2.2):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(direction) * speed
        self.damage = damage
        self.color = color
        self.radius = radius
        self.owner = owner
        self.life = life
        self.alive = True

    def update(self, dt, obstacles, player=None, enemies=None):
        self.life -= dt
        self.position += self.velocity * dt
        if self.life <= 0 or not (0 <= self.position.x <= WORLD_WIDTH and 0 <= self.position.y <= WORLD_HEIGHT):
            self.alive = False
            return None
        if any(rect.collidepoint(self.position) for rect in obstacles):
            self.alive = False
            return None
        if self.owner == "enemy" and player:
            if self.position.distance_squared_to(player.position) < (self.radius + player.radius) ** 2:
                self.alive = False
                player.take_damage(self.damage)
                return ("player", self.position)
        elif self.owner == "player" and enemies:
            for enemy in enemies:
                if enemy.alive and self.position.distance_squared_to(enemy.position) < (self.radius + enemy.radius) ** 2:
                    self.alive = False
                    enemy.take_damage(self.damage)
                    return ("enemy", self.position)
        return None

    def draw(self, surface, camera):
        point = camera.apply(self.position)
        pygame.draw.circle(surface, self.color, point, self.radius + 3)
        pygame.draw.circle(surface, (255, 255, 235), point, max(2, self.radius - 1))


class Player:
    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2()
        self.radius = PLAYER_RADIUS
        self.health = 100
        self.max_health = 100
        self.invulnerability = 0.0
        self.facing = pygame.Vector2(1, 0)
        self.walk_time = 0.0
        self.score = 0
        self.defeated = 0
        self.weapons = None

    def update(self, dt, keys, obstacles):
        direction = pygame.Vector2(
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP]),
        )
        if direction.length_squared():
            direction = direction.normalize()
        speed = 305 if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else 225
        self.velocity += (direction * speed - self.velocity) * min(1, dt * 13)
        move_with_obstacles(self.position, self.velocity, dt, self.radius, obstacles)
        if direction.length_squared():
            self.walk_time += dt * (13 if speed > 225 else 9)
        self.invulnerability = max(0, self.invulnerability - dt)

    def aim_at(self, world_point):
        delta = pygame.Vector2(world_point) - self.position
        if delta.length_squared():
            self.facing = delta.normalize()

    def take_damage(self, amount):
        if self.invulnerability > 0:
            return False
        self.health = max(0, self.health - amount)
        self.invulnerability = 0.68
        return True

    def heal(self, amount):
        old = self.health
        self.health = min(self.max_health, self.health + amount)
        return self.health - old

    def draw(self, surface, camera, firing=False):
        point = camera.apply(self.position)
        if self.invulnerability and int(self.invulnerability * 18) % 2:
            return
        weapon_id = self.weapons.current if self.weapons else "pistol"
        _draw_humanoid(surface, point, self.facing, ((43, 123, 123), (77, 183, 166),
                                                       (230, 184, 143), (42, 48, 63)),
                       "hero", self.walk_time, weapon_id, firing)


class Enemy:
    def __init__(self, kind, position, index=0):
        stats = ENEMY_STATS[kind]
        self.kind = kind
        self.position = pygame.Vector2(position)
        self.origin = pygame.Vector2(position)
        self.radius = 34 if kind == "guardian" else (24 if kind == "heavy" else 19)
        self.max_health = stats["health"]
        self.health = self.max_health
        self.speed = stats["speed"]
        self.damage = stats["damage"]
        self.detection = stats["range"]
        self.color = stats["color"]
        self.score_value = stats["score"]
        self.fire_timer = random.uniform(0.35, 1.2)
        self.pattern_timer = 0
        self.phase = random.random() * math.tau
        self.alive = True
        self.index = index
        self.bob = random.random() * math.tau
        self.alerted = False
        self.facing = pygame.Vector2(1, 0)

    def update(self, dt, player, obstacles, projectiles):
        if not self.alive:
            return
        self.fire_timer -= dt
        self.phase += dt
        self.bob += dt * 5
        delta = player.position - self.position
        distance = delta.length()
        if distance < self.detection and distance > 1:
            direction = delta.normalize()
            self.facing = direction
            if self.kind == "guardian":
                if distance > 240:
                    move_with_obstacles(self.position, direction * self.speed, dt, self.radius, obstacles)
                elif distance < 165:
                    move_with_obstacles(self.position, -direction * self.speed * 0.65, dt, self.radius, obstacles)
            elif self.kind == "hunter" or distance > (185 if self.kind in ("patrol", "heavy") else 250):
                move_with_obstacles(self.position, direction * self.speed, dt, self.radius, obstacles)
            else:
                strafe = pygame.Vector2(-direction.y, direction.x)
                move_with_obstacles(self.position, strafe * self.speed * 0.35, dt, self.radius, obstacles)
            if distance < 520 and self.fire_timer <= 0:
                self._attack(player, projectiles)
        else:
            wander = pygame.Vector2(math.cos(self.phase + self.index), math.sin(self.phase * 0.73 + self.index))
            if wander.length_squared():
                self.facing = wander.normalize()
            if self.kind == "guard":
                toward_origin = self.origin - self.position
                if toward_origin.length() > 100:
                    wander = toward_origin.normalize()
                else:
                    wander *= 0.27
            move_with_obstacles(self.position, wander * self.speed * 0.34, dt, self.radius, obstacles)

    def _attack(self, player, projectiles):
        aim = (player.position - self.position).normalize()
        if self.kind == "guardian":
            # Alternate a tight aimed burst with a broad, dodgeable radial volley.
            if int(self.phase / 3.2) % 2 == 0:
                for angle in (-0.23, 0, 0.23):
                    direction = aim.rotate_rad(angle)
                    projectiles.append(Projectile(self.position, direction, 330, self.damage, (255, 92, 130), 8, "enemy"))
                self.fire_timer = 1.05
            else:
                for i in range(12):
                    direction = pygame.Vector2(1, 0).rotate(i * 30 + self.phase * 40)
                    projectiles.append(Projectile(self.position, direction, 245, self.damage * 0.72, (122, 224, 255), 7, "enemy"))
                self.fire_timer = 2.0
        else:
            projectiles.append(Projectile(self.position, aim, 310 if self.kind == "heavy" else 365,
                                          self.damage, (255, 105, 110), 6, "enemy"))
            self.fire_timer = 1.5 if self.kind == "heavy" else random.uniform(1.0, 1.8)

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.alive = False
            return True
        return False

    def draw(self, surface, camera):
        if not self.alive:
            return
        if self.kind != "guardian":
            palettes = {
                "patrol": ((133, 65, 58), (184, 91, 68), (207, 159, 126), (51, 43, 48)),
                "guard": ((159, 112, 52), (218, 164, 83), (207, 159, 126), (59, 49, 43)),
                "hunter": ((100, 67, 133), (146, 97, 185), (198, 147, 122), (44, 39, 57)),
                "heavy": ((103, 54, 59), (157, 77, 73), (191, 142, 113), (49, 43, 48)),
            }
            _draw_humanoid(surface, camera.apply(self.position), self.facing, palettes[self.kind],
                           self.kind, self.bob, "rifle" if self.kind in ("patrol", "hunter") else "pistol")
            if self.health < self.max_health:
                point = camera.apply(self.position)
                width = self.radius * 2
                rect = pygame.Rect(round(point.x) - width // 2, round(point.y) - self.radius - 12, width, 5)
                pygame.draw.rect(surface, (38, 25, 35), rect, border_radius=3)
                fill = rect.copy()
                fill.width = max(0, round(width * self.health / self.max_health))
                pygame.draw.rect(surface, (242, 82, 94), fill, border_radius=3)
            return
        point = camera.apply(self.position)
        x, y = round(point.x), round(point.y + math.sin(self.bob) * 1.5)
        pygame.draw.ellipse(surface, (13, 15, 26), (x - self.radius, y + self.radius - 4, self.radius * 2, 13))
        pygame.draw.circle(surface, (35, 37, 54), (x, y + 2), self.radius + 2)
        pygame.draw.circle(surface, self.color, (x, y), self.radius)
        pygame.draw.circle(surface, tuple(min(255, c + 32) for c in self.color),
                           (x - self.radius // 3, y - self.radius // 3), max(4, self.radius // 3))
        if self.kind == "guardian":
            for angle in range(0, 360, 45):
                p = pygame.Vector2(self.radius + 10, 0).rotate(angle + self.phase * 20) + (x, y)
                pygame.draw.circle(surface, (152, 238, 255), (round(p.x), round(p.y)), 4)
            pygame.draw.circle(surface, (227, 250, 255), (x, y), 10)
        else:
            pygame.draw.circle(surface, (255, 219, 161), (x + 5, y - 3), max(2, self.radius // 7))
            pygame.draw.line(surface, (45, 39, 54), (x - 5, y + 4), (x + 9, y + 5), 3)
        if self.health < self.max_health or self.kind == "guardian":
            width = self.radius * 2
            rect = pygame.Rect(x - width // 2, y - self.radius - 12, width, 5)
            pygame.draw.rect(surface, (38, 25, 35), rect, border_radius=3)
            fill = rect.copy()
            fill.width = max(0, round(width * self.health / self.max_health))
            pygame.draw.rect(surface, (242, 82, 94), fill, border_radius=3)


class Particle:
    def __init__(self, position, color):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(random.uniform(-115, 115), random.uniform(-115, 115))
        self.life = random.uniform(0.25, 0.6)
        self.max_life = self.life
        self.color = color

    def update(self, dt):
        self.position += self.velocity * dt
        self.velocity *= 0.91
        self.life -= dt

    def draw(self, surface, camera):
        if self.life > 0:
            p = camera.apply(self.position)
            radius = max(1, round(4 * self.life / self.max_life))
            pygame.draw.circle(surface, self.color, (round(p.x), round(p.y)), radius)
