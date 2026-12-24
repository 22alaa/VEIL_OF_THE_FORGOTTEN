"""Ready-made lights: every size and colour is drawn once and then reused."""
from __future__ import annotations

import pygame

from core.component import Component
from core.utils import make_color_glow, make_light


class LightFactory(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self._light_cache = {}
        self._beacon_cache = {}

    def pair(self, radius: int, color) -> tuple:
        key = (radius, color)
        if key not in self._light_cache:
            self._light_cache[key] = (make_light(radius), make_color_glow(radius, color))
        return self._light_cache[key]

    def beacon(self, color: tuple[int, int, int], level: int) -> pygame.Surface:
        key = (color, level)
        surf = self._beacon_cache.get(key)
        if surf is None:
            surf = make_color_glow(46, color)
            v = int(255 * (0.18 + 0.30 * level / 7))
            surf.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
            self._beacon_cache[key] = surf
        return surf
