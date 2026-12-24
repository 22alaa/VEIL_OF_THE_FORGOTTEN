"""Rain drops, fog, lightning, branches and the footprints in the mud of every place outside."""
from __future__ import annotations

import math
import random

import pygame

from core.component import Component
from core.config import HEIGHT, WIDTH
from core.utils import clamp, fill_box

# stage: (fog = (speed, world height, strength)), (branches from the left, from the right) in world pixels
AIR = {1: (((9.0, 110, 66), (-15.0, 640, 60), (12.0, 1080, 84)), (((-60, 760), (900, 1120)), ((1500, 700), (560, 330)))),
       2: (((9.0, 90, 70), (-13.0, 700, 52), (12.0, 1180, 88)), (((-60, 860), (1000, 1230)), ((1900, 1000), (480, 500)))),
       3: (((9.0, 130, 60), (-13.0, 760, 56), (12.0, 1180, 88)), (((-60, 700), (760, 1180)), ((1720, 1330), (420, 820)))),
       4: (((9.0, 560, 60), (-13.0, 1180, 56), (12.0, 1600, 88)), (((-60, 760), (1140, 1600)), ((1720, 1330), (860, 1240)))),
       6: (((9.0, 600, 60), (-13.0, 1260, 56), (12.0, 1740, 90)), (((-60, 760), (60, 1700)), ((2010, 1480), (1720, 2010)))),
       7: (((9.0, 400, 60), (-13.0, 1040, 52), (12.0, 1480, 90)), (((-60, 660), (60, 1420)), ((1960, 1480), (1940, 700))))}


class Weather(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.flash = 0.0
        self.next_flash = 9.0
        self._fog = None
        self._mud: list = []             # Noah's own footprints
        self._mud_step = 0.0
        self._marks = {}
        self._branches = None

    def update(self, dt: float) -> None:
        if not self.map.indoor:
            self._update_mud(dt)
        self._update_storm(dt)

    def reset(self) -> None:
        self._mud = []

    def _update_storm(self, dt: float) -> None:
        """Far lightning: the sky and the wet road light up for a moment."""
        self.flash = max(0.0, self.flash - dt * 1.7)
        self.next_flash -= dt
        if self.next_flash <= 0:
            self.next_flash = random.uniform(11.0, 21.0)
            self.flash = random.uniform(0.6, 1.0)
            self.play("thunder", 0.2 if self.map.indoor else 0.45)

    def _update_mud(self, dt: float) -> None:
        p = self.player
        self._mud = [m for m in self._mud if self.session.stage_clock - m[2] < 14.0]
        if p.moving:
            self._mud_step += p.vel.length() * dt
            if self._mud_step > 25:
                self._mud_step = 0.0
                side = 1 if len(self._mud) % 2 else -1
                across = (0, side * 5) if p.facing in ("left", "right") else (side * 6, 0)
                self._mud.append((p.x + across[0], p.y + 22 + across[1], self.session.stage_clock, p.facing))

    def draw_mud_prints(self, cam_x: int, cam_y: int) -> None:
        for x, y, born, facing in self._mud:
            a = int(120 * clamp(1.0 - (self.session.stage_clock - born) / 14.0, 0.0, 1.0))
            mark = self.print_mark(facing in ("left", "right"), (10, 8, 8))
            mark.set_alpha(a)
            self.screen.blit(mark, mark.get_rect(center=(x - cam_x, y - cam_y)))

    def print_mark(self, flat: bool, color) -> pygame.Surface:
        key = (flat, color)
        if key not in self._marks:
            s = pygame.Surface((9, 15), pygame.SRCALPHA)
            pygame.draw.ellipse(s, color, (1, 4, 7, 10))
            for x, y in ((1, 2), (3, 0), (6, 1)):
                fill_box(s, color, (x, y, 2, 2))
            self._marks[key] = pygame.transform.rotate(s, 90) if flat else s
        return self._marks[key]

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        """Rain drops on the ground, low fog, lightning and branches close to the eye."""
        fogs, branches = AIR[self.session.stage_number]
        rng = random.Random(int(t * 9))
        for _ in range(34):                                    # drops hit the mud
            x, y, k = rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.random()
            if y + cam_y > 330:
                r = 2 + int(4 * k)
                v = int(46 * (1 - k)) + 12
                pygame.draw.ellipse(self.screen, (v, int(v * 1.1), int(v * 1.3)), (x - r, y - r // 2, r * 2, max(2, r)), 1)
        if self._fog is None:
            path = self.assets.find("menu_fog.png")
            self._fog = pygame.image.load(str(path)).convert_alpha() if path else False
        if self._fog:
            w = self._fog.get_width()
            for speed, y, a in fogs:       # world heights
                sy = y - cam_y
                if -300 < sy < HEIGHT:
                    self._fog.set_alpha(a)
                    x = int((t * speed - cam_x) % w)
                    self.screen.blit(self._fog, (x - w, sy))
                    self.screen.blit(self._fog, (x, sy))
        if self.flash > 0.02:
            k = self.flash ** 2 * (0.72 + 0.28 * math.sin(self.flash * 26))
            self.screen.fill((int(44 * k), int(56 * k), int(84 * k)), special_flags=pygame.BLEND_RGB_ADD)
        self._draw_branches(cam_x, cam_y, t, branches)

    def _draw_branches(self, cam_x: int, cam_y: int, t: float, places) -> None:
        if self._branches is None:
            path = self.assets.find("branches.png")
            left = pygame.image.load(str(path)).convert_alpha() if path else None
            self._branches = (left, pygame.transform.flip(left, True, False)) if left else ()
        for i, img in enumerate(self._branches):               # they pass faster than the ground
            sway = 3 * math.sin(t * 0.6 + i)
            for wx, wy in places[i]:
                x, y = (wx - cam_x) * 1.35 + 60, (wy - cam_y) * 1.35 - 160
                if -560 < x < WIDTH and -420 < y < 60:
                    self.screen.blit(img, (x + sway, y))
