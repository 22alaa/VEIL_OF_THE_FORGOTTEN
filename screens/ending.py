"""The very last page of the game."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from screens.base import DOWN, Screen, UP


class EndPage(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.pick = 0

    def open(self) -> None:
        self.pick = 0
        self.screens.show("ending")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if self.screens.time < 1.5 or self.screens.fade_phase:
            return
        if key in UP:
            self.pick = (self.pick - 1) % 3
        elif key in DOWN:
            self.pick = (self.pick + 1) % 3
        elif confirm:
            if self.pick == 0:
                self.screens.transition(self.game.menu.open)
            elif self.pick == 1:
                self.screens.transition(lambda: (self.game.saves.new_game(), self.game.wake.start()))
            else:
                self.game.running = False

    def draw(self, dt: float) -> None:
        self.screen.fill((0, 0, 0))
        name = self.assets.first("core_ending.png", "stage7_morning.png")
        art = self.assets.cover(name, (WIDTH, HEIGHT)) if name else None
        if art:                                            # the morning stays behind the last page
            self.screen.blit(art, (0, 0))
            self.ui.draw_veil(168)
        a = self.ui.title_fade(0.0, 1.5)
        self.ui.text("VEIL OF THE FORGOTTEN", (WIDTH // 2, 150), self.ui.f_title, C.GOLD, True, alpha=a)
        self.ui.divider(200, 420)
        self.ui.text("THE END", (WIDTH // 2, 240), self.ui.f_head, C.TEXT, True, alpha=a)
        for i, label in enumerate(("Main Menu", "New Game", "Quit")):
            box = pygame.Rect(WIDTH // 2 - 130, 310 + i * 75, 260, 55)
            sel = i == self.pick
            pygame.draw.rect(self.screen, C.GOLD if sel else C.GOLD_DIM, box, 3 if sel else 1, border_radius=10)
            self.ui.text(label, box.center, self.ui.f_sub, C.GOLD if sel else C.TEXT, True)
        self.ui.text("W / S  -  navigate        ENTER  -  select", (WIDTH // 2, HEIGHT - 24), self.ui.f_small, C.DIM, True)
