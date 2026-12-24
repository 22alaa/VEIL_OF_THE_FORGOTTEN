"""Stage 6 - The Final Transmission: builds the maps."""
from __future__ import annotations

import pygame

from core.models import Interactable, Prop, StageMap
from stages.base import MapBuilder
from stages.props import drum, furn, lamp, make_tree, rock, wire
from stages.stage6.data import COLORS, FENCE_Y, GATE6, INSIDE, K6, LOOK6, NAMES, SOLID6, TOWER_IN, YARD6, YARD6_START

R = pygame.Rect


class Stage6Maps(MapBuilder):
    def build(self, area: str = "tower_out") -> StageMap:
        st = self._inside() if area == "tower_in" else self._outside()
        for ident, (label, rect, _) in LOOK6[area].items():
            st.interactables.append(Interactable(ident, label, rect.copy(), ident, draw=False))
        return st

    def _outside(self) -> StageMap:
        I, f = Interactable, self.flags
        st = StageMap(6, "THE FINAL TRANSMISSION", "The Signal Tower", YARD6_START, world_w=YARD6[0], world_h=YARD6[1])

        car = lambda x, y, w=250: Prop(R(x, y, w, round(w * 0.56)), "tower_car.png", (70, 64, 60), True)
        is_open = "gate_open" in f
        gate = Prop(GATE6.move(238 if is_open else 0, -6 if is_open else 0), "tower_gate.png", (120, 124, 130), True,
                    hit=R(GATE6.x + (300 if is_open else 0), FENCE_Y - 18, 0 if is_open else 300, 16))
        self.stage.fx.gate_prop = gate
        st.props = [
            gate, *[wire(x, FENCE_Y) for x in (174, 418, 662, 906)], *[wire(x, FENCE_Y) for x in (1450, 1694, 1938, 2182)],
            # inside the fence
            drum(520, 1190), drum(576, 1200), drum(1240, 1080), furn(1760, 1080, 130, 116, "generator.png"), drum(1900, 1110),
            furn(1960, 1120, 62, 62, "crate.png"), furn(1960, 1060, 62, 56, "crate_broken.png"), car(2060, 1210), car(340, 1010, 230),
            furn(1300, 1160, 62, 62, "crate.png"),
            # the convoy on the side road
            car(1880, 1600), car(2130, 1620), car(1560, 1620, 230), drum(1830, 1640),
            Prop(R(1060, 1450 + 26, 100, 156), "signpost.png", (62, 46, 36), True, hit=R(1100, 1616, 24, 14)),
            lamp(1130, 1520 + 8), lamp(1476, 1528), lamp(560, 1840), lamp(900, 1700), lamp(1700, 1290), lamp(1190, 1210),
            rock(330, 1840, 130, 90), rock(980, 1850, 120, 84), rock(1500, 1880, 130, 90), rock(2250, 1360, 120, 84),
            make_tree(240, 1530, 130, 220), make_tree(420, 1490, 120, 210), make_tree(780, 1520, 120, 210),
            make_tree(1240, 1780, 130, 220), make_tree(1720, 1790, 120, 210), make_tree(2160, 1800, 130, 220),
            make_tree(250, 1190, 120, 210), make_tree(2260, 1020, 130, 220), make_tree(700, 860, 120, 200),
            make_tree(1980, 830, 120, 210), make_tree(2180, 880, 110, 190), make_tree(900, 1830, 110, 190),
        ]
        st.interactables = [
            I("tower_gate", "Tower Gate", R(1190, FENCE_Y - 26, 220, 44), "tower_gate", draw=False, active=not is_open),
            I("tower_door", "Enter The Station", R(1500, 1122, 108, 44), "tower_door", draw=False),
        ]
        red, warm = (150, 24, 18), (120, 82, 34)
        st.lights = [(979, 132, 120, red), (1446, 586, 60, red), (991, 233, 40, red), (1058, 603, 40, red),
                     (1547, 980, 120, warm), (1380, 1002, 70, warm), (1631, 994, 60, warm), (938, 956, 80, warm)]
        self.finish(st, [
            R(0, 0, YARD6[0], 740), R(740, 930, 480, 96), R(830, 1020, 330, 80), R(1280, 840, 400, 284),        # tower, station
            R(0, 0, 150, YARD6[1]), R(2440, 0, 160, YARD6[1]), R(0, 2000, YARD6[0], 60)])
        return st

    def _inside(self) -> StageMap:
        I, f = Interactable, self.flags
        st = StageMap(6, "THE FINAL TRANSMISSION", "Inside The Station", INSIDE, world_w=TOWER_IN[0], world_h=TOWER_IN[1], indoor=True)
        pillar = lambda x, y: Prop(R(x, y, 96, 150), "tower_pillar.png", (84, 86, 92), True)
        st.props = [
            pillar(480, 430), pillar(1400, 430), pillar(480, 800), pillar(1400, 800), pillar(940, 590),
            furn(700, 640, 62, 62, "crate.png"), furn(764, 650, 62, 56, "crate_broken.png"), drum(1200, 640), drum(1256, 654),
            furn(1690, 860, 62, 62, "crate.png"), drum(240, 960),
        ]
        st.interactables = [
            I("control_panel", "Control Desk", R(690, 268, 170, 36), "control_panel", draw=False),
            I("tower_gen", "Tower Generator", R(1560, 306, 150, 34), "tower_gen", draw=False),
            I("tower_exit", "Leave The Station", R(920, 1030, 160, 36), "tower_exit", draw=False)]
        for i, (x, y) in {1: (330, 660), 2: (1690, 600), 3: (300, 1030)}.items():
            if f"component_{i}" not in f:
                st.interactables.append(I(f"component_{i}", NAMES[i], R(x, y, 44, 44), f"component_{i}",
                                          color=COLORS[i], image=f"component_{i}.png", size=(54, 54),
                                          beacon=(150, 220, 255)))
        warm, cold = (120, 84, 40), (76, 92, 100)
        # first the emergency lamps, then what only burns with power
        st.lights = [(772, 100, 170, warm), (60, 262, 90, warm), (1940, 590, 90, warm), (1000, 1038, 120, warm)]
        if "tower_gen_on" in f:
            st.lights += [(420, 640, 260, cold), (1000, 480, 280, cold), (1580, 640, 260, cold), (1000, 860, 240, cold),
                          (400, 300, 170, cold), (1200, 230, 150, (50, 110, 80)), (660, 170, 120, (50, 120, 84))]
        self.finish(st, [R(round(x * K6), round(y * K6), round(w * K6), round(h * K6)) for x, y, w, h in SOLID6])
        return st
