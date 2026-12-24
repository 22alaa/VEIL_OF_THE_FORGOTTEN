"""The main menu."""
from __future__ import annotations

import math

import pygame

from core.config import C, HEIGHT, TITLE, WIDTH
from core.levels import chapter_of
from core.utils import clamp
from screens.backdrop import ABOUT, MENU_BUTTON_HEIGHT, MENU_BUTTON_WIDTHS, MENU_CENTERS, MENU_ITEMS, MENU_SX, MENU_SY
from screens.base import DOWN, Screen, UP


class MainMenu(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.index = 0
        self._frame_y = None  # the frame glides between the entries
        self._frame_w = 0.0
        self._about_line = ""
        self._about_since = 0.0

    def open(self) -> None:
        """Back to the main menu; runs while the screen is black."""
        self.hunter.leave()
        self.stages.quiet()
        self.audio.start_music()
        self.screens.show("menu")

    def rects(self) -> list[pygame.Rect]:
        rects = []
        for (cx, cy), width in zip(MENU_CENTERS, MENU_BUTTON_WIDTHS):
            r = pygame.Rect(0, 0, int(width * MENU_SX), int(MENU_BUTTON_HEIGHT * MENU_SY))
            r.center = (int(cx * MENU_SX), int(cy * MENU_SY))
            rects.append(r)
        return rects

    def draw(self, dt: float) -> None:
        t, clock, s = self.screens.time, pygame.time.get_ticks() / 1000.0, self.screen
        art = self.game.backdrop.art()
        self.game.backdrop.draw(clock)
        rects = self.rects()
        target = rects[self.index]
        # the frame glides to the chosen entry
        if self._frame_y is None or t < 0.05:
            self._frame_y, self._frame_w = float(target.centery), float(target.width)
        self._frame_y += (target.centery - self._frame_y) * 0.22
        self._frame_w += (target.width - self._frame_w) * 0.22
        frame = pygame.Rect(0, 0, round(self._frame_w), target.height)
        frame.center = (target.centerx, round(self._frame_y))
        if art["living"]:
            self._draw_title(art, t, clock)
        elif not self.assets.find("menu_bg.png"):
            self.ui.text(TITLE.upper(), (WIDTH // 2, 120), self.ui.f_title, C.GOLD, True)
        if t > 0.7 or not art["living"]:
            self.ui.draw_pulse_frame(frame)
        for i, (label, rect) in enumerate(zip(MENU_ITEMS, rects)):
            near = clamp(1.0 - abs(self._frame_y - rect.centery) / 34.0, 0.0, 1.0)
            show = clamp((t - 0.45 - i * 0.14) / 0.6, 0.0, 1.0)
            if art["living"]:
                img, halo = art["items"][i], art["halo"][i]
                if near > 0.02:
                    halo.set_alpha(int(170 * near * show * (0.8 + 0.2 * math.sin(clock * 3))))
                    s.blit(halo, halo.get_rect(center=rect.center), special_flags=0)
                img.set_alpha(int(255 * show * (0.80 + 0.20 * near)))
                s.blit(img, img.get_rect(center=(rect.centerx, rect.centery + round(10 * (1 - show) ** 2))))
            elif not self.assets.find("menu_bg.png"):
                self.ui.text(label, rect.center, self.ui.f_head, C.GOLD if near > 0.5 else C.TEXT, True)
        self._draw_footer(t)

    def _draw_title(self, art: dict, t: float, clock: float) -> None:
        title = art["title"]
        at = title.get_rect(topleft=(round(359 * MENU_SX), round(193 * MENU_SY)))
        title.set_alpha(self.ui.title_fade(0.0, 1.0))
        self.screen.blit(title, at)
        sweep = (clock % 7.0) / 1.5                        # a line of light runs over the gold
        if sweep < 1.0 and t > 1.0:
            shine = pygame.Surface(title.get_size(), pygame.SRCALPHA)
            shine.blit(art["band"], (int(-120 + (title.get_width() + 240) * sweep), 0))
            shine.blit(art["white"], (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            self.screen.blit(shine, at)

    def _draw_footer(self, t: float) -> None:
        """What the chosen entry does, and the keys."""
        label = MENU_ITEMS[self.index]
        if label == "Play":
            chapter = chapter_of(self.session.stage_number)
            line = (f"Chapter {chapter.word.title()}  -  {chapter.name}" if self.session.has_progress
                    else "Wake up, Noah. The night has already begun.")
        else:
            line = ABOUT.get(label, "")
        if self._about_line != label:
            self._about_line, self._about_since = label, t
        a = int(255 * clamp((t - max(self._about_since, 0.9)) / 0.45, 0.0, 1.0))
        cx = round(828 * MENU_SX)
        self.ui.text(line, (cx, 510), self.ui.f_italic, C.TEXT, True, alpha=a)
        keys = (("W", ""), ("S", "Navigate"), ("ENTER", "Select"))
        widths = [max(26, self.ui.f_key.size(k)[0] + 16) + (self.ui.f_ui.size(d)[0] + 34 if d else 6) for k, d in keys]
        x = cx - (sum(widths) - 24) // 2
        for (key, desc), w in zip(keys, widths):
            badge = self.ui.key_badge(key, (x, HEIGHT - 44), C.GOLD_DIM)
            if desc:
                self.ui.text(desc, (badge.right + 9, HEIGHT - 41), self.ui.f_ui, C.MUTED)
            x += w

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key in UP:
            self._move(-1)
        elif key in DOWN:
            self._move(1)
        elif confirm:
            self._activate()
        elif key == pygame.K_ESCAPE:
            self.game.running = False

    def _move(self, step: int) -> None:
        self.index = (self.index + step) % len(MENU_ITEMS)
        self.ui.selector_start = pygame.time.get_ticks()
        self.play("menu_move", 0.5)

    def _activate(self) -> None:
        self.play("menu_select", 0.7)
        if self.index == 0:
            self.ui.selector_start = pygame.time.get_ticks()
            self.screens.transition(self.game.chapter_select.open)
        elif self.index == 1:
            self.screens.show("instructions")
        elif self.index == 2:
            self.game.settings_page.open("menu")
        elif self.index == 3:
            self.screens.show("credits")
        else:
            self.game.running = False
