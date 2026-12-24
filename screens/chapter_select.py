"""Chapter selection: one background, three doors that light up softly while the selection moves."""
from __future__ import annotations

import math

import pygame

from core.config import C, HEIGHT, WIDTH
from core.levels import CHAPTERS, chapter_of
from core.utils import clamp, fill_box
from screens.base import DOWN, LEFT, RIGHT, Screen, UP

ART = (1672, 941)                                                      # size of chapters_bg.png
PANELS = [(68, 131, 377, 640), (641, 131, 394, 641), (1238, 131, 372, 641)]
TITLE_Y = 442                                                          # centre of the painted chapter name
BACK = (92, 849, 265, 55)
KX, KY = WIDTH / ART[0], HEIGHT / ART[1]


def to_screen(r) -> pygame.Rect:
    return pygame.Rect(round(r[0] * KX), round(r[1] * KY), round(r[2] * KX), round(r[3] * KY))


class ChapterSelect(Screen):
    toast_y = HEIGHT - 62

    def __init__(self, game) -> None:
        super().__init__(game)
        self.selected = 0      # 0, 1, 2 = chapters, 3 = BACK
        self.last = 0
        self.glow = [0.0, 0.0, 0.0]      # how bright every panel is right now (0..1); eased, so changes never jump
        self.shake = 0.0
        self.layers = None
        self.unlock = -1.0  # seconds since the chosen chapter was unlocked (-1 = nothing new)

    def is_open(self, i: int) -> bool:
        """Chapter i+1 opens when the chapter before it is finished."""
        return i == 0 or CHAPTERS[i].done_flag in self.flags

    def open(self, unlock: bool = False) -> None:
        """The chapter page.  unlock: a chapter has just been finished, so the lock of the next one falls off."""
        self.stages.quiet()
        self.unlock = 0.0 if unlock else -1.0
        self.hunter.leave()
        self.audio.start_music()
        self.selected = self.last = chapter_of(self.session.stage_number).number - 1
        self.glow = [0.0, 0.0, 0.0]
        self.ui.selector_start = pygame.time.get_ticks()
        self.screens.show("chapter_select")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if 0.0 <= self.unlock < 1.5:
            return                                             # first look: the lock is still falling
        if key == pygame.K_ESCAPE:
            self.play("menu_back", 0.6)
            self.screens.transition(self.game.menu.open)
        elif key in LEFT + RIGHT and self.selected < 3:
            self.selected = (self.selected + (1 if key in RIGHT else -1)) % 3
            self.last = self.selected
            self.play("menu_move", 0.5)
        elif key in DOWN and self.selected < 3:
            self.selected = 3
            self.ui.selector_start = pygame.time.get_ticks()
            self.play("menu_move", 0.5)
        elif key in UP and self.selected == 3:
            self.selected = self.last
            self.play("menu_move", 0.5)
        elif confirm:
            self._activate()

    def _activate(self) -> None:
        i = self.selected
        if i == 3:
            self.play("menu_back", 0.6)
            self.screens.transition(self.game.menu.open)
        elif not self.is_open(i):
            self.play("menu_back", 0.5)
            self.shake = 0.45
            self.notify(f"Finish Chapter {CHAPTERS[i].word.title()} first.", 2)
        else:
            self.play("menu_select", 0.7)
            self.game.intro.open(i + 1)
            if self.game.intro.options() == ["Begin"] and i and chapter_of(self.session.stage_number).number == i + 1:
                self.screens.transition(lambda: self.stages.begin(self.session.stage_number))      # goes on with the hearts that are left
            elif self.game.intro.options() == ["Begin"] and i:       # nothing to choose: start at once
                self.screens.transition(lambda: self.game.saves.replay_chapter(i + 1))
            else:
                self.screens.transition(lambda: self.screens.show("intro"))

    def art(self) -> list:
        """For every chapter: the lit panel, the white name, the golden name and its halo."""
        if self.layers is not None:
            return self.layers
        self.layers = []
        bg = self.assets.stretch("chapters_bg.png", (WIDTH, HEIGHT))
        for i, panel in enumerate(PANELS):
            r = to_screen(panel)
            lit = pygame.Surface(r.size)
            if bg:
                lit.blit(bg, (0, 0), r)
                lit.blit(lit.copy(), (0, 0), special_flags=pygame.BLEND_RGB_ADD)
            else:
                lit.fill((26, 26, 36))
            path = self.assets.find(f"chapter_title_{i + 1}.png")
            if path:
                raw = pygame.image.load(str(path)).convert_alpha()
                white = pygame.transform.smoothscale(raw, (round(raw.get_width() * KX), round(raw.get_height() * KY)))
            else:
                white = self.ui.f_head.render(f"Chapter {CHAPTERS[i + 1].word.title()}", True, (255, 255, 255))
            gold = white.copy()
            gold.fill((255, 206, 104, 255), special_flags=pygame.BLEND_RGBA_MULT)
            w, h = white.get_size()
            halo = pygame.Surface((w + 60, h + 60), pygame.SRCALPHA)
            halo.blit(gold, (30, 30))
            small = pygame.transform.smoothscale(halo, ((w + 60) // 9, (h + 60) // 9))
            halo = pygame.transform.smoothscale(small, (w + 60, h + 60))
            self.layers.append((r, lit, white, gold, halo))
        return self.layers

    def update(self, dt: float) -> None:
        k = 1.0 - math.exp(-dt * 7.0)
        for i in range(3):
            self.glow[i] += ((1.0 if self.selected == i else 0.0) - self.glow[i]) * k
        self.shake = max(0.0, self.shake - dt)
        if self.unlock >= 0.0:
            before, self.unlock = self.unlock, self.unlock + dt
            for at, name, volume in ((0.7, "lock_break", 0.9), (1.1, "solved", 0.7)):
                if before < at <= self.unlock:
                    self.play(name, volume)

    def draw(self, dt: float) -> None:
        s, t = self.screen, self.screens.time
        bg = self.assets.stretch("chapters_bg.png", (WIDTH, HEIGHT))
        s.fill((0, 0, 0))
        if bg:
            s.blit(bg, (0, 0))
        for i, (r, lit, white, gold, halo) in enumerate(self.art()):
            g, unlocked, chapter = self.glow[i], self.is_open(i), CHAPTERS[i + 1]
            opening = self.unlock if self.selected == i and 0.0 <= self.unlock < 2.2 else -1.0
            if opening >= 0.0:                                 # dark until the lock is gone
                g *= clamp((opening - 0.9) / 0.8, 0.0, 1.0)
            breathe = 0.88 + 0.12 * math.sin(t * 2.6)
            shake = int(5 * math.sin(self.shake * 60)) if self.shake and self.selected == i else 0
            r = r.move(shake, 0)
            if unlocked and g > 0.01:
                lit.set_alpha(int(200 * g * breathe))
                s.blit(lit, r)
            shade = pygame.Surface(r.size, pygame.SRCALPHA)
            shade.fill((2, 3, 8, int((110 if unlocked else 165) * (1 - g) + (0 if unlocked else 90) * g)))
            s.blit(shade, r)
            cy = round(TITLE_Y * KY) - round(8 * g)
            tone = 1.0 if unlocked else 0.45
            if g > 0.01:
                halo.set_alpha(int(190 * g * breathe * tone))
                s.blit(halo, halo.get_rect(center=(r.centerx, cy)))
            white.set_alpha(int(255 * (1 - g) * (0.8 if unlocked else 0.4)))
            s.blit(white, white.get_rect(center=(r.centerx, cy)))
            gold.set_alpha(int(255 * g * (1.0 if unlocked else 0.5)))
            s.blit(gold, gold.get_rect(center=(r.centerx, cy)))
            line = tuple(int(a + (b - a) * g) for a, b in zip((70, 68, 72), C.GOLD if unlocked else (120, 112, 110)))
            pygame.draw.rect(s, line, r, 1 + round(g), border_radius=2)
            self.ui.text(chapter.name, (r.centerx, cy + 62), self.ui.f_ui, C.TEXT, True, alpha=int(235 * g))
            state = ("COMPLETE" if chapter.done_flag in self.flags else "IN PROGRESS" if f"started_{i + 1}" in self.flags
                     else "NEW") if unlocked else "LOCKED"
            if 0.0 <= opening < 0.8:
                state = "LOCKED"
            y = r.bottom - 26
            if not unlocked:
                self._padlock(r.centerx, y - 34, (150, 144, 140) if g < 0.5 else C.WARN)
            if opening >= 0.0:
                self._falling_lock(r, y - 34, opening)
            self.ui.spaced_text(state, (r.centerx, y - 7), self.ui.f_hud_label,
                                C.GOLD if state == "COMPLETE" else C.ACCENT if state != "LOCKED" else C.MUTED, 2, "center")
        if self.selected == 3:
            self.ui.draw_pulse_frame(to_screen(BACK))
        self.ui.text("A / D  -  choose        ENTER  -  select        ESC  -  back",
                     (WIDTH // 2, HEIGHT - 16), self.ui.f_small, C.DIM, True)

    def _falling_lock(self, r: pygame.Rect, y: int, t: float) -> None:
        """The padlock shakes, breaks and falls; a wave of light runs over the door."""
        if t < 0.7:
            self._padlock(r.centerx + int(3 * math.sin(t * 70) * clamp((t - 0.3) / 0.2, 0, 1)), y, C.WARN)
        elif t < 1.4:
            k = t - 0.7
            fade = clamp(1.0 - k / 0.7, 0.0, 1.0)
            self._padlock(r.centerx + int(26 * k), y + int(240 * k * k - 40 * k), tuple(int(v * fade) for v in C.GOLD))
        k = (t - 1.0) / 0.9
        if 0.0 < k < 1.0:
            v = int(90 * (1.0 - k))
            clip = self.screen.get_clip()
            self.screen.set_clip(r)
            fill_box(self.screen, (v, int(v * 0.8), int(v * 0.4)), (r.x, r.bottom - int(r.h * k * 1.2), r.w, 90), pygame.BLEND_RGB_ADD)
            self.screen.set_clip(clip)
            pygame.draw.rect(self.screen, C.GOLD, r.inflate(int(26 * k), int(26 * k)), 1, border_radius=4)

    def _padlock(self, x: int, y: int, color) -> None:
        pygame.draw.arc(self.screen, color, (x - 8, y - 14, 16, 20), 0, math.pi, 3)
        pygame.draw.rect(self.screen, color, (x - 11, y - 3, 22, 17), border_radius=3)
        pygame.draw.circle(self.screen, (20, 18, 22), (x, y + 4), 3)
        pygame.draw.line(self.screen, (20, 18, 22), (x, y + 4), (x, y + 9), 2)
