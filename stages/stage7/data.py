"""Stage 7 - The Truth Beyond the Veil: places, words and picture names."""
from __future__ import annotations

import math

import pygame

R = pygame.Rect
AREAS = {"core_outside": "The Facility", "core_entry": "The Descent", "core_archive": "The Memory Archive",
         "core_chamber": "The Observation Chamber", "core_heart": "The Heart Of The Veil"}
YARD7, YARD7_START = (2400, 1760), (580, 1640)             # assets/tiles/stage7_yard.png
BUNKER = R(700, 520, 1000, 500)                             # the building; its gate is in the middle, at the foot
ROOM, HEART = (1800, 1200), (2000, 1520)                    # assets/tiles/core_room1..4.png
DOOR_X = {"core_entry": 900, "core_archive": 900, "core_chamber": 1460}     # the vault door in the north wall
CENTER, RADIUS = (1000, 760), (760, 560)                    # the round platform of the last room
SOUTH = {"core_heart": (1000, 1262)}                        # where Noah comes in (other rooms: (900, 1046))
DOCS = {    # ident: (title, text, position, picture)
    "core_doc_a": ("Admission Log", "Oct 12, 2097. Dr. Hale admits the first patients.", (250, 262), "patient_file_1.png"),
    "core_doc_b": ("Consent Form", "Oct 14, 2097. Noah volunteers, to help them forget their pain.", (1510, 262),
                   "patient_file_2.png"),
    "core_doc_c": ("Incident Report", "Oct 17, 2097. The Veil spreads to the village. Lily is inside.", (250, 990),
                   "patient_file_3.png"),
    "core_doc_d": ("Reset Order", "Oct 18, 2097. Erase Noah. Seven attempts: 001 to 007.", (1510, 990),
                   "subject_001_file.png"),
}
ANCHORS = {"core_anchor_1": (1000, 330), "core_anchor_2": (1540, 930), "core_anchor_3": (460, 930)}    # the pedestals
CLOCK = R(1045, 62, 130, 130)                              # the stopped clock on the wall of the archive
ARCS = [R(640, 420, 40, 300), R(1320, 420, 40, 300), R(740, 1040, 520, 40)]                         # electric floor lines
MEMORIES = ["Lily's laugh. I signed the form because she asked me to help people.",
            "03:17. She called my name. I locked the chamber with her inside.",
            "I asked them to erase it. Seven times. It kept what I threw away."]

# Every picture of this stage: the first name that exists in assets/ is used, so a new picture only needs the first name.
PICTURES = {
    "bunker": ("core_bunker.png", "core7_bunker.png"), "container": ("core_container.png", "core7_container.png"),
    "pod": ("core_pod.png", "core7_pod.png"), "pod_broken": ("core_pod_broken.png", "core7_pod_broken.png"),
    "tank": ("core_tank.png", "core7_tank.png"), "machine": ("core_machine.png", "core7_machine.png"),
    "chair": ("core_chair.png", "core7_chair.png"), "screens": ("core_screens.png", "core7_screens.png"),
    "coil": ("core_coil.png", "core7_coil.png"), "server": ("core_server.png", "core_rack.png"),
    "clock": ("core_clock.png", "core7_clock.png"),
    "gate_closed": ("core_gate_closed.png",), "gate_open": ("core_gate_open.png", "core7_gate_open.png"),
    "vault_closed": ("core_vault_closed.png", "core7_vault_closed.png"), "vault_open": ("core_vault_open.png", "core7_vault_open.png"),
}

# things that only tell something: ident -> (label, trigger, lines)
LOOK7 = {
    "core_outside": {
        "core_boxes": ("Sealed Container", R(370, 1096, 280, 34), ["Children's shoes. School books. A whole village, packed and numbered.",
                                                                   "The delivery date is October 18."]),
        "core_supply": ("Coolant Tanks", R(1716, 1018, 230, 30), ["Still cold. Something down there has been running all this time."]),
    },
    "core_entry": {
        "core_lift": ("The Lift", R(852, 1074, 96, 40), ["The lift does not answer any more.", "The only way out is forward."]),
        "core_tags": ("Locked Lockers", R(110, 206, 150, 26), ["Seven lockers. Seven names scratched off. The same hand every time.",
                                                               "Mine."]),
        "core_capsule": ("Glass Capsules", R(1050, 440, 130, 28), ["Somebody is floating inside. No... it is only a shape. A memory of a person.",
                                                                   "The capsule on the other side was broken from within."]),
    },
    "core_archive": {
        "core_racks": ("Memory Racks", R(1050, 520, 560, 24), ["Every light is a memory somebody asked to lose.",
                                                               "One drive is warm. The label says: LILY, AGE 7, BIRTHDAY."]),
        "core_clock": ("Stopped Clock", R(1056, 190, 110, 26), ["Every clock down here shows the same time.",
                                                                "Somebody wanted to be reminded of it."]),
    },
    "core_chamber": {
        "core_beds": ("Seven Beds", R(130, 660, 260, 26), ["Seven beds. The straps have been opened from the inside.",
                                                           "All of them fit me."]),
        "core_glass": ("Observation Window", R(640, 196, 420, 24), ["The glass is fogged from the other side.",
                                                                    "When I step closer, something behind it steps closer too."]),
        "core_extractor": ("Memory Machine", R(1130, 690, 130, 28), ["The helmet still fits.", "I remember the sound it makes. I remember asking them to turn it on."]),
    },
    "core_heart": {},
}


def ellipse_walls() -> list:
    """The edge of the round platform, as rows of rectangles left and right of it."""
    (cx, cy), (rx, ry), walls = CENTER, (RADIUS[0] - 22, RADIUS[1] - 16), []
    for y in range(cy - ry, cy + ry, 20):
        half = rx * math.sqrt(max(0.0, 1.0 - ((y + 10 - cy) / ry) ** 2))
        half = int(max(half, 66 if y > cy else 0))
        walls += [R(0, y, cx - half, 20), R(cx + half, y, HEART[0] - cx - half, 20)]
    bottom = cy + ry
    return walls + [R(0, 0, HEART[0], cy - ry), R(0, bottom, cx - 66, 400), R(cx + 66, bottom, 1000, 400), R(0, 1488, HEART[0], 32)]


GATE7 = R(BUNKER.x + 396, BUNKER.y + 292, 208, 204)      # the roller gate of the facility
ROOM_ART = {"core_entry": 1, "core_archive": 2, "core_chamber": 3, "core_heart": 4}
GLASS = R(534, 54, 672, 124)                     # the window of the observation chamber
BOARD_FRAMES = [R(444 + i * 74, 84, 58, 66) for i in range(4)]
ORDER = ("patient_file_1.png", "patient_file_2.png", "patient_file_3.png", "subject_001_file.png")
CYAN, RED, WARM = (44, 104, 126), (140, 26, 20), (120, 82, 38)

# where an enemy may appear
ENEMY_SPOTS = [(1000, 1180), (560, 700), (1440, 700), (780, 480), (1220, 480), (620, 1060), (1380, 1060), (1000, 440)]
