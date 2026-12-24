"""The two quiet pages of the menu: how to play, and who made the game."""
from __future__ import annotations

import pygame

from core.config import C, MAX_HEARTS, WIDTH
from core.utils import clamp
from screens.base import Screen


class MenuPage(Screen):
    def key(self, key: int, char: str, confirm: bool) -> None:
        if key == pygame.K_ESCAPE or confirm:
            self.screens.show("menu")


class InstructionsPage(MenuPage):
    def draw(self, dt: float) -> None:
        panel = pygame.Rect(170, 42, 620, 520)
        self.game.backdrop.page("INSTRUCTIONS", panel)
        rows = [("W A S D", "Move (arrow keys also work)"), ("E", "Interact, pick up, listen, continue dialogue"),
                ("F", "Lantern on / off (it recovers while it is off)"), ("R", "Use the Signal Radio"),
                ("I", "Inventory and evidence"), ("ESC", "Pause menu"), ("F11", "Fullscreen")]
        for i, (key, desc) in enumerate(rows):
            y = panel.y + 112 + i * 42
            a = int(255 * clamp((self.screens.time - 0.1 - i * 0.07) / 0.35, 0.0, 1.0))
            self.ui.key_badge(key, (panel.x + 44, y))
            self.ui.text(desc, (panel.x + 168, y + 3), self.ui.f_ui, C.TEXT, alpha=a)
        y = panel.bottom - 84
        for i in range(MAX_HEARTS):
            heart = self.ui.heart(2)
            self.screen.blit(heart, heart.get_rect(center=(panel.x + 62 + i * 34, y + 8)))
        self.ui.text("Three hearts. Lose them all and the chapter starts again.", (panel.x + 168, y), self.ui.f_ui, C.TEXT)


class CreditsPage(MenuPage):
    def draw(self, dt: float) -> None:
        panel = pygame.Rect(210, 42, 540, 520)
        self.game.backdrop.page("CREDITS", panel)
        rows = [("Game Design & Story", "Veil Of The Forgotten Team"), ("Programming", "Python  /  pygame"),
                ("Art & Animation", "Original character and environment art"), ("Music & Sound", "Original ambience and effects")]
        for i, (role, name) in enumerate(rows):
            a = int(255 * clamp((self.screens.time - 0.15 - i * 0.16) / 0.5, 0.0, 1.0))
            y = panel.y + 124 + i * 76
            self.ui.text(role.upper(), (WIDTH // 2, y), self.ui.f_small, C.GOLD_DIM, True, alpha=a)
            self.ui.text(name, (WIDTH // 2, y + 27), self.ui.f_body, C.TEXT, True, alpha=a)
        self.ui.text("Thank you for playing.", (WIDTH // 2, panel.bottom - 62), self.ui.f_italic, C.MUTED, True)
