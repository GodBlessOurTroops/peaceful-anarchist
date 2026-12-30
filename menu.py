import pygame as pg

from levels import LEVELS
from settings import game_height, game_width
from sound import audio, change_volume, toggle_mute


# ---------------- Menus and text ----------------
def make_button(label, center_x, center_y, width, action):
    rect = pg.Rect(0, 0, width, 56)
    rect.center = (center_x, center_y)
    return rect, label, action


def sound_buttons(top):
    """The two rows of volume controls, used by both menus."""
    buttons = []
    for row, kind in enumerate(("music", "sfx")):
        y = top + row * 70
        mute_label = "Unmute" if audio[kind]["muted"] else "Mute"
        buttons += [
            make_button("-", 610, y, 56, lambda k=kind: change_volume(k, -1)),
            make_button("+", 770, y, 56, lambda k=kind: change_volume(k, 1)),
            make_button(mute_label, 900, y, 160, lambda k=kind: toggle_mute(k)),
        ]
    return buttons


def menu_buttons(game_state, start_level, set_state, quit_game):
    """Every button of the current screen as (rect, label, action)."""
    middle = game_width // 2
    if game_state == "menu":
        first_x = middle - (len(LEVELS) - 1) * 110
        buttons = [
            make_button(f"Level {n + 1}", first_x + n * 220, 300, 190, lambda n=n: start_level(n))
            for n in range(len(LEVELS))
        ]
        buttons += sound_buttons(440)
        buttons.append(make_button("Exit", middle, 640, 260, quit_game))
        return buttons
    if game_state == "paused":
        buttons = [make_button("Resume", middle, 270, 260, lambda: set_state("playing"))]
        buttons += sound_buttons(380)
        buttons.append(make_button("Main menu", middle, 560, 260, lambda: set_state("menu")))
        return buttons
    return []


def draw_text(surface, text, text_font, center):
    text_surf = text_font.render(text, True, (255, 255, 255))
    surface.blit(text_surf, text_surf.get_rect(center=center))


def draw_menu(surface, game_state, mouse_pos, paused_frame, font, big_font, buttons):
    if game_state == "menu":
        surface.fill((30, 30, 30))
        draw_text(surface, "Peaceful Anarchist", big_font, (game_width // 2, 140))
        draw_text(surface, "Choose a level", font, (game_width // 2, 230))
        sound_top = 440
    else:
        surface.blit(paused_frame, (0, 0))
        shade = pg.Surface((game_width, game_height), pg.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        surface.blit(shade, (0, 0))
        draw_text(surface, "Paused", big_font, (game_width // 2, 160))
        sound_top = 380

    for row, (kind, name) in enumerate((("music", "Music"), ("sfx", "Effects"))):
        y = sound_top + row * 70
        draw_text(surface, name, font, (470, y))
        draw_text(surface, f"{audio[kind]['volume'] * 10}%", font, (690, y))

    for rect, label, _ in buttons:
        color = (170, 170, 170) if rect.collidepoint(mouse_pos) else (100, 100, 100)
        pg.draw.rect(surface, color, rect, border_radius=8)
        draw_text(surface, label, font, rect.center)


def draw_end_screen(surface, game_state, level_number, font, big_font):
    title, prompt = {
        "level_complete": (f"Level {level_number + 1} complete!", "Press Enter for the next level"),
        "won": ("You win!", "Press Enter to play again"),
        "game_over": ("Game over", "Press R or Enter to retry"),
    }[game_state]
    surface.fill((30, 30, 30))
    for text, text_font, y in (
        (title, big_font, game_height // 2 - 40),
        (prompt, font, game_height // 2 + 50),
    ):
        draw_text(surface, text, text_font, (game_width // 2, y))
    draw_text(surface, "Esc: main menu", font, (game_width // 2, game_height // 2 + 110))
