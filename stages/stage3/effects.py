"""Stage 3 - The Silent Clinic: everything that moves."""
from __future__ import annotations

import math
import random

import pygame

from core.config import HEIGHT, WHISPER_BANISH_RANGE, WIDTH
from core.utils import clamp, fill_box, make_color_glow
from stages.base import StageEffects
from stages.stage3.data import (
    BACK_DOOR, CLINIC_DOOR, FLOORS3, FRONTS3, HALL_SIZE, HIDDEN_LETTERS, LAMPS, LAMPS3, NAMES3, PICTURES3, WINDOWS,
    WINDOWS3)
from world.cutscene import ease

R = pygame.Rect


class Stage3Effects(StageEffects):
    def __init__(self, stage) -> None:
        super().__init__(stage)
        self.window = None  # [index, seconds] of the lit window
        self.door = 0.0  # the clinic door / the back door while it opens
        self.dead_lamps = 0  # how many lamps of the hall are out
        self.blackout_done = False
        self._sparks = None
        self._lamp = None
        self._off = frozenset()  # the lamps that are dark in this frame
        self._room = None
        self._glow = None

    def reset(self) -> None:
        self.window, self.door, self.dead_lamps, self.blackout_done = None, 0.0, 0, False
        self._sparks = []

    def scene(self, kind: str, t: float) -> None:
        if kind == "arrive":
            self.window = [1, 0.0] if 1.5 < t < 2.9 else [6, 0.0] if t >= 3.1 else None
        elif not kind and self.map.area == "exterior":
            self.door = 0.0
        elif kind == "clinic_door":
            self.door = ease((t - 1.0) / 1.0)
        elif kind == "back_door":
            self.door = ease((t - 0.4) / 1.0)
        elif kind == "blackout":
            self.dead_lamps = int(clamp((t - 0.5) / 2.2, 0, 1) * LAMPS)

    def blackout(self) -> bool:
        """Before the Whisper comes: the lamps of the clinic die one after another.  True = the scene has started."""
        if self.blackout_done:
            return False
        self.blackout_done = True
        self.director.start("blackout", 4.0, [(0, 0, None), (4.0, 0, None)],
                            marks=[(0.5, lambda: self.play("switch", 0.8)), (1.4, lambda: self.play("switch", 0.7)),
                                   (2.3, lambda: self.play("switch", 0.6)), (2.9, lambda: self.play("breath", 0.7))])
        return True

    def exit_opens(self) -> None:
        """The Whisper is gone: the lamp above the back door turns green."""
        def green() -> None:
            self.map.lights = [q if (q[0], q[1]) != (BACK_DOOR[0], 74) else (q[0], q[1], 100, (30, 130, 64)) for q in self.map.lights]
            self.play("solved", 0.7)
        x, y = BACK_DOOR[0], BACK_DOOR[1] + 110
        self.director.start("exit", 5.0, [(0, 0, None), (1.6, x, y), (3.4, x, y), (4.8, 0, None)], marks=[(2.1, green)])

    def update(self, dt: float) -> None:
        f = self.flags
        if self.map.area == "exterior":
            self._follow(dt)
        elif "whisper_defeated" in f:
            self.dead_lamps = max(0, self.dead_lamps - 1)
        elif "whisper_seen" in f and "password_ok" in f:
            self.dead_lamps = LAMPS

    def _follow(self, dt: float) -> None:
        """One window is lit.  It is always the one nearest to Noah."""
        if "clinic_open" in self.flags:
            self.window = None
            return
        p = self.player
        near = min(range(8), key=lambda i: abs(WINDOWS[i][0] - p.x))
        if self.window is None:
            self.window = [near, 0.0]
        elif self.window[0] == near:
            self.window[1] = 0.0
        else:
            self.window[1] += dt                            # it goes out, then burns in the next window
            if self.window[1] > 1.1:
                self.window = [near, 0.0]

    def darkness(self) -> int:
        return 138 if not self.map.indoor else 150 if self.dead_lamps else 122

    def dim_lights(self, lights: list) -> list:
        if self.map.area != "hall":
            return lights
        off = set()
        out, tick, hunted = [], pygame.time.get_ticks() / 1000.0, bool(self.game.shadows.enemy)
        for i, (x, y, r, c) in enumerate(lights):
            if i >= LAMPS:
                out.append((x, y, r, c))
                continue
            if i < self.dead_lamps:
                off.add(i)
                if hunted and i % 2 == 0:                      # emergency light while it hunts
                    out.append((x, y, int(r * 0.8), (52, 20, 78)))
                continue
            k = math.sin(tick * (1.3 + i * 0.37) + i * 5)
            if i % 3 == 1 and k > 0.86 and int(tick * 17 + i) % 2:         # an old tube flickers
                off.add(i)
                out.append((x, y, int(r * 0.7), tuple(v // 3 for v in c)))
            else:
                out.append((x, y, r, c))
        self._off = off
        return out

    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        if self.map.area == "exterior":
            self.weather.draw_mud_prints(cam_x, cam_y)
            k = 1.0 if "clinic_open" in self.flags else self.door
            if k > 0:
                art = self.assets.background(self.assets.first(*PICTURES3["entrance_open"]), CLINIC_DOOR.size)
                if art:                                        # the picture of the open door, from the middle to both sides
                    wide = max(2, int(CLINIC_DOOR.w * k))
                    self.screen.blit(art, (CLINIC_DOOR.centerx - wide // 2 - cam_x, CLINIC_DOOR.y - cam_y),
                                     ((CLINIC_DOOR.w - wide) // 2, 0, wide, CLINIC_DOOR.h))
            return
        door = self.assets.sprite("clinic_door.png", (104, 136))
        if not door:
            return
        at = door.get_rect(midbottom=(BACK_DOOR[0] - cam_x, BACK_DOOR[1] - cam_y))
        self.screen.blit(door, at)
        if self.door > 0 and self.director.time_of("clinic_door") < 0:
            opened = self.assets.sprite("clinic_door_open.png", (104, 136))
            if opened:
                opened.set_alpha(int(255 * self.door))
                self.screen.blit(opened, opened.get_rect(midbottom=at.midbottom))
                opened.set_alpha(255)

    def draw_front(self, cam_x: int, cam_y: int) -> None:
        """Above Noah: the name over every door and the lamps that hang from the ceiling."""
        if self.map.area != "hall":
            return
        view = self.screen.get_rect()
        plate = self.assets.background(self.assets.first(*PICTURES3["sign"]), (124, 32))
        for (a, b), foot, name in NAMES3:
            q = R(0, 0, 124, 32)
            q.midbottom = ((a + b) // 2 - cam_x, foot - 138 - cam_y)
            if plate and q.colliderect(view):
                self.screen.blit(plate, q)
                self.ui.text(name, q.center, self.ui.f_small, (226, 204, 156), True)
        lamp = self.assets.sprite(self.assets.first(*PICTURES3["lamp"]), (56, 200))
        if not lamp:
            return
        if self._lamp is None or self._lamp[0] is not lamp:
            dark = lamp.copy()
            dark.fill((92, 92, 100), special_flags=pygame.BLEND_RGB_MULT)
            self._lamp = (lamp, dark, make_color_glow(34, (150, 118, 70)))
        for i, (top, foot) in LAMPS3.items():
            q = lamp.get_rect(midbottom=(self.map.lights[i][0] - cam_x, foot - cam_y))
            if not q.colliderect(view):
                continue
            off = i in self._off
            hidden = max(0, top - (foot - q.h))                # the cable ends at the ceiling of its own room
            self.screen.blit(self._lamp[1] if off else lamp, (q.x, q.y + hidden), (0, hidden, q.w, q.h - hidden))
            if not off:
                glow = self._lamp[2]
                self.screen.blit(glow, glow.get_rect(center=(q.centerx, q.bottom - 4)), special_flags=pygame.BLEND_RGB_ADD)

    def draw_overlay(self, cam_x: int, cam_y: int, t: float) -> None:
        """The four letters on the walls, then the Whisper."""
        for o, c, colour, a in self.marks_in_light(cam_x, cam_y, 180, 0.15):
            letter, number = HIDDEN_LETTERS[o.ident]
            self.ui.text(letter, c, self.ui.f_head, colour, True, shadow=False, alpha=int(255 * a))
            self.ui.text(str(number), (c[0], c[1] + 32), self.ui.f_small, colour, True, shadow=False, alpha=int(200 * a))
        self.game.shadows.draw_overlay(cam_x, cam_y)

    def room_art(self):
        """clinic_floor.png, clinic_wood_floor.png and clinic_wall.png replace the floor / the wall of the baked map."""
        if self.map.area != "hall":
            return None
        if self._room is None:
            find = self.assets.find
            art = self.assets.background("stage3_clinic.png", HALL_SIZE)
            tiles, wood, wall = find("clinic_floor.png"), find("clinic_wood_floor.png"), find("clinic_wall.png")
            over = find("stage3_clinic_over.png")
            if art and over and (tiles or wood or wall):
                art = art.copy()
                for path, rooms in ((tiles, FLOORS3), (wood, ((R(1460, 176, 644, 424), (190, 180, 172)),))):
                    if not path:
                        continue
                    raw = pygame.image.load(str(path)).convert()
                    for q, tone in rooms:
                        tile = pygame.transform.smoothscale(raw, (400, 400))
                        tile.fill(tone, special_flags=pygame.BLEND_RGB_MULT)
                        art.set_clip(q)
                        for x in range(q.x, q.right, 400):
                            for y in range(q.y, q.bottom, 400):
                                art.blit(tile, (x, y))
                art.set_clip(None)
                art.blit(pygame.image.load(str(over)).convert_alpha(), (0, 0))
                if wall:
                    raw = pygame.image.load(str(wall)).convert()
                    for q in FRONTS3:
                        strip = pygame.transform.smoothscale(raw, (max(1, round(raw.get_width() * q.h / raw.get_height())), q.h))
                        strip.fill((190, 190, 196), special_flags=pygame.BLEND_RGB_MULT)
                        art.set_clip(q)
                        for x in range(q.x, q.right, strip.get_width()):
                            art.blit(strip, (x, q.y))
                    art.set_clip(None)
            self._room = art
        return self._room

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        if self._glow is None:
            self._glow = (make_color_glow(80, (120, 84, 30)), make_color_glow(150, (54, 74, 112)))
        warm, flash = self._glow
        if self.map.area == "exterior":
            w = self.window
            if w and w[1] < 0.35:
                x, y = WINDOWS[w[0]][0] - cam_x, WINDOWS[w[0]][1] - cam_y
                if -90 < x < WIDTH + 90 and -90 < y < HEIGHT + 90:
                    pane = R(x - 17, y - 26, 34, 52)
                    lit = self.assets.background(self.assets.first(*PICTURES3["window_lit"]), pane.size)
                    if lit:
                        self.screen.blit(lit, pane)
                    self.screen.blit(warm, warm.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
            return
        if self.weather.flash > 0.03:                               # lightning in the windows of the upper rooms
            k = self.weather.flash ** 2 * (0.7 + 0.3 * math.sin(self.weather.flash * 26))
            flash.set_alpha(int(255 * clamp(k, 0, 1)))
            for x in WINDOWS3:
                at = flash.get_rect(center=(x - cam_x, 160 - cam_y))
                if at.colliderect(self.screen.get_rect()):
                    self.screen.blit(flash, at, special_flags=pygame.BLEND_RGB_ADD)
        self._beam(cam_x, cam_y, t)

    def _beam(self, cam_x: int, cam_y: int, t: float) -> None:
        """While the lantern burns the Whisper: a cone of light and sparks that tear off it."""
        e, p = self.game.shadows.enemy, self.player
        sparks = self._sparks = self._sparks or []
        if e and e.kind == "whisper" and e.state == "hunt" and p.lantern_on and e.charge > 0.02:
            dx, dy = e.x - p.x, e.y - p.y
            d = math.hypot(dx, dy) or 1.0
            if d < WHISPER_BANISH_RANGE + 20:
                nx, ny = -dy / d, dx / d
                x0, y0, x1, y1 = p.x - cam_x, p.y - cam_y, e.x - cam_x, e.y - cam_y - 10
                for wide, c in ((46, (10, 16, 22)), (30, (14, 22, 30)), (15, (20, 32, 42))):
                    box = R(min(x0, x1) - 60, min(y0, y1) - 60, abs(x1 - x0) + 120, abs(y1 - y0) + 120)
                    cone = pygame.Surface(box.size)
                    pygame.draw.polygon(cone, tuple(int(v * (0.6 + 0.6 * e.charge)) for v in c),
                                        [(x0 + nx * 4 - box.x, y0 + ny * 4 - box.y), (x1 + nx * wide - box.x, y1 + ny * wide - box.y),
                                         (x1 - nx * wide - box.x, y1 - ny * wide - box.y), (x0 - nx * 4 - box.x, y0 - ny * 4 - box.y)])
                    self.screen.blit(cone, box, special_flags=pygame.BLEND_RGB_ADD)
                if len(sparks) < 70:
                    for _ in range(2):
                        sparks.append([e.x + random.uniform(-26, 26), e.y + random.uniform(-52, 36), dx / d * 60 + random.uniform(-40, 40),
                                       dy / d * 60 - random.uniform(10, 70), 1.0])
        for q in sparks:
            q[0] += q[2] / 60
            q[1] += q[3] / 60
            q[4] -= 0.028
            v = max(0.0, q[4])
            fill_box(self.screen, (int(130 * v), int(90 * v), int(240 * v)), (q[0] - cam_x, q[1] - cam_y, 3, 3), special_flags=pygame.BLEND_RGB_ADD)
        self._sparks = [q for q in sparks if q[4] > 0]
