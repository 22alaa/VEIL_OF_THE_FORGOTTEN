"""Wake-up cinematic: Noah's eyes open slowly on the bridge of his dream."""
from __future__ import annotations

import math

import pygame

from core.config import C, HEIGHT, WIDTH
from core.utils import clamp, fill_box, make_color_glow
from screens.base import Screen

# (time, how far the eyes are open 0..1): two heavy blinks, then awake
LIDS = [(0.0, 0.0), (1.7, 0.0), (2.6, 0.20), (3.1, 0.17), (3.6, 0.0), (4.1, 0.0), (5.1, 0.46), (5.7, 0.42), (6.1, 0.03),
        (6.4, 0.03), (7.8, 1.0)]
SHARP = [(0.0, 0.0), (4.1, 0.15), (5.7, 0.45), (6.4, 0.55), (8.4, 1.0)]       # the picture comes into focus
TEXT_AT = 8.6
LAMPS = [(269, 190, 1.0), (687, 190, 1.0), (347, 213, 0.6), (609, 213, 0.6), (399, 224, 0.4), (561, 224, 0.4)]


def _along(track: list, t: float) -> float:
    for (t0, a), (t1, b) in zip(track, track[1:]):
        if t < t1:
            k = clamp((t - t0) / (t1 - t0), 0.0, 1.0)
            return a + (b - a) * k * k * (3 - 2 * k)
    return track[-1][1]


class WakeCinematic(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.frames = None
        self.shade = None
        self._lid = None
        self._glow = None

    def load_frames(self) -> list:
        """The dream picture: very blurred, blurred, sharp."""
        if self.frames is None:
            path = self.assets.find("wake_scene.png") or self.assets.find("wake_13.png")
            sharp = pygame.Surface((WIDTH, HEIGHT))
            if path:
                raw = pygame.image.load(str(path)).convert()
                k = max(WIDTH / raw.get_width(), HEIGHT / raw.get_height())
                raw = pygame.transform.smoothscale(raw, (round(raw.get_width() * k), round(raw.get_height() * k)))
                sharp.blit(raw, raw.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            soft = [pygame.transform.smoothscale(pygame.transform.smoothscale(sharp, (WIDTH // n, HEIGHT // n)), (WIDTH, HEIGHT))
                    for n in (22, 7)]
            self.frames = [*soft, sharp]
        return self.frames

    def start(self) -> None:
        self.load_frames()
        self.audio.fade_music(1500)
        self.play("breath", 0.6)
        self.screens.show("wake")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if not confirm or self.screens.time <= 1.0:
            return
        if self.screens.time < TEXT_AT:
            self.screens.time = TEXT_AT                    # skip the animation
        elif self.screens.time > TEXT_AT + 2.2:
            self.screens.transition(lambda: self.stages.begin(1))

    def _lid_edge(self) -> pygame.Surface:
        """A soft edge: black above, transparent below."""
        if self._lid is None:
            self._lid = pygame.Surface((1, 70), pygame.SRCALPHA)
            for y in range(70):
                k = 1 - y / 69
                self._lid.set_at((0, y), (6, 1, 2, int(255 * k * k * (3 - 2 * k))))
        return self._lid

    def _draw_lids(self, opened: float) -> None:
        s, edge = self.screen, self._lid_edge()
        if opened >= 0.995:
            return
        if opened <= 0.004:
            s.fill((3, 1, 2))
            return
        reach = HEIGHT * 0.66 * opened                       # half height of the opening in the middle
        step = 6
        strip = pygame.transform.scale(edge, (step, 70))
        flipped = pygame.transform.flip(strip, False, True)
        for x in range(0, WIDTH, step):
            u = (x + step / 2) / WIDTH * 2 - 1
            half = reach * (1 - abs(u) ** 2.2 * (1 - 0.72 * opened))
            top, low = HEIGHT / 2 - half, HEIGHT / 2 + half * 0.92
            fill_box(s, (6, 1, 2), (x, 0, step, max(0, top - 34)))
            s.blit(strip, (x, top - 35))
            fill_box(s, (6, 1, 2), (x, low + 34, step, HEIGHT))
            s.blit(flipped, (x, low - 35))

    def draw(self, dt: float) -> None:
        t, s, cx = self.screens.time, self.screen, WIDTH // 2
        far, near, sharp = self.load_frames()
        focus = _along(SHARP, t)
        a, b, k = (far, near, focus * 2) if focus < 0.5 else (near, sharp, focus * 2 - 1)
        s.blit(a, (0, 0))
        b.set_alpha(int(255 * clamp(k, 0.0, 1.0)))
        s.blit(b, (0, 0))
        b.set_alpha(255)
        if self._glow is None:
            self._glow = make_color_glow(110, (120, 74, 24))
        for i, (x, y, size) in enumerate(LAMPS):             # the lamps on the bridge breathe
            glow = self._glow
            glow.set_alpha(int(255 * size * (0.55 + 0.16 * math.sin(t * 6.1 + i) * math.sin(t * 2.7 + i * 2))))
            s.blit(glow, glow.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
        s.blit(self.ui.vignette, (0, 0))
        self._draw_lids(_along(LIDS, t))
        q = t - TEXT_AT
        if q <= 0:
            if t > 1.0:
                self.ui.text("ENTER  -  Skip", (WIDTH - 66, HEIGHT - 20), self.ui.f_small, C.DIM, True, alpha=int(150 * clamp(t - 1.0, 0, 1)))
            return
        if self.shade is None:
            self.shade = pygame.Surface((WIDTH, 300), pygame.SRCALPHA)
            for y in range(300):
                pygame.draw.line(self.shade, (0, 0, 0, int(225 * (y / 300) ** 1.2)), (0, y), (WIDTH, y))
        self.shade.set_alpha(int(255 * clamp(q, 0.0, 1.0)))
        s.blit(self.shade, (0, HEIGHT - 300))
        fade = lambda start, time=1.0: int(255 * clamp((q - start) / time, 0.0, 1.0))
        self.ui.text("WAKE UP, NOAH", (cx, HEIGHT - 158), self.ui.f_head, C.GOLD, True, alpha=fade(0.0))
        half = int(160 * (1 - (1 - clamp((q - 0.4) / 0.8, 0, 1)) ** 3))
        if half > 8:
            y = HEIGHT - 124
            pygame.draw.line(s, C.GOLD_DIM, (cx - half, y), (cx - 8, y))
            pygame.draw.line(s, C.GOLD_DIM, (cx + 8, y), (cx + half, y))
            pygame.draw.polygon(s, C.GOLD, [(cx, y - 4), (cx + 4, y), (cx, y + 4), (cx - 4, y)])
        self.ui.text("Welcome to the village that remembers what you tried to forget.", (cx, HEIGHT - 96), self.ui.f_italic,
                     C.TEXT, True, alpha=fade(0.8))
        self.ui.text("Find the light. Follow the voice. Uncover the truth.", (cx, HEIGHT - 64), self.ui.f_italic, C.MUTED, True,
                     alpha=fade(1.5))
        if q > 2.2:
            self.ui.text("ENTER  -  Begin", (cx, HEIGHT - 26), self.ui.f_ui_b, C.GOLD, True,
                         alpha=int(255 * (0.65 + 0.35 * math.sin(t * 3))))
