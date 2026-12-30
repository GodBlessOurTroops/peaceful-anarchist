# Edit this file to change the levels. The game plays them from top to bottom.
#
#   width     : how long the level is, in pixels
#   platforms : (x, y, tiles_wide, tiles_tall)  - one tile is 64 px, the ground is y = 600
#   pits      : (x where it starts, width)
#   enemies   : (left end, right end) of the walk on the ground,
#               or (left, right, y) to walk on a platform whose top is y
#   door      : x of the exit
#
# A jump goes about 150 px up and 270 px forward.

LEVELS = [
    {   # 1: learn to jump and shoot
        "width": 2944,
        "platforms": [
            (520, 520, 2, 1),
            (900, 520, 2, 1),
            (1060, 430, 3, 1),
            (1950, 520, 2, 1),
            (2150, 430, 3, 1),
        ],
        "pits": [(1400, 140)],
        "enemies": [(1650, 1850)],
        "door": 2800,
    },
    {   # 2: wider pits, more enemies
        "width": 4416,
        "platforms": [
            (350, 500, 2, 1),
            (1640, 500, 2, 1),
            (2300, 520, 2, 1),
            (2500, 420, 3, 1),
            (3500, 520, 2, 1),
            (3700, 440, 2, 2),
        ],
        "pits": [(700, 160), (1500, 420), (2900, 180)],
        "enemies": [(950, 1300), (2050, 2250), (2500, 2800), (3150, 3400), (3950, 4200)],
        "door": 4280,
    },
    {   # 3: platforming over long pits
        "width": 5888,
        "platforms": [
            (1220, 500, 2, 1),
            (1470, 440, 2, 1),
            (2000, 430, 4, 1),
            (3120, 520, 1, 1),
            (3320, 450, 1, 1),
            (3520, 380, 2, 1),
            (3760, 460, 1, 1),
            (4350, 520, 2, 1),
        ],
        "pits": [(600, 200), (1100, 600), (2400, 220), (3000, 900), (4700, 210)],
        "enemies": [(850, 1050), (1750, 2150), (2020, 2230, 430), (2700, 2950),
                    (3950, 4250), (5000, 5300), (5350, 5600)],
        "door": 5750,
    },
]