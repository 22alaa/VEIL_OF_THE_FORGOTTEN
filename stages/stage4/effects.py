"""Stage 4 - The Forgotten Mosque: everything that moves."""
from __future__ import annotations

import math
import random

import pygame

from core.config import HEIGHT, PLATE_RECHARGE, WIDTH
from core.utils import clamp, fill_box, make_color_glow
from stages.base import StageEffects
from stages.stage4.data import (
    BASEMENT_DOOR, BULBS4, CABLES, CELL, CELLAR, DOOR4, FRONTS4, HALL4, LANTERNS, PICTURES4, SYMBOL_ORDER, WINDOWS4)
from world.cutscene import ease

R = pygame.Rect


class Stage4Effects(StageEffects):
    def __init__(self, stage) -> None:
        super().__init__(stage)
        self.door = 0.0  # the mosque door / the basement door while it opens
        self.marks = 0  # hollows of the basement door that already glow
        self.free = False  # The Faceless has left its cell
        self.first = False  # its first appearance: it comes out of the cell
        self.dead_lamps = 0  # lamps of the cellar that are out
        self.flash = 0.0
        self._ash = None
        self._ghost = None
        self._rooms = {}
        self._soft = None

    def reset(self) -> None:
        self.door, self.marks, self.free, self.first, self.dead_lamps, self.flash = 0.0, 0, False, False, 0, 0.0
        self._ash = []

    def scene(self, kind: str, t: float) -> None:
        if not kind:
            self.door, self.marks, self.dead_lamps = 0.0, 0, 99 if "tower_key" in self.flags else 0
        elif kind == "mosque_door":
            self.door = ease((t - 1.3) / 1.2)
        elif kind == "basement_door":
            self.marks = int(clamp((t - 1.0) / 0.4, 0, 3))
            self.door = ease((t - 2.6) / 1.1)
        elif kind == "awaken":
            dark = 1.9 < t < 2.5
            self.dead_lamps = 99 if dark else 0
            if t >= 2.5 and not self.free:
                self.free, self.flash = True, 1.0
        elif kind == "leave":
            self.dead_lamps = int(clamp((t - 0.6) / 2.4, 0, 1) * 9)

    def mosque_opens(self) -> None:
        self.screens.show("world")
        self.director.start("mosque_door", 4.2, [(0, 0, None), (1.0, 1200, 930), (3.0, 1200, 930), (4.1, 0, None)], self._opened,
                            marks=[(1.2, lambda: self.play("door_creak", 0.9))])

    def _opened(self) -> None:
        self.stages.rebuild()
        self.say("The speaker settles at 09.97... and the heavy door unlocks with a groan.")

    def basement_opens(self) -> None:
        self.screens.show("world")
        x, y = BASEMENT_DOOR
        tick = lambda: self.play("pickup", 0.6)
        self.director.start("basement_door", 5.0, [(0, 0, None), (0.9, x, y - 40), (4.0, x, y - 40), (4.9, 0, None)],
                            lambda: (self.stages.rebuild(), self.say("The three symbols sink into the door. Stone grinds against stone.",
                                                                     "A staircase descends into the dark.")),
                            marks=[(1.0, tick), (1.4, tick), (1.8, tick), (2.6, lambda: self.play("door_creak", 0.9))])

    def awaken(self) -> None:
        """Power runs through the cables; when the light comes back the cell is empty."""
        x, y = CELL
        self.first = True
        self.director.start("awaken", 4.6, [(0, 0, None), (1.2, x, y + 60), (3.4, x, y + 60), (4.5, 0, None)],
                            marks=[(0.1, lambda: self.play("zap", 1.0)), (1.9, lambda: self.play("zap", 0.8)),
                                   (2.5, lambda: self.play("scare", 0.5))])

    def key_shines(self) -> None:
        key = next((o for o in self.map.interactables if o.ident == "tower_key"), None)
        if key:
            x, y = key.rect.center
            self.director.start("key", 3.6, [(0, 0, None), (1.0, x, y), (2.6, x, y), (3.5, 0, None)])

    def leave(self) -> None:
        """The cellar goes dark, lamp after lamp, and the radio answers."""
        off = lambda: self.play("switch", 0.6)
        self.director.start("leave", 4.4, [(0, 0, None), (4.4, 0, None)], self.game.stage_end.complete,
                            marks=[(0.6, off), (1.3, off), (2.0, off), (2.8, lambda: self.play("radio", 0.8))])

    def burst(self, x: float, y: float) -> None:
        """The Faceless falls apart into ash."""
        self._ash = [[x + random.uniform(-34, 34), y + random.uniform(-80, 50), random.uniform(-60, 60), random.uniform(-90, 20),
                      random.uniform(0.7, 1.6)] for _ in range(150)]

    def darkness(self) -> int:
        return {"interior": 98, "basement": 126}.get(self.map.area, 132)

    def dim_lights(self, lights: list) -> list:
        area, t = self.map.area, pygame.time.get_ticks() / 1000.0
        if area != "basement":
            return lights
        out, live = [], self.stage.breakers
        powered = "switches_done" in self.flags
        for i, (x, y, r, c) in enumerate(lights):
            if i < self.dead_lamps:
                continue
            if i < 3:                                          # the lamp above a breaker: red, then cold blue
                if powered or f"switch_{i + 1}" in live:
                    c = (40, 96, 130)
            elif self.game.shadows.enemy and 5 <= i < 9:                  # alarm light while it hunts
                k = round((0.5 + 0.5 * math.sin(t * 3.2 + i)) * 5) / 5
                c = (int(40 + 70 * k), 16, 20)
            elif i == 5 and math.sin(t * 1.7) > 0.9 and int(t * 19) % 2:
                continue
            out.append((x, y, r, c))
        return out

    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        area = self.map.area
        if area == "exterior":
            self.weather.draw_mud_prints(cam_x, cam_y)
            k = 1.0 if "mosque_open" in self.flags and not self.director.scene else self.door
            art = self.assets.background(self.assets.first(*PICTURES4["door_open"]), DOOR4.size) if k > 0 else None
            if art:                                            # both leaves move apart
                wide = max(2, int(DOOR4.w * k))
                self.screen.blit(art, (DOOR4.centerx - wide // 2 - cam_x, DOOR4.y - cam_y), ((DOOR4.w - wide) // 2, 0, wide, DOOR4.h))
        elif area == "interior":
            self._basement_door(cam_x, cam_y, t)
        elif area == "basement":
            self._cables(cam_x, cam_y, t)
            self._draw_cell(cam_x, cam_y, t)
            self._plates(cam_x, cam_y, t)

    def _basement_door(self, cam_x: int, cam_y: int, t: float) -> None:
        door = self.assets.sprite("basement_door.png", (128, 150))
        if not door:
            return
        at = door.get_rect(midbottom=(BASEMENT_DOOR[0] - cam_x, BASEMENT_DOOR[1] - cam_y))
        if not at.colliderect(self.screen.get_rect()):
            return
        k = 1.0 if "basement_open" in self.flags and not self.director.scene else self.door
        stairs = self.assets.sprite(self.assets.first(*PICTURES4["stairs_door"]), (128, 150)) if k > 0 else None
        if stairs:                                             # the wood sinks into the floor, the stairs appear behind it
            down = int(at.h * k)
            place = stairs.get_rect(midbottom=at.midbottom)
            self.screen.blit(stairs, place)
            if down < at.h:
                self.screen.blit(door, (at.x, at.y + down), (0, down, at.w, at.h - down))
        else:
            self.screen.blit(door, at)
        marks = 3 if "basement_open" in self.flags and not self.director.scene else self.marks
        if k < 0.5:
            glow = self.lights.beacon((90, 190, 255), 7)
            for i in range(marks):
                x = at.x + at.w * (0.36 + i * 0.14)
                self.screen.blit(glow, glow.get_rect(center=(x, at.y + at.h * 0.54)), special_flags=pygame.BLEND_RGB_ADD)

    def _cables(self, cam_x: int, cam_y: int, t: float) -> None:
        live = set(CABLES) if "switches_done" in self.flags else set(self.stage.breakers)
        start = self.director.time_of("awaken")
        for ident in live:
            pts = [(x - cam_x, y - cam_y) for x, y in CABLES[ident]]
            pulse = 0.6 + 0.4 * math.sin(t * 6 + len(ident))
            pygame.draw.lines(self.screen, (int(24 + 20 * pulse), int(70 + 50 * pulse), int(110 + 60 * pulse)), False, pts, 5)
            pygame.draw.lines(self.screen, (170, 226, 255), False, pts, 1)
            total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
            for n in range(3):                                 # sparks travel to the plate
                d = ((t * (520 if start >= 0 else 260) + n * total / 3) % total)
                for a, b in zip(pts, pts[1:]):
                    seg = math.dist(a, b)
                    if d <= seg:
                        x, y = a[0] + (b[0] - a[0]) * d / seg, a[1] + (b[1] - a[1]) * d / seg
                        fill_box(self.screen, (230, 248, 255), (x - 3, y - 3, 6, 6))
                        break
                    d -= seg

    def _draw_cell(self, cam_x: int, cam_y: int, t: float) -> None:
        x, y = CELL[0] - cam_x, CELL[1] - cam_y
        if not -120 < x < WIDTH + 120 or y < -20:
            return
        free = self.free or ("switches_done" in self.flags and not self.director.scene)
        art = self.assets.sprite(self.assets.first(*PICTURES4["cell_open" if free else "cell"]), (134, 152))
        if art:
            self.screen.blit(art, art.get_rect(midbottom=(x, y + 2)))
        img = None if free else self.game.shadows.art_for("faceless")["static"]
        if img:                                                # only its pale shape can be seen behind the bars
            if self._ghost is None:
                body = pygame.transform.smoothscale(img, (int(img.get_width() * 0.76), int(img.get_height() * 0.76)))
                self._ghost = pygame.Surface(body.get_size())
                self._ghost.blit(body, (0, 0))
                self._ghost.fill((120, 124, 156), special_flags=pygame.BLEND_RGB_MULT)
            sway = int(2 * math.sin(t * 1.4))
            self.screen.blit(self._ghost, self._ghost.get_rect(midbottom=(x + sway, y)), special_flags=pygame.BLEND_RGB_ADD)

    def _plates(self, cam_x: int, cam_y: int, t: float) -> None:
        powered = "switches_done" in self.flags
        for i, plate in enumerate(self.map.plates):
            r = plate.inflate(14, 14).move(-cam_x, -cam_y)
            wait = self.stage.plate_wait[i]
            ready = powered and wait <= 0
            fill_box(self.screen, (4, 4, 8), r.inflate(6, 6))
            off, on = self.assets.sprite("plate_off.png", r.size), self.assets.sprite("plate_on.png", r.size)
            if not (off and on):
                pygame.draw.rect(self.screen, (34, 60, 84) if ready else (46, 45, 50), r, border_radius=6)
                continue
            self.screen.blit(off, off.get_rect(center=r.center))
            shock = clamp((wait - (PLATE_RECHARGE - 1.1)) / 1.1, 0.0, 1.0)        # just used: full of lightning
            k = 0.0
            if ready:
                k = 0.78 + 0.22 * math.sin(t * 3.4 + i * 2)
            elif powered:
                k = max(shock, 0.35 * (1.0 - wait / PLATE_RECHARGE))              # slowly fills again
            if k > 0.02:
                on.set_alpha(int(255 * k))
                self.screen.blit(on, on.get_rect(center=r.center))
                glow = self.lights.pair(150, (30, 84, 150))[1]
                glow.set_alpha(int((120 + 60 * math.sin(t * 5 + i)) * k))
                self.screen.blit(glow, glow.get_rect(center=r.center), special_flags=pygame.BLEND_RGB_ADD)
            if powered and wait > 0:                                              # recharge ring
                ring = pygame.Rect(0, 0, 104, 104)
                ring.center = r.center
                pygame.draw.arc(self.screen, (110, 190, 255), ring, math.pi / 2,
                                math.pi / 2 + math.tau * (1.0 - wait / PLATE_RECHARGE), 4)
            if ready or shock > 0:
                rng = random.Random(int(t * 14) * 7 + i)
                for _ in range(2 if ready else 7):
                    self._bolt(r.center, rng, 52 if ready else 84)

    def _led(self, obj, cam_x: int, cam_y: int) -> None:
        r = obj.rect.move(-cam_x, -cam_y)
        on = obj.ident in self.stage.breakers or "switches_done" in self.flags
        color = (90, 235, 120) if on else (210, 70, 60)
        pygame.draw.circle(self.screen, color, (r.centerx, r.top - 8), 6)
        pygame.draw.circle(self.screen, (20, 20, 20), (r.centerx, r.top - 8), 6, 1)

    def _bolt(self, c, rng, reach: int) -> None:
        """One small lightning from the middle of a plate to its edge."""
        a = rng.uniform(0, math.tau)
        points = [c]
        for n in range(1, 6):
            d = reach * n / 5
            points.append((c[0] + math.cos(a) * d + rng.uniform(-7, 7), c[1] + math.sin(a) * d + rng.uniform(-7, 7)))
        pygame.draw.lines(self.screen, (70, 130, 220), False, points, 4)
        pygame.draw.lines(self.screen, (214, 238, 255), False, points, 1)

    def things(self, cam_x: int, cam_y: int, t: float) -> list:
        return [(o.rect.bottom + 1, 1, lambda o=o: self._led(o, cam_x, cam_y)) for o in self.map.interactables if o.action == "switch"]

    def draw_overlay(self, cam_x: int, cam_y: int, t: float) -> None:
        """The drawing on the wall of the hall, then the Faceless."""
        for _, c, colour, _ in self.marks_in_light(cam_x, cam_y, 180, 0.15):
            for i, number in enumerate(SYMBOL_ORDER):
                self.game.symbol_puzzle.glyph(number, (c[0] + (i - 1) * 54, c[1]), 18, colour)
        self.game.shadows.draw_overlay(cam_x, cam_y)

    def room_art(self):
        """mosque_wall.png, cellar_wall.png and cellar_floor.png replace the wall / the floor of the baked maps."""
        area = self.map.area
        if area not in ("interior", "basement"):
            return None
        if area not in self._rooms:
            find = self.assets.find
            hall = area == "interior"
            wall, floor = find("mosque_wall.png" if hall else "cellar_wall.png"), None if hall else find("cellar_floor.png")
            art = self.assets.background("stage4_hall.png" if hall else "stage4_cellar.png", HALL4 if hall else CELLAR)
            if art and (wall or floor):
                art = art.copy()
                if floor:
                    tile = pygame.transform.smoothscale(pygame.image.load(str(floor)).convert(), (400, 400))
                    tile.fill((176, 176, 182), special_flags=pygame.BLEND_RGB_MULT)
                    for x in range(96, 1704, 400):
                        for y in range(196, 1110, 400):
                            art.blit(tile, (x, y))
                    over = find("stage4_cellar_over.png")
                    if over:
                        art.blit(pygame.image.load(str(over)).convert_alpha(), (0, 0))
                if wall:
                    raw = pygame.image.load(str(wall)).convert()
                    for q in FRONTS4 if hall else (R(96, 66, 1608, 130),):
                        strip = pygame.transform.smoothscale(raw, (max(1, round(raw.get_width() * q.h / raw.get_height())), q.h))
                        strip.fill((190, 190, 196), special_flags=pygame.BLEND_RGB_MULT)
                        art.set_clip(q)
                        for x in range(q.x, q.right, strip.get_width()):
                            art.blit(strip, (x, q.y))
                    art.set_clip(None)
            self._rooms[area] = art
        return self._rooms[area]

    def draw_front(self, cam_x: int, cam_y: int) -> None:
        if self.map.area == "exterior":
            return
        if self.map.area == "basement":
            bulb = self.assets.sprite(self.assets.first(*PICTURES4["bulb"]), (44, 210))
            for x, y in BULBS4 if bulb else ():
                self.screen.blit(bulb, bulb.get_rect(midbottom=(x - cam_x, y + 24 - cam_y)))
            return
        img = self.assets.sprite("mosque_lantern.png", (78, 221))
        if img:
            for x, y in LANTERNS:                              # (x, y) = the flame
                sx, sy = x - cam_x, y - cam_y
                if -60 < sx < WIDTH + 60 and -90 < sy < HEIGHT + 230:
                    for n in range(8):                         # the rest of the chain is lost in the dark
                        v = 1 - n / 8
                        pygame.draw.line(self.screen, (int(112 * v), int(88 * v), int(56 * v)), (sx, sy - 146 - n * 9), (sx, sy - 153 - n * 9), 2)
                    self.screen.blit(img, img.get_rect(midtop=(sx, sy - 150)))

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        if self.map.area == "interior":
            self._shafts(cam_x, cam_y, t)
        elif self.map.area == "basement":
            self.flash = max(0.0, self.flash - 0.03)
            if self.flash > 0.02:
                v = int(150 * self.flash ** 2)
                self.screen.fill((v, v, int(v * 1.2)), special_flags=pygame.BLEND_RGB_ADD)
            e = self.game.shadows.enemy
            if e and e.state == "stun":                        # electricity runs over it
                rng = random.Random(int(t * 18))
                for _ in range(4):
                    self._bolt((e.x - cam_x, e.y - cam_y - rng.randint(-20, 50)), rng, 62)
            for q in self._ash or ():
                q[0] += q[2] / 60
                q[1] += q[3] / 60
                q[3] += 0.9
                q[4] -= 0.014
                v = clamp(q[4], 0.0, 1.0)
                fill_box(self.screen, (int(150 * v), int(152 * v), int(170 * v)), (q[0] - cam_x, q[1] - cam_y, 3, 3), special_flags=pygame.BLEND_RGB_ADD)
            self._ash = [q for q in self._ash or () if q[4] > 0]

    def _shafts(self, cam_x: int, cam_y: int, t: float) -> None:
        """Moonlight falls through the coloured glass and lies on the floor."""
        if self._soft is None:
            beam = pygame.Surface((260, 330))
            for i in range(12):
                g = i * 3
                pygame.draw.polygon(beam, (3 + i, 6 + int(i * 1.6), 9 + int(i * 2.2)), [(24 + g // 2, 0), (100 - g // 2, 0), (236 - g, 330 - g * 2), (96 + g, 330 - g * 2)])
            fade = pygame.Surface(beam.get_size())
            for y in range(330):
                v = int(255 * (1 - y / 330) ** 0.8)
                pygame.draw.line(fade, (v, v, v), (0, y), (260, y))
            beam.blit(fade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            self._soft = (beam, make_color_glow(60, (120, 74, 24)))
        beam, flame = self._soft
        k = 0.8 + 0.2 * math.sin(t * 0.7) + 1.6 * self.weather.flash ** 2
        beam.set_alpha(int(255 * clamp(k, 0, 1)))
        for x in WINDOWS4:
            sx, sy = x - 62 - cam_x, 150 - cam_y
            if -260 < sx < WIDTH and sy > -330:
                self.screen.blit(beam, (sx, sy), special_flags=pygame.BLEND_RGB_ADD)
        for i, (x, y) in enumerate(LANTERNS):
            sx, sy = x - cam_x, y - cam_y
            if -60 < sx < WIDTH + 60 and -60 < sy < HEIGHT + 60:
                flame.set_alpha(int(170 + 60 * math.sin(t * 6.3 + i * 2) * math.sin(t * 2.9 + i)))
                self.screen.blit(flame, flame.get_rect(center=(sx, sy)), special_flags=pygame.BLEND_RGB_ADD)
