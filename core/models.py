"""Plain data models (no game logic)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import pygame

FEET_W, FEET_H, FEET_DROP = 28, 16, 24       # size of the feet box and how far its bottom is below the centre


def feet_box(x: float, y: float) -> pygame.Rect:
    return pygame.Rect(round(x) - FEET_W // 2, round(y) + FEET_DROP - FEET_H, FEET_W, FEET_H)


@dataclass
class Item:
    name: str
    description: str


@dataclass
class Player:
    x: float = 170
    y: float = 520
    speed: float = 210
    facing: str = "down"
    lantern_on: bool = False
    lantern_energy: float = 100.0
    radius: int = 24
    moving: bool = False
    anim: float = 0.0                                   # walking phase, 0..1
    vel: pygame.Vector2 = field(default_factory=pygame.Vector2)

    @property
    def feet(self) -> pygame.Rect:
        """The collision box: only his feet, so he can stand close to walls and behind furniture."""
        return feet_box(self.x, self.y)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x - self.radius), round(self.y - self.radius), self.radius * 2, self.radius * 2)


@dataclass
class Interactable:
    ident: str
    label: str
    rect: pygame.Rect
    action: str
    active: bool = True
    color: tuple[int, int, int] = (130, 100, 70)
    image: str = ""                                # sprite file name ('a.png|b.png' = fallbacks)
    size: tuple[int, int] = (0, 0)                 # drawn size; (0, 0) = rect size
    draw: bool = True                              # False = invisible trigger
    needs_light: bool = False                      # only usable while the lantern is on
    beacon: Optional[tuple[int, int, int]] = None  # pulsing glow, to find it in the dark
    solid: bool = False                            # True = Noah cannot walk through it
    hit: Optional[pygame.Rect] = None              # collision box (filled in from the picture by finish_stage)


@dataclass
class Prop:
    """Decoration (house, well, tree...). solid=True means Noah cannot walk through it."""
    rect: pygame.Rect
    image: str = ""
    color: tuple[int, int, int] = (70, 62, 58)
    solid: bool = False
    flat: bool = False        # flat decoration (rug): drawn below everything, without shadow
    hit: Optional[pygame.Rect] = None   # collision box when it is smaller than the picture (tree trunk)
    optional: bool = False    # skipped completely when its image file is missing


@dataclass
class Watcher:
    """Where the hunter is and what it does (entities/hunter.py)."""
    x: float
    y: float
    state: str = "appear"     # appear -> hunt
    timer: float = 0.0
    facing: str = "down"
    anim: float = 0.0         # animation phase in cycles
    speed: float = 0.0        # current speed (accelerates smoothly)
    top_speed: float = 0.0    # fixed hunting speed (0 = decided by how well it sees Noah)
    repath: float = 0.0       # navigation (entities/navigation.py)
    way: Optional[tuple] = None
    stuck: float = 0.0        # seconds without a step


@dataclass
class StageMap:
    """One map: its walls, the things on it and its lights."""
    number: int
    title: str
    subtitle: str
    player_start: tuple[int, int]
    interactables: list[Interactable] = field(default_factory=list)
    walls: list[pygame.Rect] = field(default_factory=list)
    props: list[Prop] = field(default_factory=list)
    world_w: int = 0
    world_h: int = 0
    indoor: bool = False
    retry_at: Optional[tuple] = None                        # where Noah wakes up after a jump scare
    area: str = ""                                          # "street" / "house" / "exterior" / "hall" / ...
    plates: list[pygame.Rect] = field(default_factory=list)  # Stage 4 basement floor plates
    lights: list = field(default_factory=list)              # (x, y, radius, colour): lamps, fires, screens
