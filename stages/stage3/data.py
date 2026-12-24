"""Stage 3 - The Silent Clinic: places, words and picture names."""
from __future__ import annotations

import pygame

R = pygame.Rect
YARD_SIZE, YARD_START = (2400, 1500), (1200, 1390)
CLINIC_STEPS = (1200, 640)                                  # in front of the clinic door
HALL_SIZE, HALL_START = (2420, 1300), (430, 1160)           # assets/tiles/stage3_clinic.png
SYMBOL_ROOMS = {"sym_v": "Ward 1", "sym_e": "Surgery", "sym_i": "Reception", "sym_l": "Isolation"}
BACK_DOOR = (2232, 178)                                     # foot of the back door, on the wall of the east hall
DOORS_UP = ((360, 470), (1045, 1155), (1720, 1830))         # doorways: corridor -> ward, surgery, Dr. Hale
DOORS_DOWN = ((250, 360), (950, 1060), (1640, 1750))        # doorways: corridor -> reception, records, isolation

# Every picture of the clinic: the first name that exists in assets/ is used, so an own picture only needs the first name.
PICTURES3 = {k: (f"clinic_{k}.png", f"clinic3_{k}.png") for k in (
    "wheelchair", "gurney", "med_cabinet", "trolley", "radiator", "bench", "plant", "plant_dead", "med_shelf", "bottle_table",
    "covered_table", "sign", "doorway", "lamp", "stain", "window_lit", "entrance_open")}
PICTURES3.update({f"window_{i}": ("clinic_window.png", f"clinic3_window_{i}.png") for i in (1, 2, 3)})
PICTURES3.update({f"board_{i}": (f"clinic_board_{i}.png", "clinic_board_1.png", f"clinic3_board_{i}.png") for i in (1, 2, 3, 4)})
PICTURES3.update({f"papers_{i}": ("clinic_papers.png", f"clinic3_papers_{i}.png") for i in (1, 2, 3)})
PICTURES3["clock"] = ("clinic_clock.png", "core_clock.png", "core7_clock.png")
WINDOWS3 = (216, 606, 886, 1336, 1596, 1996)                # middle of every window of the upper rooms
NAMES3 = tuple(zip(DOORS_UP, (600,) * 3, ("WARD 1", "SURGERY", "DR. HALE"))) + \
         tuple(zip(DOORS_DOWN, (930,) * 3, ("RECEPTION", "RECORDS", "ISOLATION")))     # doorway, foot of the wall, name
LAMPS3 = {0: (480, 610), 1: (480, 610), 2: (480, 610), 3: (480, 610), 4: (420, 610), 5: (810, 950), 6: (40, 236), 7: (40, 236),
          9: (810, 940), 10: (810, 930)}                    # light -> ceiling and foot of its hanging lamp

# things that only tell something: ident -> (label, trigger, lines)
YARD_LOOK = {
    "numbered_graves": ("Numbered Graves", R(330, 1010, 330, 40), ["No names. Only numbers: 01, 02, 03... up to 06.",
                                                                   "The seventh grave is open. And empty."]),
    "hale_car": ("Rusted Car", R(1840, 1090, 240, 50), ["A doctor's badge on the seat: HALE.",
                                                        "The keys are still in it. He never meant to stay."]),
    "clinic_well": ("Old Well", R(1140, 1060, 120, 50), ["Hospital bracelets, hundreds of them, at the bottom."]),
    "lost_bed": ("Hospital Bed", R(748, 860, 110, 40), ["A bed, out here in the rain.", "The straps were torn from the inside."]),
}
HALL_LOOK = {
    "ward_beds": ("Empty Beds", R(470, 300, 230, 24), ["Four beds, four radios. All of them tuned to nothing.",
                                                       "They slept with the static on, so they would not hear the other voice."]),
    "surgery_table": ("Operating Table", R(1085, 392, 110, 34), ["The straps are small.", "They did not only treat adults here."]),
    "hale_desk": ("Dr. Hale's Desk", R(1700, 330, 170, 36), ["A letter, never sent: 'Take our daughter and leave before the 17th.'",
                                                             "It is signed: Hale."]),
    "waiting_sofa": ("Waiting Room", R(110, 1064, 190, 26), ["The visitors' book. The same name on every page.",
                                                             "Noah. Noah. Noah. In my handwriting."]),
    "isolation_bed": ("Isolation Bed", R(1490, 1100, 100, 26), ["Scratched into the frame: IT USES MY VOICE."]),
    "lockers": ("Staff Lockers", R(894, 606, 96, 26), ["Locker 7 has my name on it.", "I have never worked here. Have I?"]),
    "covered_table": ("Covered Table", R(120, 434, 112, 26), ["Something small lies under the sheet.", "I am not going to lift it."]),
    "corridor_bed": ("Rolling Bed", R(1240, 726, 150, 26), ["The wheels are wet. Somebody pushed it here a minute ago."]),
}

# the dark windows of the clinic, upper floor then ground floor (middle points)
WINDOWS = [(round(561 + u * 0.72), 104 + round(v * 0.72)) for v, us in (
    (385, (169, 321, 433, 545, 1231, 1342, 1454, 1606)), (532, (169, 321, 433, 545, 1231, 1342, 1454, 1606))) for u in us]
CLINIC_DOOR = R(1168, 503, 66, 74)
FLOORS3 = ((R(96, 176, 644, 424), (176, 196, 190)), (R(776, 176, 648, 424), (186, 200, 204)), (R(96, 600, 2228, 330), (178, 190, 186)),
           (R(2140, 176, 184, 1054), (178, 190, 186)), (R(96, 826, 644, 474), (204, 190, 166)), (R(776, 826, 648, 404), (176, 184, 204)),
           (R(1460, 826, 644, 404), (176, 200, 178)))
FRONTS3 = tuple(R(x0, y0, x1 - x0, h) for y0, h, spans in (
    (66, 110, ((96, 740), (776, 1424), (1460, 2104), (2140, 2324))), (496, 104, ((96, 360), (470, 1045), (1155, 1720), (1830, 2140))),
    (826, 104, ((96, 250), (360, 740), (776, 950), (1060, 1424), (1460, 1640), (1750, 2104)))) for x0, x1 in spans)
LAMPS = 11                       # the first lights of the hall are electric lamps, the rest is moonlight

# where an enemy may appear
ENEMY_SPOTS = [(180, 690), (700, 700), (1160, 700), (1500, 700), (1900, 700), (2230, 420), (2230, 1000), (410, 380), (960, 340),
               (1600, 400), (400, 1120), (1010, 1010), (1680, 1160)]

# the computer: its password and the four letters on the walls
PC_WORD = "VEIL"                                      # clinic computer password
HIDDEN_LETTERS = {"sym_v": ("V", 1), "sym_e": ("E", 2), "sym_i": ("I", 3), "sym_l": ("L", 4)}

PATIENT_FILES = {
    "pf_1": ("Patient File 1", "Patient 07. Hears his own voice answering from empty rooms.",
             [("Note", "PATIENT 07 - Admitted Oct 12, 2097."),
              ("Note", "He hears his own voice answering from empty rooms. He sleeps with the radio on.")]),
    "pf_2": ("Patient File 2", "Patient 11. Draws four marks on every wall.",
             [("Note", "PATIENT 11 - Admitted Oct 14, 2097."),
              ("Note", "Forgets his name every morning. Draws four marks on every wall, always in the same order.")]),
    "pf_3": ("Patient File 3", "Patient 19. 'It listens through the radio.'",
             [("Note", "PATIENT 19 - Admitted Oct 16, 2097."),
              ("Note", "'It listens through the radio,' she whispers. Moved to observation. Next in line: Subject 001.")]),
}
