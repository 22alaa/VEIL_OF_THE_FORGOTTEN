"""Stage 1 - The Awakening: places, words and picture names."""
from __future__ import annotations

import pygame

R = pygame.Rect
SIZE = (2200, 1400)
START = (430, 1112)
GATE = (1240, 344)                    # middle of the gate, at its foot
WALL_FOOT = 312                       # nobody walks above this line: the village wall

# things that only tell something: ident -> (label, trigger, lines)
LOOK = {
    "cart": ("Broken Cart", R(196, 960, 190, 60), ["Suitcases, a doll, a wedding dress. Somebody left in a hurry.",
                                                   "The wheel marks lead out of the village. The footprints do not."]),
    "sign": ("Old Signpost", R(872, 640, 70, 50), ["EVERSHADE - 200 steps.", "Under it, scratched with a nail: DO NOT."]),
    "well": ("Old Well", R(1652, 800, 110, 60), ["The rope is wet, but the bucket is dry.",
                                                 "Far below, someone is humming. It stops when I listen."]),
    "house": ("Boarded House", R(1720, 600, 100, 40), ["The door is nailed shut. From the inside."]),
    "grave": ("Nameless Grave", R(226, 704, 84, 34), ["The stone has a date, but no name.",
                                                      "October 17, 2097. That is... today?"]),
}

WARN = (1075, 900, 190)                      # the first warning waits here (x, y, radius)
SHADOWS = [(1330, 1012), (780, 1010)]          # where the Watcher stands between the trees during the warning
WINDOWS = [(330, 176, 34), (655, 168, 30), (985, 180, 32), (1530, 168, 30), (1888, 106, 40), (1782, 180, 30)]
TRAIL = [(1040, 770), (1048, 725), (1054, 690), (1068, 650), (1088, 610), (1118, 572), (1156, 536), (1194, 502),
         (1220, 462), (1234, 424), (1240, 386)]
GATE_TIME = 5.4
