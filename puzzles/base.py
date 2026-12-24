"""The base class of all puzzles: ESC leaves, a wrong answer shakes the boxes."""
from __future__ import annotations

import math

from screens.base import Screen


class Puzzle(Screen):
    toast_y = 16
    shake = 0.0

    def cool_down(self, dt: float) -> None:
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt)

    @property
    def shake_offset(self) -> int:
        return int(6 * math.sin(self.shake * 50) * min(1.0, self.shake * 4)) if self.shake > 0 else 0

    def wrong(self, message: str, seconds: float, sound: str = "") -> None:
        self.shake = 0.5
        if sound:
            self.play(sound, 0.8)
        self.notify(message, seconds)

    def leave(self) -> None:
        self.screens.show("world")
