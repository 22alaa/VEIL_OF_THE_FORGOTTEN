"""The base class of every page (menu, world, dialogue, puzzles ...)."""
from __future__ import annotations

import pygame

from core.component import Component

UP, DOWN = (pygame.K_UP, pygame.K_w), (pygame.K_DOWN, pygame.K_s)
LEFT, RIGHT = (pygame.K_LEFT, pygame.K_a), (pygame.K_RIGHT, pygame.K_d)
CONFIRM = (pygame.K_RETURN, pygame.K_KP_ENTER)


class Screen(Component):
    toast_y = None            # where short messages stand on this page (None = it draws none)

    def update(self, dt: float) -> None:
        """Every frame while the page is open."""

    def draw(self, dt: float) -> None:
        raise NotImplementedError

    def key(self, key: int, char: str, confirm: bool) -> None:
        """A key was pressed while the page is open."""
