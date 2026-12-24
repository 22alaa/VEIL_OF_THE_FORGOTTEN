"""Stage 7 - The Truth Beyond the Veil: builds the maps."""
from __future__ import annotations

import pygame

from core.models import Interactable, Prop, StageMap
from stages.base import MapBuilder
from stages.props import drum, furn, hospital_bed, lamp, make_tree, rock, wire
from stages.stage7.data import (
    ANCHORS, AREAS, BUNKER, CENTER, CLOCK, CYAN, DOCS, DOOR_X, HEART, LOOK7, PICTURES, RED, ROOM, SOUTH, WARM, YARD7,
    YARD7_START, ellipse_walls)

R = pygame.Rect


class Stage7Maps(MapBuilder):
    def build(self, area: str = "core_entry") -> StageMap:
        area = area if area in AREAS else "core_entry"
        f, heart = self.flags, area == "core_heart"
        size = HEART if heart else ROOM
        if area == "core_outside":
            return self._yard()
        st = StageMap(7, "THE TRUTH BEYOND THE VEIL", AREAS[area], SOUTH.get(area, (900, 1046)), world_w=size[0], world_h=size[1],
                      indoor=True)
        things = st.interactables

        def add(ident, label, rect, art="", color=(120, 110, 100), size=None, **kw):
            rect = R(rect)
            things.append(Interactable(ident, label, rect, ident, color=color, image=art, size=size or rect.size, **kw))

        pic = lambda name: self.assets.first(*PICTURES[name])
        thing = lambda name, x, y, w, h: Prop(R(x, y, w, h), pic(name), (70, 76, 84), True)
        if area != "core_entry":
            add("core_back", "Go Back", (940, 1436, 120, 44) if heart else (842, 1122, 116, 40), draw=False)
        if not heart:
            add("core_next", "Vault Door", (DOOR_X[area] - 62, 184, 124, 34), draw=False)

        rack = lambda x, y: Prop(R(x, y, 124, 192), pic("server"), (40, 46, 60), True, hit=R(x + 3, y + 134, 118, 54))
        walls = [R(0, 0, ROOM[0], 196), R(0, 0, 96, ROOM[1]), R(1704, 0, 96, ROOM[1]), R(0, 1110, 830, 90), R(970, 1110, 830, 90),
                 R(830, 1168, 140, 32)]
        if area == "core_entry":
            if "core_has_fuse" not in f:
                add("core_fuse", "Spare Fuse", (300, 960, 44, 44), "core_fuse.png|component_1.png", (230, 160, 70), beacon=(230, 160, 70))
            add("core_box", "Fuse Box", (1210, 96, 86, 96), "core_fusebox.png|fusebox.png", (120, 130, 140))
            add("core_wreck", "Broken Transmitter", (430, 420, 150, 136), "core_wreck.png|generator.png", (90, 86, 90), solid=True)
            st.props = [*[furn(x, 104, 46, 118, "locker.png") for x in (112, 160, 208)], furn(1250, 470, 170, 116, "table.png"),
                        furn(1310, 590, 50, 62, "chair.png"), furn(1590, 940, 62, 62, "crate.png"), furn(1530, 950, 62, 56, "crate_broken.png"),
                        furn(1600, 1010, 54, 66, "barrel.png"), furn(200, 900, 62, 62, "crate.png"), furn(130, 1010, 54, 66, "barrel.png"),
                        furn(190, 1020, 62, 56, "crate_broken.png"), furn(1500, 110, 150, 96, "controlpanel.png"),
                        thing("pod_broken", 620, 246, 110, 194), thing("pod", 1062, 246, 110, 194), thing("tank", 1450, 280, 108, 194),
                        thing("tank", 1570, 280, 108, 194), thing("screens", 380, 700, 210, 164)]
        elif area == "core_archive":
            for ident, (title, _, (x, y), paper) in DOCS.items():
                add(ident, title, (x, y, 46, 46), paper, (225, 215, 180), beacon=None if ident in f else (225, 205, 150))
            add("core_board", "Timeline Board", (440, 176, 280, 36), draw=False)
            st.props = [rack(x, y) for y in (328, 690) for x in (180, 326, 472, 618, 1058, 1204, 1350, 1496)]
            st.props.append(thing("screens", 1210, 150, 190, 148))
            st.props.append(Prop(CLOCK.copy(), pic("clock"), (150, 112, 60), False, flat=True))
        elif area == "core_chamber":
            if "core_mark" not in f:
                add("core_mark", "Faded Writing", (230, 112, 150, 72), draw=False, needs_light=True)
            add("core_console", "Observation Console", (786, 556, 170, 124), "core_console.png|computer.png", (60, 110, 150),
                size=(170, 130), solid=True, beacon=(100, 180, 255))
            st.props = [*[hospital_bed(x, y) for y in (300, 540) for x in (130, 260, 390)], hospital_bed(1560, 420), furn(1250, 740, 160, 110, "table.png"),
                        furn(1300, 850, 50, 62, "chair.png"), furn(980, 590, 92, 72, "printer.png"), furn(1590, 104, 46, 118, "locker.png"),
                        furn(1638, 104, 46, 118, "locker.png"), furn(850, 700, 46, 58, "chair.png"), thing("machine", 1150, 290, 340, 256),
                        thing("chair", 1130, 520, 130, 172), thing("pod", 150, 790, 110, 194), thing("pod_broken", 280, 790, 110, 194),
                        thing("pod", 410, 790, 110, 194)]
        else:
            done = [a for a in ANCHORS if a in f]
            for i, (ident, (x, y)) in enumerate(ANCHORS.items(), 1):
                on = ident in f
                add(ident, f"Memory Anchor {i}", (x - 32, y - 92, 64, 96), "core_anchor_on.png|component_3.png" if on
                    else "core_anchor_off.png|crystal.png", (120, 220, 160) if on else (170, 90, 200),
                    beacon=(120, 230, 255) if on else (190, 130, 255))
                walls.append(R(x - 44, y - 16, 88, 24))
            if len(done) == 3:
                add("core_self", "The Whisper", (CENTER[0] - 60, CENTER[1] - 130, 120, 180), "core_whisper_kneel.png|whisper.png", (30, 14, 50),
                    size=(172, 214))
            else:
                walls.append(R(CENTER[0] - 74, CENTER[1] - 24, 148, 48))
            walls = ellipse_walls() + walls[6:]
            st.props = [thing("coil", x, y, 88, 232) for x, y in ((556, 400), (1356, 400), (680, 960), (1232, 960))]
        for ident, (label, rect, _) in LOOK7[area].items():
            add(ident, label, rect, draw=False)
        st.lights = self.room_lights(area)
        self.finish(st, walls)
        return st

    def _yard(self) -> StageMap:
        """The research facility in the forest behind the tower."""
        pic = lambda name: self.assets.first(*PICTURES[name])
        st = StageMap(7, "THE TRUTH BEYOND THE VEIL", AREAS["core_outside"], YARD7_START, world_w=YARD7[0], world_h=YARD7[1])
        thing = lambda name, x, y, w, h: Prop(R(x, y, w, h), pic(name), (70, 76, 84), True)

        st.props = [
            Prop(BUNKER.copy(), pic("bunker"), (90, 92, 92), True, hit=R(BUNKER.x + 6, BUNKER.y + 260, BUNKER.w - 12, BUNKER.h - 268)),
            thing("container", 360, 928, 300, 168), thing("container", 1760, 1230, 300, 168), thing("tank", 1716, 812, 108, 206),
            thing("tank", 1838, 812, 108, 206), furn(1960, 920, 130, 116, "generator.png"), furn(560, 1230, 62, 62, "crate.png"),
            furn(626, 1240, 62, 56, "crate_broken.png"), drum(330, 1120), drum(1700, 1330), drum(1560, 1060), furn(800, 1040, 62, 62, "crate.png"),
            Prop(R(1420, 1330, 250, 140), "tower_car.png", (70, 64, 60), True),
            wire(174, 1400), wire(418, 1400), wire(662, 1400), wire(1700, 1540), wire(1944, 1540),
            lamp(1040, 1180), lamp(1360, 1180), lamp(800, 1640), lamp(560, 1500), lamp(1330, 1420), lamp(1720, 1180),
            rock(260, 1560, 130, 90), rock(1080, 1560, 120, 84), rock(2060, 1080, 130, 90), rock(420, 720, 120, 84),
            make_tree(240, 700, 130, 230), make_tree(520, 620, 120, 210), make_tree(1780, 560, 120, 210), make_tree(2060, 640, 130, 230),
            make_tree(240, 1160, 120, 210), make_tree(860, 1240, 120, 210), make_tree(1540, 1480, 130, 220), make_tree(2100, 1300, 130, 220),
            make_tree(960, 1500, 120, 200), make_tree(1290, 1500, 110, 190),
        ]
        for ident, (label, rect, _) in LOOK7["core_outside"].items():
            st.interactables.append(Interactable(ident, label, rect.copy(), ident, draw=False))
        st.interactables.append(Interactable("core_next", "Facility Gate", R(1110, 1004, 180, 44), "core_next", draw=False))
        st.lights = self.room_lights("core_outside")
        self.finish(st, [R(0, 0, YARD7[0], 540), R(0, 0, 140, YARD7[1]), R(2260, 0, 140, YARD7[1]), R(0, 1700, YARD7[0], 60)])
        return st

    def room_lights(self, area: str) -> list:
        f = self.flags
        if area == "core_outside":
            x, y = BUNKER.topleft
            return [(1200, 648, 120, (96, 44, 150)), (x + 392, y + 246, 110, (116, 90, 48)), (x + 608, y + 246, 110, (116, 90, 48)), (1200, 526, 60, (150, 24, 18)),
                    (x + 60, y + 312, 60, (30, 84, 100)), (x + 204, y + 312, 60, (30, 84, 100)), (x + 868, y + 312, 60, (30, 84, 100)), (1200, 1090, 220, (56, 60, 66))]
        if area == "core_heart":
            lights = [(x, y - 50, 150, (56, 128, 140) if a in f else (96, 40, 150)) for a, (x, y) in ANCHORS.items()]
            return lights + [(CENTER[0], CENTER[1] - 40, 300, (86, 40, 136)), (1000, 1250, 170, (66, 40, 96)), (620, 640, 190, (50, 28, 80)),
                             (1380, 640, 190, (50, 28, 80)), (1000, 1010, 190, (50, 28, 80))]
        lamp = (DOOR_X[area], 40, 90, (40, 130, 70) if self.stage.door_open(area) else RED)
        if area == "core_entry":
            lights = [lamp, (900, 1040, 170, WARM)]
            if "core_power" in f:
                lights += [(x, 128, 160, CYAN) for x in (240, 560, 1240, 1560)] + [(900, 380, 180, (30, 76, 116)), (900, 720, 180, (30, 76, 116)),
                                                                                   (400, 700, 220, (56, 76, 84)), (1400, 720, 220, (56, 76, 84))]
            return lights
        if area == "core_archive":
            return [lamp, (580, 120, 150, WARM), (1110, 120, 90, WARM), (900, 420, 170, (84, 58, 30)), (900, 860, 170, (84, 58, 30))] + \
                   [(x, y, 170, (30, 82, 104)) for y in (430, 790) for x in (300, 590, 1190, 1480)]
        return [lamp, (870, 120, 230, (58, 40, 96) if "core_truth" in f else (40, 56, 62)), (870, 600, 170, (44, 104, 120))] + \
               [(x, y, 200, (74, 96, 96)) for x, y in ((330, 420), (1420, 420), (420, 900), (1400, 920))]
