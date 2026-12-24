"""The settings page (main menu and pause menu)."""
from __future__ import annotations

import pygame

from core.config import C, HEIGHT, WIDTH
from core.settings import LIMITS, TEXT_SPEEDS
from core.utils import clamp, draw_panel
from core.window import SIZES, set_window_size
from screens.base import DOWN, LEFT, RIGHT, Screen, UP

ROWS = (("music", "Music", "The music of the menu and of the chases."),
        ("effects", "Sound Effects", "Doors, steps, voices and everything that hunts you."),
        ("ambience", "Rain & Ambience", "Rain, wind and the hum of empty rooms."),
        ("brightness", "Brightness", "Turn it up if the village is too dark on your screen."),
        ("text", "Text Speed", "How fast the dialogue is written."),
        ("fullscreen", "Fullscreen", "Also with the F11 key, at any time."),
        ("size", "Window Size", "The size of the window when fullscreen is off."),
        ("hints", "Key Hints", "The line with the keys at the lower edge of the game."),
        ("reset", "Restore Defaults", "Press ENTER to put everything back."))


class SettingsPage(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.index = 0
        self.back = "menu"               # the page to go back to
        self._bar_y = None               # the golden bar glides between the rows

    @property
    def values(self) -> dict:
        return self.game.settings.values

    def open(self, back: str) -> None:
        self.back, self.index, self._bar_y = back, 0, None
        self.screens.show("settings")

    def key(self, key: int, char: str, confirm: bool) -> None:
        name = ROWS[self.index][0]
        if key == pygame.K_ESCAPE:
            self.game.settings.store()
            self.play("menu_back", 0.6)
            self.screens.show(self.back)
        elif key in UP + DOWN:
            self.index = (self.index + (-1 if key in UP else 1)) % len(ROWS)
            self.play("menu_move", 0.5)
        elif key in LEFT:
            self._change(name, -1)
        elif key in RIGHT:
            self._change(name, 1)
        elif confirm:
            self._change(name, 0)

    def _change(self, name: str, step: int) -> None:
        s = self.values
        if name == "reset":
            if step == 0:
                self.game.settings.restore()
                self.play("menu_select", 0.7)
        elif name == "fullscreen":
            self.game.settings.toggle_fullscreen()
        elif name == "hints":
            s[name] = not s[name]
        elif name == "size":
            if s["fullscreen"]:
                return
            now = s["size"] if s["size"] >= 0 else 0
            s["size"] = (now + (step or 1)) % len(SIZES) if step == 0 else int(clamp(now + step, *LIMITS[name]))
            set_window_size(SIZES[s["size"]])
        else:
            low, high = LIMITS[name]
            value = s[name] + (step or 1)
            s[name] = low if step == 0 and value > high else int(clamp(value, low, high))
            if name in ("music", "effects", "ambience"):
                self.audio.apply_volumes()
                if name == "effects":
                    self.play("pickup", 0.7)                       # so the new volume can be heard
        self.game.settings.store()

    def _value_text(self, name: str) -> str:
        s = self.values
        if name == "text":
            return TEXT_SPEEDS[s["text"]][0]
        if name == "size":
            return "Automatic" if s["size"] < 0 else f"{round(WIDTH * SIZES[s['size']])} x {round(HEIGHT * SIZES[s['size']])}"
        return "On" if s[name] else "Off"

    def draw(self, dt: float) -> None:
        panel = pygame.Rect(150, 22, 660, 556)
        if self.back == "pause":
            self.world.draw(0)
            self.ui.draw_veil(170)
            self.game.backdrop.panel("SETTINGS", panel)
        else:
            self.game.backdrop.page("SETTINGS", panel, "")
        top, step = panel.y + 118, 41
        want = top + self.index * step
        self._bar_y = want if self._bar_y is None else self._bar_y + (want - self._bar_y) * 0.3
        bar = pygame.Rect(panel.x + 24, round(self._bar_y) - 18, panel.w - 48, 36)
        draw_panel(self.screen, bar, fill=(54, 43, 26, 190), border=C.GOLD, radius=9)
        for i, (name, label, _) in enumerate(ROWS):
            y, active = top + i * step, i == self.index
            dead = name == "size" and self.values["fullscreen"]
            colour = C.DIM if dead else C.GOLD if active else C.TEXT
            if name == "reset":
                self.ui.text(label, (WIDTH // 2, y), self.ui.f_body, colour, True)
                continue
            size = self.ui.f_body.size(label)[1]
            self.ui.text(label, (panel.x + 50, y - size // 2), self.ui.f_body, colour)
            if name in ("music", "effects", "ambience", "brightness"):
                self._slider(name, y, active)
            else:
                cx = panel.right - 160
                self.ui.text(self._value_text(name), (cx, y), self.ui.f_body, colour, True)
                if active and not dead:
                    for side in (-1, 1):
                        x = cx + side * 96
                        pygame.draw.polygon(self.screen, C.GOLD, [(x + side * 7, y), (x - side * 3, y - 7), (x - side * 3, y + 7)])
        self.ui.text(ROWS[self.index][2], (WIDTH // 2, panel.bottom - 54), self.ui.f_italic, C.MUTED, True)
        self.ui.text("W / S  -  choose        A / D  -  change        ESC  -  back", (WIDTH // 2, panel.bottom - 22), self.ui.f_small, C.MUTED, True)

    def _slider(self, name: str, y: int, active: bool) -> None:
        low, high = LIMITS[name]
        value = self.values[name]
        x0, w = 520, 190
        k = (value - low) / (high - low)
        track = pygame.Rect(x0, y - 4, w, 8)
        pygame.draw.rect(self.screen, (26, 23, 28), track, border_radius=4)
        middle = x0 + w // 2 if low < 0 else x0
        x = x0 + round(w * k)
        fill = pygame.Rect(min(middle, x), y - 4, abs(x - middle), 8)
        if fill.w > 1:
            pygame.draw.rect(self.screen, C.GOLD if active else C.GOLD_DIM, fill, border_radius=4)
        pygame.draw.rect(self.screen, (104, 86, 58), track, 1, border_radius=4)
        pygame.draw.circle(self.screen, (24, 18, 10), (x, y), 10)
        pygame.draw.circle(self.screen, C.GOLD if active else (178, 150, 98), (x, y), 8)
        pygame.draw.circle(self.screen, (255, 240, 200), (x - 2, y - 2), 2)
        shown = f"{value:+d}" if low < 0 and value else str(value)
        self.ui.text(shown, (x0 + w + 34, y), self.ui.f_ui_b, C.GOLD if active else C.TEXT, True)
