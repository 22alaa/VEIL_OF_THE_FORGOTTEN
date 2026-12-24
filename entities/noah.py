"""Noah: his pictures, his steps, what he can reach and how he is drawn."""
from __future__ import annotations

import math
from typing import Optional

import pygame

from core.component import Component
from core.config import INTERACT_DISTANCE, LANTERN_DRAIN, LANTERN_RECOVER, NOAH_FRAMES, PLAYER_ACCEL, PLAYER_HEIGHT, WALK_CYCLE
from core.models import Interactable
from core.utils import clamp, complete_directions

FACING = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


class NoahController(Component):
    CORNER = 20          # how many pixels of a corner Noah slips around by himself

    def __init__(self, game) -> None:
        super().__init__(game)
        self.art: dict = {"idle": {}, "walk": {}}          # loaded on the loading screen

    def load_art(self) -> None:
        """Noah's art.
        walk : noah_walk_down / up / left / right.png - 16 frames each, played while he moves.
        idle : noah_sheet.png - 4 standing poses (front, right, back, left), shown when he stops.
        Every picture is bottom-aligned and centred on his head and torso, so the switch between
        standing and walking never makes him jump."""
        h = PLAYER_HEIGHT
        walk = {d: self.assets.strip(f"noah_walk_{d}", NOAH_FRAMES, h, force=True, anchor="upper", baseline=True)
                for d in ("down", "up", "left", "right")}
        walk = complete_directions(walk)
        sheet = self.assets.sheet("noah_sheet.png", 4, h, explicit=True, anchor="upper", baseline=True)
        idle = dict(zip(("down", "right", "up", "left"), sheet)) if len(sheet) == 4 else {}
        self.art = {"idle": idle, "walk": walk}

    def image(self) -> Optional[pygame.Surface]:
        """The picture for Noah right now: a walking frame while he moves, a standing pose otherwise."""
        p, walk = self.player, self.art["walk"].get(self.player.facing)
        if p.moving and walk:
            loop = walk[1:] or walk                        # frame 1 is a standing pose, not part of the loop
            return loop[int(p.anim * len(loop)) % len(loop)]
        return self.art["idle"].get(p.facing) or (walk[0] if walk else None)

    def stand_at(self, place: tuple) -> None:
        p = self.player
        p.x, p.y = place
        p.moving = False
        p.vel.update(0, 0)

    def switch_lantern(self) -> None:
        p = self.player
        if "lantern_obtained" in self.flags and p.lantern_energy > 0:
            p.lantern_on = not p.lantern_on
            self.play("lantern_on" if p.lantern_on else "lantern_off", 0.7)

    def move(self, dt: float) -> None:
        p = self.player
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            direction.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            direction.x += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            direction.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            direction.y += 1
        pressing = direction.length_squared() > 0
        want = direction.normalize() * p.speed if pressing else pygame.Vector2(0, 0)
        p.vel += (want - p.vel) * min(1.0, dt * PLAYER_ACCEL)          # smooth acceleration / braking
        if not pressing and p.vel.length_squared() < 25:
            p.vel.update(0, 0)
        p.moving = pressing or p.vel.length_squared() > 400     # a held key keeps the walk animation (no flicker at walls)

        if pressing:   # facing follows the dominant axis; diagonals keep the current facing
            if abs(direction.x) > abs(direction.y):
                p.facing = "right" if direction.x > 0 else "left"
            elif abs(direction.y) > abs(direction.x):
                p.facing = "down" if direction.y > 0 else "up"
            elif p.facing in ("left", "right") and direction.x == 0:
                p.facing = "down" if direction.y > 0 else "up"

        if p.vel.length_squared() > 0:
            step = p.vel * dt
            blockers = self.nav.blockers()
            st = self.map
            free_x = self._slide("x", step.x, 40, st.world_w - 40, blockers)
            free_y = self._slide("y", step.y, 40, st.world_h - 40, blockers)
            # walking straight into a corner: slip around it instead of stopping
            if not free_x and direction.x and not direction.y:
                self._round_corner("y", direction.x, 0, dt, blockers)
            elif not free_y and direction.y and not direction.x:
                self._round_corner("x", 0, direction.y, dt, blockers)
        if p.moving:   # the walking phase follows the real speed -> feet do not slide
            rate = max(min(1.0, p.vel.length() / p.speed), 0.4 if pressing else 0.0)
            p.anim = (p.anim + dt / WALK_CYCLE * rate) % 1.0
        else:
            p.anim = 0.0
        if p.lantern_on:
            p.lantern_energy = max(0.0, p.lantern_energy - dt * LANTERN_DRAIN)
            if p.lantern_energy <= 0:
                p.lantern_on = False
                self.notify("The lantern went out. In the dark it slowly recovers.", 4)
        elif "lantern_obtained" in self.flags:                  # it can never be lost for good
            p.lantern_energy = min(100.0, p.lantern_energy + dt * LANTERN_RECOVER)

    def _slide(self, axis: str, step: float, low: float, high: float, blockers: list) -> bool:
        """Move along one axis. At a wall Noah stops exactly against it; returns False when it stopped him."""
        p, free = self.player, True
        while True:
            old = getattr(p, axis)
            setattr(p, axis, clamp(old + step, low, high))
            if p.feet.collidelist(blockers) < 0:
                break
            setattr(p, axis, old)
            free = False
            setattr(p.vel, axis, 0)
            step /= 2
            if abs(step) < 0.4:
                break
        return free

    def _round_corner(self, axis: str, dx: float, dy: float, dt: float, blockers: list) -> None:
        p = self.player
        for gap in range(4, self.CORNER + 1, 4):
            for sign in (-1, 1):
                ox, oy = (0, sign * gap) if axis == "y" else (sign * gap, 0)
                side = p.feet.move(ox, oy)
                if side.collidelist(blockers) < 0 and side.move(round(dx) * 6, round(dy) * 6).collidelist(blockers) < 0:
                    self._slide(axis, sign * min(gap, p.speed * 0.6 * dt), 40, 9999, blockers)
                    return

    def nearest(self) -> Optional[Interactable]:
        best, best_distance = None, INTERACT_DISTANCE
        px, py = self.player.x, self.player.y
        p_facing = pygame.Vector2(*FACING[self.player.facing])
        for obj in self.map.interactables:
            if not obj.active or obj.action == "none" or (obj.needs_light and not self.player.lantern_on):
                continue
            nx = clamp(px, obj.rect.left, obj.rect.right)
            ny = clamp(py, obj.rect.top, obj.rect.bottom)
            distance = math.hypot(px - nx, py - ny)
            if p_facing.dot((nx - px, ny - py)) < -8:       # something behind his back is less likely meant
                distance += 14
            if distance < best_distance:
                best, best_distance = obj, distance
        return best

    def draw(self, cam_x: int, cam_y: int) -> None:
        pr = self.player.rect.move(-cam_x, -cam_y)
        if self.session.wake_timer > 0:                    # he lies in the mud, then pushes himself up
            k = clamp((0.62 - self.session.wake_timer) / 0.42, 0.0, 1.0)
            angle = 90 * (1 - k * k * (3 - 2 * k))
            front = self.art["idle"].get("down") or self.image()
            body = pygame.transform.rotozoom(front, angle, 1.0) if angle > 0.5 else front
            self.ui.draw_shadow((pr.centerx, pr.bottom - 3), 44 + int(angle * 0.4), 120)
            self.screen.blit(body, body.get_rect(midbottom=(pr.centerx, pr.bottom + int(angle * 0.05))))
            return
        self.ui.draw_shadow((pr.centerx, pr.bottom - 3), 44, 120)
        img = self.image()
        if img:
            self.screen.blit(img, img.get_rect(midbottom=(pr.centerx, pr.bottom)))
