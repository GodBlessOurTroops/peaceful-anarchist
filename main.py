import pygame as pg
import sys

# Game variables
game_width = 1280
game_height = 800
ground_y = 650


def load_sprite_frames(path, num_frames):
    sheet = pg.image.load(path).convert_alpha()
    frame_width = sheet.get_width() // num_frames
    frame_height = sheet.get_height()

    frames = []
    for i in range(num_frames):
        frame_rect = pg.Rect(i * frame_width, 0, frame_width, frame_height)
        frames.append(sheet.subsurface(frame_rect))
    return frames


# Initialize the window before calling .convert() / .convert_alpha()
pg.init()
windows = pg.display.set_mode((game_width, game_height))
pg.display.set_caption("Game")
clock = pg.time.Clock()
font = pg.font.SysFont("Arial", 32)

game_state = "menu"
start_button = pg.Rect(0,0,200,60)
start_button.center = (game_width // 2, game_height // 2)


# Images
background_image = pg.transform.scale(
    pg.image.load("assets/Background_grassy.png").convert(),
    (game_width, game_height),
)


class Player(pg.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        self.animations = {
            "idle": load_sprite_frames("assets/Cowboy_1/Idle.png", num_frames=6),
            "run": load_sprite_frames("assets/Cowboy_1/Run.png", num_frames=12),
            "jump": load_sprite_frames("assets/Cowboy_1/Jump.png", num_frames=10),
        }

        self.animation_speeds = {
            "idle": 0.15,
            "run": 0.08,
            "jump": 0.07,
        }

        self.state = "idle"
        self.frame_index = 0
        self.animation_timer = 0.0
        self.facing_right = True

        self.image = self.animations[self.state][self.frame_index]
        self.rect = self.image.get_rect(midbottom=pos)
        self.ground_y = pos[1]

        # Movement & jump physics
        self.speed = 300
        self.vel_y = 0
        self.gravity = 1400
        self.jump_speed = -550
        self.on_ground = True

    def handle_input(self, dt):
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

        # Horizontal movement & screen bounds
        self.rect.x += dx * self.speed * dt
        self.rect.clamp_ip(windows.get_rect())

        # Vertical movement & floor check
        self.vel_y += self.gravity * dt
        self.rect.y += self.vel_y * dt

        if self.rect.bottom >= self.ground_y:
            self.rect.bottom = self.ground_y
            self.vel_y = 0
            self.on_ground = True

        # State priority: jump > run > idle
        if not self.on_ground:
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

        bottom_center = self.rect.midbottom
        self.image = frame
        self.rect = self.image.get_rect(midbottom=bottom_center)

    def update(self, dt):
        self.handle_input(dt)
        self.animate(dt)


player = Player((400, ground_y))
all_sprites = pg.sprite.Group(player)

while True:
    dt = clock.tick(60) / 1000.0

    mouse_pos = pg.mouse.get_pos()

    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            exit()

        if game_state == "menu":
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if start_button.collidepoint(mouse_pos):
                    game_state = "playing"

    if game_state == "menu":
        windows.fill((30, 30, 30))
        # Draw Start button with hover effect
        color = (170, 170, 170) if start_button.collidepoint(mouse_pos) else (100, 100, 100)
        pg.draw.rect(windows, color, start_button, border_radius=8)

        # Center the text inside the button
        text_surf = font.render("Start", True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=start_button.center)
        windows.blit(text_surf, text_rect)

    elif game_state == "playing":


        all_sprites.update(dt)

        windows.blit(background_image, (0, 0))
        all_sprites.draw(windows)
    pg.display.flip()