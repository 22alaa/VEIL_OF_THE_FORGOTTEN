"""The settings of the player: volumes, brightness, text speed and window.  Kept in settings.json, beside the save file."""
from __future__ import annotations

import json

import pygame

from core.component import Component
from core.config import HEIGHT, SETTINGS_PATH, WIDTH
from core.utils import clamp
from core.window import SIZES, paint_title_bar

DEFAULTS = {"music": 8, "effects": 8, "ambience": 8, "brightness": 0, "text": 1, "fullscreen": False, "size": -1, "hints": True}
TEXT_SPEEDS = (("Slow", 0.55), ("Normal", 1.0), ("Fast", 2.0), ("Instant", 1000.0))
LIMITS = {"music": (0, 10), "effects": (0, 10), "ambience": (0, 10), "brightness": (-5, 5), "text": (0, len(TEXT_SPEEDS) - 1),
          "size": (0, len(SIZES) - 1)}


class Settings(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.values = dict(DEFAULTS)
        self._light = None
        self.load()

    def load(self) -> None:
        self.values = dict(DEFAULTS)
        try:
            data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            for key, default in DEFAULTS.items():
                value = data.get(key, default)
                if isinstance(default, bool):
                    self.values[key] = bool(value)
                elif key == "size" and int(value) < 0:
                    self.values[key] = -1
                else:
                    self.values[key] = int(clamp(int(value), *LIMITS[key]))
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def store(self) -> None:
        try:
            SETTINGS_PATH.write_text(json.dumps(self.values, indent=2), encoding="utf-8")
        except OSError:
            pass

    def toggle_fullscreen(self) -> None:
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            self.notify("Fullscreen is not available here.", 2.5)
            return
        self.values["fullscreen"] = not self.values["fullscreen"]
        self.store()
        if not self.values["fullscreen"]:
            paint_title_bar()

    def restore(self) -> None:
        """Everything as it was on the first day."""
        if self.values["fullscreen"]:
            self.toggle_fullscreen()
        self.values = dict(DEFAULTS)
        self.audio.apply_volumes()

    @property
    def text_speed(self) -> float:
        return TEXT_SPEEDS[self.values["text"]][1]

    def apply_brightness(self) -> None:
        """Makes the finished picture darker or brighter."""
        b = self.values["brightness"]
        if b < 0:
            v = 255 + b * 22
            self.screen.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
        elif b > 0:
            if self._light is None:
                self._light = pygame.Surface((WIDTH, HEIGHT))
            self._light.blit(self.screen, (0, 0))
            v = b * 26
            self._light.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
            self.screen.blit(self._light, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
