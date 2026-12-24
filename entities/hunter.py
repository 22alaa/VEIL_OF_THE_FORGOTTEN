"""What follows Noah: the Watcher in chapter 1, the Whisper in chapter 3 (the stage decides, see Stage.hunter_kind)."""
from __future__ import annotations

import math
from typing import Optional

import pygame

from core.component import Component
from core.config import (
    C, WATCHER_ACCEL, WATCHER_APPEAR, WATCHER_APPEAR_FRAMES, WATCHER_CATCH, WATCHER_CHASE, WATCHER_CREEP, WATCHER_FRAMES,
    WATCHER_HEIGHT, WATCHER_IDLE_CYCLE, WATCHER_SIGHT_DARK, WATCHER_SIGHT_LIGHT, WATCHER_WALK_CYCLE, WIDTH)
from core.models import Watcher
from core.utils import clamp, complete_directions, make_color_glow


def face(enemy, vx: float, vy: float) -> None:
    """Turn an enemy toward its walking direction (diagonals keep the current facing)."""
    if abs(vx) > abs(vy) * 1.15:
        enemy.facing = "right" if vx > 0 else "left"
    elif abs(vy) > abs(vx) * 1.15:
        enemy.facing = "down" if vy > 0 else "up"


class Hunter(Component):
    CAUGHT_LINES = ["...That cold. It almost had me. I have to keep moving.",
                    "It found me again. Don't stand still... and don't stay in the light.",
                    "Again. It never gets tired. I can't let it touch me."]

    def __init__(self, game) -> None:
        super().__init__(game)
        self.watcher: Optional[Watcher] = None             # None = nobody hunts him
        self.watcher_art: dict = {}                        # loaded on the loading screen
        self._whisper_frames = None
        self._eye_glow = make_color_glow(70, (120, 40, 220))
        self._whisper_glow = make_color_glow(34, (84, 34, 140))

    @property
    def kind(self) -> str:
        return self.stages.current.hunter_kind

    # ------------------------------------------------------------ pictures
    def load_art(self) -> None:
        a, h, n = self.assets, WATCHER_HEIGHT, WATCHER_FRAMES
        walk = {d: a.strip_fixed(f"watcher_walk_{d}", n, h) for d in ("down", "up", "left", "right")}
        self.watcher_art = {"idle": a.strip_fixed("watcher_idle", n, h), "walk": complete_directions(walk, fill_vertical=True),
                            "appear": a.strip_fixed("watcher_appear", WATCHER_APPEAR_FRAMES, h),
                            "static": a.sprite("watcher.png", (int(h * 0.85), h))}

    def frames(self) -> dict:
        """The pictures of whoever hunts in this stage."""
        if self.kind == "watcher":
            return self.watcher_art
        tall = self.stages.current.hunter_height
        if self._whisper_frames is None or self._whisper_frames["h"] != tall:
            def lift(img):                                 # a little brighter: these rooms are darker than the clinic
                if img:
                    img = img.copy()
                    img.fill((26, 17, 40), special_flags=pygame.BLEND_RGB_ADD)
                return img
            strip = lambda name: [lift(i) for i in self.assets.strip_fixed(f"whisper_{name}", 16, tall)]
            walk = {d: strip(f"walk_{d}") for d in ("down", "up", "left", "right")}
            self._whisper_frames = {"h": tall, "idle": strip("idle"), "walk": complete_directions(walk, fill_vertical=True),
                                    "static": lift(self.assets.sprite("whisper.png", (int(tall * 0.85), tall)))}
        return self._whisper_frames

    def image(self) -> Optional[pygame.Surface]:
        w, art = self.watcher, self.frames()
        phase = w.anim
        frames = art["walk"].get(w.facing) if w.speed > 8 else None
        if w.state == "appear" and art.get("appear"):
            frames, phase = art["appear"], w.timer / WATCHER_APPEAR
        frames = frames or art["idle"] or art["walk"].get(w.facing)
        if not frames:
            return art["static"]
        return frames[min(int((phase % 1.0) * len(frames)), len(frames) - 1)]

    # ------------------------------------------------------------ hunting
    def spot(self, target: float = 600.0) -> tuple[int, int]:
        """The free place of the map whose distance to Noah is closest to `target`."""
        return self.nav.free_spot(self.stages.current.enemy_spots(), target)

    def spawn(self, announce: bool = True) -> None:
        """Create a hunter at a safe distance and begin its normal encounter."""
        x, y = self.spot(430.0 if announce else 600.0)
        self.watcher = Watcher(x, y, "appear" if announce else "hunt")
        self.audio.start_whisper()
        if announce:
            self.play("watcher_appear", 0.9)

    def leave(self) -> None:
        self.watcher = None
        self.audio.stop_whisper()

    def update(self, dt: float) -> None:
        """Appearance, pursuit, animation and the touch that catches Noah."""
        w, player = self.watcher, self.player
        if w is None or dt <= 0:
            return
        if self.stages.current.light_slows_hunter and player.lantern_on and w.state == "hunt" \
                and math.hypot(player.x - w.x, player.y - w.y) < 230:
            dt *= 0.55                            # in the core, close light slows it
        dt = min(dt, 0.05)                        # a slow frame must not carry it through the map

        if w.state == "appear":
            w.timer += dt
            w.speed = 0.0
            w.anim = (w.anim + dt / WATCHER_IDLE_CYCLE) % 1.0
            if w.timer >= WATCHER_APPEAR:
                w.state, w.timer = "hunt", 0.0
            return

        distance = math.hypot(player.x - w.x, player.y - w.y)
        self.audio.update_whisper(distance)
        sight = WATCHER_SIGHT_LIGHT if player.lantern_on else WATCHER_SIGHT_DARK
        want = w.top_speed or (WATCHER_CHASE if distance < sight else WATCHER_CREEP)
        w.speed += clamp(want - w.speed, -WATCHER_ACCEL * dt, WATCHER_ACCEL * dt)

        old_x, old_y = w.x, w.y
        if distance > 1.0:
            vx, vy = self.nav.step(w, player.x, player.y, w.speed, dt)      # walks around furniture
            w.anim = (w.anim + dt / WATCHER_WALK_CYCLE) % 1.0
            face(w, vx, vy)
        if math.hypot(w.x - old_x, w.y - old_y) < 0.05 and distance > 90:
            w.stuck += dt
            if w.stuck > 1.0:
                w.x, w.y = self.spot(300)
                w.stuck = 0.0
        else:
            w.stuck = 0.0
        if math.hypot(player.x - w.x, player.y - w.y) < WATCHER_CATCH:
            self.game.caught.catch(self.kind)

    def after_catch(self) -> None:
        """Runs while the screen is black after the hunter took a heart."""
        self.game.noah.stand_at(self.map.player_start if self.map.indoor else self.map.retry_at or self.map.player_start)
        self.camera.snap()
        self.watcher = Watcher(*self.spot(600), "appear")
        self.audio.start_whisper()
        self.screens.show("world")
        self.say(self.CAUGHT_LINES[max(0, min(self.session.catches - 1, len(self.CAUGHT_LINES) - 1))])

    # ------------------------------------------------------------ drawing
    def draw(self, cam_x: int, cam_y: int, t: float) -> None:
        w, image = self.watcher, self.image()
        if not image:
            return
        bob = int(round(5 * math.sin(t * 2.2)))
        x, y = int(round(w.x - cam_x)), int(round(w.y - cam_y))
        fade = clamp(w.timer / WATCHER_APPEAR, 0.0, 1.0) if w.state == "appear" else 1.0
        rect = image.get_rect(midbottom=(x, y + min(image.get_height() // 2, 66) + bob))
        self.ui.draw_shadow((rect.centerx, rect.bottom - 4), max(1, int(image.get_width() * 0.7)), int(70 * fade))
        if fade < 0.999:
            image = image.copy()
            image.set_alpha(int(255 * fade))
        self.screen.blit(image, rect)

    def draw_eyes(self, cam_x: int, cam_y: int) -> None:
        """A small light at its eyes, so its shape stays visible in the dark."""
        w = self.watcher
        if w is None or (w.state == "appear" and w.timer < WATCHER_APPEAR * 0.4):
            return
        glow, up = (self._eye_glow, WATCHER_HEIGHT * 0.15) if self.kind == "watcher" else (self._whisper_glow, self.stages.current.hunter_eyes)
        at = (int(w.x - cam_x), int(w.y - cam_y - up))
        self.screen.blit(glow, glow.get_rect(center=at), special_flags=pygame.BLEND_RGB_ADD)

    def draw_dread(self) -> None:
        """The violet border and the warning while it is near."""
        if self.watcher is None:
            return
        near = self.game.world.draw_danger(math.hypot(self.watcher.x - self.player.x, self.watcher.y - self.player.y))
        if near > 0.25:
            words = "SOMETHING IS WATCHING YOU" if self.kind == "watcher" else "IT KNOWS YOUR NAME"
            self.ui.spaced_text(words, (WIDTH // 2, 140), self.ui.f_hud_label, C.VOICE, 3, align="center")
