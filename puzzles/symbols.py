"""Stage 4: the basement door. Place the three old symbols in the order the book describes."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from core.utils import draw_panel
from puzzles.base import Puzzle
from stages.stage4.data import SYMBOL_INFO, SYMBOL_ORDER

DIGIT_KEYS = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3, pygame.K_KP1: 1, pygame.K_KP2: 2, pygame.K_KP3: 3}


class SymbolPuzzle(Puzzle):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.slots: list = []            # the symbols that are already in the door

    def open(self) -> None:
        self.slots, self.shake = [], 0.0
        self.screens.show("symbols")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key == pygame.K_ESCAPE:
            self.leave()
        elif key == pygame.K_BACKSPACE:
            self.slots = self.slots[:-1]
        elif key in DIGIT_KEYS:
            if DIGIT_KEYS[key] not in self.slots and len(self.slots) < 3:
                self.slots.append(DIGIT_KEYS[key])
        elif confirm and len(self.slots) == 3:
            self._submit()

    def _submit(self) -> None:
        if self.slots == SYMBOL_ORDER:
            self.stages[4].symbols_placed()
        else:
            self.slots = []
            self.wrong("The hollows reject the arrangement.", 2.5)

    def glyph(self, number: int, c, s: int, color) -> None:
        """The carved stone of symbol `number`."""
        img = self.assets.sprite(f"symbol_{number}.png", (int(s * 2.5), int(s * 2.5)))
        if img:                                                # dim = already used
            img.set_alpha(110 if tuple(color) == tuple(C.DIM) else 255)
            self.screen.blit(img, img.get_rect(center=c))
            img.set_alpha(255)

    def draw(self, dt: float) -> None:
        self.ui.background_gradient((16, 14, 20), (5, 5, 8))
        self.ui.text("THE BASEMENT DOOR", (WIDTH // 2, 80), self.ui.f_head, C.GOLD, True)
        self.ui.divider(115, 300)
        self.ui.text("Place the three symbols in the order the old book describes.",
                     (WIDTH // 2, 150), self.ui.f_italic, C.MUTED, True)
        for i in range(3):          # the three hollows in the door
            box = pygame.Rect(0, 0, 110, 110)
            box.center = (WIDTH // 2 + (i - 1) * 150 + self.shake_offset, 270)
            filled = i < len(self.slots)
            draw_panel(self.screen, box, fill=(24, 20, 26, 235), border=C.GOLD if filled else C.GOLD_DIM, radius=10, width=2)
            if filled:
                self.glyph(self.slots[i], box.center, 34, C.TEXT)
            else:
                self.ui.text(str(i + 1), box.center, self.ui.f_sub, C.DIM, True)
        for i, number in enumerate((1, 2, 3)):     # the symbols you carry
            box = pygame.Rect(0, 0, 90, 90)
            box.center = (WIDTH // 2 + (i - 1) * 150, 430)
            used = number in self.slots
            draw_panel(self.screen, box, fill=(16, 14, 20, 235), border=(70, 62, 52) if used else C.GOLD_DIM, radius=10)
            self.glyph(number, box.center, 28, C.DIM if used else C.GOLD)
            self.ui.text(f"[{number}]  {SYMBOL_INFO[number][0]}", (box.centerx, box.bottom + 22), self.ui.f_small,
                         C.DIM if used else C.TEXT, True)
        self.ui.text("Press 1 / 2 / 3 to place a symbol  -  BACKSPACE remove  -  ENTER confirm  -  ESC leave",
                     (WIDTH // 2, HEIGHT - 40), self.ui.f_small, C.DIM, True)
