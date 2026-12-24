"""Which page is on the screen, and the fade to black between two pages."""
from __future__ import annotations

from typing import Callable, Optional

from core.component import Component
from core.config import FADE_SPEED


class ScreenManager(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.pages: dict = {}                              # name -> Screen
        self.current = "loading"
        self.time = 0.0                                    # seconds since the page was opened
        self.fade_phase: Optional[str] = None
        self.fade_alpha = 0.0
        self.fade_speed = FADE_SPEED
        self.fade_callback: Optional[Callable] = None

    @property
    def page(self):
        return self.pages[self.current]

    def show(self, name: str) -> None:
        self.current = name
        self.time = 0.0
        if name != "world":                       # never keep sliding after a dialogue / menu
            self.player.vel.update(0, 0)
            self.player.moving = False

    def transition(self, callback: Callable[[], None], speed: float = FADE_SPEED) -> None:
        """Fade to black, run `callback` while the screen is black, fade back in."""
        if self.fade_phase:
            return
        self.fade_phase, self.fade_callback, self.fade_speed = "out", callback, speed

    def update_fade(self, dt: float) -> None:
        if not self.fade_phase:
            return
        if self.fade_phase == "out":
            self.fade_alpha = min(255.0, self.fade_alpha + self.fade_speed * dt)
            if self.fade_alpha >= 255:
                callback, self.fade_callback = self.fade_callback, None
                self.fade_phase = None
                if callback:
                    callback()
                if self.fade_phase is None:              # the callback may ask for another change: stay black then
                    self.fade_phase = "in"
        else:
            self.fade_alpha = max(0.0, self.fade_alpha - self.fade_speed * dt)
            if self.fade_alpha <= 0:
                self.fade_phase = None

    def draw(self, dt: float) -> None:
        self.page.draw(dt)
        if self.page.toast_y is not None:
            self.hud.draw_toast(self.page.toast_y)
        if self.fade_alpha > 0:
            self.ui.draw_veil(self.fade_alpha)
