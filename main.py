import os
import sys
import pygame as pg

# Make the relative "assets/..." paths work no matter where the game is started from
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from entities import Enemy, Player
from levels import LEVELS
from menu import draw_end_screen, draw_menu, menu_buttons
from settings import DEBUG_PLATFORMS, START_POS, game_height, game_width
from sound import init_sound, play_sound, toggle_mute
from world import build_level, load_world_assets


def quit_game():
    pg.quit()
    sys.exit()


def load_level(number, assets):
    """Build everything for one level and put the player at its start."""
    level = build_level(number, assets)
    player = Player(START_POS)
    level["player"] = player
    level["all_sprites"] = pg.sprite.Group(player)
    level["enemies"] = [Enemy(*patrol) for patrol in level["enemy_spawns"]]
    level["bullets"] = []
    level["enemy_bullets"] = []
    return level


def main():
    # ---------------- Initialize window ----------------
    pg.mixer.pre_init(44100, -16, 1, 512)   # small buffer = less sound delay
    pg.init()
    windows = pg.display.set_mode((game_width, game_height))
    pg.display.set_caption("Game")
    clock = pg.time.Clock()
    font = pg.font.SysFont("Arial", 32)
    big_font = pg.font.SysFont("Arial", 72)

    init_sound()
    assets = load_world_assets()
    current = load_level(0, assets)
    game_state = "menu"
    paused_frame = None     # picture of the game, shown behind the pause menu

    def start_level(number):
        nonlocal current, game_state
        current = load_level(number, assets)
        game_state = "playing"

    def set_state(state):
        nonlocal game_state
        game_state = state

    # ---------------- Main loop ----------------
    while True:
        # Cap dt so a lag spike (e.g. dragging the window) can't push you through platforms
        dt = min(clock.tick(60) / 1000.0, 1 / 30)
        mouse_pos = pg.mouse.get_pos()

        for event in pg.event.get():
            if event.type == pg.QUIT:
                quit_game()

            if event.type == pg.KEYDOWN and event.key == pg.K_m:   # M = mute music
                toggle_mute("music")

            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                if game_state == "playing":
                    paused_frame = windows.copy()
                    game_state = "paused"
                elif game_state == "paused":
                    game_state = "playing"
                elif game_state != "menu":      # from the win / game over screens
                    game_state = "menu"

            elif game_state in ("menu", "paused"):
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    buttons = menu_buttons(game_state, start_level, set_state, quit_game)
                    for rect, _, action in buttons:
                        if rect.collidepoint(event.pos):
                            action()
                            break

            elif game_state == "playing":
                key_shot = event.type == pg.KEYDOWN and event.key in (pg.K_f, pg.K_j)
                mouse_shot = event.type == pg.MOUSEBUTTONDOWN and event.button == 1
                if key_shot or mouse_shot:
                    bullet = current["player"].shoot()
                    if bullet:
                        current["bullets"].append(bullet)

            elif game_state in ("level_complete", "won", "game_over"):
                if event.type == pg.KEYDOWN and event.key in (pg.K_r, pg.K_RETURN):
                    if game_state == "level_complete":
                        start_level(current["number"] + 1)
                    elif game_state == "won":
                        start_level(0)
                    else:
                        start_level(current["number"])       # retry the same level

        if game_state in ("menu", "paused"):
            buttons = menu_buttons(game_state, start_level, set_state, quit_game)
            draw_menu(windows, game_state, mouse_pos, paused_frame, font, big_font, buttons)

        elif game_state == "playing":
            player = current["player"]
            enemies = current["enemies"]
            bullets = current["bullets"]
            enemy_bullets = current["enemy_bullets"]
            solid_rects = current["solid_rects"]
            world_width = current["world_width"]

            # 1) Physics / animation
            current["all_sprites"].update(dt, solid_rects, world_width)

            for bullet in bullets[:]:
                bullet.update(dt)
                target = bullet.rect.collidelist([enemy.rect for enemy in enemies])
                if target != -1:
                    enemies.pop(target)
                    play_sound("hit")
                    bullets.remove(bullet)
                elif bullet.life <= 0 or bullet.rect.collidelist(solid_rects) != -1:
                    bullets.remove(bullet)

            for enemy in enemies[:]:
                enemy_bullet = enemy.update(dt, player)
                if enemy_bullet:
                    enemy_bullets.append(enemy_bullet)
                if player.rect.colliderect(enemy.rect):
                    if player.vel_y > 0 and player.rect.bottom - enemy.rect.top < 25:
                        enemies.remove(enemy)          # stomped from above
                        player.vel_y = -400            # small bounce
                        play_sound("hit")
                    else:
                        game_state = "game_over"

            # Enemy projectiles travel toward the player and are stopped by platforms.
            for bullet in enemy_bullets[:]:
                bullet.update(dt)
                if bullet.rect.colliderect(player.rect):
                    enemy_bullets.remove(bullet)
                    game_state = "game_over"
                elif bullet.life <= 0 or bullet.rect.collidelist(solid_rects) != -1:
                    enemy_bullets.remove(bullet)

            # 2) Clamped camera
            camera_x = player.rect.centerx - game_width // 2
            camera_x = max(0, min(camera_x, world_width - game_width))

            # 3) Tiled background
            bg_width = assets["bg_width"]
            start_x = -(camera_x % bg_width)
            for x in range(start_x, game_width, bg_width):
                windows.blit(assets["bg"], (x, assets["bg_y"]))

            # Paint the pits over the background's grass
            for pit_x, pit_width in current["pits"]:
                pg.draw.rect(windows, (30, 42, 82), (pit_x - camera_x, 560, pit_width, game_height - 560))

            # 4) Draw platforms (only visible ones)
            screen_rect = windows.get_rect()
            for surf, rect in current["platform_surfs"]:
                draw_rect = rect.move(-camera_x, 0)
                if screen_rect.colliderect(draw_rect):
                    windows.blit(surf, draw_rect)

            if DEBUG_PLATFORMS:
                for plat in current["platforms"]:
                    pg.draw.rect(windows, (255, 0, 0), plat.move(-camera_x, 0), 2)

            # Exit door (drawn before the player so he walks in front of it)
            windows.blit(assets["door_image"], current["door_rect"].move(-camera_x, 0))

            for enemy in enemies:
                enemy.draw(windows, camera_x, dt)

            for bullet in enemy_bullets:
                pg.draw.rect(windows, (235, 75, 55), bullet.rect.move(-camera_x, 0), border_radius=3)

            for bullet in bullets:
                pg.draw.rect(windows, (255, 220, 90), bullet.rect.move(-camera_x, 0))

            # 5) Player shifted by camera
            image_rect = player.image.get_rect(midbottom=player.rect.midbottom)
            windows.blit(player.image, image_rect.move(-camera_x, 0))

            hint = font.render(
                f"Level {current['number'] + 1}/{len(LEVELS)}    F or click: shoot    Avoid enemy fire    Esc: pause",
                True,
                (20, 20, 40),
            )
            windows.blit(hint, (16, 12))

            if game_state == "playing":
                if player.rect.colliderect(current["door_trigger"]):
                    last = current["number"] == len(LEVELS) - 1
                    game_state = "won" if last else "level_complete"
                elif player.rect.top > game_height:      # fell into a pit
                    game_state = "game_over"

            if game_state != "playing":                  # the game just ended
                play_sound("lose" if game_state == "game_over" else "win")

        elif game_state in ("level_complete", "won", "game_over"):
            draw_end_screen(windows, game_state, current["number"], font, big_font)

        pg.display.flip()


if __name__ == "__main__":
    main()
