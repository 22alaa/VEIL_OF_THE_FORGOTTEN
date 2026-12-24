"""The dialogue box."""
from __future__ import annotations

from typing import Callable, Optional

import pygame

from core.config import C, HEIGHT, SPEAKER_COLORS, TYPE_SPEED, WIDTH
from core.utils import draw_panel, wrap_text
from screens.base import Screen


class DialogueBox(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.lines: list[tuple[str, str]] = []
        self.index = 0
        self.progress = 0.0
        self.then = None

    def say(self, *lines, then: Optional[Callable] = None) -> None:
        """Open the dialogue box.  A line is a text of Noah or a (speaker, text) pair; speaker "" = no name tag."""
        self.lines = [ln if isinstance(ln, tuple) else ("Noah", ln) for ln in lines]
        self.index = 0
        self.progress = 0.0
        self.then = then
        self.screens.show("dialogue")

    def clear(self) -> None:
        self.lines, self.then = [], None

    def update(self, dt: float) -> None:
        if self.screens.time > 0.5:
            self.camera.open_bars(dt)
        if self.lines:
            self.progress += TYPE_SPEED * self.game.settings.text_speed * dt

    def key(self, key: int, char: str, confirm: bool) -> None:
        if not (confirm or key in (pygame.K_e, pygame.K_SPACE)):
            return
        line = self.lines[self.index][1] if self.lines else ""
        if self.progress < len(line):
            self.progress = float(len(line))               # finish typing first
        elif self.index + 1 < len(self.lines):
            self.index += 1
            self.progress = 0.0
        else:
            self.screens.show("world")
            then, self.then = self.then, None
            if then:
                then()

    def draw(self, dt: float) -> None:
        self.world.draw(dt)
        speaker, line = self.lines[self.index] if self.lines else ("", "")
        box = pygame.Rect(30, HEIGHT - 180, WIDTH - 60, 150)
        draw_panel(self.screen, box, fill=(8, 8, 14, 238), border=(120, 100, 70), radius=14, width=2)
        if speaker:
            tab_w = self.ui.f_ui_b.size(speaker.upper())[0] + 40
            tab = pygame.Rect(box.x + 24, box.y - 17, tab_w, 34)
            draw_panel(self.screen, tab, fill=(24, 20, 18, 250), border=C.GOLD_DIM, radius=8, width=2)
            self.ui.text(speaker.upper(), tab.center, self.ui.f_ui_b, SPEAKER_COLORS.get(speaker, C.GOLD), True, shadow=False)
        font = self.ui.f_dialog if speaker else self.ui.f_italic
        color = SPEAKER_COLORS.get(speaker, C.TEXT) if speaker else (210, 200, 190)
        revealed = int(self.progress)
        y = box.y + 30
        for ln in wrap_text(font, line, box.width - 60):
            if revealed <= 0:
                break
            self.ui.text(ln[:revealed], (box.x + 30, y), font, color)
            revealed -= len(ln) + 1
            y += 32
        if self.progress >= len(line):
            blink = int(self.screens.time * 2.5) % 2 == 0
            if blink:
                pygame.draw.polygon(self.screen, C.GOLD, [(box.right - 38, box.bottom - 30), (box.right - 22, box.bottom - 30), (box.right - 30, box.bottom - 18)])
        self.ui.text(f"{self.index + 1}/{len(self.lines)}", (box.x + 30, box.bottom - 26), self.ui.f_small, C.DIM, shadow=False)
        self.ui.text("E / ENTER", (box.right - 112, box.bottom - 29), self.ui.f_small, C.DIM, shadow=False)
