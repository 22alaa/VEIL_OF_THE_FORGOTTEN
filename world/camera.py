"""The camera: it follows Noah and never shows the black rim of a room."""
from __future__ import annotations

import math

import pygame

from core.component import Component
from core.config import CAMERA_STIFFNESS, HEIGHT, WIDTH
from core.utils import clamp, fill_box
from stages.areas import VIEW_INSET


class Camera(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.pos = pygame.Vector2(0, 0)
        self.bars = 0.0  # 1 = closed like a film picture, 0 = open

    def follow(self, dt: float) -> tuple[int, int]:
        """Moves softly toward Noah (or whatever a scene looks at); returns the corner of the picture."""
        tx, ty = self.corner(*(self.director.focus() or (self.player.x, self.player.y)))
        k = 1.0 if self.director.scene else 1.0 - math.exp(-dt * (2.6 if self.director.locked else CAMERA_STIFFNESS))
        self.pos.x += (tx - self.pos.x) * k
        self.pos.y += (ty - self.pos.y) * k
        return int(round(self.pos.x)), int(round(self.pos.y))

    def snap(self) -> None:
        self.pos.update(self.corner(self.player.x, self.player.y))

    def view_edges(self) -> tuple:
        """The part of the map the camera may show: without the black rim outside the walls (VIEW_INSET)."""
        left, top, right, bottom = VIEW_INSET.get(self.stages.area_key(), (0, 0, 0, 0))
        return left, top, self.map.world_w - right, self.map.world_h - bottom

    def corner(self, x: float, y: float) -> tuple:
        left, top, right, bottom = self.view_edges()
        return clamp(round(x) - WIDTH // 2, left, right - WIDTH), clamp(round(y) - HEIGHT // 2, top, bottom - HEIGHT)

    def open_bars(self, dt: float) -> None:
        self.bars = max(0.0, self.bars - dt * 1.1)

    def draw_bars(self) -> None:
        if self.bars > 0.01:
            h = int(86 * (1 - (1 - self.bars) ** 3))
            fill_box(self.screen, (0, 0, 0), (0, 0, WIDTH, h))
            fill_box(self.screen, (0, 0, 0), (0, HEIGHT - h, WIDTH, h))
