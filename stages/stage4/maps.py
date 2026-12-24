"""Stage 4 - The Forgotten Mosque: builds the maps."""
from __future__ import annotations

import pygame

from core.models import Interactable, Prop, StageMap
from stages.base import MapBuilder
from stages.props import fence, furn, grave, lamp, make_tree, rock
from stages.stage4.data import (
    BASEMENT_DOOR, CELL, CELLAR, CELLAR_START, HALL4, HALL4_START, LANTERNS, LOOK4, PICTURES4, SCONCES4, WINDOWS4, YARD4,
    YARD4_START, column)

R = pygame.Rect


class Stage4Maps(MapBuilder):
    def build(self, area: str) -> StageMap:
        st = {"basement": self._cellar, "interior": self._hall}.get(area, self._yard)()
        for ident, (label, rect, _) in LOOK4.get(area, LOOK4["exterior"]).items():
            if ident != "cell" or "switches_done" not in self.flags:
                st.interactables.append(Interactable(ident, label, rect.copy(), ident, draw=False))
        return st

    def _yard(self) -> StageMap:
        st = StageMap(4, "THE FORGOTTEN MOSQUE", "The Courtyard", YARD4_START, world_w=YARD4[0], world_h=YARD4[1])
        st.interactables = [Interactable("mosque_door", "Sealed Mosque Door", R(1140, 1044, 120, 44), "mosque_door", draw=False)]

        stones = [(330 + i % 3 * 120, 1250 + i // 3 * 106) for i in range(6)]
        st.props = [
            fence(300, 1160), fence(510, 1160),
            *[grave(x, y) for x, y in stones],
            Prop(R(1700, 1250, 150, 155), "well.png", (80, 80, 88), True),
            Prop(R(1960, 1310, 200, 132), "cart.png", (90, 70, 50), True), furn(1900, 1380, 54, 66, "barrel.png"),
            furn(520, 1010, 60, 60, "crate.png"), furn(1850, 1010, 54, 66, "barrel.png"), furn(1910, 1030, 62, 56, "crate_broken.png"),
            lamp(1086, 1770), lamp(1314, 1770), lamp(900, 1330), lamp(1500, 1330), lamp(1030, 1190), lamp(1370, 1190),
            lamp(560, 1640), lamp(1820, 1650), rock(620, 1690, 130, 90), rock(1560, 1680, 120, 84), rock(2050, 1120, 130, 90),
            make_tree(230, 960, 130, 230), make_tree(430, 860, 120, 210), make_tree(1920, 780, 130, 220), make_tree(2080, 900, 130, 230),
            make_tree(800, 1590, 120, 210), make_tree(1480, 1560, 110, 190), make_tree(1600, 1130, 120, 210),
            make_tree(200, 1520, 120, 210), make_tree(2100, 1590, 130, 220), make_tree(740, 1190, 110, 190),
        ]
        warm = (120, 80, 30)
        st.lights = [(870, 895, 84, warm), (1528, 895, 84, warm), (1580, 228, 54, warm), (1580, 395, 54, warm), (1580, 600, 54, warm)]
        if "mosque_open" in self.flags:
            st.lights.append((1200, 1000, 120, (124, 86, 38)))
        self.finish(st, [
            R(0, 0, YARD4[0], 730), R(588, 600, 1224, 466), R(0, 0, 130, YARD4[1]), R(2270, 0, 130, YARD4[1]),
            R(0, 1880, YARD4[0], 60)])
        return st

    def _hall(self) -> StageMap:
        I = Interactable
        st = StageMap(4, "THE FORGOTTEN MOSQUE", "The Prayer Hall", HALL4_START, world_w=HALL4[0], world_h=HALL4[1], indoor=True)
        carved = dict(color=(200, 190, 150), size=(56, 56), beacon=(80, 150, 150))
        st.interactables = [
            I("mosque_exit", "Exit To The Courtyard", R(1040, 1322, 120, 44), "mosque_exit", draw=False),
            I("basement_door", "Basement Door", R(BASEMENT_DOOR[0] - 56, BASEMENT_DOOR[1] - 24, 112, 40), "basement_door", draw=False),
            I("symbol_1", "Old Symbol 1", R(150, 800, 56, 56), "symbol_1", image="symbol_1.png", **carved),
            I("symbol_2", "Old Symbol 2", R(1852, 104, 56, 56), "symbol_2", image="symbol_2.png", **carved),
            I("symbol_3", "Old Symbol 3", R(287, 104, 56, 56), "symbol_3", image="symbol_3.png", **carved),
            I("old_book", "Old Book", R(1076, 246, 48, 40), "old_book", color=(120, 80, 50), image="old_book.png|note.png",
              size=(60, 60), beacon=(200, 180, 120)),
            I("hidden_drawing", "Hidden Drawing", R(866, 92, 128, 90), "hidden_drawing", draw=False, needs_light=True),
        ]
        pic = lambda name: self.assets.first(*PICTURES4[name])
        shelf = lambda x, y: furn(x, y, 92, 122, "bookshelf.png")
        st.props = [
            Prop(R(690, 320, 820, 820), pic("carpet"), (74, 22, 28), False, flat=True),
            Prop(R(1036, 6, 128, 190), pic("mihrab"), (30, 74, 82), False, flat=True),
            *[Prop(R(x - 34, 68, 68, 124), pic(f"window_{i % 3 + 1}"), (24, 48, 66), False, flat=True) for i, x in enumerate(WINDOWS4)],
            *[Prop(R(x - 14, 92, 28, 60), pic("sconce"), (150, 110, 60), False, flat=True) for x in SCONCES4],
            Prop(R(1184, 50, 124, 262), pic("minbar"), (92, 62, 40), True, hit=R(1194, 190, 104, 120)),
            Prop(R(408, 846, 128, 86), pic("basin"), (74, 86, 86), True, hit=R(406, 880, 132, 50)),
            *[Prop(R(x - 92, 716, 184, 168), pic("archway"), (74, 84, 80), True, hit=R(x - 70, 868, 6, 14)) for x in (317, 1835)],
            # these appear as soon as their picture exists
            Prop(R(830, 1200, 150, 100), "mosque_shoe_rack.png", (90, 66, 46), True, optional=True),
            Prop(R(1220, 1196, 110, 104), "mosque_book_stand.png", (90, 66, 46), True, optional=True),
            Prop(R(300, 1206, 120, 96), "mosque_jars.png", (110, 84, 60), True, optional=True),
            *[column(x, y) for x in (638, 1562) for y in (430, 760, 1090)],
            # library
            shelf(120, 330), shelf(216, 330), shelf(120, 560), shelf(216, 560), furn(380, 330, 140, 100, "table.png"),
            furn(424, 440, 50, 62, "chair.png"),
            # the imam's room
            Prop(R(1684, 330, 220, 150), "rug.png", (70, 40, 34), False, flat=True), furn(1744, 282, 84, 98, "armchair.png"),
            furn(1700, 340, 172, 116, "table.png"), furn(2000, 330, 84, 112, "cabinet.png"), furn(1930, 616, 150, 100, "sofa.png"),
            # ablution room and store
            furn(110, 1210, 62, 62, "crate.png"), furn(180, 1206, 54, 68, "barrel.png"), furn(450, 1200, 70, 88, "armchair.png"),
            furn(112, 1100, 84, 112, "cabinet.png"), furn(1676, 1210, 62, 62, "crate.png"), furn(1746, 1206, 54, 68, "barrel.png"),
            furn(1676, 1130, 62, 56, "crate_broken.png"), shelf(1672, 834), furn(2030, 1190, 62, 62, "crate.png"),
            furn(1970, 1216, 54, 68, "barrel.png"),
        ]
        glass, warm = (36, 62, 84), (124, 86, 40)
        st.lights = [(x, y - 6, 200, warm) for x, y in LANTERNS] + [(1100, 150, 110, (74, 56, 30))]
        st.lights += [(x, 130, 90, glass) for x in WINDOWS4]
        st.lights += [(x, 124, 64, (110, 72, 30)) for x in SCONCES4]
        st.lights.append((*BASEMENT_DOOR[:1], 830, 110, (70, 46, 120)))
        self.finish(st, [
            R(0, 0, HALL4[0], 196), R(0, 0, 96, HALL4[1]), R(2104, 0, 96, HALL4[1]),
            R(540, 60, 36, 430), R(540, 610, 36, 720), R(1624, 60, 36, 430), R(1624, 610, 36, 720),      # walls beside the hall
            R(60, 740, 202, 144), R(372, 740, 204, 144), R(1624, 740, 156, 144), R(1890, 740, 214, 144),  # walls of the lower rooms
            R(0, 1310, 1030, 90), R(1170, 1310, 1030, 90), R(1030, 1368, 140, 32)])
        return st

    def _cellar(self) -> StageMap:
        I = Interactable
        st = StageMap(4, "THE FORGOTTEN MOSQUE", "The Cellar", CELLAR_START, world_w=CELLAR[0], world_h=CELLAR[1], indoor=True)
        st.interactables = [
            *[I(f"switch_{i}", f"Breaker Switch {'ABC'[i - 1]}", R(x - 38, 100, 76, 90), "switch", color=(150, 60, 50),
                image=f"switch_{i}.png", size=(76, 92)) for i, x in ((1, 380), (2, 900), (3, 1420))],
            I("subject_file", "Subject 001 Records", R(212, 500, 56, 46), "subject_file", color=(210, 200, 160),
              image="subject_001_file.png|note.png", size=(56, 52), beacon=(200, 150, 80)),
            I("tower_key", "Signal Tower Key", R(876, 540, 48, 48), "tower_key", color=(215, 180, 70),
              image="tower_key.png|key.png", size=(50, 60), active=False, beacon=(90, 200, 220)),
            I("basement_exit", "Back Upstairs", R(842, 1120, 116, 40), "basement_exit", draw=False),
        ]
        st.plates = [R(300, 520, 130, 130), R(835, 720, 130, 130), R(1370, 520, 130, 130)]
        pic = lambda name: self.assets.first(*PICTURES4[name])
        flat = lambda name, x, y, w, h: Prop(R(x, y, w, h), pic(name), (66, 70, 76), False, flat=True)
        st.props = [
            flat("breaker_box", 480, 86, 70, 104), flat("breaker_box", 1284, 86, 70, 104), flat("valve", 262, 82, 58, 112),
            flat("grate", 1000, 1010, 150, 40), Prop(R(1470, 104, 88, 150), pic("shelf"), (66, 70, 76), True, hit=R(1472, 206, 82, 40)),
            *[column(x, y) for x in (600, 1200) for y in (500, 960)],
            furn(112, 150, 118, 104, "generator.png"), furn(150, 370, 150, 104, "table.png"),
            Prop(R(690, 104, 66, 72), "fusebox.png", (60, 60, 66), False, optional=True),
            furn(1560, 96, 46, 118, "locker.png"), furn(1608, 96, 46, 118, "locker.png"), furn(1656, 96, 46, 118, "locker.png"),
            furn(110, 1030, 54, 66, "barrel.png"), furn(168, 1036, 62, 60, "crate.png"), furn(112, 960, 62, 56, "crate_broken.png"),
            furn(1520, 990, 176, 100, "controlpanel.png"), furn(1630, 400, 54, 66, "barrel.png"), furn(1628, 330, 62, 62, "crate.png"),
        ]
        st.lights = [(x, 96, 130, (120, 40, 30)) for x in (380, 900, 1420)]
        st.lights += [(900, 1090, 150, (104, 78, 42)), (230, 400, 140, (100, 74, 40)), (900, 560, 170, (54, 64, 70)),
                      (1500, 860, 170, (104, 74, 36)), (420, 860, 170, (104, 74, 36)), (1320, 330, 150, (104, 74, 36)), (CELL[0], 130, 96, (58, 58, 86))]
        self.finish(st, [
            R(0, 0, CELLAR[0], 196), R(0, 0, 96, CELLAR[1]), R(1704, 0, 96, CELLAR[1]), R(0, 1110, 830, 90), R(970, 1110, 830, 90),
            R(830, 1168, 140, 32)])
        return st
