"""Everything with a code: the computer of the clinic, the speaker of the mosque and the control desks."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from core.utils import draw_panel
from puzzles.base import Puzzle

ALLOWED = {"letters": lambda ch: ch.isascii() and ch.isalpha(), "digits": str.isdigit, "both": lambda ch: ch.isascii() and ch.isalnum()}


class CodePuzzle(Puzzle):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.title = self.sub = self.answer = self.input = ""
        self.hints: list = []
        self.solved = None               # runs when the code is right
        self.allowed = "both"            # which keys count
        self.green = True                # an old green monitor, or the golden speaker
        self.dot = 0                     # a decimal point after this box
        self.denied = ""

    def open(self, title: str, sub: str, answer: str, hints: list, solved, allowed: str = "both", green: bool = True, dot: int = 0,
             denied: str = "ACCESS DENIED.") -> None:
        self.title, self.sub, self.answer, self.hints, self.solved = title, sub, answer, hints, solved
        self.allowed, self.green, self.dot, self.denied = allowed, green, dot, denied
        self.input, self.shake = "", 0.0
        self.screens.show("code")

    @property
    def length(self) -> int:
        return len(self.answer)

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key == pygame.K_ESCAPE:
            self.leave()
        elif key == pygame.K_BACKSPACE:
            self.input = self.input[:-1]
        elif confirm:
            if len(self.input) == self.length:
                self._submit()
        elif char and len(self.input) < self.length and ALLOWED[self.allowed](char):
            self.input += char.upper()

    def _submit(self) -> None:
        if self.input != self.answer:
            self.input = ""
            self.wrong(self.denied, 2, "tick")
            return
        self.leave()
        self.play("solved", 0.9)
        self.solved()

    def draw(self, dt: float) -> None:
        if self.green:
            self.ui.background_gradient((6, 16, 12), (2, 6, 5))
            accent = (120, 235, 150)
        else:
            self.ui.background_gradient((18, 14, 12), (6, 5, 5))
            accent = C.GOLD
        self.ui.text(self.title, (WIDTH // 2, 80), self.ui.f_head, accent, True)
        self.ui.divider(115, 300)
        self.ui.text(self.sub, (WIDTH // 2, 150), self.ui.f_italic, C.MUTED, True)
        n, bw, gap = self.length, 62, 14
        total = n * bw + (n - 1) * gap + (24 if self.dot else 0)
        x = WIDTH // 2 - total // 2 + self.shake_offset
        for i in range(n):
            box = pygame.Rect(x, 240, bw, 84)
            filled = i < len(self.input)
            draw_panel(self.screen, box, fill=(12, 20, 16, 235) if self.green else (24, 20, 18, 235),
                       border=accent if filled else C.GOLD_DIM, radius=8, width=2)
            if filled:
                self.ui.text(self.input[i], box.center, self.ui.f_head, C.TEXT, True)
            elif i == len(self.input) and int(self.screens.time * 2) % 2 == 0:
                pygame.draw.line(self.screen, accent, (box.centerx - 12, box.bottom - 16),
                                 (box.centerx + 12, box.bottom - 16), 3)
            x += bw + gap
            if self.dot == i + 1:
                self.ui.text(".", (x - gap // 2 + 4, box.bottom - 12), self.ui.f_head, accent, True)
                x += 24
        y = 380
        for line in self.hints:
            self.ui.text(line, (WIDTH // 2, y), self.ui.f_ui, C.MUTED, True)
            y += 30
        self.ui.text("Type  -  ENTER confirm  -  BACKSPACE erase  -  ESC leave",
                     (WIDTH // 2, HEIGHT - 40), self.ui.f_small, C.DIM, True)
