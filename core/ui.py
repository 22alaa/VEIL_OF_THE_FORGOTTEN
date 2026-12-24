"""Drawing tools that every page shares: fonts, words, panels, shadows and the golden frame."""
from __future__ import annotations

import math

import pygame

from core.component import Component
from core.config import C, HEIGHT, WIDTH
from core.utils import clamp, draw_panel, fill_box, make_font, make_vignette

HEART = ("..XX...XX..", ".XXXX.XXXX.", "XXXXXXXXXXX", "XXXXXXXXXXX", "XXXXXXXXXXX", ".XXXXXXXXX.", "..XXXXXXX..",
         "...XXXXX...", "....XXX....", ".....X.....")


class UI(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self._text_cache = {}
        self._shadow_cache = {}
        self._heart_cache: dict = {}
        self.selector_start = pygame.time.get_ticks()      # when the golden frame began to pulse
        self.veil = pygame.Surface((WIDTH, HEIGHT))
        self.vignette = make_vignette((WIDTH, HEIGHT))
        # fonts
        self.f_title = make_font(62, bold=True)
        self.f_head = make_font(40, bold=True)
        self.f_sub = make_font(26)
        self.f_body = make_font(22)
        self.f_dialog = make_font(25)
        self.f_italic = make_font(25, italic=True)
        self.f_ui = make_font(17, serif=False)
        self.f_ui_b = make_font(17, serif=False, bold=True)
        self.f_small = make_font(14, serif=False)
        self.f_key = make_font(16, serif=False, bold=True)
        self.f_hud_label = make_font(12, serif=False, bold=True)
        self.f_hud_titles = [make_font(n, bold=True) for n in (19, 17, 15, 13)]       # long names get smaller letters
        self.f_hud_texts = [make_font(n) for n in (17, 15, 13)]
        self.f_hud_num = make_font(15, serif=False, bold=True)
        self.f_prompt = make_font(16, bold=True)

    def _render(self, font: pygame.font.Font, value: str, color: tuple) -> pygame.Surface:
        key = (id(font), value, color)
        img = self._text_cache.get(key)
        if img is None:
            if len(self._text_cache) > 900:
                self._text_cache.clear()
            img = font.render(value, True, color)
            self._text_cache[key] = img
        return img

    def text(self, value, pos, font=None, color=C.TEXT, center=False, shadow=True, alpha=255) -> pygame.Rect:
        font = font or self.f_body
        value = str(value)
        image = self._render(font, value, color)
        rect = image.get_rect(center=pos) if center else image.get_rect(topleft=pos)
        if shadow:
            sh = self._render(font, value, (0, 0, 0))
            sh.set_alpha(min(alpha, 170))
            self.screen.blit(sh, rect.move(2, 2))
        image.set_alpha(alpha)
        self.screen.blit(image, rect)
        return rect

    def key_badge(self, label: str, pos: tuple[int, int], color=C.GOLD) -> pygame.Rect:
        """Small keyboard-key icon. `pos` is its top-left corner."""
        w = max(26, self.f_key.size(label)[0] + 16)
        rect = pygame.Rect(pos, (w, 26))
        draw_panel(self.screen, rect, fill=(28, 24, 20, 235), border=color, radius=6, width=2)
        self.text(label, rect.center, self.f_key, color, center=True, shadow=False)
        return rect

    def spaced_text(self, value: str, pos: tuple[int, int], font, color, spacing: int = 2, align: str = "left") -> None:
        """Text with extra letter spacing (gives small headings a professional look)."""
        glyphs = [self._render(font, ch, color) for ch in value]
        total = sum(g.get_width() for g in glyphs) + spacing * (len(glyphs) - 1)
        x = pos[0] - (total if align == "right" else total // 2 if align == "center" else 0)
        for g in glyphs:
            g.set_alpha(255)
            self.screen.blit(g, (x, pos[1]))
            x += g.get_width() + spacing

    def title_fade(self, base: float = 0.0, duration: float = 0.9) -> int:
        return int(255 * clamp((self.screens.time - base) / duration, 0.0, 1.0))

    def background_gradient(self, top=(14, 15, 24), bottom=(6, 6, 10)) -> None:
        for y in range(0, HEIGHT, 4):
            k = y / HEIGHT
            color = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
            pygame.draw.rect(self.screen, color, (0, y, WIDTH, 4))

    def divider(self, y: int, width: int = 260) -> None:
        cx = WIDTH // 2
        pygame.draw.line(self.screen, C.GOLD_DIM, (cx - width // 2, y), (cx - 10, y), 1)
        pygame.draw.line(self.screen, C.GOLD_DIM, (cx + 10, y), (cx + width // 2, y), 1)
        pygame.draw.polygon(self.screen, C.GOLD, [(cx, y - 5), (cx + 5, y), (cx, y + 5), (cx - 5, y)])

    def draw_veil(self, alpha: float) -> None:
        self.veil.set_alpha(int(clamp(alpha, 0, 255)))
        self.screen.blit(self.veil, (0, 0))

    def draw_shadow(self, center: tuple[int, int], width: int, alpha: int = 90) -> None:
        width = max(8, int(width))
        key = (width, alpha // 8)
        shadow = self._shadow_cache.get(key)
        if shadow is None:
            shadow = pygame.Surface((width, max(8, width // 3)), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, alpha), shadow.get_rect())
            self._shadow_cache[key] = shadow
        self.screen.blit(shadow, shadow.get_rect(center=center))

    def draw_pulse_frame(self, rect: pygame.Rect) -> None:
        """The pulsing golden selector frame, drawn around any rectangle."""
        elapsed = (pygame.time.get_ticks() - self.selector_start) / 1000.0
        pulse = 0.5 + 0.5 * math.sin(elapsed * 2 * math.pi * 1.5)
        pad = 40
        surf = pygame.Surface((rect.width + pad * 2, rect.height + pad * 2), pygame.SRCALPHA)
        box = pygame.Rect(pad, pad, rect.width, rect.height)
        gold = (255, int(205 + 30 * pulse), int(90 + 50 * pulse))
        for i, width in enumerate((10, 6, 3)):
            pygame.draw.rect(surf, (*gold, int(25 + 35 * pulse) + i * 10), box.inflate(i * 2, i * 2), width, border_radius=14)
        pygame.draw.rect(surf, (8, 5, 2, 70), box, border_radius=12)
        pygame.draw.rect(surf, gold, box, 3, border_radius=12)
        pygame.draw.rect(surf, (200, 150, 50), box.inflate(-14, -14), 1, border_radius=9)
        mid = box.centery
        for side in (-1, 1):
            edge = box.left if side < 0 else box.right
            tip = edge + side * 26
            pygame.draw.line(surf, gold, (edge, mid), (tip, mid), 3)
            d = 7 + 3 * pulse
            pygame.draw.polygon(surf, gold, [(edge, mid - d), (edge - side * d, mid), (edge, mid + d), (edge + side * d, mid)])
            pygame.draw.circle(surf, gold, (tip, mid), 4)
        self.screen.blit(surf, surf.get_rect(center=rect.center))

    def gauge(self, track: pygame.Rect, fraction: float, color) -> None:
        pygame.draw.rect(self.screen, (24, 22, 30), track, border_radius=5)
        fill = track.copy()
        fill.width = int(track.width * clamp(fraction, 0.0, 1.0))
        if fill.width > 0:
            pygame.draw.rect(self.screen, color, fill, border_radius=5)
        pygame.draw.rect(self.screen, (100, 88, 72), track, 1, border_radius=5)

    def heart(self, px: int, full: bool = True) -> pygame.Surface:
        """A pixel heart; `px` is the size of one of its pixels."""
        key = (px, full)
        if key not in self._heart_cache:
            w, h = len(HEART[0]), len(HEART)
            s = pygame.Surface(((w + 2) * px, (h + 2) * px), pygame.SRCALPHA)
            cells = [(x, y) for y, row in enumerate(HEART) for x, ch in enumerate(row) if ch == "X"]
            for x, y in cells:                                          # dark outline
                fill_box(s, (16, 8, 12, 255), (x * px, y * px, px * 3, px * 3))
            for x, y in cells:
                if full:
                    tone = 236 - y * 13 - max(0, x - 6) * 7
                    color = (tone, max(18, 46 - y * 3), max(30, 62 - y * 3))
                else:
                    color = (46, 40, 48) if y > 1 else (56, 50, 58)
                fill_box(s, color, ((x + 1) * px, (y + 1) * px, px, px))
            if full:
                for x, y in ((2, 1), (1, 2), (2, 2), (3, 1)):           # shine
                    fill_box(s, (255, 158, 162), ((x + 1) * px, (y + 1) * px, px, px))
            self._heart_cache[key] = s
        return self._heart_cache[key]
