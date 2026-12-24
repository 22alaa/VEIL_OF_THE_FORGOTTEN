"""Stage 3 - The Silent Clinic: builds the maps."""
from __future__ import annotations

import pygame

from core.models import Interactable, Prop, StageMap
from stages.base import MapBuilder
from stages.props import fence, furn, grave, hospital_bed, lamp, make_tree, rock
from stages.stage3.data import (
    BACK_DOOR, DOORS_DOWN, DOORS_UP, HALL_LOOK, HALL_SIZE, HALL_START, NAMES3, PICTURES3, WINDOWS3, YARD_LOOK, YARD_SIZE,
    YARD_START)

R = pygame.Rect


class Stage3Maps(MapBuilder):
    def build(self, area: str) -> StageMap:
        return self._hall() if area == "hall" else self._yard()

    def _yard(self) -> StageMap:
        I = Interactable
        st = StageMap(3, "THE SILENT CLINIC", "Clinic Grounds", YARD_START, world_w=YARD_SIZE[0], world_h=YARD_SIZE[1])
        st.interactables = [I("clinic_door", "Locked Clinic Door", R(1146, 566, 108, 44), "clinic_door", draw=False)]

        graves = [(330 + i % 3 * 120, 880 + i // 3 * 100) for i in range(6)]
        st.props = [
            Prop(R(1125, 940, 150, 155), "well.png", (80, 80, 88), True),
            # the graves of the patients
            fence(300, 790), fence(510, 790),
            *[grave(x, y) for x, y in graves],
            # the drive where Dr. Hale left his car
            Prop(R(1830, 1000, 260, 150), "tower_car.png", (80, 60, 50), True), furn(2110, 1040, 54, 66, "barrel.png"),
            furn(1770, 1010, 60, 60, "crate.png"), Prop(R(750, 740, 106, 150), "bed.png", (92, 70, 86), True),
            furn(1560, 690, 60, 60, "crate_broken.png"), furn(690, 700, 54, 66, "barrel.png"),
            lamp(1090, 1330), lamp(1310, 1330), lamp(990, 880), lamp(1410, 880), lamp(1050, 712), lamp(1350, 712),
            lamp(560, 1210), lamp(1740, 1250), rock(560, 1240, 130, 90), rock(1560, 1230, 120, 84), rock(1960, 760, 130, 90),
            make_tree(230, 560, 130, 230), make_tree(430, 440, 120, 210), make_tree(1880, 420, 130, 220),
            make_tree(2060, 560, 130, 230), make_tree(840, 1140, 120, 210), make_tree(1450, 960, 110, 190),
            make_tree(1620, 780, 120, 210), make_tree(200, 1080, 120, 210), make_tree(2100, 1150, 130, 220),
            make_tree(960, 1190, 110, 190), make_tree(660, 930, 110, 190),
        ]
        for ident, (label, rect, _) in YARD_LOOK.items():
            st.interactables.append(I(ident, label, rect.copy(), ident, draw=False))
        if "clinic_open" in self.flags:
            st.lights.append((1200, 552, 100, (60, 96, 92)))
        self.finish(st, [
            R(0, 0, YARD_SIZE[0], 280), R(612, 0, 1180, 566), R(1078, 560, 50, 46), R(1276, 560, 50, 46),       # clinic
            R(790, 642, 281, 34), R(1328, 642, 281, 34),                                                    # low walls
            R(0, 0, 130, YARD_SIZE[1]), R(2270, 0, 130, YARD_SIZE[1]), R(0, 1440, YARD_SIZE[0], 60)])
        return st

    def _hall(self) -> StageMap:
        I, P, f = Interactable, Prop, self.flags
        st = StageMap(3, "THE SILENT CLINIC", "Main Corridor", HALL_START, world_w=HALL_SIZE[0], world_h=HALL_SIZE[1],
                      indoor=True)
        paper = dict(color=(210, 200, 160), size=(40, 40), beacon=(200, 180, 120))
        st.interactables = [
            I("front_door", "Exit To The Grounds", R(372, 1216, 116, 50), "front_door", draw=False),
            I("back_door", "Back Door", R(BACK_DOOR[0] - 46, BACK_DOOR[1] - 30, 92, 44), "back_door", draw=False),
            I("pf_1", "Patient File 1", R(560, 372, 40, 40), "pf_1", image="patient_file_1.png|note.png", **paper),
            I("pf_2", "Patient File 2", R(846, 338, 40, 40), "pf_2", image="patient_file_2.png|note.png", **paper),
            I("pf_3", "Patient File 3", R(1530, 330, 40, 40), "pf_3", image="patient_file_3.png|note.png", **paper),
            I("tape", "Scientists' Tape", R(1310, 296, 44, 36), "tape", color=(120, 120, 135),
              image="tape.png|cassette.png", size=(44, 36), beacon=(130, 160, 210)),
            I("recorder", "Tape Recorder", R(1990, 206, 70, 60), "recorder", color=(90, 100, 110),
              image="recorder.png|radio.png", size=(70, 66), solid=True),
            I("computer", "Old Computer", R(1100, 1050, 150, 110), "computer", color=(70, 90, 80), image="computer.png",
              size=(150, 116), solid=True),
            I("freq_paper", "Frequency Paper", R(1296, 1148, 40, 34), "freq_paper", color=(225, 225, 205),
              image="frequency_paper.png|note.png", size=(40, 40), active=False, beacon=(120, 220, 160)),
            I("sym_v", "Hidden Symbol", R(284, 106, 64, 70), "sym_v", draw=False, needs_light=True),
            I("sym_e", "Hidden Symbol", R(1200, 106, 64, 70), "sym_e", draw=False, needs_light=True),
            I("sym_i", "Hidden Symbol", R(132, 856, 64, 74), "sym_i", draw=False, needs_light=True),
            I("sym_l", "Hidden Symbol", R(1556, 856, 64, 74), "sym_l", draw=False, needs_light=True),
        ]
        shelf = lambda x, y: furn(x, y, 92, 122, "bookshelf.png")
        cab = lambda x, y: furn(x, y, 84, 112, "cabinet.png")
        locker = lambda x, y: furn(x, y, 46, 118, "locker.png")
        pic = lambda name: self.assets.first(*PICTURES3[name])
        on_wall = lambda name, x, y, w, h: P(R(x, y, w, h), pic(name), (70, 74, 78), False, flat=True)
        stand = lambda name, x, y, w, h: P(R(x, y, w, h), pic(name), (84, 86, 92), True, hit=R(x + 4, y + int(h * .62), w - 8, int(h * .34)))
        st.props = [
            # on the walls and on the floor
            *[on_wall(f"window_{i % 3 + 1}", x - 36, 66, 72, 108) for i, x in enumerate(WINDOWS3)],
            on_wall("board_1", 560, 504, 46, 66), on_wall("board_2", 1262, 508, 44, 56), on_wall("board_3", 832, 506, 44, 62),
            on_wall("board_4", 400, 832, 46, 66), on_wall("board_1", 1552, 504, 46, 66), on_wall("board_3", 2146, 80, 40, 58),
            on_wall("clock", 636, 506, 44, 44), on_wall("clock", 500, 836, 44, 44),
            on_wall("stain", 1050, 384, 170, 90), on_wall("stain", 1046, 600, 110, 60), on_wall("stain", 1630, 986, 130, 70),
            *[on_wall(f"papers_{i % 3 + 1}", x, y, 84, 58) for i, (x, y) in enumerate((
                (250, 330), (520, 420), (420, 690), (700, 640), (1130, 720), (1480, 640), (1830, 700), (1480, 230), (1980, 390),
                (120, 950), (470, 1130), (800, 960), (1000, 1140), (1220, 970), (1330, 1160), (1590, 1130), (1930, 1140), (2200, 620)))],
            *[P(R((a + b) // 2 - 72, foot - 142, 144, 142), pic("doorway"), (96, 98, 104), True, hit=R(a - 14, foot - 18, 6, 14))
              for (a, b), foot, _ in NAMES3],
            # ward
            hospital_bed(112, 172), hospital_bed(232, 172), hospital_bed(474, 172), hospital_bed(602, 172), cab(376, 84), stand("wheelchair", 640, 346, 84, 90),
            stand("covered_table", 120, 344, 114, 94),
            # surgery
            P(R(1085, 258, 110, 164), "bed.png", (92, 70, 86), True), stand("med_cabinet", 946, 64, 100, 134),
            stand("med_cabinet", 1050, 64, 100, 134), stand("trolley", 1216, 330, 68, 76), P(R(1040, 258, 38, 120), "clinic_iv_stand.png", (90, 92, 98), True, optional=True),
            furn(790, 116, 148, 92, "controlpanel.png"), stand("bottle_table", 1290, 172, 92, 104),
            # Dr. Hale's room
            P(R(1630, 250, 310, 190), "rug.png", (70, 30, 40), False, flat=True), furn(1744, 196, 84, 98, "armchair.png"),
            furn(1700, 254, 172, 116, "table.png"), shelf(1656, 80), shelf(1750, 80), shelf(1844, 80),
            P(R(1470, 90, 72, 52), "painting.png", (70, 50, 40), False, optional=True), furn(1960, 340, 140, 96, "sofa.png"),
            # corridor
            locker(892, 506), locker(940, 506), stand("gurney", 1240, 654, 152, 86),
            stand("bench", 560, 566, 146, 78), stand("bench", 1520, 566, 146, 78), stand("radiator", 1330, 548, 116, 62),
            stand("radiator", 180, 548, 116, 62), stand("plant_dead", 108, 508, 56, 118), stand("plant", 2030, 494, 58, 136),
            # reception
            furn(110, 972, 190, 112, "sofa.png"), furn(112, 1108, 80, 94, "armchair.png"), shelf(630, 832),
            stand("plant", 566, 822, 58, 136), furn(520, 1016, 176, 120, "table.png"), furn(690, 1136, 46, 58, "chair.png"),
            # records
            *[shelf(x, 832) for x in (786, 852, 1084, 1180, 1276)], shelf(790, 1030), shelf(882, 1030),
            furn(1270, 1070, 92, 72, "printer.png"), locker(1374, 834), furn(1146, 1150, 46, 58, "chair.png"),
            # isolation
            hospital_bed(1490, 978), hospital_bed(1996, 978), locker(1468, 834), stand("med_shelf", 1532, 838, 70, 112), furn(1846, 846, 118, 104, "generator.png"),
            P(R(1980, 838, 66, 72), "fusebox.png", (60, 60, 66), False, optional=True),
            furn(1770, 1070, 176, 100, "controlpanel.png"),
            # east hall
            furn(2148, 1136, 62, 62, "crate.png"), furn(2256, 1128, 54, 68, "barrel.png"), furn(2214, 1150, 56, 50, "crate_broken.png"),
            furn(2262, 420, 54, 68, "barrel.png"),
        ]
        for ident, (label, rect, _) in HALL_LOOK.items():
            st.interactables.append(I(ident, label, rect.copy(), ident, draw=False))
        cold, moon = (62, 82, 82), (34, 50, 76)
        st.lights = [(x, y, r, c) for x, y, r, c in (
            (250, 690, 170, cold), (760, 690, 170, cold), (1240, 690, 170, cold), (1684, 690, 170, cold), (2232, 700, 170, cold),
            (430, 1030, 180, (92, 78, 52)), (420, 290, 160, cold), (1140, 320, 190, (92, 104, 104)), (1785, 270, 180, (110, 78, 38)),
            (1124, 1010, 160, cold), (1800, 1010, 160, (54, 78, 58)),
            (216, 130, 96, moon), (606, 130, 96, moon), (886, 130, 96, moon), (1336, 130, 96, moon), (1596, 130, 96, moon),
            (1996, 130, 96, moon))]
        done = "whisper_defeated" in f
        st.lights.append((BACK_DOOR[0], 74, 90, (30, 120, 60) if done else (130, 26, 22)))
        if "computer_on" in f:
            st.lights.append((1172, 1084, 120, (40, 120, 70)))

        def split(x0: int, x1: int, y: int, gaps) -> list:
            """One long wall with doorways in it."""
            walls, x = [], x0
            for a, b in (*gaps, (x1, x1)):
                walls.append(R(x, y, a - x, 130))
                x = b
            return walls

        self.finish(st, [
            R(0, 0, HALL_SIZE[0], 176), R(0, 0, 96, HALL_SIZE[1]), R(2324, 0, 96, HALL_SIZE[1]),
            *split(60, 2140, 470, DOORS_UP), *split(60, 2140, 800, DOORS_DOWN),
            *[R(x, y, 36, h) for x in (740, 1424) for y, h in ((60, 430), (900, 360))],
            R(2104, 60, 36, 430), R(2104, 900, 36, 360), R(0, 1230, 360, 70), R(500, 1230, 1920, 70), R(360, 1264, 140, 36)])
        return st
