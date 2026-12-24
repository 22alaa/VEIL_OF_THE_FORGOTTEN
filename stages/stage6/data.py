"""Stage 6 - The Final Transmission: places, words and picture names."""
from __future__ import annotations

import pygame

R = pygame.Rect
NAMES = {1: "Capacitor", 2: "Coil", 3: "Crystal"}
COLORS = {1: (230, 150, 70), 2: (200, 110, 70), 3: (120, 210, 230)}
CHASE_TIME = 24.0
YARD6, YARD6_START = (2600, 2060), (652, 1930)              # assets/tiles/stage6_yard.png
FENCE_Y = 1490                                              # foot of the fence around the compound
GATE6 = R(1150, FENCE_Y - 150, 300, 150)                    # the sliding gate
STATION_STEPS = (1553, 1200)
K6 = 4 / 3                                                  # tower_interior.png is measured at 1500 x 900
TOWER_IN = (2000, 1200)
INSIDE = (1000, 990)                                        # where Noah stands after walking through the door
CHASE_START = (870, 400)                                    # Noah, in front of the control desk
CHASE_WATCHER = (1000, 990)                                 # the Whisper comes in through the door

# what is painted on the floor of the station and cannot be walked through (picture pixels: x, y, w, h)
SOLID6 = [
    (0, 0, 1500, 186), (155, 0, 650, 212), (634, 226, 38, 22), (828, 206, 36, 22),                      # desks, chairs
    (1165, 100, 335, 140), (1138, 236, 45, 30), (1290, 224, 50, 42), (1335, 262, 52, 42),               # generator, cans
    (1403, 200, 97, 120), (1425, 250, 75, 110), (1360, 345, 140, 145), (1322, 420, 26, 24),             # right side
    (1400, 495, 100, 95), (1364, 514, 26, 24), (1378, 604, 122, 44), (1412, 645, 88, 110), (1440, 0, 60, 900),
    (0, 0, 70, 900), (70, 190, 75, 92), (70, 280, 42, 66), (60, 326, 94, 112), (70, 430, 78, 110),      # left side
    (76, 520, 42, 80), (134, 560, 66, 54), (92, 606, 38, 46), (68, 704, 30, 98),
    (0, 838, 680, 62), (820, 838, 680, 62), (660, 796, 180, 104), (262, 800, 48, 60), (1198, 802, 48, 60)]

# things that only tell something: ident -> (label, trigger, lines)
LOOK6 = {
    "tower_out": {
        "convoy": ("Army Convoy", R(1890, 1716, 420, 40), ["Three cars, all facing away from the tower. None of them made it.",
                                                           "Every radio is still tuned to 09.97."]),
        "warning_sign": ("Warning Sign", R(1080, 1590, 70, 40), ["SIGNAL STATION - PROJECT VEIL. TURN BACK.",
                                                                 "Under it, in a child's handwriting: 'please don't'."]),
        "tower_foot": ("Foot Of The Tower", R(880, 1118, 200, 34), ["The metal is humming. I can feel it in my teeth.",
                                                                    "It is not a radio tower. It is an eraser."]),
        "drums": ("Burnt Files", R(520, 1262, 120, 40), ["They burned the archive in these barrels before they left.",
                                                         "One corner survived: '...subject 007 volunteered.'"]),
    },
    "tower_in": {
        "tape_reels": ("Tape Reels", R(880, 270, 80, 34), ["The reels are turning. They have been recording for years.",
                                                           "I hear my own footsteps coming in through the door."]),
        "workbench": ("Workbench", R(1776, 480, 40, 150), ["A half-finished music box and a tiny screwdriver.",
                                                           "Somebody was making a present between two shifts."]),
        "old_lockers": ("Equipment Racks", R(1080, 254, 200, 30), ["A label on every drive: a family name from the village.",
                                                                   "Their memories were never destroyed. They are stored here."]),
    },
}

BEACON = (979, 132)
SCREENS = (R(626, 142, 66, 42), R(1090, 140, 52, 38))        # the two monitors of the control desk
REELS = ((876, 160), (914, 160))
DOOR6 = R(908, 1066, 184, 118)                               # the steel door of the station
WATCHED = ((1290, 1800), (760, 1700), (1900, 1840), (1300, 1610))   # where something stands during lightning

# where an enemy may appear
ENEMY_SPOTS = [(300, 420), (1000, 480), (1640, 440), (300, 880), (1000, 960), (1640, 900), (680, 860), (1290, 520)]
