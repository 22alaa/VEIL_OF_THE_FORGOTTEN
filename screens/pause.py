"""The pause menu."""
from __future__ import annotations

import pygame

from core.config import C, WIDTH
from core.utils import draw_panel
from screens.base import DOWN, Screen, UP


class PauseMenu(Screen):
    ITEMS = ("Resume", "Save Game", "Settings", "Main Menu")

    def __init__(self, game) -> None:
        super().__init__(game)
        self.index = 0

    def open(self) -> None:
        self.index = 0
        self.screens.show("pause")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key == pygame.K_ESCAPE:
            self.screens.show("world")
        elif key in UP + DOWN:
            self.index = (self.index + (-1 if key in UP else 1)) % len(self.ITEMS)
            self.play("menu_move", 0.5)
        elif confirm:
            choice = self.ITEMS[self.index]
            if choice == "Resume":
                self.screens.show("world")
            elif choice == "Settings":
                self.game.settings_page.open("pause")
            elif choice == "Save Game":
                self.notify("Game saved." if self.save() else "Could not write the save file.", 2.5)
            else:
                self.save()
                self.screens.transition(self.game.menu.open)

    def draw(self, dt: float) -> None:
        self.world.draw(0)
        self.ui.draw_veil(150)
        self.game.backdrop.panel("PAUSED", pygame.Rect(WIDTH // 2 - 230, 96, 460, 420))
        for i, label in enumerate(self.ITEMS):
            rect = pygame.Rect(0, 0, 320, 48)
            rect.center = (WIDTH // 2, 232 + i * 60)
            active = i == self.index
            draw_panel(self.screen, rect, fill=(34, 28, 22, 235) if active else (14, 13, 20, 200),
                       border=C.GOLD if active else (70, 62, 52), radius=10, width=2 if active else 1)
            self.ui.text(label, rect.center, self.ui.f_sub, C.GOLD if active else C.TEXT, True, shadow=False)
        self.ui.text("W / S  -  navigate        ENTER  -  select        ESC  -  resume", (WIDTH // 2, 494), self.ui.f_small, C.MUTED, True)
        if self.hud.toast_timer > 0:
            self.ui.text(self.hud.toast, (WIDTH // 2, 466), self.ui.f_ui_b, C.GOLD, True)
