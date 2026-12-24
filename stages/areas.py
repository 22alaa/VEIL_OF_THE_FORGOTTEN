"""The picture of every map, and how much of its rim the camera hides.  Keys: number of the stage + name of the area."""
from __future__ import annotations

# the first name that exists is used.
AREA_ART = {
    "1_street": ("stage1_road_bg.png", "stage1_road.png"),
    "2_street": ("stage2_village.png", "stage2_street_road.png", "stage2_ground.png"),
    "2_house": ("stage2_house_map.png",),
    "3_hall": ("stage3_clinic.png",),
    "3_exterior": ("stage3_yard.png", "stage3_grounds_bg.png", "stage3_ground.png"),
    "4_interior": ("stage4_hall.png",),
    "4_basement": ("stage4_cellar.png",),
    "4_exterior": ("stage4_yard.png", "stage4_courtyard_bg.png", "stage4_ground.png"),
    "6_tower_out": ("stage6_yard.png", "tower_exterior.png", "stage6_ground.png"),
    "6_tower_in": ("tower_interior.png",),
    "7_core_outside": ("stage7_yard.png",),
    "7_core_entry": ("core_room1.png",),
    "7_core_archive": ("core_room2.png",),
    "7_core_chamber": ("core_room3.png",),
    "7_core_heart": ("core_room4.png",),
}

# black rim outside the walls of an indoor map that the camera never shows: left, top, right, bottom
# (a negative top moves the wall out from under the bar with the objective)
VIEW_INSET = {"4_interior": (60, -56, 60, 40), "4_basement": (60, -56, 60, 40), "3_hall": (60, -56, 60, 40),
              **{k: (60, -56, 60, 40) for k in ("7_core_entry", "7_core_archive", "7_core_chamber")}}
