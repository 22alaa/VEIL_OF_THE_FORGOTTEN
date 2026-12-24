"""The bar at the top of the game, the prompt at the bottom and the short messages."""
from __future__ import annotations

import math

import pygame

from core.component import Component
from core.config import C, HEIGHT, MAX_HEARTS, WIDTH
from core.levels import stage_label
from core.models import Interactable
from core.utils import clamp, draw_panel, wrap_text


class HUD(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.toast = ""
        self.toast_timer = 0.0

    def notify(self, message: str, seconds: float = 3.0) -> None:
        self.toast, self.toast_timer = message, seconds

    def update(self, dt: float) -> None:
        if self.toast_timer > 0:
            self.toast_timer -= dt

    def draw(self) -> None:
        bar = pygame.Rect(12, 10, WIDTH - 24, 66)
        draw_panel(self.screen, bar, fill=(8, 8, 14, 215), border=(120, 98, 66), radius=12)
        pygame.draw.rect(self.screen, (60, 50, 38), bar.inflate(-8, -8), 1, border_radius=9)   # thin inner frame
        pygame.draw.line(self.screen, C.GOLD, (bar.x + 40, bar.y), (bar.x + 150, bar.y), 2)    # golden accent on top

        def separator(x: int) -> None:
            pygame.draw.line(self.screen, (80, 68, 52), (x, bar.y + 14), (x, bar.bottom - 14), 1)

        # ---- stage ----
        self.ui.spaced_text(stage_label(self.session.stage_number), (32, 20), self.ui.f_hud_label, C.GOLD_DIM, 2)
        font = next((f for f in self.ui.f_hud_titles if f.size(self.map.title)[0] <= 256), self.ui.f_hud_titles[-1])
        self.ui.text(self.map.title, (32, 48 - font.get_height() // 2), font, C.GOLD, shadow=False)
        separator(300)

        # ---- objective ----
        ox = 334
        pygame.draw.polygon(self.screen, C.GOLD, [(ox - 14, 27), (ox - 9, 22), (ox - 4, 27), (ox - 9, 32)])
        self.ui.spaced_text("OBJECTIVE", (ox, 20), self.ui.f_hud_label, C.GOLD_DIM, 2)
        font = next((f for f in self.ui.f_hud_texts if len(wrap_text(f, self.session.quest, 274)) <= 2), self.ui.f_hud_texts[-1])
        for i, ln in enumerate(wrap_text(font, self.session.quest, 274)[:2]):      # long objective: smaller letters, never cut
            self.ui.text(ln, (ox, 36 + i * 18), font, C.TEXT, shadow=False)
        separator(622)

        # ---- lantern ----
        lx = 660
        energy = self.player.lantern_energy
        if "lantern_obtained" in self.flags:
            on = self.player.lantern_on
            color = C.ACCENT if energy > 40 else C.WARN if energy > 15 else C.DANGER
            dot = color if on else C.DIM
            pygame.draw.circle(self.screen, dot, (lx - 14, 27), 5)
            pygame.draw.circle(self.screen, dot, (lx - 14, 27), 8, 1)
            self.ui.spaced_text(f"LANTERN  \u00b7  {'ON' if on else 'OFF'}", (lx, 20), self.ui.f_hud_label, C.GOLD_DIM, 2)
            self.ui.text(f"{int(energy)}%", (lx + 140, 19), self.ui.f_hud_num, C.TEXT, shadow=False)
            track = pygame.Rect(lx, 44, 160, 10)
            pygame.draw.rect(self.screen, (24, 22, 30), track, border_radius=5)
            fill = track.copy()
            fill.width = int(track.width * energy / 100)
            if fill.width > 0:
                pygame.draw.rect(self.screen, color, fill, border_radius=5)
                pygame.draw.line(self.screen, (255, 255, 255), (fill.x + 4, fill.y + 2), (fill.right - 4, fill.y + 2), 1)
            pygame.draw.rect(self.screen, (100, 88, 72), track, 1, border_radius=5)
        else:
            pygame.draw.circle(self.screen, C.DIM, (lx - 14, 27), 5, 1)
            self.ui.spaced_text("LANTERN", (lx, 20), self.ui.f_hud_label, C.GOLD_DIM, 2)
            self.ui.text("Not found yet", (lx, 38), self.ui.f_hud_texts[0], C.DIM, shadow=False)
        separator(836)

        # ---- items ----
        self.ui.spaced_text("ITEMS", (888, 20), self.ui.f_hud_label, C.GOLD_DIM, 2, align="center")
        self.ui.text(str(len(self.session.inventory)), (888, 47), self.ui.f_hud_titles[0], C.TEXT, True, shadow=False)

        self.draw_toast()

        if self.screens.current == "world" and self.session.wake_timer <= 0 and self.screens.time < 12 and self.game.settings.values["hints"]:
            self.ui.text("E  interact    |    F  lantern    |    I  inventory    |    ESC  pause",
                         (22, HEIGHT - 24), self.ui.f_small, C.DIM, alpha=int(255 * clamp((12 - self.screens.time) / 2, 0, 1)))

    def draw_prompt(self, target: Interactable) -> None:
        label = " ".join(w[:1].upper() + w[1:] for w in target.label.split())
        spacing = 1
        label_w = sum(self.ui.f_prompt.size(ch)[0] for ch in label) + spacing * (len(label) - 1)
        rect = pygame.Rect(0, 0, label_w + 92, 42)
        rect.midbottom = (WIDTH // 2, HEIGHT - 30)
        draw_panel(self.screen, rect, fill=(8, 8, 14, 230), border=C.GOLD, radius=21, width=2)
        pygame.draw.rect(self.screen, (70, 58, 42), rect.inflate(-8, -8), 1, border_radius=17)
        self.ui.key_badge("E", (rect.x + 14, rect.centery - 13))
        pygame.draw.line(self.screen, (90, 76, 56), (rect.x + 52, rect.y + 10), (rect.x + 52, rect.bottom - 10), 1)
        self.ui.spaced_text(label, (rect.x + 66, rect.centery - 10), self.ui.f_prompt, C.TEXT, spacing)

    def draw_toast(self, y: int = 86) -> None:
        """The short message under the top bar (also used by menus and puzzles)."""
        if self.toast_timer > 0:
            a = int(255 * min(1.0, self.toast_timer / 0.5))
            if a < 70:                                       # no empty frame while the words fade away
                return
            w = self.ui.f_ui_b.size(self.toast)[0] + 44
            r = pygame.Rect(0, 0, w, 38)
            r.midtop = (WIDTH // 2, y)
            draw_panel(self.screen, r, fill=(12, 11, 18, 225), border=C.GOLD_DIM, radius=19)
            self.ui.text(self.toast, r.center, self.ui.f_ui_b, C.GOLD, True, shadow=False, alpha=a)

    def draw_hearts(self) -> None:
        box = pygame.Rect(12, 82, 126, 40)
        draw_panel(self.screen, box, fill=(8, 8, 14, 205), border=(120, 98, 66), radius=12)
        t = pygame.time.get_ticks() / 1000.0
        for i in range(MAX_HEARTS):
            img = self.ui.heart(2, i < self.session.hearts)
            c = (box.x + 27 + i * 36, box.centery + 1)
            if self.session.hearts == 1 and i == 0:                             # the last heart beats
                k = 1.0 + 0.16 * max(0.0, math.sin(t * 6.5)) ** 3
                img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
            self.screen.blit(img, img.get_rect(center=c))
