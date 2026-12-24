"""Inventory and evidence (8 cards per page, A / D to turn the page)."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from core.utils import draw_panel, wrap_text
from screens.base import LEFT, RIGHT, Screen

PER_PAGE = 8


class InventoryPage(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.page = 0

    def open(self) -> None:
        self.page = 0
        self.screens.show("inventory")

    def key(self, key: int, char: str, confirm: bool) -> None:
        if key in (pygame.K_i, pygame.K_ESCAPE):
            self.screens.show("world")
        elif key in LEFT:
            self.page = max(0, self.page - 1)
        elif key in RIGHT:
            self.page += 1

    def draw(self, dt: float) -> None:
        self.ui.background_gradient((16, 15, 22), (6, 6, 10))
        self.ui.text("INVENTORY & EVIDENCE", (WIDTH // 2, 70), self.ui.f_head, C.GOLD, True)
        self.ui.divider(106, 320)
        if not self.session.inventory:
            self.ui.text("Your pockets are empty.", (WIDTH // 2, 290), self.ui.f_italic, C.MUTED, True)
        items = list(self.session.inventory.values())
        pages = max(1, -(-len(items) // PER_PAGE))
        self.page = max(0, min(self.page, pages - 1))
        card_w, card_h, gap = 410, 84, 20
        for i, item in enumerate(items[self.page * PER_PAGE:(self.page + 1) * PER_PAGE]):
            col, row = i % 2, i // 2
            rect = pygame.Rect(WIDTH // 2 - card_w - gap // 2 + col * (card_w + gap), 140 + row * (card_h + 14), card_w, card_h)
            if rect.bottom > HEIGHT - 70:
                break
            draw_panel(self.screen, rect, fill=(22, 20, 28, 235), border=(100, 84, 60), radius=10)
            pygame.draw.rect(self.screen, C.GOLD, (rect.x, rect.y + 12, 4, rect.height - 24), border_radius=2)
            self.ui.text(item.name, (rect.x + 20, rect.y + 12), self.ui.f_ui_b, C.GOLD, shadow=False)
            for j, line in enumerate(wrap_text(self.ui.f_ui, item.description, card_w - 40)[:2]):
                self.ui.text(line, (rect.x + 20, rect.y + 38 + j * 21), self.ui.f_ui, C.MUTED, shadow=False)
        self.ui.text(f"{len(self.session.inventory)} item(s) collected", (WIDTH // 2, HEIGHT - 62), self.ui.f_small, C.DIM, True)
        if pages > 1:
            self.ui.text(f"A / D  -  Page {self.page + 1} / {pages}          I / ESC  -  Close",
                         (WIDTH // 2, HEIGHT - 36), self.ui.f_small, C.MUTED, True)
        else:
            self.ui.text("I / ESC  -  Close", (WIDTH // 2, HEIGHT - 36), self.ui.f_small, C.MUTED, True)
