"""Full-screen title cards (stages, areas, chapters) and the result page at the end of every stage."""
from __future__ import annotations

import math

import pygame

from core.config import C, HEIGHT, WIDTH
from core.levels import STAGE_CARDS, stage_label
from core.utils import clamp
from screens.base import Screen

CARD_TIME = 4.2          # seconds before a card closes by itself
RESULT_TIME = 9.0


class TitleCard(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.card = None  # (image, title, subtitle, then, small line on top) while a card is shown
        self._shade = None

    def open(self, image, title: str, sub: str, then=None, kicker: str = "") -> None:
        """`then` runs while the screen is black, after the card has faded out."""
        self.card = (image, title, sub, then, kicker)
        self.screens.show("card")

    def stage_card(self) -> None:
        n = self.session.stage_number
        self.open(self.stage_picture(n), self.map.title, self.map.subtitle, self.stages.enter_world, stage_label(n))

    def stage_picture(self, number: int):
        return self.assets.first(*STAGE_CARDS[number].split("|")) or None

    def open_area(self, image, title: str, sub: str, then=None) -> None:
        """Establishing shot of an area (skipped when the picture does not exist)."""
        if image and self.assets.find(image):
            self.open(image, title, sub, then)
        elif then:
            then()

    def walk_to(self, area: str, spawn, card=None, title: str = "", sub: str = "", then=None) -> None:
        """Walk through a door, then show the area card (if any), then run `then`."""
        self.stages.go_area(area, spawn, then=lambda: self.open_area(card, title, sub, then))

    def _done(self) -> None:
        then = self.card[3] if self.card else None
        self.card = None
        self.screens.show("world")
        if then:
            then()

    def key(self, key: int, char: str, confirm: bool) -> None:
        if confirm and self.screens.time > 0.8:
            self.screens.transition(self._done)

    def update(self, dt: float) -> None:
        if self.screens.time > CARD_TIME:
            self.screens.transition(self._done)

    def draw_picture(self, image: str, dim: int = 0) -> bool:
        if isinstance(image, pygame.Surface):              # a picture the game has drawn itself
            bg = image
        else:
            bg = self.assets.cover(image, (WIDTH, HEIGHT)) if image else None
        if not bg:
            return False
        self.screen.blit(bg, (0, 0))
        if dim:
            self.ui.draw_veil(dim)
        return True

    def draw(self, dt: float) -> None:
        self.screen.fill((0, 0, 0))
        if not self.card:
            return
        image, title, sub, _, kicker = self.card
        bg = self.draw_picture(image)
        if bg:
            if self._shade is None:
                self._shade = pygame.Surface((WIDTH, 260), pygame.SRCALPHA)
                for y in range(260):
                    pygame.draw.line(self._shade, (0, 0, 0, int(225 * (y / 260) ** 1.1)), (0, y), (WIDTH, y))
            self.screen.blit(self._shade, (0, HEIGHT - 260))
        y = HEIGHT - 128 if bg else HEIGHT // 2
        if kicker:
            self.ui.text(kicker, (WIDTH // 2, y - 42), self.ui.f_ui_b, C.GOLD_DIM, True, alpha=self.ui.title_fade(0.4))
        self.ui.text(title, (WIDTH // 2, y), self.ui.f_head, C.GOLD, True, alpha=self.ui.title_fade(0.6))
        self.growing_line(y + 32, 0.9)
        self.ui.text(sub, (WIDTH // 2, y + 58), self.ui.f_italic, C.TEXT, True, alpha=self.ui.title_fade(1.2))

    def growing_line(self, y: int, start: float) -> None:
        k = clamp((self.screens.time - start) / 0.8, 0.0, 1.0)
        half = int(150 * (1 - (1 - k) ** 3))
        if half > 6:
            cx = WIDTH // 2
            pygame.draw.line(self.screen, C.GOLD_DIM, (cx - half, y), (cx - 8, y))
            pygame.draw.line(self.screen, C.GOLD_DIM, (cx + 8, y), (cx + half, y))
            pygame.draw.polygon(self.screen, C.GOLD, [(cx, y - 4), (cx + 4, y), (cx, y + 4), (cx - 4, y)])


class ResultPage(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.result = None  # dict while the result page of a stage is shown

    def open(self, image, line: str, then) -> None:
        self.result = dict(image=image, line=line, then=then, title=self.map.title, label=stage_label(self.session.stage_number),
                           time=self.session.stage_clock, items=max(0, len(self.session.inventory) - self.session.stage_items),
                           caught=self.session.catches - self.session.stage_catches)
        self.play("solved", 0.6)
        self.screens.show("result")

    def _done(self) -> None:
        then, self.result = self.result["then"], None
        then()

    def update(self, dt: float) -> None:
        if self.screens.time > RESULT_TIME:
            self.screens.transition(self._done)

    def key(self, key: int, char: str, confirm: bool) -> None:
        if confirm and self.screens.time > 1.6:
            self.screens.transition(self._done)

    def draw(self, dt: float) -> None:
        r, cx = self.result, WIDTH // 2
        self.screen.fill((3, 4, 7))
        if not r:
            return
        own = "_end." in (r["image"] or "")             # a picture made for this page may stay brighter
        self.game.card.draw_picture(r["image"], 100 if own else 150)
        self.screen.blit(self.ui.vignette, (0, 0))
        self.ui.text(r["label"], (cx, 118), self.ui.f_ui_b, C.GOLD_DIM, True, alpha=self.ui.title_fade(0.2))
        self.ui.text("STAGE COMPLETE", (cx, 160), self.ui.f_head, C.GOLD, True, alpha=self.ui.title_fade(0.4))
        self.game.card.growing_line(194, 0.6)
        self.ui.text(r["title"].title(), (cx, 222), self.ui.f_sub, C.TEXT, True, alpha=self.ui.title_fade(0.8))
        caught = r["caught"]
        stats = (("TIME", f"{int(r['time'] // 60):02d}:{int(r['time'] % 60):02d}"), ("EVIDENCE FOUND", str(r["items"])),
                 ("TIMES CAUGHT", "None" if caught <= 0 else str(caught)))
        for i, (name, value) in enumerate(stats):
            a = self.ui.title_fade(1.2 + i * 0.3)
            x = cx + (i - 1) * 210
            self.ui.text(value, (x, 312), self.ui.f_head, C.TEXT, True, alpha=a)
            self.ui.text(name, (x, 350), self.ui.f_hud_label, C.GOLD_DIM, True, alpha=a)
            if i:
                pygame.draw.line(self.screen, tuple(int(v * a / 255) for v in (90, 76, 56)), (x - 105, 292), (x - 105, 356))
        self.ui.text(r["line"], (cx, 432), self.ui.f_italic, C.MUTED, True, alpha=self.ui.title_fade(2.3, 1.4))
        if self.screens.time > 2.6:
            blink = 0.65 + 0.35 * math.sin(self.screens.time * 3)
            self.ui.text("ENTER  -  Continue", (cx, HEIGHT - 44), self.ui.f_ui_b, C.GOLD, True, alpha=int(255 * blink))
