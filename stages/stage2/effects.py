"""Stage 2 - The Abandoned House: everything that moves."""
from __future__ import annotations

import math
import random

import pygame

from core.config import HEIGHT, WIDTH
from core.utils import clamp, fill_box, make_color_glow
from stages.base import StageEffects
from stages.stage2.data import CHANDELIER, CLINIC_GATE, FIRE, HIDDEN_ROOM, MANOR, PASSAGE_LIGHT, TOWER, WINDOWS
from world.cutscene import ease

R = pygame.Rect


class Stage2Effects(StageEffects):
    def __init__(self, stage) -> None:
        super().__init__(stage)
        self.power = 1.0  # all lamps and candles: 1 = burning, 0 = out
        self.tower = 1.0  # the window in the tower
        self.tower_time = 0.0
        self.passage = 1.0  # violet light behind the side stairs
        self.gate = 0.0  # 0 = the clinic gate is closed, 1 = open
        self._embers = None
        self._door = None
        self._glow = None
        self._tint = None

    def reset(self) -> None:
        self.power = self.tower = self.passage = 1.0
        self.tower_time = self.gate = 0.0

    def scene(self, kind: str, t: float) -> None:
        """Lights and doors during the camera scenes of this stage."""
        if not kind:
            self.power = self.tower = self.passage = 1.0
        elif kind == "arrive":                                 # somebody walks past the lit window
            self.tower = 1.0 - 0.9 * clamp((t - 1.7) / 0.25, 0, 1) * clamp((2.7 - t) / 0.25, 0, 1)
        elif kind == "passage":
            self.passage = ease((t - 1.5) / 1.8)
        elif kind == "gate":
            self.gate = ease((t - 1.0) / 1.1)
        elif kind == "dark":                                   # the lights die, and come back
            flick = 0.5 + 0.5 * math.sin(t * 31) * math.sin(t * 13)
            self.power = flick if t < 0.9 else 0.0 if t < 2.0 else ease((t - 2.0) / 0.5)

    def update(self, dt: float) -> None:
        if self.map.area == "street":
            f = self.flags
            if "s2_tower" not in f and "house_open" not in f and \
                    math.hypot(self.player.x - MANOR.centerx, self.player.y - 760) < 330:
                f.add("s2_tower")
                self.tower_time = 3.2
                self.notify("The light in the tower went out. Someone knows I am here.", 4)
            if self.tower_time > 0:
                self.tower_time = max(0.0, self.tower_time - dt)
                self.tower = clamp((0.4 - self.tower_time) / 0.4, 0.0, 1.0)

    def darkness(self) -> int:
        seen = "watcher_seen" in self.flags
        return (150 if seen else 118) if self.map.area == "house" else (146 if seen else 128)

    def dim_lights(self, lights: list) -> list:
        """Dims the lamps of the stage (failing power, the tower, the passage) before they are drawn."""
        out = []
        for x, y, r, c in lights:
            k = self.power
            if (x, y) == TOWER:
                k = min(k, self.tower)
            elif (x, y) == PASSAGE_LIGHT:
                k = min(k, self.passage)
            k = round(k * 6) / 6
            if k >= 1:
                out.append((x, y, r, c))
            elif k > 0:
                out.append((x, y, int(r * (0.6 + 0.4 * k)), tuple(int(v * k) for v in c)))
        return out

    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        if self.map.area != "street":
            return
        self.weather.draw_mud_prints(cam_x, cam_y)
        door = self.assets.sprite("clinic_gate.png", (150, 206))
        if not door:
            return
        at_ = door.get_rect(midbottom=(CLINIC_GATE[0] - cam_x, CLINIC_GATE[1] - cam_y))
        if not at_.colliderect(self.screen.get_rect()):
            return
        k = self.gate
        if k > 0:                                              # cold light, and the two halves slide away
            if self._door is None:
                mask = pygame.mask.from_surface(door, 120)
                self._door = mask.to_surface(setcolor=(9, 15, 24, 255), unsetcolor=(0, 0, 0, 0))
            self.screen.blit(self._door, at_)
            half, shift = door.get_width() // 2, int(door.get_width() * 0.42 * k)
            keep = half - shift
            if keep > 0:
                self.screen.blit(door, at_.topleft, (shift, 0, keep, door.get_height()))
                self.screen.blit(door, (at_.x + half + shift, at_.y), (half, 0, keep, door.get_height()))
            glow = self.lights.pair(120, (52, 84, 112))[1]
            glow.set_alpha(int(255 * k))
            self.screen.blit(glow, glow.get_rect(center=(at_.centerx, at_.centery + 20)), special_flags=pygame.BLEND_RGB_ADD)
        else:
            self.screen.blit(door, at_)
        self._draw_chain(at_, t)

    def _draw_chain(self, door: pygame.Rect, t: float) -> None:
        """The chain across the gate; it falls when the gate opens."""
        fall = 0.0
        if self.director.time_of("gate") >= 0:
            fall = max(0.0, self.director.time_of("gate") - 0.35)
        elif self.gate > 0:
            return
        if fall > 0.9:
            return
        drop = 420 * fall * fall
        for side in (1, -1):
            for i in range(17):
                k = i / 16
                x = door.x + 14 + (door.w - 28) * k
                sag = math.sin(math.pi * k) * 12
                y = door.centery + 26 + side * (k - 0.5) * 66 + sag + drop * (0.6 + 0.4 * abs(k - 0.5) * 2)
                y = min(y, door.bottom + 6)
                box = R(0, 0, 11, 7) if i % 2 else R(0, 0, 8, 9)
                box.center = (int(x), int(y))
                pygame.draw.ellipse(self.screen, (18, 18, 22), box.inflate(3, 3))
                pygame.draw.ellipse(self.screen, (120, 122, 132), box, 2)

    def draw_front(self, cam_x: int, cam_y: int) -> None:
        """The chandelier hangs above him: he walks under it."""
        if self.map.area != "house":
            return
        if "secret_entered" not in self.flags:                 # nobody can see the hidden room yet
            fill_box(self.screen, (0, 0, 0), HIDDEN_ROOM.move(-cam_x, -cam_y))
        img = self.assets.sprite("house_chandelier.png", (153, 300))
        x, y = CHANDELIER[0] - cam_x, CHANDELIER[1] - cam_y
        if img and -160 < x < WIDTH and -300 < y < HEIGHT:
            self.screen.blit(img, (x, y))

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        if self.map.area != "house":
            return
        if self._glow is None:
            self._glow = (make_color_glow(190, (74, 92, 128)), make_color_glow(46, (110, 56, 16)))
        flash, flame = self._glow
        if self.weather.flash > 0.03:                               # lightning looks in through the windows
            k = self.weather.flash ** 2 * (0.7 + 0.3 * math.sin(self.weather.flash * 26))
            flash.set_alpha(int(255 * clamp(k, 0, 1)))
            for x, y in WINDOWS:
                at_ = flash.get_rect(center=(x - cam_x, y - cam_y + 50))
                if at_.colliderect(self.screen.get_rect()):
                    self.screen.blit(flash, at_, special_flags=pygame.BLEND_RGB_ADD)
        fx, fy = FIRE[0] - cam_x, FIRE[1] - cam_y
        if -140 < fx < WIDTH + 140 and -60 < fy < HEIGHT + 220 and self.power > 0.3:
            for i in range(3):                                 # the flames move
                a = 0.5 + 0.5 * math.sin(t * (7.3 + i * 2.9) + i * 2)
                flame.set_alpha(int(150 * a))
                self.screen.blit(flame, flame.get_rect(center=(fx + (i - 1) * 16, fy - 4 * a)), special_flags=pygame.BLEND_RGB_ADD)
            if self._embers is None:
                rng = random.Random(8)
                self._embers = [(rng.uniform(-24, 24), rng.uniform(26, 60), rng.random(), rng.uniform(4, 15)) for _ in range(16)]
            for x, v, ph, wide in self._embers:
                k = (t * v / 100 + ph) % 1.0
                b = (1 - k) * (0.6 + 0.4 * math.sin(t * 9 + ph * 20))
                fill_box(self.screen, (int(230 * b), int(110 * b), int(26 * b)),
                         (fx + x + math.sin(k * 6 + ph * 9) * wide, fy + 6 - k * 104, 2, 2), special_flags=pygame.BLEND_RGB_ADD)

    def draw_overlay(self, cam_x: int, cam_y: int, t: float) -> None:
        """The fading violet tint of the Watcher, and the hidden writing."""
        left = self.stage.flash_timer
        if left > 0.0:
            alpha = int(112 * min(1.0, left / 1.8) ** 2)       # strong at first, then a clean return to normal
            if alpha > 0:
                if self._tint is None:
                    self._tint = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    self._tint.fill((92, 35, 150, 255))
                self._tint.set_alpha(alpha)
                self.screen.blit(self._tint, (0, 0))
        self.draw_hidden_marks(cam_x, cam_y)
