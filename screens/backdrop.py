"""The living picture behind the menu (fire, fog, moon, something that watches) and the panels of its pages."""
from __future__ import annotations

import math
import random

import pygame

from core.component import Component
from core.config import C, HEIGHT, WIDTH
from core.utils import clamp, draw_panel, fill_box, make_color_glow

# the painted menu
MENU_ART_SIZE = (1630, 965)
MENU_SX, MENU_SY = WIDTH / MENU_ART_SIZE[0], HEIGHT / MENU_ART_SIZE[1]
MENU_CENTERS = [(828, 440), (828, 514), (828, 588), (828, 660), (828, 730)]
MENU_ITEMS = ["Play", "Instructions", "Settings", "Credits", "Exit"]
MENU_BUTTON_WIDTHS = [310, 440, 380, 380, 310]
MENU_BUTTON_HEIGHT = 76

# lights of the picture: x, y, radius, colour, how nervous the flame is
FIRES = [(190, 291, 118, (120, 66, 20), 1.0), (773, 322, 84, (110, 60, 18), 1.0), (263, 279, 46, (96, 48, 14), 0.5),
         (554, 279, 50, (96, 48, 14), 0.5), (651, 279, 50, (96, 48, 14), 0.5), (138, 306, 26, (110, 58, 16), 0.9),
         (430, 294, 26, (110, 58, 16), 0.9), (695, 306, 24, (110, 58, 16), 0.9), (872, 292, 30, (110, 58, 16), 0.9),
         (42, 283, 24, (110, 58, 16), 0.9)]
MOON = (472, 46)
EYES = [(802, 248), (100, 214), (352, 236)]          # dark places where two violet eyes may open
ABOUT = {"Instructions": "How to stay alive in the village.",
         "Settings": "Sound, brightness, text and window.",
         "Credits": "The people behind the veil.",
         "Exit": "Leave. The village will wait for you."}


class MenuBackdrop(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self._art = None
        self._sparks = []

    def art(self) -> dict:
        if self._art is not None:
            return self._art

        def layer(name: str):
            path = self.assets.find(name)
            if not path:
                return None
            raw = pygame.image.load(str(path)).convert_alpha()
            return pygame.transform.smoothscale(raw, (round(raw.get_width() * MENU_SX), round(raw.get_height() * MENU_SY)))

        art = {"scene": self.assets.background("menu_scene.png", (WIDTH, HEIGHT)), "title": layer("menu_title.png"),
               "items": [layer(f"menu_{label.lower()}.png") for label in MENU_ITEMS]}
        art["living"] = bool(art["scene"] and art["title"] and all(art["items"]))
        if not art["living"]:                            # a layer is missing: the old painted picture
            art["scene"] = self.assets.background("menu_bg.png", (WIDTH, HEIGHT))
        fog = self.assets.find("menu_fog.png")
        art["fog"] = pygame.image.load(str(fog)).convert_alpha() if fog else None
        art["fires"] = [make_color_glow(r, color) for _, _, r, color, _ in FIRES]
        art["moon"] = make_color_glow(150, (34, 50, 72))
        if art["living"]:
            white = art["title"].copy()
            white.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_ADD)
            w, h = white.get_size()
            band = pygame.Surface((120, h), pygame.SRCALPHA)
            for x in range(120):
                a = int(190 * math.sin(math.pi * x / 119) ** 2)
                pygame.draw.line(band, (255, 250, 226, a), (x, 0), (x - 26, h))
            art["white"], art["band"] = white, band
            art["halo"] = []
            for img in art["items"]:
                iw, ih = img.get_size()
                pad = pygame.Surface((iw + 40, ih + 40), pygame.SRCALPHA)
                pad.blit(img, (20, 20))
                small = pygame.transform.smoothscale(pad, ((iw + 40) // 7, (ih + 40) // 7))
                art["halo"].append(pygame.transform.smoothscale(small, pad.get_size()))
        self._art = art
        return art

    def draw(self, t: float, dim: int = 0) -> None:
        art, s = self.art(), self.screen
        if not art["scene"]:
            self.ui.background_gradient((20, 18, 30), (6, 6, 10))
            return
        s.blit(art["scene"], (0, 0))
        moon = art["moon"]
        moon.set_alpha(int(150 + 50 * math.sin(t * 0.7)))
        s.blit(moon, moon.get_rect(center=MOON), special_flags=pygame.BLEND_RGB_ADD)
        self._eyes(t)
        if art["fog"]:                                   # two layers of fog with different speed
            for speed, y, alpha in ((7.0, 196, 95), (-12.0, 258, 80)):
                fog = art["fog"]
                fog.set_alpha(int(alpha + 18 * math.sin(t * 0.3 + y)))
                x = (t * speed) % fog.get_width()
                s.blit(fog, (int(x) - fog.get_width(), y))
                s.blit(fog, (int(x), y))
        for i, ((x, y, _, _, nerves), glow) in enumerate(zip(FIRES, art["fires"])):
            flame = 0.66 + nerves * (0.15 * math.sin(t * 7.3 + i * 2.1) * math.sin(t * 3.1 + i) + 0.09 * math.sin(t * 13.7 + i * 4))
            glow.set_alpha(int(255 * clamp(flame, 0.0, 1.0)))
            s.blit(glow, glow.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
        self._draw_sparks(t)
        s.blit(self.ui.vignette, (0, 0))
        if dim:
            self.ui.draw_veil(dim)

    def _eyes(self, t: float) -> None:
        """Every few seconds something opens its eyes between the trees, looks, and is gone."""
        period = 13.0
        n, k = int(t // period), t % period
        if k < 6.0 or k > 9.6:
            return
        k -= 6.0
        a = clamp(k / 0.7, 0, 1) * clamp((3.6 - k) / 0.5, 0, 1)
        blink = 0.12 if 1.7 < k < 1.86 else 1.0
        x, y = EYES[n % len(EYES)]
        glow = self.lights.beacon((120, 60, 220), 3)
        glow.set_alpha(int(150 * a * blink))
        self.screen.blit(glow, glow.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
        glow.set_alpha(255)
        v = a * blink
        for side in (-1, 1):
            r = pygame.Rect(0, 0, 6, max(1, round(3 * blink)))
            r.center = (x + side * 6, y)
            pygame.draw.ellipse(self.screen, (int(40 + 170 * v), int(26 + 110 * v), int(60 + 195 * v)), r)

    def _draw_sparks(self, t: float) -> None:
        """Small sparks rise from the two stone lamps."""
        if not self._sparks:
            rng = random.Random(6)
            self._sparks = [(rng.choice(((190, 282), (190, 282), (773, 316))), rng.uniform(3.0, 6.0), rng.random() * 6,
                             rng.uniform(-16, 16), rng.random() * 6.3) for _ in range(22)]
        for (x, y), life, start, drift, ph in self._sparks:
            k = ((t + start) % life) / life
            px = x + drift * k + 7 * math.sin(t * 1.6 + ph)
            py = y - 96 * k
            a = (1.0 - k) * min(1.0, k * 8)
            fill_box(self.screen, (int(200 * a), int(112 * a), int(34 * a)), (px, py, 2, 2), special_flags=pygame.BLEND_RGB_ADD)

    def page(self, title: str, panel: pygame.Rect, keys: str = "ESC / ENTER  -  Back") -> None:
        self.draw(pygame.time.get_ticks() / 1000.0, 120)
        self.panel(title, panel)
        if keys:
            self.ui.text(keys, (WIDTH // 2, panel.bottom - 26), self.ui.f_small, C.MUTED, True)

    def panel(self, title: str, panel: pygame.Rect) -> None:
        draw_panel(self.screen, panel, fill=(7, 8, 14, 222), border=(124, 100, 64), radius=16, width=2)
        pygame.draw.rect(self.screen, (58, 48, 36), panel.inflate(-14, -14), 1, border_radius=12)
        self.ui.text(title, (WIDTH // 2, panel.y + 48), self.ui.f_head, C.GOLD, True)
        self.ui.divider(panel.y + 84, 320)
