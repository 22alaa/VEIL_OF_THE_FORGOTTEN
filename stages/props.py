"""Things that stand on more than one map, and how much of each picture touches the ground."""
from __future__ import annotations

import pygame

from core.models import Prop

R = pygame.Rect

# how much of a picture's height stands on the floor (the rest is behind it: Noah can walk there)
FOOTPRINT = {"bed": 0.86, "table": 0.5, "computer": 0.45, "cabinet": 0.26, "bookshelf": 0.26, "locker": 0.2,
             "sofa": 0.5, "armchair": 0.5, "chair": 0.45, "crate": 0.55, "crate_broken": 0.55, "barrel": 0.42,
             "tower_barrel": 0.38, "cart": 0.5, "well": 0.5, "tower_car": 0.5, "recorder": 0.5, "generator": 0.5,
             "fusebox": 0.3, "controlpanel": 0.4, "tower_pillar": 0.5, "printer": 0.6, "locked_chest": 0.6,
             "locked_chest_open": 0.5, "tower_fence": 0.25, "tower_gate": 0.3, "tower": 0.28, "door": 0.3,
             "clinic_door": 0.3, "house_b": 0.72, "mosque": 0.4, "rock": 0.6, "backpack": 0.6, "backpack_open": 0.6,
             "clinic_gate": 0.25, "clinic_iv_stand": 0.2, "mosque_shoe_rack": 0.4, "mosque_book_stand": 0.5,
             "mosque_jars": 0.5,
             **{f"{k}_{n}": v for k in ("core", "core7") for n, v in (("pod", 0.26), ("pod_broken", 0.26), ("tank", 0.28), ("machine", 0.3),
                                                                      ("chair", 0.32), ("screens", 0.3), ("coil", 0.2), ("container", 0.55))}}


def make_border(w: int, h: int, side: int = 35) -> list[pygame.Rect]:
    return [R(0, 0, w, side), R(0, h - side, w, side), R(0, 0, side, h), R(w - side, 0, side, h)]


def furn(x: int, y: int, w: int, h: int, image: str, color=(90, 66, 46)) -> Prop:
    """A solid piece of furniture (its collision box is measured from the picture)."""
    return Prop(R(x, y, w, h), image, color, True)


def make_tree(x: int, y: int, w: int = 100, h: int = 170) -> Prop:
    return Prop(R(x, y, w, h), "tree_dead.png", (40, 34, 30), True, hit=R(x + w // 2 - 15, y + h - 24, 30, 20))


def grave(x: int, y: int) -> Prop:
    return Prop(R(x, y, 56, 70), "tombstone.png", (90, 90, 96), True, hit=R(x + 7, y + 50, 42, 16), optional=True)


def rock(x: int, y: int, w: int, h: int) -> Prop:
    return Prop(R(x, y, w, h), "rock.png", (60, 62, 74), True)


def fence(x: int, y: int, w: int = 200) -> Prop:
    return Prop(R(x, y, w, 76), "fence.png", (62, 46, 36), True, hit=R(x + 6, y + 58, w - 12, 12))


def lamp(x: int, y: int) -> Prop:
    """A street lamp; (x, y) is its foot."""
    return Prop(R(x - 26, y - 156, 52, 156), "lamp_post.png", (60, 55, 50), True, hit=R(x - 9, y - 13, 18, 12), optional=True)


def wire(x: int, y: int) -> Prop:
    """A piece of the wire fence around the compound; y is its foot."""
    return Prop(R(x, y - 124, 244, 124), "tower_fence.png", (88, 80, 74), True, hit=R(x, y - 16, 244, 14))


def drum(x: int, y: int) -> Prop:
    return Prop(R(x, y, 54, 72), "tower_barrel.png", (112, 66, 42), True)


def hospital_bed(x: int, y: int) -> Prop:
    return Prop(R(x, y, 98, 146), "bed.png", (92, 70, 86), True)
