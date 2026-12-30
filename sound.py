import pygame as pg

SOUNDS = {}
audio = {
    "music": {"volume": 7, "muted": False},
    "sfx": {"volume": 7, "muted": False},
}


def init_sound():
    if not pg.mixer.get_init():
        return
    SOUNDS.update({
        "jump": pg.mixer.Sound("assets/audio/jump.wav"),
        "shoot": pg.mixer.Sound("assets/audio/shoot.wav"),
        "hit": pg.mixer.Sound("assets/audio/hit.wav"),
        "win": pg.mixer.Sound("assets/audio/win.wav"),
        "lose": pg.mixer.Sound("assets/audio/lose.wav"),
    })
    pg.mixer.music.load("assets/audio/music.wav")
    pg.mixer.music.play(loops=-1)
    apply_volume()


def apply_volume():
    if not pg.mixer.get_init():
        return
    music_cfg = audio["music"]
    sfx_cfg = audio["sfx"]
    pg.mixer.music.set_volume(0.0 if music_cfg["muted"] else music_cfg["volume"] / 10)
    sfx_level = 0.0 if sfx_cfg["muted"] else sfx_cfg["volume"] / 10
    for sound in SOUNDS.values():
        sound.set_volume(sfx_level)


def change_volume(kind, step):
    audio[kind]["volume"] = max(0, min(10, audio[kind]["volume"] + step))
    audio[kind]["muted"] = False
    apply_volume()


def toggle_mute(kind):
    audio[kind]["muted"] = not audio[kind]["muted"]
    apply_volume()


def play_sound(name):
    if name in SOUNDS:
        SOUNDS[name].play()
