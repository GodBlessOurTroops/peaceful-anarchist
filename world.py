import pygame as pg

from levels import LEVELS
from settings import TILE_DRAW, TILE_SIZE, game_height, ground_y


# ---------------- Background, tileset and goal ----------------
def get_tile(tileset, row, col):
    """Cut one tile out of the tileset and scale it up."""
    tile = tileset.subsurface((col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    return pg.transform.scale(tile, (TILE_DRAW, TILE_DRAW))


def load_world_assets():
    """Load the background, terrain tiles, and exit door (call after set_mode)."""
    bg = pg.image.load(
        "assets/GrassLand/Background/GrassLand_Background_Guide.png"
    ).convert()
    bg = pg.transform.scale(bg, (bg.get_width() * 4, bg.get_height() * 4))
    bg_width = bg.get_width()                # 1472
    bg_y = game_height - bg.get_height()     # align bottom (-32)

    tileset = pg.image.load(
        "assets/GrassLand/Terrain/Grassland_Terrain_47Tiles.png"
    ).convert_alpha()
    # Each entry is (left, middle, right)
    tiles = {
        name: [get_tile(tileset, row, col) for col in range(3)]
        for name, row in (("top", 0), ("middle", 1), ("bottom", 2), ("single", 3))
    }

    door_image = pg.image.load("assets/GrassLand/Props/GrassLand_Entry_3.png").convert_alpha()
    door_image = pg.transform.scale(door_image, (TILE_DRAW, TILE_DRAW * 2))

    return {
        "bg": bg,
        "bg_width": bg_width,
        "bg_y": bg_y,
        "tiles": tiles,
        "door_image": door_image,
    }


def render_platform_surface(rect, tiles):
    """Pre-render one platform, choosing edge and corner tiles by position."""
    surf = pg.Surface((rect.width, rect.height), pg.SRCALPHA)
    for y in range(0, rect.height, TILE_DRAW):
        if rect.height == TILE_DRAW:
            row = tiles["single"]
        elif y == 0:
            row = tiles["top"]
        elif y == rect.height - TILE_DRAW:
            row = tiles["bottom"]
        else:
            row = tiles["middle"]

        for x in range(0, rect.width, TILE_DRAW):
            if x == 0:
                tile = row[0]
            elif x == rect.width - TILE_DRAW:
                tile = row[2]
            else:
                tile = row[1]
            surf.blit(tile, (x, y))
    return surf


# ---------------- Level building ----------------
def build_level(number, assets):
    """Build platforms, pits, ground blocks, and exit door for one level."""
    level = LEVELS[number]
    world_width = level["width"]
    pits = sorted(level["pits"])
    platforms = [
        pg.Rect(x, y, TILE_DRAW * wide, TILE_DRAW * tall)
        for x, y, wide, tall in level["platforms"]
    ]
    platform_surfs = [(render_platform_surface(r, assets["tiles"]), r) for r in platforms]

    # The ground is made of solid blocks filling the space between the pits
    ground_rects = []
    start = 0
    for pit_x, pit_width in pits + [(world_width, 0)]:
        ground_rects.append(pg.Rect(start, ground_y, pit_x - start, game_height - ground_y))
        start = pit_x + pit_width
    solid_rects = platforms + ground_rects

    door_rect = assets["door_image"].get_rect(midbottom=(level["door"], ground_y))
    door_trigger = door_rect.inflate(-32, 0)   # you have to actually step into it

    return {
        "number": number,
        "world_width": world_width,
        "platforms": platforms,
        "pits": pits,
        "platform_surfs": platform_surfs,
        "solid_rects": solid_rects,
        "door_rect": door_rect,
        "door_trigger": door_trigger,
        "enemy_spawns": level["enemies"],
    }
