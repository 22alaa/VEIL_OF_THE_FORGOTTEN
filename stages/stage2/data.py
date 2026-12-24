"""Stage 2 - The Abandoned House: places, words and picture names."""
from __future__ import annotations

import pygame

from stages.stage2.house_map import at, spot

R = pygame.Rect
HOUSE_START = spot(850, 712)          # behind the front door
DOORSTEP = (1651, 726)                # on the street, in front of the house
STREET_SIZE = (2600, 1500)
STREET_START = (334, 1372)            # the road that comes from the village gate
STAIRWELL = spot(1198, 762)           # the hidden side of the passage
PASSAGE = spot(1132, 556)             # the foot of the side stairs in the hall
VIOLET = 1150 * 1.5, 640 * 1.5        # right of / below this point is the hidden room
HALL_SPOTS = [spot(*p) for p in ((590, 520), (1010, 500), (850, 600), (840, 690), (420, 490), (240, 610),
                                 (1290, 500), (1110, 270), (240, 290), (850, 320), (1410, 350), (400, 800))]
VIOLET_SPOTS = [spot(*p) for p in ((1530, 822), (1440, 770), (1300, 775), (1360, 750))]

# things in the house that only tell something: ident -> (label, place in the drawing, lines)
LOOK = {
    "fireplace": ("Fireplace", (360, 160, 80, 36), ["The fire is still burning.", "Nobody has lived here for years. So who feeds it?"]),
    "tea_table": ("Low Table", (366, 300, 72, 28), ["Two cups. One is cold. One is still warm."]),
    "globe": ("Old Globe", (214, 552, 36, 34), ["Every country has been scratched out. Only one village is left."]),
    "writing_desk": ("Writing Desk", (50, 450, 70, 42), ["The same sentence, over and over: 'I must not forget her name.'",
                                                         "The name itself has been cut out of every page."]),
    "stair_window": ("Tall Window", (800, 170, 70, 32), ["Rain on black glass.", "For a moment the reflection was not standing the way I am."]),
    "stove": ("Iron Stove", (1270, 440, 58, 44), ["Three plates in the sink. Three chairs. A family of three."]),
    "dinner": ("Dinner Table", (1190, 270, 150, 46), ["The table is set. Dinner turned to dust on the plates.",
                                                      "They got up in the middle of a meal and never came back."]),
    "library_shelf": ("Bookshelf", (300, 715, 90, 34), ["Medical books. 'Memory and its Removal', signed by Dr. Hale."]),
}

# the same on the street: ident -> (label, trigger, lines)
STREET_LOOK = {
    "village_well": ("Village Well", R(1000, 880, 120, 60), ["Coins at the bottom. Hundreds of them.",
                                                             "All of them thrown in on the same day: October 17."]),
    "closed_house": ("Quiet House", R(620, 770, 80, 30), ["I knock twice.", "Something inside knocks back. Three times."]),
    "open_house": ("Empty House", R(980, 654, 80, 30), ["The table is set. The food is still warm.", "Nobody is here."]),
    "street_cart": ("Broken Cart", R(1230, 1130, 180, 50), ["Toys, coats, a birdcage. They were packing to leave.",
                                                            "None of the bags has a name on it. The labels were cut out."]),
    "small_grave": ("Small Grave", R(1196, 670, 66, 34), ["A child's grave, with fresh flowers.",
                                                          "There is a photo on the stone. The little girl is holding my hand."]),
}

MANOR = R(1370, 309, 560, 381)                 # the big house on the street
TOWER = (MANOR.x + 424, MANOR.y + 131)         # its one lit window
DOORWAY = R(MANOR.x + 251, MANOR.y + 265, 62, 74)
CLINIC_GATE = (2240, 334)                      # middle of the clinic gate, at its foot
PASSAGE_LIGHT = spot(1132, 566)
FIRE = at(398, 176).topleft                    # the fireplace
WINDOWS = [at(*p).topleft for p in ((836, 140), (1378, 110), (84, 390), (1516, 670))]
HIDDEN_ROOM = at(1144, 603, 470, 310)          # stays black until Noah has been inside
CHANDELIER = (1179, 450)                       # where the cut-out of the house picture belongs
# the Watcher always comes from the village side, so the road to the clinic gate stays open
STREET_SPOTS2 = [(700, 1010), (1060, 1015), (1210, 905), (1240, 1240), (360, 1250), (900, 940), (1130, 1130)]

# every clock paper carries one fragment of the answer
CLOCK_CODE = "0317"           # 03:17, the answer of the clock puzzle
PAPER_CLUES = {
    "paper_1": ("Paper I - Desk Drawer", "'The night began at three.'  (03)"),
    "paper_2": ("Paper II - Behind the Painting", "'Seventeen minutes before the silence.'  (17)"),
    "paper_3": ("Paper III - Hidden Message", "'Set the hands to the moment everything disappeared.'"),
}
