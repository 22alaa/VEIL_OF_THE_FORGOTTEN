"""Stage 7 - The Truth Beyond the Veil: everything that moves."""
from __future__ import annotations

import math
import random

import pygame

from core.utils import clamp, fill_box, make_color_glow
from stages.base import StageEffects
from stages.stage7.data import (
    ANCHORS, ARCS, BOARD_FRAMES, BUNKER, CENTER, DOCS, DOOR_X, GATE7, GLASS, ORDER, PICTURES, ROOM, ROOM_ART)
from world.cutscene import ease

R = pygame.Rect


class Stage7Effects(StageEffects):
    def __init__(self, stage) -> None:
        super().__init__(stage)
        self.door = 0.0  # the vault door while it opens
        self.fog = 1.0  # the glass of the window: 1 = fogged, 0 = clear
        self.frames = 4  # pictures on the timeline board
        self.healed = 0.0  # the Veil lifts: purple turns to gold
        self.lily = None  # [x, y] of the small warm light
        self._safe = None
        self._walk = None  # where Noah stood when the gate was open
        self._motes = None
        self._beam_to = None  # (anchor, power) while a memory flows back
        self._rooms = {}
        self._glow = None

    def reset(self) -> None:
        self.door, self.fog, self.frames, self.healed = 0.0, 1.0, 4, 0.0
        self.lily = self._safe = self._beam_to = self._walk = None
        self._motes = []

    def scene(self, kind: str, t: float) -> None:
        if not kind:
            if self.map.area != "core_outside":              # the roller gate stays open
                self.door = 0.0
            self._beam_to, self.frames = None, 4
        elif kind == "gate7":
            self.door = ease((t - 0.9) / 1.8)
            p = self.player
            if t > 1.6 and self.lily:                      # the light goes in first
                self.lily[0] += (GATE7.centerx - self.lily[0]) * 0.06
                self.lily[1] += (GATE7.y + 96 - self.lily[1]) * 0.06
            if t > 2.8:                                        # Noah walks into the hall
                if self._walk is None:
                    self._walk = (p.x, p.y)
                k = clamp((t - 2.8) / 1.5, 0, 1)
                x, y = self._walk
                p.x, p.y = x + (GATE7.centerx - x) * min(1.0, k * 2), y - 84 * k
                p.facing, p.moving, p.anim = "up", True, (t * 1.25) % 1.0
        elif kind == "vault":
            self.door = ease((t - 1.1) / 1.7)
        elif kind == "board":
            self.frames = int(clamp((t - 1.0) / 0.45, 0, 4))
            self.door = ease((t - 4.2) / 1.6)
        elif kind == "glass":
            self.fog = 1.0 - ease((t - 1.2) / 2.0)
        elif kind in ("beam", "release"):
            self._beam_to = (self._beam_to[0], clamp((t - 0.5) / 0.8, 0, 1)) if self._beam_to else None
        elif kind == "healed":
            self.healed = ease((t - 0.8) / 3.2)

    def flash(self) -> None:
        self.weather.flash = 1.0
        self.play("thunder", 0.9)

    def open_gate(self, then) -> None:
        """The roller gate of the facility rattles up by itself."""
        x, y = GATE7.centerx, GATE7.y + 40
        self._walk = None
        self.director.start("gate7", 4.3, [(0, 0, None), (0.8, x, y), (4.3, x, y)], then, marks=[(0.8, lambda: self.play("roller_gate", 0.9))])

    def look_around(self) -> None:
        self.director.start("look", 4.6, [(0, 0, None), (0.6, 0, None), (2.0, 900, 300), (3.2, 900, 300), (4.5, 0, None)],
                            lambda: self.say(("Noah", "Under the forest... the same machines as in the tower. The same date on every wall."),
                                             ("Lily", "This is where they kept us.")))

    def open_vault(self, *lines, board: bool = False) -> None:
        """The camera goes to the vault door: the wheel turns and the door rolls away."""
        x = DOOR_X[self.map.area]
        turn, roll = (lambda: self.play("switch", 0.8)), (lambda: self.play("vault", 0.8))
        then = (lambda: self.say(*lines)) if lines else None
        if board:
            tick = lambda: self.play("pickup", 0.5)
            self.director.start("board", 6.8, [(0, 0, None), (0.9, 580, 260), (3.2, 580, 260), (4.1, x, 280), (5.9, x, 280), (6.7, 0, None)], then,
                                marks=[(1.4, tick), (1.9, tick), (2.3, tick), (2.8, tick), (4.2, turn), (4.8, roll)])
        else:
            self.director.start("vault", 4.2, [(0, 0, None), (1.0, x, 280), (3.0, x, 280), (4.1, 0, None)], then, marks=[(1.1, turn), (1.7, roll)])

    def clear_glass(self) -> None:
        self.director.start("glass", 5.4, [(0, 0, None), (1.1, 870, 280), (4.2, 870, 280), (5.3, 0, None)], self.stage.tell_truth,
                            marks=[(1.2, lambda: self.play("breath", 0.7))])

    def beam(self, ident: str, done: int, then) -> None:
        """A memory flows from its anchor back into the middle. The third one breaks the Veil open."""
        self._beam_to = (ident, 0.0)
        cx, cy = CENTER
        last = done == 3
        self.director.start("release" if last else "beam", 4.4 if last else 2.8,
                            [(0, 0, None), (0.9, cx, cy - 60), (3.2 if last else 1.8, cx, cy - 60), (4.3 if last else 2.7, 0, None)], then,
                            marks=[(1.5, self._shatter)] if last else [(1.1, lambda: self.play("solved", 0.4))])

    def _shatter(self) -> None:
        self.weather.flash = 1.0
        self.play("watcher_appear", 0.7)
        self._burst(CENTER[0], CENTER[1] - 110, 170, (170, 110, 250))

    def lift_veil(self) -> None:
        """The end of the Whisper: it becomes light, and everything purple turns to gold."""
        def go() -> None:
            for o in self.map.interactables:
                if o.ident == "core_self":
                    o.active = False
            self._burst(CENTER[0], CENTER[1] - 30, 220, (250, 200, 120), rise=True)
            self.play("solved", 0.9)
        self.director.start("healed", 6.2, [(0, 0, None), (1.6, CENTER[0], CENTER[1] - 40), (6.2, CENTER[0], CENTER[1] - 40)],
                            self.stage.complete, marks=[(1.0, go)])

    def _burst(self, x: float, y: float, n: int, color, rise: bool = False) -> None:
        self._motes = [[x + random.uniform(-40, 40), y + random.uniform(-60, 60), random.uniform(-90, 90) * (0.5 if rise else 1.4),
                        random.uniform(-90, -20) if rise else random.uniform(-120, 90), random.uniform(1.0, 2.6), color] for _ in range(n)]

    def push_back(self) -> None:
        """The arc throws Noah back to where he last stood safely."""
        p = self.player
        if self._safe:
            v = pygame.Vector2(p.vel)
            back = -v.normalize() * 54 if v.length() > 1 else pygame.Vector2(0, 40)
            x, y = self._safe
            p.x, p.y = (x + back.x, y + back.y) if self.nav.body_free(x + back.x, y + back.y, self.nav.blockers()) else (x, y)
        p.vel.update(0, 0)

    def darkness(self) -> int:
        return {"core_entry": 116 if "core_power" in self.flags else 158, "core_outside": 132,
                "core_heart": int(98 * (1 - self.healed))}.get(self.map.area, 112)

    def dim_lights(self, lights: list) -> list:
        out = lights
        if self.healed > 0:                                 # purple becomes gold
            k = round(self.healed * 8) / 8
            out = [(x, y, int(r * (1 + 0.5 * k)), (int(c[0] + (124 - c[0]) * k), int(c[1] + (86 - c[1]) * k), int(c[2] * (1 - 0.7 * k))))
                   for x, y, r, c in lights]
        if self.map.area == "core_outside" and self.gate_now() > 0:
            k = round(self.gate_now() * 6) / 6
            out = out + [(GATE7.centerx, GATE7.centery + 20, 170, (int(26 * k), int(46 * k), int(54 * k))), (GATE7.centerx, GATE7.bottom + 30, 130, (int(20 * k), int(38 * k), int(44 * k)))]
        if self.lily and self.screens.current in ("world", "dialogue"):
            out = out + [(self.lily[0], self.lily[1], 84, (104, 70, 28))]
        return out

    def _goal(self):
        """Where Lily's light wants Noah to go."""
        f, area = self.flags, self.map.area
        if area == "core_heart":
            left = [a for a in ANCHORS if a not in f]
            p = self.player
            return min((ANCHORS[a] for a in left), key=lambda q: math.hypot(q[0] - p.x, q[1] - p.y)) if left else (CENTER[0] + 130, CENTER[1] + 10)
        if area == "core_outside":
            return (1200, 830) if self.gate_now() > 0 else (1200, 1000)      # she goes in first
        if self.stage.door_open(area):
            return DOOR_X[area], 170
        if area == "core_entry":
            return (322, 970) if "core_has_fuse" not in f else (1253, 190)
        if area == "core_archive":
            left = [q[2] for d, q in DOCS.items() if d not in f]
            return min(((x + 23, y + 10) for x, y in left), key=lambda q: math.hypot(q[0] - self.player.x, q[1] - self.player.y)) if left else (580, 190)
        return (305, 180) if "core_mark" not in f else (870, 590)

    def update(self, dt: float) -> None:
        p = self.player
        if self.map.area == "core_heart" and p.feet.collidelist(ARCS) < 0:
            self._safe = (p.x, p.y)
        gx, gy = self._goal()
        dx, dy = gx - p.x, gy - p.y
        d = math.hypot(dx, dy) or 1.0
        near = min(d, 104.0)                                   # she flies ahead of him, and waits at the goal
        tx, ty = p.x + dx / d * near, p.y + dy / d * near - 34
        if self.lily is None or math.hypot(self.lily[0] - p.x, self.lily[1] - p.y) > 700:
            self.lily = [p.x, p.y - 60]
        k = 1.0 - math.exp(-dt * 2.4)
        self.lily[0] += (tx - self.lily[0]) * k
        self.lily[1] += (ty - self.lily[1]) * k

    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        area = self.map.area
        if area == "core_outside":
            self.weather.draw_mud_prints(cam_x, cam_y)
            return
        if area == "core_heart":
            self._arc_lines(cam_x, cam_y)
            self._veil(cam_x, cam_y, t)
            return
        self._vault(cam_x, cam_y, area)
        if area == "core_archive" and "core_timeline" in self.flags:
            for q, name in list(zip(BOARD_FRAMES, ORDER))[:self.frames]:
                img = self.assets.sprite(name, (46, 54))
                if img:
                    self.screen.blit(img, img.get_rect(center=q.move(-cam_x, -cam_y).center))
        elif area == "core_chamber":
            self._glass(cam_x, cam_y, t)

    def _arc_lines(self, cam_x: int, cam_y: int) -> None:
        """The electric lines: a thin mark while they sleep, lightning while they burn."""
        if not self.stage.chasing():
            return
        on, t = self.stage.arcs_on(), self.stage.arc_clock
        for n, arc in enumerate(ARCS):
            r = arc.move(-cam_x, -cam_y)
            tall = r.h > r.w
            line = R(r.centerx - 5, r.y, 10, r.h) if tall else R(r.x, r.centery - 5, r.w, 10)
            pygame.draw.rect(self.screen, (22, 20, 34), line, border_radius=5)
            pygame.draw.rect(self.screen, (120, 190, 250) if on else (74, 80, 112), line, 1, border_radius=5)
            for x, y in ((r.centerx, r.y), (r.centerx, r.bottom)) if tall else ((r.x, r.centery), (r.right, r.centery)):
                pygame.draw.circle(self.screen, (40, 38, 54), (x, y), 17)                    # a coil at both ends
                pygame.draw.circle(self.screen, (150, 122, 74), (x, y), 17, 3)
                pygame.draw.circle(self.screen, (150, 220, 255) if on else (62, 74, 110), (x, y), 7)
            if not on:
                continue
            length, last = (r.h if tall else r.w), None
            for i in range(0, length + 1, 20):
                wobble = ((i * 7 + int(t * 18) * 13 + n * 5) % 23) - 11
                point = (r.centerx + wobble, r.y + i) if tall else (r.x + i, r.centery + wobble)
                if last:
                    pygame.draw.line(self.screen, (200, 235, 255), last, point, 3)
                last = point

    def things(self, cam_x: int, cam_y: int, t: float) -> list:
        if self.map.area != "core_outside":
            return []
        return [(self.map.props[0].hit.bottom, 0.5, lambda: self._draw_gate(cam_x, cam_y))]

    def draw_overlay(self, cam_x: int, cam_y: int, t: float) -> None:
        self.draw_hidden_marks(cam_x, cam_y)

    def gate_now(self) -> float:
        """How far the roller gate is up."""
        return 1.0 if "seen_core_entry" in self.flags and not self.director.scene else self.door

    def _draw_gate(self, cam_x: int, cam_y: int) -> None:
        """The gate of the facility.  Drawn before Noah, never over him."""
        self._draw_door("gate", GATE7.move(-cam_x, -cam_y), self.gate_now())

    def _vault(self, cam_x: int, cam_y: int, area: str) -> None:
        moving = self.director.scene and self.director.scene["kind"] in ("vault", "board", "glass")
        opened = self.door if moving else 1.0 if self.stage.door_open(area) else 0.0
        self._draw_door("vault", R(DOOR_X[area] - 118, 14, 236, 212).move(-cam_x, -cam_y), opened)

    def _draw_door(self, name: str, place: pygame.Rect, opened: float) -> None:
        """A door is two pictures, closed and open; while it opens, the second one appears over the first."""
        if not place.colliderect(self.screen.get_rect()):
            return
        for state, strength in (("closed", 1.0 if opened < 1.0 else 0.0), ("open", opened)):
            art = self._door_art(f"{name}_{state}", place.size) if strength > 0 else None
            if art:
                art.set_alpha(int(255 * strength))
                self.screen.blit(art, place)

    def _door_art(self, name: str, size: tuple):
        """The picture of a door.  A closed gate without a picture of its own is already part of the building."""
        building = "core_bunker_open.png"
        if name == "gate_open" and not self.assets.find(PICTURES[name][0]) and self.assets.find(building):
            whole = self.assets.sprite(building, BUNKER.size)          # an own picture of the whole open building
            foot = whole.get_rect(midbottom=(BUNKER.centerx - GATE7.x, BUNKER.bottom - GATE7.y))
            art = pygame.Surface(size)
            art.blit(whole, foot)
            return art
        file = self.assets.first(*PICTURES[name])
        return self.assets.background(file, size) if file else None

    def _glass(self, cam_x: int, cam_y: int, t: float) -> None:
        q = GLASS.move(-cam_x, -cam_y)
        if not q.colliderect(self.screen.get_rect()):
            return
        fog = 0.0 if "core_truth" in self.flags and not self.director.scene else self.fog
        clip = self.screen.get_clip()
        self.screen.set_clip(q.clip(self.screen.get_rect()))
        for i in range(6):                                     # a room behind the glass, exactly like this one
            pygame.draw.line(self.screen, (14, 20, 26), (q.x + i * 134, q.y), (q.x + i * 134 - 60 + i * 24, q.bottom))
        fill_box(self.screen, (12, 17, 22), (q.x, q.bottom - 26, q.w, 26))
        art = self.hunter.frames()
        img = art.get("static")
        if img:                                                # it stands where he stands and moves when he moves
            walk = (art.get("walk") or {}).get("down") or [img]
            body = walk[int(self.player.anim * len(walk)) % len(walk)] if self.player.moving else img
            near = clamp(1.2 - (self.player.y - 200) / 1500, 0.72, 1.12) * 120 / img.get_height()
            body = pygame.transform.smoothscale(body, (int(body.get_width() * near), int(body.get_height() * near)))
            body.set_alpha(int(255 * (1 - 0.86 * fog)))
            x = clamp(self.player.x, GLASS.x + 40, GLASS.right - 40) - cam_x
            self.screen.blit(body, body.get_rect(midbottom=(x, q.bottom - 2 + int(10 * near))))
        if fog > 0.02:
            veil = pygame.Surface(q.size)
            veil.fill((70, 84, 90))
            veil.set_alpha(int(104 * fog))
            self.screen.blit(veil, q)
            rng = random.Random(6)
            for _ in range(26):                                # drops run down the fogged side
                x, y, v = q.x + rng.randrange(q.w), rng.random(), rng.uniform(0.02, 0.06)
                y0 = q.y + ((y + t * v) % 1.0) * q.h
                pygame.draw.line(self.screen, (int(96 * fog), int(112 * fog), int(118 * fog)), (x, y0 - 16), (x, y0))
        for x in (40, 70, 420):
            pygame.draw.line(self.screen, (54, 68, 78), (q.x + x, q.bottom), (q.x + x + 70, q.y), 3 if x == 40 else 1)
        self.screen.set_clip(clip)

    def _veil(self, cam_x: int, cam_y: int, t: float) -> None:
        """The Veil hangs over the middle of the platform and shrinks with every memory that goes home."""
        done = [a for a in ANCHORS if a in self.flags]
        cx, cy = CENTER[0] - cam_x, CENTER[1] - cam_y
        for a in done:                                         # lines of light from the anchors
            k = self._beam_to[1] if self._beam_to and self._beam_to[0] == a else 1.0
            x, y = ANCHORS[a][0] - cam_x, ANCHORS[a][1] - 60 - cam_y
            end = (x + (cx - x) * k, y + (cy - 90 - y) * k)
            pulse = 0.6 + 0.4 * math.sin(t * 4 + x)
            for wide, v in ((12, 0.16), (6, 0.34), (2, 1.0)):
                pygame.draw.line(self.screen, tuple(int(c * v * pulse) for c in (110, 226, 250)), (x, y), end, wide)
        shattered = len(done) == 3 and not (self.director.time_of("release") >= 0 and self.director.time_of("release") < 1.5)
        if shattered:
            return
        size = 1.0 - 0.24 * len(done)
        y0 = cy - 110 + int(6 * math.sin(t * 1.1))
        pygame.draw.ellipse(self.screen, (16, 10, 22), (cx - 70 * size, cy - 14, 140 * size, 34))
        for i in range(5):                                     # shards circle behind and in front of it
            a = t * (0.5 + i * 0.06) + i * 1.26
            if math.sin(a) < 0:
                self._shard(cx, y0, a, i, size)
        own = self.assets.sprite("core_veil.png", (int(190 * size), int(190 * size))) if self.assets.find("core_veil.png") else None
        if own:
            self.screen.blit(own, own.get_rect(center=(cx, y0)))
        for i in range(0 if own else 9):
            r = int((86 - i * 8) * size + 3 * math.sin(t * 2.2 + i))
            v = i / 8
            pygame.draw.circle(self.screen, (int(26 + 120 * v ** 2), int(8 + 60 * v ** 3), int(48 + 170 * v ** 1.6)), (cx + int(3 * math.sin(t + i)), y0), max(2, r))
        for i in range(5):
            a = t * (0.5 + i * 0.06) + i * 1.26
            if math.sin(a) >= 0:
                self._shard(cx, y0, a, i, size)

    def _shard(self, cx: float, cy: float, a: float, i: int, size: float) -> None:
        x, y = cx + math.cos(a) * 128 * size, cy + math.sin(a) * 34 + (i - 2) * 16
        s, b = 9 + i * 2, a * 2
        pts = [(x + math.cos(b + n * 2.1) * s * (1.6 if n == 0 else 0.7), y + math.sin(b + n * 2.1) * s * (1.6 if n == 0 else 0.7)) for n in range(3)]
        pygame.draw.polygon(self.screen, (84, 46, 132), pts)
        pygame.draw.polygon(self.screen, (186, 140, 246), pts, 1)

    def room_art(self):
        """core_floor_N.png / core_wall_N.png / core_platform.png replace the painted floor, wall or platform of room N."""
        n = ROOM_ART.get(self.map.area)
        if not n:
            return None
        if n in self._rooms:
            return self._rooms[n]
        floor, wall = (self.assets.find(f"core_{k}_{n}.png") for k in ("floor", "wall"))
        platform = self.assets.find("core_platform.png") if n == 4 else None
        art = self.assets.background(f"core_room{n}.png", (self.map.world_w, self.map.world_h))
        if art and (platform or (n < 4 and (floor or wall))):
            painted, art = art, art.copy()
            if platform:
                img = pygame.transform.smoothscale(pygame.image.load(str(platform)).convert_alpha(), (1520, 1164))
                art.blit(img, (CENTER[0] - 760, CENTER[1] - 560))
                for x, y in ANCHORS.values():                  # the pedestals stay
                    art.blit(painted, (x - 64, y - 36), (x - 64, y - 36, 128, 72))
            else:
                if floor:
                    tile = pygame.transform.smoothscale(pygame.image.load(str(floor)).convert(), (400, 400))
                    tile.fill((176, 176, 182), special_flags=pygame.BLEND_RGB_MULT)
                    for x in range(96, 1704, 400):
                        for y in range(196, ROOM[1], 400):
                            art.blit(tile, (x, y))
                    for i in range(40):                        # shadow under the wall
                        line = pygame.Surface((1608, 1))
                        line.set_alpha(int(170 * (1 - i / 40)))
                        art.blit(line, (96, 196 + i))
                if wall:
                    raw = pygame.image.load(str(wall)).convert()
                    strip = pygame.transform.smoothscale(raw, (max(1, round(raw.get_width() * 130 / raw.get_height())), 130))
                    strip.fill((190, 190, 196), special_flags=pygame.BLEND_RGB_MULT)
                    art.set_clip(R(96, 66, 1608, 130))
                    for x in range(96, 1704, strip.get_width()):
                        art.blit(strip, (x, 66))
                    art.set_clip(None)
                over = self.assets.find(f"core_room{n}_over.png")
                if over:
                    art.blit(pygame.image.load(str(over)).convert_alpha(), (0, 0))
        self._rooms[n] = art
        return art

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        if self._glow is None:
            self._glow = (make_color_glow(38, (255, 190, 96)), make_color_glow(190, (92, 40, 160)), make_color_glow(420, (190, 134, 60)))
        lily, purple, gold = self._glow
        if self.map.area == "core_heart":
            done = sum(a in self.flags for a in ANCHORS)
            x, y = CENTER[0] - cam_x, CENTER[1] - 100 - cam_y
            if done < 3:
                purple.set_alpha(int(190 + 50 * math.sin(t * 1.7)))
                self.screen.blit(purple, purple.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
            if self.healed > 0:
                gold.set_alpha(int(170 * self.healed))
                self.screen.blit(gold, gold.get_rect(center=(x, y + 40)), special_flags=pygame.BLEND_RGB_ADD)
        for q in self._motes or ():
            q[0] += q[2] / 60
            q[1] += q[3] / 60
            q[4] -= 0.012
            v = clamp(q[4], 0.0, 1.0)
            fill_box(self.screen, tuple(int(c * v) for c in q[5]), (q[0] - cam_x, q[1] - cam_y, 3, 3), special_flags=pygame.BLEND_RGB_ADD)
        self._motes = [q for q in self._motes or () if q[4] > 0]
        if self.lily:             # Lily: a small warm light with a tail
            x = self.lily[0] - cam_x + 7 * math.sin(t * 1.9)
            y = self.lily[1] - cam_y + 6 * math.sin(t * 2.7)
            self.screen.blit(lily, lily.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.circle(self.screen, (255, 244, 214), (int(x), int(y)), 3)
            for i in range(1, 7):
                k = i / 7
                fill_box(self.screen, (int(200 * (1 - k)), int(140 * (1 - k)), int(60 * (1 - k))),
                         (x + 9 * math.sin(t * 3 - i * 0.7), y + i * 7, 2, 2), special_flags=pygame.BLEND_RGB_ADD)
        if self.healed > 0.75:                              # at the very end everything is light
            v = int(150 * (self.healed - 0.75) * 4)
            self.screen.fill((v, int(v * 0.8), int(v * 0.5)), special_flags=pygame.BLEND_RGB_ADD)
