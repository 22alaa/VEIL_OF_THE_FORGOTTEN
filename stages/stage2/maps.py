"""Stage 2 - The Abandoned House: builds the maps."""
from __future__ import annotations

import pygame

from core.models import Interactable, Prop, StageMap
from stages.base import MapBuilder
from stages.props import fence, furn, grave, lamp, make_tree, rock
from stages.stage2.data import (
    CLINIC_GATE, DOORSTEP, DOORWAY, HOUSE_START, LOOK, MANOR, PASSAGE_LIGHT, STREET_LOOK, STREET_SIZE, STREET_START,
    TOWER)
from stages.stage2.house_map import SIZE, at, walls

R = pygame.Rect


class Stage2Maps(MapBuilder):
    def build(self, area: str = "street") -> StageMap:
        return self._house() if area == "house" else self._street()

    def _street(self) -> StageMap:
        I, P, f = Interactable, Prop, self.flags
        haunted = "watcher_seen" in f
        st = StageMap(2, "THE ABANDONED HOUSE", "Evershade Village", STREET_START, retry_at=DOORSTEP,
                      world_w=STREET_SIZE[0], world_h=STREET_SIZE[1])

        def house(kind: int, x: int, base: int, w: int = 280) -> Prop:
            """A village house; the back of the roof hides Noah, the walls stop him."""
            h = round(w * 0.948)
            return P(R(x, base - h, w, h), f"village_house_{kind}.png", (52, 44, 46), True,
                     hit=R(x + 14, base - round(h * 0.62), w - 28, round(h * 0.62) - 8))

        st.interactables = [
            I("house_door", "Locked House Door", R(DOORWAY.x - 14, 650, DOORWAY.w + 28, 40), "house_door", draw=False),
            I("key_crate", "Old Iron Key", R(1450, 1262, 40, 40), "key_crate", color=(215, 180, 70),
              image="key_gold.png|key.png", size=(38, 38), active="house_key" not in f, beacon=(215, 180, 70)),
            I("street_note", "Torn Message", R(1300, 822, 36, 36), "street_note", color=(195, 185, 140),
              image="note.png", size=(34, 34), beacon=None if "street_note" in f else (200, 180, 120)),
            I("clinic_exit", "Road to the Clinic", R(CLINIC_GATE[0] - 75, CLINIC_GATE[1] - 50, 150, 60), "clinic_exit",
              draw=False),
            I("cassette_street", "Cassette Tape", R(452, 936, 46, 38), "cassette_street", color=(120, 120, 135),
              image="cassette.png|radio.png", size=(44, 36), active="s2_radio" not in f, beacon=(130, 160, 210)),
        ]
        st.props = [
            # north side; the big house stands at the end of the street
            house(3, 150, 890), house(2, 520, 800), house(1, 880, 684),
            P(MANOR.copy(), "village_manor.png", (60, 46, 40), True,
              hit=R(MANOR.x + 10, MANOR.y + 190, MANOR.w - 20, MANOR.h - 200)),
            # south side
            house(1, 580, 1402), house(4, 1590, 1210), house(3, 1990, 1130),
            # the well in the middle of the square
            P(R(985, 800, 150, 155), "well.png", (80, 80, 88), True),
            # the yard behind the square, where the key lies
            P(R(1220, 1050, 200, 132), "cart.png", (90, 70, 50), True), fence(1130, 1330), fence(1335, 1336),
            fence(1545, 1330, 180), furn(1512, 1210, 60, 60, "crate.png"), furn(1500, 1150, 62, 56, "crate_broken.png"),
            # small things beside the houses
            furn(436, 850, 54, 66, "barrel.png"), furn(806, 742, 50, 60, "barrel.png"), furn(464, 772, 58, 58, "crate.png"),
            furn(866, 1340, 60, 60, "crate.png"), furn(870, 1290, 50, 60, "barrel.png"), furn(2276, 1070, 54, 66, "barrel.png"),
            furn(1880, 1160, 62, 56, "crate_broken.png"),
            P(R(1255, 660, 100, 156), "signpost.png", (62, 46, 36), True, hit=R(1295, 800, 24, 14)),
            # the family graves beside the big house
            fence(1190, 420, 170), grave(1210, 500), grave(1290, 505), grave(1200, 606),
            # lamps along the road
            lamp(520, 1010), lamp(866, 838), lamp(1262, 1020), lamp(1490, 776), lamp(1812, 772), lamp(2052, 662),
            lamp(2076, 366), lamp(2404, 366), lamp(474, 1300),
            rock(1010, 1180, 120, 84), rock(2330, 700, 130, 90), rock(240, 1090, 96, 66), rock(1980, 420, 96, 66),
            make_tree(440, 560, 130, 230), make_tree(800, 440, 120, 200), make_tree(1180, 320, 100, 160),
            make_tree(1950, 480, 120, 210), make_tree(2330, 480, 130, 220), make_tree(2350, 860, 130, 220),
            make_tree(1880, 900, 110, 190), make_tree(950, 1210, 120, 200), make_tree(170, 1130, 120, 210),
            make_tree(1420, 940, 110, 190), make_tree(270, 420, 120, 200), make_tree(620, 330, 120, 190),
            make_tree(2230, 1200, 130, 220), make_tree(1800, 1220, 120, 200),
        ]
        if "house_open" not in f:                                         # a closed door in the doorway
            st.props.append(P(DOORWAY.copy(), "door.png", (48, 36, 30), False, hit=R(DOORWAY.x, 640, DOORWAY.w, 52)))
        st.lights = [(*TOWER, 74, (134, 94, 34)), (CLINIC_GATE[0], CLINIC_GATE[1] - 110, 84, (64, 26, 86))]
        if not haunted:
            st.lights.append((290, 830, 60, (30, 48, 66)))
        if "house_open" in f:
            st.lights.append((DOORWAY.centerx, DOORWAY.bottom - 24, 90, (92, 40, 130) if haunted else (120, 82, 40)))
        for ident, (label, rect, _) in STREET_LOOK.items():
            st.interactables.append(I(ident, label, rect.copy(), ident, draw=False))
        self.finish(st, [R(0, 0, STREET_SIZE[0], 312), R(0, 0, 130, STREET_SIZE[1]), R(2470, 0, 130, STREET_SIZE[1]),
                         R(0, 1440, STREET_SIZE[0], 60), R(2098, 300, 284, 34)])
        if haunted:                                                       # half of the lamps never came back
            lamps = [q for q in st.lights if q[3] == (120, 84, 40)]
            for n, lit in enumerate(lamps):
                if n % 2:
                    st.lights.remove(lit)
        return st

    def _house(self) -> StageMap:
        I, f = Interactable, self.flags
        opened = "chest_open" in f
        st = StageMap(2, "THE ABANDONED HOUSE", "Inside The House", HOUSE_START, world_w=SIZE[0], world_h=SIZE[1],
                      indoor=True)

        def zone(ident, label, place, action="", **kw):          # part of the picture, nothing extra is drawn
            return I(ident, label, at(*place), action or ident, draw=False, **kw)

        def thing(ident, label, x, y, w, h, image, **kw):         # an object lying on the picture
            r = at(x, y, w, h)
            return I(ident, label, r, ident, image=image, size=r.size, **kw)

        solved = "clock_solved" in f
        st.interactables = [
            zone("house_exit", "Exit To The Street", (815, 772, 70, 40)),
            zone("family_photo", "Family Portrait", (1216, 110, 110, 74)),
            zone("painting", "Old Painting", (648, 385, 48, 66)),
            thing("paper_2", "Fallen Paper", 622, 478, 24, 24, "note.png", active="painting_moved" in f,
                  beacon=(200, 180, 120)),
            zone("chair", "Red Chair", (122, 440, 34, 46)),
            zone("paper_1", "Desk Drawer", (300, 520, 76, 36), beacon=(200, 180, 120)),
            zone("paper_3", "Hidden Message", (1262, 520, 44, 40), needs_light=True),
            zone("clock", "Grandfather Clock", (950, 420, 46, 56), beacon=None if solved else (150, 120, 70)),
            zone("hidden_door", "Hidden Passage" if solved else "Side Stairs", (1106, 556, 52, 20),
                 beacon=(150, 70, 230) if solved else None),
            zone("passage_back", "Back To The Hall", (1176, 716, 46, 14)),
            thing("strange_key", "Strange Key", 372, 776, 24, 22, "strange_key.png|key.png",
                  active="strange_key" not in f, beacon=(170, 110, 240)),
            thing("recorder", "Old Recorder", 1284, 682, 34, 30, "recorder.png|radio.png"),
            zone("table_notes", "Experiment Notes", (1366, 806, 32, 26), beacon=(200, 180, 120) if "secret_entered" in f else None),
            thing("chest", "Locked Chest", 1398, 694, 56, 44, "locked_chest.png", solid=True, active=not opened),
            thing("chest_open", "Open Chest", 1398, 690, 56, 48, "locked_chest_open.png|locked_chest.png", solid=True,
                  active=opened),
            thing("clinic_key", "Clinic Key", 1372, 752, 24, 24, "clinic_key.png|key.png",
                  active=opened and "clinic_key" not in f, beacon=(215, 180, 70)),
            thing("old_tape", "Old Recording", 1412, 760, 28, 24, "old_recording.png|cassette.png",
                  active=opened and "old_tape" not in f, beacon=(130, 160, 210)),
            thing("veil_paper", "Veil Symbol", 1452, 742, 24, 24, "note.png",
                  active=opened and "veil_paper" not in f, beacon=(170, 110, 240)),
        ]
        for o in st.interactables:
            if o.ident == "chest_open":
                o.action = "none"
        st.interactables += [zone(ident, label, place) for ident, (label, place, _) in LOOK.items()]
        st.lights = self.house_lights()
        self.finish(st, walls())
        return st

    def house_lights(self) -> list:
        lights = [(x * 1.5, y * 1.5, r, c) for x, y, r, c in (
            (400, 172, 210, (170, 92, 34)), (838, 465, 230, (120, 84, 40)), (281, 425, 110, (100, 70, 36)),
            (590, 392, 80, (90, 66, 36)), (1346, 648, 230, (78, 38, 140)), (717, 352, 70, (90, 66, 36)),
            (1520, 660, 120, (40, 60, 120)), (836, 135, 130, (36, 54, 96)), (1378, 130, 110, (36, 54, 96)),
            (84, 385, 110, (36, 54, 96)), (1310, 540, 90, (70, 56, 40)), (1264, 262, 130, (74, 52, 28)),
            (360, 730, 100, (58, 42, 26)))]
        if "secret_entered" not in self.flags:
            lights = [q for q in lights if not (q[0] > 1300 * 1.5 and q[1] > 600 * 1.5)]
        if "watcher_seen" in self.flags:                                  # warm light turns violet
            lights = [(x, y, r, (int(c[0] * 0.55), int(c[1] * 0.34), int(max(c[0], c[2]) * 0.95))) for x, y, r, c in lights]
        if "clock_solved" in self.flags:
            lights.append((*PASSAGE_LIGHT, 110, (84, 40, 150)))
        return lights
