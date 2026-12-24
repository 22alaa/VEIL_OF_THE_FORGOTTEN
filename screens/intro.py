"""The Continue / New Game page of a chapter."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from core.levels import CHAPTERS, chapter_of
from screens.base import DOWN, Screen, UP


class ChapterIntro(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.chapter = 1
        self.index = 0

    def options(self) -> list[str]:
        """What the chosen chapter offers right now."""
        n = self.chapter
        if not self.session.has_progress:
            return ["Begin"]
        here = chapter_of(self.session.stage_number).number == n
        started = here and (self.session.stage_number != CHAPTERS[n].stages[0] or f"started_{n}" in self.flags
                            or CHAPTERS[n].done_flag in self.flags)
        again = "New Game" if n == 1 else "Replay Chapter"
        if started or (here and n == 1):
            return ["Continue", again]
        return [again] if CHAPTERS[n].done_flag in self.flags or n == 1 else ["Begin"]

    def open(self, chapter: int) -> None:
        self.chapter, self.index = chapter, 0
        self.ui.selector_start = pygame.time.get_ticks()

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key in UP + DOWN:
            self.index = (self.index + (-1 if key in UP else 1)) % len(self.options())
            self.ui.selector_start = pygame.time.get_ticks()
        elif confirm:
            self._activate()
        elif key == pygame.K_ESCAPE:
            self.play("menu_back", 0.6)
            self.screens.transition(self.game.chapter_select.open)

    def _activate(self) -> None:
        choice, n = self.options()[self.index], self.chapter
        self.play("menu_select", 0.7)
        if choice == "Continue":
            self.screens.transition(lambda: self.stages.begin(self.session.stage_number))
        elif n == 1:
            self.screens.transition(lambda: (self.game.saves.new_game(), self.game.wake.start()))
        else:
            self.screens.transition(lambda: self.game.saves.replay_chapter(n))

    def draw(self, dt: float) -> None:
        cx, options = WIDTH // 2, self.options()
        self.index = min(self.index, len(options) - 1)
        bg = self.assets.background("intro_bg.png", (WIDTH, HEIGHT))
        if bg:
            self.screen.blit(bg, (0, 0))
            shade = pygame.Surface((WIDTH, 230), pygame.SRCALPHA)
            for y in range(230):
                pygame.draw.line(shade, (0, 0, 0, int(190 * y / 230)), (0, y), (WIDTH, y))
            self.screen.blit(shade, (0, HEIGHT - 230))
        else:
            self.ui.background_gradient((16, 14, 24), (5, 5, 9))
        chapter = CHAPTERS[self.chapter]
        base_y = HEIGHT - 150 if len(options) > 1 else HEIGHT - 110
        self.ui.text(f"CHAPTER {chapter.word}  -  {chapter.name}", (cx, base_y - 62), self.ui.f_sub, C.TEXT, True)
        for i, label in enumerate(options):
            rect = pygame.Rect(0, 0, 340, 50)
            rect.center = (cx, base_y + i * 70)
            if i == self.index:
                self.ui.draw_pulse_frame(rect)
            self.ui.text(label.upper(), rect.center, self.ui.f_sub, C.GOLD if i == self.index else C.MUTED, True)
        self.ui.text("W / S  -  navigate        ENTER  -  select        ESC  -  back",
                     (cx, HEIGHT - 16), self.ui.f_small, C.DIM, True)
