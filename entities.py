import math
import random
import pygame as pg

from settings import ground_y
from sound import play_sound


def load_sprite_frames(path, num_frames):
    sheet = pg.image.load(path).convert_alpha()
    frame_width = sheet.get_width() // num_frames
    frame_height = sheet.get_height()

    frames = []
    for i in range(num_frames):
        frame_rect = pg.Rect(i * frame_width, 0, frame_width, frame_height)
        frames.append(sheet.subsurface(frame_rect))
    return frames


# ---------------- Bullets ----------------
class Bullet:
    def __init__(self, x, y, direction):
        self.x = float(x)
        self.direction = direction
        self.rect = pg.Rect(0, 0, 14, 4)
        self.rect.center = (x, y)
        self.life = 0.7                  # seconds, so it has a limited range

    def update(self, dt):
        self.x += self.direction * 900 * dt
        self.rect.centerx = round(self.x)
        self.life -= dt


# ---------------- Player ----------------
class Player(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        self.animations = {
            "idle": load_sprite_frames("assets/Cowboy_1/Idle.png", num_frames=6),
            "run": load_sprite_frames("assets/Cowboy_1/Run.png", num_frames=12),
            "jump": load_sprite_frames("assets/Cowboy_1/Jump.png", num_frames=10),
            "shoot": load_sprite_frames("assets/Cowboy_1/Shot.png", num_frames=4),
        }

        self.animation_speeds = {
            "idle": 0.15,
            "run": 0.08,
            "jump": 0.07,
            "shoot": 0.07,
        }

        self.state = "idle"
        self.frame_index = 0
        self.animation_timer = 0.0
        self.facing_right = True
        self.shoot_timer = 0.0      # > 0 while the shot animation is playing

        self.image = self.animations[self.state][self.frame_index]
        # Collision box fits the cowboy, not the whole 128x128 frame
        self.rect = pg.Rect(0, 0, 30, 72)
        self.rect.midbottom = pos
        # Exact position as floats (Rect only stores whole pixels)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        # Movement & jump physics
        self.speed = 300
        self.vel_y = 0
        self.gravity = 1400
        self.jump_speed = -650
        self.on_ground = True

    def handle_input(self, dt, platforms, world_width):
        keys = pg.key.get_pressed()
        dx = 0

        if keys[pg.K_LEFT] or keys[pg.K_a]:
            dx = -1
            self.facing_right = False
        elif keys[pg.K_RIGHT] or keys[pg.K_d]:
            dx = 1
            self.facing_right = True

        if (keys[pg.K_SPACE] or keys[pg.K_w] or keys[pg.K_UP]) and self.on_ground:
            self.vel_y = self.jump_speed
            self.on_ground = False
            play_sound("jump")

        # --- X axis movement & horizontal collision ---
        self.x += dx * self.speed * dt
        self.x = max(0, min(self.x, world_width - self.rect.width))
        self.rect.x = round(self.x)

        for plat in platforms:
            if self.rect.colliderect(plat):
                if dx > 0:
                    self.rect.right = plat.left
                elif dx < 0:
                    self.rect.left = plat.right
                self.x = float(self.rect.x)

        # --- Y axis movement & vertical collision ---
        self.vel_y += self.gravity * dt
        self.y += self.vel_y * dt
        self.rect.y = round(self.y)

        for plat in platforms:
            if self.rect.colliderect(plat):
                if self.vel_y > 0:          # falling -> land on top
                    self.rect.bottom = plat.top
                elif self.vel_y < 0:        # rising -> hit underside
                    self.rect.top = plat.bottom
                self.vel_y = 0
                self.y = float(self.rect.y)

        # Standing on something = ground or a platform is 1 px below the feet
        feet = self.rect.move(0, 1)
        self.on_ground = self.vel_y >= 0 and feet.collidelist(platforms) != -1
        if self.on_ground:
            self.vel_y = 0
            self.y = float(self.rect.y)

        # State priority: shoot > jump > run > idle
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        if self.shoot_timer > 0:
            new_state = "shoot"
        elif not self.on_ground:
            new_state = "jump"
        elif dx != 0:
            new_state = "run"
        else:
            new_state = "idle"

        if new_state != self.state:
            self.state = new_state
            self.frame_index = 0
            self.animation_timer = 0.0

    def animate(self, dt):
        frames = self.animations[self.state]
        frame_duration = self.animation_speeds[self.state]

        self.animation_timer += dt
        if self.animation_timer >= frame_duration:
            self.animation_timer -= frame_duration
            if self.state == "jump":
                self.frame_index = min(self.frame_index + 1, len(frames) - 1)
            else:
                self.frame_index = (self.frame_index + 1) % len(frames)

        frame = frames[self.frame_index]
        if not self.facing_right:
            frame = pg.transform.flip(frame, True, False)
        self.image = frame

    def shoot(self):
        """Fire a bullet, unless the last shot is still playing."""
        if self.shoot_timer > 0:
            return None
        self.shoot_timer = 0.28          # 4 frames x 0.07 s
        self.state = "shoot"
        self.frame_index = 0
        self.animation_timer = 0.0
        play_sound("shoot")
        direction = 1 if self.facing_right else -1
        return Bullet(self.rect.centerx + 48 * direction, self.rect.bottom - 56, direction)

    def update(self, dt, platforms, world_width):
        self.handle_input(dt, platforms, world_width)
        self.animate(dt)


# ---------------- Enemies ----------------
class EnemyBullet:
    """A projectile fired by an enemy toward the player's position."""
    def __init__(self, x, y, target_x, target_y):
        self.x = float(x)
        self.y = float(y)
        dx = target_x - x
        dy = target_y - y
        length = max(1.0, math.hypot(dx, dy))
        self.vx = dx / length * 520
        self.vy = dy / length * 520
        self.rect = pg.Rect(0, 0, 12, 7)
        self.rect.center = (round(self.x), round(self.y))
        self.life = 1.8

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rect.center = (round(self.x), round(self.y))
        self.life -= dt


class Enemy:
    def __init__(self, left, right, floor=ground_y):
        # Soldier_1 sprites are horizontal strips of 128x128 animation frames.
        self.animations = {
            "idle": load_sprite_frames("assets/Soldier_1/Idle.png", num_frames=7),
            "walk": load_sprite_frames("assets/Soldier_1/Walk.png", num_frames=7),
            "shoot": load_sprite_frames("assets/Soldier_1/Shot_1.png", num_frames=4),
        }
        self.animation_speeds = {"idle": 0.14, "walk": 0.10, "shoot": 0.075}
        self.state = "walk"
        self.frame_index = 0
        self.animation_timer = 0.0
        self.shoot_timer = random.uniform(0.35, 1.0)
        self.shot_animation_timer = 0.0
        self.shot_facing_right = False

        self.left = left
        self.right = right
        self.x = float(right)
        self.direction = -1
        self.speed = 100
        self.rect = pg.Rect(0, 0, 34, 74)
        self.rect.midbottom = (right, floor)

    def update(self, dt, player):
        self.x += self.direction * self.speed * dt
        if self.x <= self.left:
            self.x, self.direction = self.left, 1
        elif self.x >= self.right:
            self.x, self.direction = self.right, -1
        self.rect.centerx = round(self.x)

        self.shoot_timer -= dt
        self.shot_animation_timer = max(0.0, self.shot_animation_timer - dt)
        can_see_player = abs(player.rect.centerx - self.rect.centerx) <= 650
        if can_see_player and self.shoot_timer <= 0:
            self.shoot_timer = 1.45
            self.shot_animation_timer = 0.30
            self.state = "shoot"
            self.frame_index = 0
            self.animation_timer = 0.0
            self.shot_facing_right = player.rect.centerx >= self.rect.centerx
            direction = 1 if self.shot_facing_right else -1
            muzzle_x = self.rect.centerx + direction * 48
            muzzle_y = self.rect.centery - 8
            play_sound("shoot")
            return EnemyBullet(muzzle_x, muzzle_y, player.rect.centerx, player.rect.centery)
        return None

    def draw(self, surface, camera_x, dt):
        if self.shot_animation_timer > 0:
            state = "shoot"
        else:
            state = "walk"
        if state != self.state:
            self.state = state
            self.frame_index = 0
            self.animation_timer = 0.0

        frames = self.animations[self.state]
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speeds[self.state]:
            self.animation_timer -= self.animation_speeds[self.state]
            self.frame_index = (self.frame_index + 1) % len(frames)

        frame = frames[self.frame_index]
        # Soldier artwork faces right by default; flip to face left.
        facing_right = self.direction > 0
        if self.shot_animation_timer > 0:
            # During a shot, face the player rather than the patrol direction.
            facing_right = self.shot_facing_right
        if not facing_right:
            frame = pg.transform.flip(frame, True, False)
        image_rect = frame.get_rect(midbottom=self.rect.midbottom)
        surface.blit(frame, image_rect.move(-camera_x, 0))
