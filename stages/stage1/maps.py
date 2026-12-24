"""Stage 1 - The Awakening: builds the maps."""
from __future__ import annotations

import pygame

from core.models import Interactable, Prop, StageMap
from stages.base import MapBuilder
from stages.props import fence, furn, grave, lamp, make_tree, rock
from stages.stage1.data import GATE, LOOK, SIZE, START, WALL_FOOT

R = pygame.Rect


class Stage1Maps(MapBuilder):
    def build(self, area: str = "street") -> StageMap:
        I, f = Interactable, self.flags
        opened = "backpack_open" in f
        is_open = "gate_revealed" in f and not self.stage.fx.gate_scene
        st = StageMap(1, "THE AWAKENING", "The Road To Evershade", START, world_w=SIZE[0], world_h=SIZE[1])
        st.props = [
            # the clearing where Noah wakes up
            Prop(R(180, 880, 230, 150), "cart.png", (62, 46, 36), True), rock(300, 1180, 120, 84), rock(690, 1200, 96, 66),
            furn(430, 960, 62, 56, "crate_broken.png"), furn(150, 1040, 60, 60, "crate.png"),
            # the road
            lamp(705, 1040), lamp(1168, 905), lamp(912, 590), lamp(1130, 372), lamp(1352, 372),
            Prop(R(856, 560, 100, 156), "signpost.png", (62, 46, 36), True, hit=R(896, 700, 24, 14)),
            rock(1290, 560, 130, 90), rock(880, 1000, 84, 58), rock(1190, 1120, 150, 104),
            # the graveyard on the left
            fence(190, 420), fence(400, 420), fence(610, 420), fence(190, 800), fence(400, 800),
            *[grave(x, y) for x, y in ((250, 520), (350, 510), (450, 525), (550, 512), (240, 640), (460, 648), (570, 640))],
            # the well and the boarded house on the right
            Prop(R(1630, 700, 150, 155), "well.png", (70, 70, 78), True), furn(1800, 800, 54, 66, "barrel.png"),
            furn(1850, 826, 50, 60, "barrel.png"), Prop(R(1620, 350, 290, 280), "house_b.png", (48, 42, 44), True),
            furn(1925, 560, 62, 62, "crate.png"), fence(1430, 960), fence(1640, 965), fence(1850, 955, 180),
            # trees
            make_tree(640, 480, 130, 230), make_tree(520, 860, 120, 210), make_tree(1330, 330, 120, 200),
            make_tree(1450, 640, 130, 220), make_tree(770, 760, 110, 190), make_tree(1500, 1060, 140, 230),
            make_tree(980, 1120, 120, 200), make_tree(1960, 640, 130, 220), make_tree(160, 580, 110, 190),
            make_tree(760, 330, 110, 180), make_tree(1770, 1080, 130, 220),
        ]
        gate = "village_gate_open.png" if is_open else "village_gate_closed.png"
        note = dict(color=(195, 185, 140), image="note.png", size=(38, 38), beacon=(200, 180, 120))
        st.interactables = [
            I("backpack", "Abandoned Backpack", R(560, 1120, 70, 60), "backpack", color=(60, 70, 90), image="backpack.png",
              size=(76, 70), solid=True, active=not opened, beacon=(110, 150, 210)),
            I("backpack_open", "Open Backpack", R(560, 1120, 70, 60), "none", color=(60, 70, 90),
              image="backpack_open.png|backpack.png", size=(76, 70), solid=True, active=opened),
            I("lantern", "Memory Lantern", R(506, 1168, 50, 50), "lantern", color=(210, 170, 70), image="lantern.png",
              size=(54, 54), active=opened and "lantern_obtained" not in f, beacon=(90, 160, 255)),
            I("radio", "Signal Radio", R(640, 1172, 60, 50), "radio", color=(100, 130, 145), image="radio.png",
              size=(60, 50), active=opened and "radio_obtained" not in f, beacon=(120, 205, 255)),
            I("note_1", "Old Note", R(566, 700, 40, 40), "note_1", active="note_read" not in f, **note),
            I("footprints", "Hidden Footprints", R(1010, 690, 90, 80), "footprints", draw=False, needs_light=True,
              active="footprints_found" not in f),
            I("stage1_exit", "Village Gate", R(GATE[0] - 90, GATE[1] - 60, 180, 70), "stage1_exit", color=(80, 115, 75),
              image=gate, size=(210, 258), draw=False),
        ]
        for ident, (label, rect, _) in LOOK.items():
            st.interactables.append(I(ident, label, rect.copy(), ident, draw=False))
        self.finish(st, [R(0, 0, SIZE[0], WALL_FOOT), R(0, 0, 130, SIZE[1]), R(2070, 0, 130, SIZE[1]),
                         R(0, 1300, SIZE[0], 100), R(GATE[0] - 105, 300, 210, 38)])
        self.stage.fx.scene_lights(st, is_open)
        if not opened:
            st.lights.append((595, 1150, 100, (46, 58, 84)))
        return st
