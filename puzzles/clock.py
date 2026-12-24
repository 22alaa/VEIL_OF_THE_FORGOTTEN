"""Stage 2: the great clock. Three papers remember the time."""
from __future__ import annotations

import math

import pygame

from core.config import C, WIDTH
from core.utils import draw_panel
from puzzles.base import Puzzle
from stages.stage2.data import CLOCK_CODE


class ClockPuzzle(Puzzle):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.input = ""

    def open(self) -> None:
        self.input = ""
        self.screens.show("clock")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key == pygame.K_ESCAPE:
            self.leave()
        elif key == pygame.K_BACKSPACE:
            self.input = self.input[:-1]
        elif confirm:
            if self.input.zfill(4) == CLOCK_CODE:
                self.stages[2].clock_solved()
            else:
                self.input = ""
                self.wrong("The clock rejects that time.", 2, "tick")
        elif char and char.isdigit() and len(self.input) < 4:
            self.input += char

    def draw(self, dt: float) -> None:
        self.ui.background_gradient((18, 12, 16), (6, 5, 8))
        self.ui.text("THE CLOCK PUZZLE", (WIDTH // 2, 70), self.ui.f_head, C.GOLD, True)
        self.ui.divider(105, 300)
        self.ui.text("Enter the time that the three papers remember.", (WIDTH // 2, 135), self.ui.f_italic, C.MUTED, True)

        shake = self.shake_offset
        cx, cy, r = WIDTH // 2 + shake, 305, 112
        pygame.draw.circle(self.screen, (24, 18, 16), (cx, cy), r + 14)
        pygame.draw.circle(self.screen, (105, 83, 62), (cx, cy), r + 14, 7)
        pygame.draw.circle(self.screen, (30, 24, 22), (cx, cy), r)
        for i in range(12):
            ang = math.radians(i * 30)
            p1 = (cx + (r - 14) * math.sin(ang), cy - (r - 14) * math.cos(ang))
            p2 = (cx + (r - 4) * math.sin(ang), cy - (r - 4) * math.cos(ang))
            pygame.draw.line(self.screen, C.GOLD_DIM, p1, p2, 3 if i % 3 == 0 else 1)
        digits = self.input.ljust(4, "0")[:4] if self.input else "1200"
        hour, minute = int(digits[:2]) % 12, int(digits[2:]) % 60
        for length, angle, width in ((r * 0.52, (hour + minute / 60) * 30, 6), (r * 0.80, minute * 6, 4)):
            a = math.radians(angle)
            pygame.draw.line(self.screen, (230, 210, 170), (cx, cy),
                             (cx + length * math.sin(a), cy - length * math.cos(a)), width)
        pygame.draw.circle(self.screen, C.GOLD, (cx, cy), 7)

        # digit boxes
        shown = self.input
        bw, gap = 54, 12
        total = bw * 4 + gap * 3 + 30
        x = WIDTH // 2 - total // 2 + shake
        for i in range(4):
            box = pygame.Rect(x, 458, bw, 72)
            filled = i < len(shown)
            draw_panel(self.screen, box, fill=(24, 20, 18, 235), border=C.GOLD if filled else C.GOLD_DIM, radius=8, width=2)
            if filled:
                self.ui.text(shown[i], box.center, self.ui.f_head, C.TEXT, True)
            elif i == len(shown) and int(self.screens.time * 2) % 2 == 0:
                pygame.draw.line(self.screen, C.GOLD, (box.centerx - 10, box.bottom - 16), (box.centerx + 10, box.bottom - 16), 3)
            x += bw + gap
            if i == 1:
                self.ui.text(":", (x - gap + 15, box.centery - 4), self.ui.f_head, C.GOLD, True)
                x += 30
        self.ui.text("Type the four digits  -  ENTER confirm  -  BACKSPACE erase  -  ESC leave",
                     (WIDTH // 2, 565), self.ui.f_small, C.MUTED, True)
