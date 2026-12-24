"""Stage 4 - The Forgotten Mosque: places, words and picture names."""
from __future__ import annotations

import pygame

from core.models import Prop

R = pygame.Rect
YARD4, YARD4_START = (2400, 1940), (1200, 1820)                 # assets/tiles/stage4_yard.png
MOSQUE_STEPS = (1200, 1112)
HALL4, HALL4_START = (2200, 1400), (1100, 1250)                 # assets/tiles/stage4_hall.png
BASEMENT_DOOR = (2000, 888)                                     # foot of the door with the three hollows
CELLAR, CELLAR_START = (1800, 1200), (900, 1056)                # assets/tiles/stage4_cellar.png
CELL = (1166, 194)                                              # the barred cell in the wall of the cellar
LANTERNS = ((890, 520), (1310, 520), (890, 900), (1310, 900), (1100, 700), (430, 600), (1950, 540), (330, 1130), (1870, 1130))

# Every picture of this stage: the first name that exists in assets/ is used, so an own picture only needs the first name.
PICTURES4 = {
    "carpet": ("mosque_carpet.png", "mosque4_carpet.png"), "mihrab": ("mosque_mihrab.png", "mosque4_mihrab.png"),
    "minbar": ("mosque_minbar.png", "mosque4_minbar.png"), "sconce": ("mosque_wall_lamp.png", "mosque4_sconce.png"),
    "archway": ("mosque_archway.png", "mosque4_archway.png"), "basin": ("mosque_basin.png", "mosque4_basin.png"),
    "window_1": ("mosque_window.png", "mosque4_window_1.png"), "window_2": ("mosque_window.png", "mosque4_window_2.png"),
    "window_3": ("mosque_window.png", "mosque4_window_3.png"), "stairs_door": ("basement_door_open.png", "mosque4_stairs_door.png"),
    "door_open": ("mosque_door_open.png", "mosque4_door_open.png"), "breaker_box": ("cellar_breaker_box.png", "cellar4_breaker_box.png"),
    "shelf": ("cellar_shelf.png", "cellar4_shelf.png"), "valve": ("cellar_valve.png", "cellar4_valve.png"),
    "grate": ("cellar_grate.png", "cellar4_grate.png"), "bulb": ("cellar_bulb.png", "cellar4_bulb.png"),
    "cell": ("cellar_cell.png", "cellar4_cell.png"), "cell_open": ("cellar_cell_open.png", "cellar4_cell_open.png"),
}
WINDOWS4 = (200, 430, 664, 790, 1380, 1500, 1760, 2000)         # middle of every window of the hall
SCONCES4 = (727, 1326, 1560, 258, 1938)                         # small lamps on the wall between them
BULBS4 = ((420, 860), (1500, 860), (1320, 330))                 # hanging bulbs of the cellar (the flame)

# things that only tell something: ident -> (label, trigger, lines)
LOOK4 = {
    "exterior": {
        "cemetery": ("Old Cemetery", R(330, 1450, 330, 40), ["Every stone faces the same way.", "Someone still keeps them clean."]),
        "yard_well": ("Well", R(1716, 1370, 120, 50), ["Clean, cold water.", "It is the first clean thing I have seen in Evershade."]),
        "mosque_wall": ("Cracked Wall", R(700, 1054, 170, 34), ["Warm light behind the glass. No footsteps inside.",
                                                                "Whoever lit those lamps has been gone for a long time."]),
    },
    "interior": {
        "mihrab": ("Mihrab", R(1040, 190, 110, 30), ["The niche still points the way. The stone is warm.",
                                                     "For the first time tonight, nothing is whispering."]),
        "minbar": ("Minbar", R(1200, 304, 88, 24), ["The wood is worn smooth by a hundred years of footsteps.",
                                                    "The last sermon is still folded on the top step. Its date: October 16."]),
        "ablution": ("Ablution Taps", R(396, 926, 132, 24), ["The water still runs.", "The floor is wet. Somebody washed here tonight."]),
        "imam_desk": ("Imam's Desk", R(1700, 440, 172, 30), ["'They came with their machine and asked us to forget.'",
                                                             "'So I wrote down every name in the village. All of them. Even the child's.'"]),
        "name_books": ("Books Of Names", R(120, 440, 190, 28), ["Hundreds of names, page after page.",
                                                                "One is written twice: Noah. Beside it: 'He asked to forget. Forgive him.'"]),
    },
    "basement": {
        "cell": ("Barred Cell", R(1100, 190, 132, 30), ["Behind the bars somebody is standing. It does not move.",
                                                        "It turns toward me. There is nothing where its face should be."]),
        "cellar_desk": ("Work Table", R(150, 470, 150, 30), ["Wires, burnt gloves, a cup of tea.",
                                                             "The note says: 'It follows sound and warmth. It does not understand electricity.'"]),
    },
}


def column(x: int, base: int) -> Prop:
    """A stone column; (x, base) is the middle of its foot."""
    return Prop(R(x - 38, base - 214, 76, 214), "column.png", (96, 90, 82), True, hit=R(x - 25, base - 26, 50, 24))


# breaker -> the cable painted on the floor of the cellar
CABLES = {"switch_1": ((380, 188), (380, 300), (365, 300), (365, 500)),
          "switch_2": ((900, 188), (900, 430), (835, 430), (835, 620), (900, 620), (900, 700)),
          "switch_3": ((1420, 188), (1420, 300), (1435, 300), (1435, 500))}
DOOR4 = R(1148, 896, 104, 156)                                       # the inner door of the mosque
# the walls of the hall that show their front (x, y, w, h), for an own mosque_wall.png
FRONTS4 = (R(96, 66, 444, 130), R(576, 66, 1048, 130), R(1660, 66, 444, 130), R(96, 766, 166, 118), R(372, 766, 168, 118),
           R(1660, 766, 120, 118), R(1890, 766, 214, 118))

# where an enemy may appear
ENEMY_SPOTS = [(250, 300), (1560, 280), (250, 860), (1560, 860), (900, 300), (740, 560), (1060, 560), (1166, 260), (420, 1040)]

# the answers of the puzzles
FREQ_CODE = "0997"                                    # mosque door speaker (09.97 MHz)
SYMBOL_ORDER = [3, 1, 2]                              # lamp, star, crescent
SWITCH_ORDER = ["switch_2", "switch_3", "switch_1"]   # middle, right, left

SYMBOL_INFO = {1: ("Star", "an eight-pointed star"),
               2: ("Crescent", "a slender crescent"),
               3: ("Lamp", "a hanging lamp")}
ROMAN = {1: "I", 2: "II", 3: "III"}
