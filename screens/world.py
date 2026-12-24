"""The page on which Noah walks around, and the few seconds in which he leaves a stage."""
from __future__ import annotations

import pygame

from screens.base import Screen


class WorldPage(Screen):
    def update(self, dt: float) -> None:
        self.camera.open_bars(dt)
        self.session.stage_clock += dt
        if self.session.wake_timer > 0:
            self._wake_up(dt)
            return
        stage = self.stages.current
        if not self.director.locked:
            self.game.noah.move(dt)
        self.hunter.update(dt)
        if self.director.scene:                            # nothing else happens while a scene plays
            self.director.update(dt)
        else:
            stage.update(dt)
        self.weather.update(dt)
        stage.update_always(dt)

    def _wake_up(self, dt: float) -> None:
        self.session.wake_timer = max(0.0, self.session.wake_timer - dt)
        if self.session.wake_timer == 0.0:
            self.flags.add("woke")
            self.save()
            self.say("...My head. Where am I?",
                     "Rain, mud, and a village gate in the dark.",
                     "I need some light.  (W A S D  move,  E  interact)")

    def draw(self, dt: float) -> None:
        self.world.draw(dt)

    def key(self, key: int, char: str, confirm: bool) -> None:
        if self.session.wake_timer > 0 or self.director.locked:
            return
        if confirm or key == pygame.K_e:
            self.stages.interact()
        elif key == pygame.K_i:
            self.game.inventory_page.open()
        elif key == pygame.K_r:
            self.stages.current.use_radio()
        elif key == pygame.K_f:
            self.game.noah.switch_lantern()
        elif key == pygame.K_ESCAPE:
            self.game.pause.open()
        elif key == pygame.K_F3:
            self.world.debug_walls = not self.world.debug_walls
