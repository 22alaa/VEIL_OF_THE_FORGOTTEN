"""Put things in the right order: the parts of the control desk and the timeline board."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from core.utils import draw_panel
from puzzles.base import Puzzle


class SequencePuzzle(Puzzle):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.title = self.prompt = self.hint = ""
        self.options: list = []          # (name, colour)
        self.answer: list = []           # the right order, as positions in `options`
        self.picked: list = []
        self.solved = None               # runs when the order is right

    def open(self, title: str, prompt: str, options: list, answer: list, hint: str, solved) -> None:
        self.title, self.prompt, self.options, self.answer, self.hint, self.solved = title, prompt, options, answer, hint, solved
        self.picked, self.shake = [], 0.0
        self.screens.show("sequence")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key == pygame.K_ESCAPE:
            self.leave()
        elif key == pygame.K_BACKSPACE:
            self.picked = self.picked[:-1]
        elif char and char.isdigit():
            i = int(char) - 1
            if 0 <= i < len(self.options) and i not in self.picked:
                self.picked.append(i)
                if len(self.picked) == len(self.answer):
                    self._submit()

    def _submit(self) -> None:
        if self.picked == self.answer:
            self.leave()
            self.solved()
        else:
            self.picked = []
            self.wrong("Wrong order. Try again.", 2)

    def draw(self, dt: float) -> None:
        R = pygame.Rect
        self.ui.background_gradient((16, 14, 22), (6, 5, 9))
        self.ui.text(self.title, (WIDTH // 2, 80), self.ui.f_head, C.GOLD, True)
        self.ui.divider(118, 300)
        self.ui.text(self.prompt, (WIDTH // 2, 160), self.ui.f_italic, C.MUTED, True)
        n = len(self.answer)
        for i in range(n):
            box = R(WIDTH // 2 - (n * 110) // 2 + i * 110 + 5 + self.shake_offset, 215, 100, 90)
            draw_panel(self.screen, box, fill=(24, 20, 18, 235), border=C.GOLD_DIM, radius=8, width=2)
            if i < len(self.picked):
                label, col = self.options[self.picked[i]]
                pygame.draw.rect(self.screen, col, box.inflate(-30, -50), border_radius=6)
                self.ui.text(label, (box.centerx, box.bottom - 16), self.ui.f_small, C.TEXT, True, shadow=False)
            else:
                self.ui.text(f"SLOT {i + 1}", box.center, self.ui.f_small, C.DIM, True, shadow=False)
        for i, (label, col) in enumerate(self.options):
            box = R(WIDTH // 2 - (n * 150) // 2 + i * 150 + 5, 350, 140, 80)
            used = i in self.picked
            draw_panel(self.screen, box, fill=(20, 18, 24, 235), border=(60, 56, 52) if used else col, radius=8, width=2)
            self.ui.key_badge(str(i + 1), (box.x + 8, box.y + 8), C.DIM if used else C.GOLD)
            self.ui.text(label, (box.centerx, box.centery + 14), self.ui.f_ui_b, C.DIM if used else C.TEXT, True, shadow=False)
        self.ui.text(self.hint, (WIDTH // 2, 480), self.ui.f_ui, C.NOTE, True)
        self.ui.text(f"Press 1 to {len(self.options)}  -  BACKSPACE undo  -  ESC leave", (WIDTH // 2, HEIGHT - 40), self.ui.f_small, C.MUTED, True)
