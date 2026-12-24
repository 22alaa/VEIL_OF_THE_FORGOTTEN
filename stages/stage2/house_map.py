"""The picture map of the abandoned house (assets/menu/stage2_house_map.png).

All numbers are pixels of the original drawing (1672 x 941); K is how much bigger it is in the game.
FLOOR   - where feet may stand (rooms, doorways, stairs)
THINGS  - furniture standing on the floor
Everything else is wall.  Press F3 in the game to see the result.
"""
from __future__ import annotations

import pygame

K = 1.5
SIZE = (2508, 1412)
STEP = 4                          # precision of the wall map

FLOOR = [    # x0, y0, x1, y1
    # living room                    dining room
    (142, 197, 600, 368), (1062, 185, 1488, 366),
    # their doors to the hall
    (529, 360, 559, 480), (1122, 360, 1156, 480),
    # study, the small writing room and the doors between them
    (200, 468, 512, 634), (92, 490, 182, 570), (45, 490, 92, 544), (176, 496, 206, 532),
    (440, 360, 472, 472), (506, 532, 534, 570),
    # library in the south-west and its door
    (442, 628, 470, 700), (446, 690, 500, 750), (292, 748, 500, 792), (346, 750, 424, 830),
    # great hall, stairs, front door
    (530, 470, 1060, 572), (1056, 470, 1164, 552), (1102, 470, 1162, 574), (662, 560, 1060, 670),
    (768, 430, 906, 480), (774, 200, 898, 440), (760, 660, 956, 724), (812, 715, 888, 800),
    # kitchen
    (1150, 518, 1206, 556), (1202, 482, 1450, 522), (1202, 482, 1342, 574),
    # behind the hidden passage: stairwell and the violet room
    (1168, 724, 1230, 780), (1222, 744, 1262, 780), (1256, 738, 1462, 802), (1334, 722, 1462, 802),
    (1432, 796, 1552, 834),
]
THINGS = [
    (138, 185, 166, 306), (138, 306, 182, 372),                                                  # living room
    (282, 226, 334, 262), (346, 226, 456, 258), (462, 232, 488, 262), (360, 296, 444, 332),
    (480, 300, 526, 346), (292, 318, 342, 346), (564, 210, 602, 318), (540, 185, 560, 226),
    (1164, 212, 1368, 322), (1438, 200, 1482, 232), (1450, 240, 1490, 348), (1056, 348, 1112, 372),   # dining room
    (290, 510, 386, 556), (268, 506, 292, 532), (322, 556, 350, 582), (212, 566, 254, 590),       # study
    (376, 566, 424, 596), (198, 618, 230, 640),
    (984, 604, 1062, 672), (1030, 542, 1100, 592), (662, 560, 682, 604), (668, 628, 698, 660),     # hall
    (666, 440, 716, 474), (944, 440, 1000, 480),
    (768, 708, 796, 740), (900, 708, 924, 740),
    (1344, 540, 1384, 580), (1462, 770, 1542, 804),                                               # kitchen, violet room
]


def _world(r) -> pygame.Rect:
    x0, y0, x1, y1 = (round(v * K) for v in r)
    return pygame.Rect(x0, y0, x1 - x0, y1 - y0)


def at(x: float, y: float, w: float = 0, h: float = 0) -> pygame.Rect:
    """A rectangle of the drawing, in world pixels."""
    return pygame.Rect(round(x * K), round(y * K), round(w * K), round(h * K))


def spot(x: float, y: float) -> tuple[int, int]:
    """A point of the drawing where feet stand -> Noah's position."""
    return round(x * K), round(y * K) - 16


_walls: list = []


def walls() -> list:
    """Everything that is not floor, as a short list of rectangles."""
    if _walls:
        return list(_walls)
    s = round(STEP * K)
    cols, rows = SIZE[0] // s + 1, SIZE[1] // s + 1
    mask = pygame.Mask((cols, rows))
    for rects, value in ((FLOOR, 1), (THINGS, 0)):
        for r in rects:
            w = _world(r)
            for y in range(max(0, w.top // s), min(rows, w.bottom // s)):
                for x in range(max(0, w.left // s), min(cols, w.right // s)):
                    mask.set_at((x, y), value)
    open_runs: dict = {}
    for y in range(rows + 1):
        runs = set()
        if y < rows:
            x = 0
            while x < cols:
                if mask.get_at((x, y)):
                    x += 1
                    continue
                x0 = x
                while x < cols and not mask.get_at((x, y)):
                    x += 1
                runs.add((x0, x))
        for run in [k for k in open_runs if k not in runs]:
            y0 = open_runs.pop(run)
            _walls.append(pygame.Rect(run[0] * s, y0 * s, (run[1] - run[0]) * s, (y - y0) * s))
        for run in runs:
            open_runs.setdefault(run, y)
    return list(_walls)
