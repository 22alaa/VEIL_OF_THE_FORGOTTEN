"""Stage 6 - The Final Transmission: everything that moves."""
from __future__ import annotations

import math
import random

import pygame

from core.config import C, HEIGHT, WIDTH
from core.utils import clamp, fill_box, make_color_glow
from stages.base import StageEffects
from stages.stage6.data import BEACON, DOOR6, FENCE_Y, GATE6, REELS, SCREENS, WATCHED
from world.cutscene import ease

R = pygame.Rect


class Stage6Effects(StageEffects):
    def __init__(self, stage) -> None:
        super().__init__(stage)
        self.gate_prop = None
        self.dark = 0.0  # 1 = the lights of the station are out
        self.broken = False  # the door of the station has been torn open
        self.wave = -1.0  # seconds since the transmission reached its end
        self.bolt = 0.0
        self._static = None
        self._surges = 0
        self._red = None

    def reset(self) -> None:
        self.dark, self.broken, self.wave, self.bolt, self._static, self._surges = 0.0, False, -1.0, 0.0, [], 0

    def scene(self, kind: str, t: float) -> None:
        if not kind:
            self.dark = 0.0
        elif kind == "tower_gate" and self.gate_prop:
            k = ease((t - 0.8) / 1.7)
            self.gate_prop.rect.topleft = (GATE6.x + int(238 * k), GATE6.y - int(6 * k))
        elif kind == "breach":
            self.camera.bars = min(self.camera.bars, 0.2)                    # the door stands at the lower edge of the picture
            self.dark = 1.0 if 0.9 < t < 1.2 or 1.7 < t < 1.9 or 2.5 < t < 3.0 else 0.0
            if t >= 2.9 and not self.broken:
                self.broken, self.weather.flash = True, 1.0

    def strike(self) -> None:
        """Lightning hits the tower."""
        self.bolt = self.weather.flash = 1.0
        self.play("thunder", 0.9)

    def breach(self) -> None:
        """Something hits the steel door three times. Then the door is open."""
        x, y = DOOR6.centerx, 900
        hit = lambda: self.play("door_metal", 0.9)
        self.director.start("breach", 4.2, [(0, 0, None), (0.8, x, y), (3.7, x, y), (4.1, 0, None)], self.stage.start_chase,
                            marks=[(0.9, hit), (1.7, hit), (2.5, hit), (2.9, lambda: self.play("watcher_appear", 0.9))])

    def surge(self, t: float) -> None:
        """During the chase the power fails twice."""
        self.dark = 0.0
        for n, start in enumerate((8.0, 16.5)):
            if start < t < start + 1.7:
                self.dark = 1.0 if t < start + 1.4 else 0.4
                if self._surges == n:
                    self._surges = n + 1
                    self.play("switch", 0.9)

    def erase(self, x: float, y: float) -> None:
        """The transmission is complete: a wave of light leaves the desk and the Whisper turns into static."""
        self.wave = 0.0
        self._static = [[x + random.uniform(-40, 40), y + random.uniform(-90, 40), random.uniform(-90, 90), random.uniform(-70, 50),
                         random.uniform(0.8, 1.7)] for _ in range(190)]
        self.play("solved", 0.8)
        self.play("monster_death", 0.8)
        self.director.start("erase", 2.6, [(0, 0, None), (0.7, x, y), (2.6, x, y)], lambda: self.screens.transition(self.stage.show_ending))

    def darkness(self) -> int:
        if self.map.area == "tower_out":
            return 130
        return 150 if self.dark >= 1.0 else 112 if self.stage.chase else 78 if "tower_gen_on" in self.flags else 140

    def dim_lights(self, lights: list) -> list:
        t = pygame.time.get_ticks() / 1000.0
        if self.map.area == "tower_out":
            beat = round(max(0.0, math.sin(t * 1.9)) ** 3 * 6) / 6           # the beacon beats like a heart
            out = []
            for i, (x, y, r, c) in enumerate(lights):
                if i < 4:
                    if beat > 0:
                        out.append((x, y, int(r * (0.7 + 0.5 * beat)), tuple(int(v * beat) for v in c)))
                else:
                    out.append((x, y, r, c))
            return out
        if self.dark >= 1.0:
            return lights[3:4]
        if not self.stage.chase:
            return [q for i, q in enumerate(lights) if not (i == 0 and math.sin(t * 1.3) > 0.93 and int(t * 19) % 2)]
        k = round((0.5 + 0.5 * math.sin(t * 5)) * 5) / 5                      # alarm while it hunts
        return [(x, y, r, (int(50 + 80 * k), int(26 * k) + 12, 18)) if i > 3 else (x, y, r, c) for i, (x, y, r, c) in enumerate(lights)]

    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        if self.map.area == "tower_out":
            self.weather.draw_mud_prints(cam_x, cam_y)
            return
        self._screens(cam_x, cam_y, t)
        q = DOOR6.move(-cam_x, -cam_y)
        if not q.colliderect(self.screen.get_rect()):
            return
        c = self.director.time_of("breach")
        if self.broken:                                     # the picture of the torn door
            art = self.assets.background(self.assets.first("tower_door_open.png", "tower6_door_open.png"), q.size)
            if art:
                self.screen.blit(art, q)
            else:
                fill_box(self.screen, (4, 5, 8), q)
        elif c >= 0:                                           # dust with every hit
            for n, start in enumerate((0.9, 1.7, 2.5)):
                if c > start:
                    k = clamp(1.0 - (c - start) / 0.5, 0.0, 1.0)
                    x, y = q.x + (54, 128, 92)[n], q.y + (52, 40, 70)[n]
                    rng = random.Random(n)
                    for _ in range(22):
                        a, d = rng.uniform(math.pi, math.tau), (1 - k) * rng.uniform(20, 90)
                        v = int(110 * k)
                        fill_box(self.screen, (v, v, v), (x + math.cos(a) * d, y + math.sin(a) * d * 0.7, 2, 2), special_flags=pygame.BLEND_RGB_ADD)

    def _screens(self, cam_x: int, cam_y: int, t: float) -> None:
        """Green monitors, turning tape reels and blinking lamps, once there is power."""
        power = "tower_gen_on" in self.flags and self.dark < 1.0
        for x, y in REELS:                                     # the tape runs even without power
            c = (x - cam_x, y - cam_y)
            for n in range(3):
                a = t * 1.6 + n * math.tau / 3
                pygame.draw.line(self.screen, (20, 22, 24), c, (c[0] + math.cos(a) * 12, c[1] + math.sin(a) * 12), 3)
        if not power:
            return
        sending = "transmission_started" in self.flags
        for n, scr in enumerate(SCREENS):
            q = scr.move(-cam_x, -cam_y)
            if not q.colliderect(self.screen.get_rect()):
                continue
            fill_box(self.screen, (8, 40, 26), q)
            pts = []
            for i in range(0, q.w, 3):
                a = math.sin(i * 0.22 + t * 5 + n) * (math.sin(i * 0.07 + t * 2) if sending else 0.3)
                pts.append((q.x + i, q.centery + a * q.h * 0.38))
            pygame.draw.lines(self.screen, (110, 240, 160), False, pts, 2)
            fill_box(self.screen, (14, 60, 40), (q.x, q.y + int(t * 26) % q.h, q.w, 2))
        rng = random.Random(5)
        for i in range(26):
            x, y = rng.randint(700, 1060) - cam_x, rng.randint(140, 178) - cam_y
            if (int(t * rng.uniform(1.5, 5)) + i) % 3 == 0:
                fill_box(self.screen, rng.choice(((240, 170, 60), (90, 230, 130), (230, 80, 60))), (x, y, 3, 3))

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        if self._red is None:
            self._red = make_color_glow(150, (170, 26, 18))
        if self.map.area == "tower_out":
            beat = max(0.0, math.sin(t * 1.9)) ** 3
            x, y = BEACON[0] - cam_x, BEACON[1] - cam_y
            if -150 < x < WIDTH + 150 and -150 < y < HEIGHT + 150 and beat > 0.03:
                self._red.set_alpha(int(255 * beat))
                self.screen.blit(self._red, self._red.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
            self._lightning(cam_x, cam_y)
            self._watched(cam_x, cam_y)
            return
        for q in self._static or ():                        # what is left of the Whisper: static
            q[0] += q[2] / 60
            q[1] += q[3] / 60
            q[4] -= 0.013
            v = clamp(q[4], 0.0, 1.0)
            if v > 0 and random.random() < 0.8:
                c = random.choice(((150, 110, 240), (220, 220, 235), (90, 60, 170)))
                fill_box(self.screen, tuple(int(u * v) for u in c), (q[0] - cam_x, q[1] - cam_y, random.choice((3, 5, 9)), 3), special_flags=pygame.BLEND_RGB_ADD)
        if self.wave >= 0:
            self.wave += 1 / 60
            c = (772 - cam_x, 200 - cam_y)
            for n in range(3):
                r = int((self.wave - n * 0.16) * 900)
                if 8 < r < 1900:
                    v = int(clamp(1.0 - r / 1900, 0, 1) * 34)
                    ring = pygame.Surface((WIDTH, HEIGHT))
                    for i, wide in enumerate((90, 64, 40, 20, 8)):      # soft edges, bright in the middle
                        u = v * (i + 1)
                        pygame.draw.circle(ring, (int(u * 0.5), int(u * 0.8), u), c, r + wide // 2, wide)
                    self.screen.blit(ring, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    def _lightning(self, cam_x: int, cam_y: int) -> None:
        if self.bolt <= 0:
            return
        self.bolt = max(0.0, self.bolt - 0.03)
        rng = random.Random(3 + int(self.bolt * 5))
        x, y = 1160 - cam_x, -20
        pts = [(x, y)]
        end = (BEACON[0] - cam_x, BEACON[1] - cam_y - 14)
        for i in range(1, 8):
            k = i / 8
            pts.append((x + (end[0] - x) * k + rng.randint(-22, 22), y + (end[1] - y) * k + rng.randint(-6, 6)))
        pts.append(end)
        v = self.bolt
        pygame.draw.lines(self.screen, (int(90 * v), int(110 * v), int(190 * v)), False, pts, 7)
        pygame.draw.lines(self.screen, (int(235 * v) + 20, int(240 * v) + 15, 255), False, pts, 2)

    def _watched(self, cam_x: int, cam_y: int) -> None:
        """Once the gate is open: every flash of lightning shows it a little closer, outside the fence."""
        if self.weather.flash < 0.35 or "gate_open" not in self.flags or self.player.y > FENCE_Y or self.director.scene:
            return
        img = self.hunter.frames().get("static")
        if img:
            x, y = min(WATCHED, key=lambda q: abs(q[0] - self.player.x) + abs(q[1] - self.player.y))
            dark = img.copy()
            dark.fill((26, 20, 44, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.screen.blit(dark, dark.get_rect(midbottom=(x - cam_x, y - cam_y)))

    def draw_overlay(self, cam_x: int, cam_y: int, t: float) -> None:
        self.draw_hidden_marks(cam_x, cam_y)
        c = self.stage.chase
        if c and self.screens.current == "world":
            self.ui.text("TRANSMISSION  -  survive!", (WIDTH // 2, HEIGHT - 118), self.ui.f_ui_b, C.GOLD, True)
            self.ui.gauge(R(WIDTH // 2 - 150, HEIGHT - 100, 300, 10), c["t"] / c["dur"], C.DANGER)
