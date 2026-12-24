"""GAME OVER: every monster has its own picture and its own last words."""
from __future__ import annotations

import math

import pygame

from core.config import C, HEIGHT, MAX_HEARTS, WIDTH
from core.levels import CHAPTERS, chapter_of, chapter_start_state
from core.utils import clamp
from entities.monsters import MONSTERS
from screens.base import Screen


class GameOverPage(Screen):
    TITLE_AT = (WIDTH // 2 + 5, 274)        # where the golden words stand in every picture

    def __init__(self, game) -> None:
        super().__init__(game)
        self.over = None  # dict while GAME OVER is shown
        self._shade = None
        self._title = None

    def open(self, kind: str) -> None:
        """All hearts are gone: the whole chapter starts again (already saved, so quitting does not help)."""
        chapter = chapter_of(self.session.stage_number)
        self.stages.quiet()
        self.hunter.leave()
        self.session.flags, self.session.inventory = chapter_start_state(chapter.number, self.flags, self.session.inventory)
        self.session.hearts = MAX_HEARTS
        self.session.stage_number = CHAPTERS[chapter.number].stages[0]
        self.flags.add(f"started_{chapter.number}")
        self.save()
        self.over = dict(kind=kind, chapter=chapter)
        self.screens.show("game_over")
        self.play("game_over", 0.9)

    def key(self, key: int, char: str, confirm: bool) -> None:
        if self.screens.time < 1.4 or self.screens.fade_phase:
            return
        if key == pygame.K_ESCAPE:
            self.screens.transition(self.game.menu.open)
        elif confirm:
            self.screens.transition(lambda: self.stages.begin(self.session.stage_number))

    def title(self) -> pygame.Surface:
        """GAME OVER in worn gold, between two ornaments (game_over_title.png)."""
        path = self.assets.find("game_over_title.png")
        if self._title is None and path:
            raw = pygame.image.load(str(path)).convert_alpha()
            k = WIDTH / 1672                              # the pictures are drawn 1672 pixels wide
            self._title = pygame.transform.smoothscale(raw, (round(raw.get_width() * k), round(raw.get_height() * k)))
        elif self._title is None:
            self._title = self.ui.f_title.render("GAME OVER", True, C.GOLD)
        return self._title

    def draw(self, dt: float) -> None:
        s, t, cx = self.screen, self.screens.time, WIDTH // 2
        s.fill((3, 3, 6))
        if not self.over:
            return
        kind, chapter = self.over["kind"], self.over["chapter"]
        name, light, _, line = MONSTERS[kind]
        own = self.assets.first(f"lose_{kind}.png")
        if own:
            s.blit(self.assets.cover(own, (WIDTH, HEIGHT)), (0, 0))
        else:                                            # built from the monster's own picture
            glow = self.game.caught.monster_glow(kind)
            glow.set_alpha(int(200 + 40 * math.sin(t * 1.3)))
            s.blit(glow, glow.get_rect(center=(cx, 225)), special_flags=pygame.BLEND_RGB_ADD)
            img = self.game.caught.monster_portrait(kind)
            if img:
                img.set_alpha(235)
                s.blit(img, img.get_rect(midtop=(cx, 18)) if img.get_height() > 600 else img.get_rect(center=(cx, 268)))
                img.set_alpha(255)
        if self._shade is None:                     # only the bottom gets darker, for the small words
            self._shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for y in range(HEIGHT):
                k = clamp((y - 430) / 90, 0.0, 1.0)
                pygame.draw.line(self._shade, (0, 0, 0, int(205 * k)), (0, y), (WIDTH, y))
        s.blit(self._shade, (0, 0))
        title = self.title()
        title.set_alpha(self.ui.title_fade(0.5, 1.2))
        s.blit(title, title.get_rect(center=self.TITLE_AT))
        self.ui.text(line, (cx, 506), self.ui.f_italic, C.TEXT, True, alpha=self.ui.title_fade(1.4, 1.0))
        self.ui.text(f"All hearts are lost. Chapter {chapter.word.title()} starts again.", (cx, 537), self.ui.f_ui, C.MUTED,
                     True, alpha=self.ui.title_fade(1.8, 1.0))
        if t > 2.0:
            a = int(170 + 85 * math.sin(t * 3))
            self.ui.text("ENTER  -  Restart the chapter        ESC  -  Main menu", (cx, HEIGHT - 28), self.ui.f_ui_b, C.GOLD,
                         True, alpha=a)
