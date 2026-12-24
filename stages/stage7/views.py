"""Stage 7: the picture shown when Noah enters a place for the first time.

core_scene_entry.png / _archive / _chamber / _heart.png are used when they exist.  Without them the room itself is drawn
from Noah's height, with the same floor, wall and equipment pictures as on the map."""
from __future__ import annotations

import math
import random

import pygame

from core.config import HEIGHT, WIDTH
from core.utils import clamp, make_color_glow
from stages.base import StagePart

R = pygame.Rect
VIEW = (480, 300)                 # drawn small and enlarged, like the other pixel pictures
FOCUS, EYE, HORIZON = 330.0, 172.0, 122
DEEP, NEAR = 1.35, 300.0          # how far a map pixel goes into the picture / distance to the south wall
ENTRY_CARDS = {
    "core_entry": ("core_scene_entry.png", "THE FACILITY", "Sublevel 07. Nobody has signed out since October 18."),
    "core_archive": ("core_scene_archive.png", "THE MEMORY ARCHIVE", "Everything the village was made to forget."),
    "core_chamber": ("core_scene_chamber.png", "THE OBSERVATION CHAMBER", "Seven beds. One window. One patient."),
    "core_heart": ("core_scene_heart.png", "THE HEART OF THE VEIL", "Where every lost memory ends up."),
}
FOG = {"core_entry": (14, 34, 42), "core_archive": (16, 36, 50), "core_chamber": (30, 44, 44), "core_heart": (44, 20, 70)}


class Stage7Views(StagePart):
    def open_card(self, area: str, then) -> None:
        name, title, line = ENTRY_CARDS[area]
        own = self.assets.first(name)
        self.game.card.open(own or self.view(area), title, line, then)

    def view(self, area: str):
        """The room of the current map, seen from its door."""
        room = self.stage.fx.room_art()
        if not room:
            return None
        heart = area == "core_heart"
        w, h = VIEW
        view = pygame.Surface(VIEW)
        fog = FOG[area]
        view.fill(tuple(v // 3 for v in fog))
        left, right, top, south = (0, room.get_width(), 150, 1420) if heart else (96, 1704, 196, 1110)
        mid = 1000 if heart else 900
        far = (south - top) * DEEP + NEAR
        point = lambda x, y, z=0.0: ((w / 2 + (x - mid) * FOCUS / ((south - y) * DEEP + NEAR)),
                                     HORIZON + (EYE - z) * FOCUS / ((south - y) * DEEP + NEAR))
        if heart:
            self._void(view, w)
        else:
            self._walls(view, room, w, far)
        for sy in range(HORIZON + 1, h):                       # the floor, line by line
            deep = EYE * FOCUS / (sy - HORIZON)
            y = south - (deep - NEAR) / DEEP
            if y < top:
                continue
            y = min(y, south - 2)
            wide = (right - left) * FOCUS / deep
            line = pygame.transform.smoothscale(room.subsurface((left, int(y), right - left, 2)), (max(2, int(wide)), 1))
            view.blit(line, (w / 2 + (left - mid) * FOCUS / deep, sy))
        self._mist(view, fog, far, heart)
        things = [(p.rect, p.image) for p in self.map.props if not p.flat]
        things += [(o.rect, o.image) for o in self.map.interactables if o.draw and o.image]
        for rect, image in sorted(things, key=lambda q: q[0].bottom):
            if rect.bottom < 236 or rect.bottom > 1240 or (not heart and rect.w < 60):
                continue
            self._stand(view, image, rect, point, (south - rect.bottom) * DEEP + NEAR, far, fog)
        if heart:
            self._sphere(view, point)
        self._shine(view, area, point, south, top)
        self._visitor(view, point, mid, south)
        shade = pygame.Surface((w, 1), pygame.SRCALPHA)        # darker to both sides
        for x in range(w):
            shade.set_at((x, 0), (0, 0, 0, int(150 * abs(x / w * 2 - 1) ** 2.4)))
        view.blit(pygame.transform.scale(shade, VIEW), (0, 0))
        return pygame.transform.scale(view, (WIDTH, HEIGHT))

    def _walls(self, view, room, w: int, far: float) -> None:
        k = FOCUS / far
        x0, x1, foot = int(w / 2 - 804 * k), int(w / 2 + 804 * k), int(HORIZON + EYE * k)
        tall = int(330 * k)
        strip = room.subsurface((96, 40, 1608, 156))
        upper = pygame.transform.smoothscale(room.subsurface((96, 210, 1608, 200)), (x1 - x0, tall))
        upper.fill((52, 56, 62), special_flags=pygame.BLEND_RGB_MULT)
        view.blit(upper, (x0, foot - tall))
        front = pygame.transform.smoothscale(strip, (x1 - x0, int(190 * k)))
        view.blit(front, (x0, foot - front.get_height()))
        side = strip.subsurface((0, 26, 330, 130))             # the side walls: the same wall, running towards us
        for sx in list(range(0, x0)) + list(range(x1, w)):
            deep = 804 * FOCUS / max(1.0, abs(sx - w / 2))
            u = int(deep * 0.8) % 330
            y1, y0 = HORIZON + EYE * FOCUS / deep, HORIZON + (EYE - 190) * FOCUS / deep
            y2 = HORIZON + (EYE - 330) * FOCUS / deep
            v = int(clamp(200 - (deep - NEAR) / (far - NEAR) * 60, 90, 200))
            column = pygame.transform.scale(side.subsurface((u, 0, 1, 130)), (1, max(1, int(y1 - y0) + 1)))
            column.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
            pygame.draw.line(view, (v // 9, v // 8, v // 7), (sx, y2), (sx, y0))
            view.blit(column, (sx, y0))
        for sy in range(0, foot - tall):                       # beams and lamps under the ceiling
            deep = (330 - EYE) * FOCUS / max(1, HORIZON - sy)
            if deep > far:
                continue
            half, u = 804 * FOCUS / deep, int(deep) % 260
            c = (9, 11, 14) if u < 40 else (30, 36, 42) if u < 52 else (18, 22, 26)
            pygame.draw.line(view, c, (w / 2 - half, sy), (w / 2 + half, sy))
            if 120 < u < 190:
                for x in (-430, 430):
                    a = w / 2 + (x - 90) * FOCUS / deep
                    pygame.draw.line(view, (196, 222, 226), (a, sy), (a + 180 * FOCUS / deep, sy))

    def _void(self, view, w: int) -> None:
        rng = random.Random(8)
        for y in range(0, HORIZON + 60):
            k = y / (HORIZON + 60)
            pygame.draw.line(view, (int(8 + 46 * k), int(5 + 18 * k), int(18 + 70 * k)), (0, y), (w, y))
        for _ in range(110):
            v = rng.randint(50, 190)
            view.set_at((rng.randrange(w), rng.randrange(HORIZON)), (v, int(v * 0.8), v))
        for x, y, s in ((44, 66, 20), (98, 34, 12), (384, 40, 14), (442, 78, 22), (148, 82, 9), (338, 86, 9)):      # pieces of the village
            rock = [(x - s, y), (x + s, y), (x + s * 0.55, y + s * 0.7), (x + s * 0.1, y + s * 1.2), (x - s * 0.6, y + s * 0.6)]
            pygame.draw.polygon(view, (22, 15, 34), rock)
            pygame.draw.line(view, (86, 58, 122), rock[0], rock[1])
            pygame.draw.rect(view, (18, 12, 28), (x - s * 0.5, y - s * 0.6, s * 0.9, s * 0.6))
            pygame.draw.polygon(view, (30, 20, 46), [(x - s * 0.65, y - s * 0.6), (x - s * 0.05, y - s * 1.15), (x + s * 0.55, y - s * 0.6)])
            view.fill((226, 160, 80), (int(x - s * 0.2), int(y - s * 0.4), max(1, int(s * 0.15)), max(1, int(s * 0.2))))

    def _mist(self, view, fog, far: float, heart: bool) -> None:
        w, h = VIEW
        for sy in range(HORIZON - 60, h):
            k = clamp(1.0 - abs(sy - HORIZON - 24) / 110, 0, 1) ** 1.6
            line = pygame.Surface((w, 1))
            line.fill(tuple(int(c * k * 0.9) for c in fog))
            view.blit(line, (0, sy), special_flags=pygame.BLEND_RGB_ADD)
            v = int(clamp(150 + (sy - HORIZON) * 0.35, 120, 200)) if not heart else 215
            view.fill((v, v, v), (0, sy, w, 1), special_flags=pygame.BLEND_RGB_MULT)

    def _stand(self, view, image: str, rect, point, deep: float, far: float, fog) -> None:
        img = self.assets.sprite_any(image, rect.size)
        if not img:
            return
        k = FOCUS / deep
        size = (max(2, int(img.get_width() * k)), max(2, int(img.get_height() * k)))
        x, y = point(rect.centerx, rect.bottom)
        if x + size[0] < 0 or x - size[0] > VIEW[0]:
            return
        small = pygame.transform.smoothscale(img, size)
        near = clamp(1.0 - (deep - NEAR) / (far - NEAR), 0, 1)
        v = int(150 + 60 * near)
        small.fill((v, v, v), special_flags=pygame.BLEND_RGB_MULT)
        small.fill(tuple(int(c * 0.6 * (1 - near)) for c in fog), special_flags=pygame.BLEND_RGB_ADD)
        dark = pygame.Surface((size[0] + 8, max(3, size[0] // 5)), pygame.SRCALPHA)
        pygame.draw.ellipse(dark, (0, 0, 0, 130), dark.get_rect())
        view.blit(dark, dark.get_rect(center=(x, y)))
        view.blit(small, small.get_rect(midbottom=(x, y + 1)))

    def _sphere(self, view, point) -> None:
        x, y = point(1000, 760, 190)
        own = self.assets.sprite("core_veil.png", (92, 92)) if self.assets.find("core_veil.png") else None
        if own:
            view.blit(own, own.get_rect(center=(x, y)))
            return
        for i in range(12):
            v = i / 11
            pygame.draw.circle(view, (int(26 + 150 * v ** 2), int(8 + 100 * v ** 3), int(52 + 190 * v ** 1.5)), (int(x), int(y)), 42 - int(i * 3.3))

    def _shine(self, view, area: str, point, south: int, top: int) -> None:
        def glow(x, y, r, color) -> None:
            g = make_color_glow(max(3, int(r)), color)
            view.blit(g, g.get_rect(center=(x, y)), special_flags=pygame.BLEND_RGB_ADD)
        if area == "core_heart":
            x, y = point(1000, 760, 190)
            glow(x, y, 150, (96, 44, 150))
            glow(x, y, 60, (120, 80, 160))
            return
        color = {"core_entry": (44, 84, 98), "core_archive": (30, 84, 112), "core_chamber": (70, 92, 88)}[area]
        for y in (300, 560, 800):
            for x in (470, 1330):
                px, py = point(x, y)
                glow(px, py, 260 * FOCUS / ((south - y) * DEEP + NEAR), color)
        x, y = point(900, top, 110)
        glow(x, y, 90, tuple(c // 2 for c in color))

    def _visitor(self, view, point, mid: int, south: int) -> None:
        """Noah from behind, small, with Lily's light in front of him."""
        n = self.game.noah.art or {}
        frames = (n.get("walk") or {}).get("up") or []
        img = (n.get("idle") or {}).get("up") or (frames[0] if frames else None)
        y0 = south - 330
        x, y = point(mid, y0)
        k = FOCUS / ((south - y0) * DEEP + NEAR)
        if img:
            tall = int(150 * k)
            body = pygame.transform.smoothscale(img, (int(img.get_width() * tall / img.get_height()), tall))
            body.fill((118, 118, 128), special_flags=pygame.BLEND_RGB_MULT)
            dark = pygame.Surface((body.get_width() + 14, 12), pygame.SRCALPHA)
            pygame.draw.ellipse(dark, (0, 0, 0, 160), dark.get_rect())
            view.blit(dark, dark.get_rect(center=(x, y - 1)))
            view.blit(body, body.get_rect(midbottom=(x, y)))
        lx, ly = int(x + 38), int(y - 92 * k * 1.5)
        for r, c in ((62, (84, 56, 22)), (20, (150, 108, 52))):
            g = make_color_glow(r, c)
            view.blit(g, g.get_rect(center=(lx, ly)), special_flags=pygame.BLEND_RGB_ADD)
        pygame.draw.circle(view, (255, 246, 222), (lx, ly), 2)
        for i in range(1, 6):
            view.fill((230 - i * 30, 170 - i * 24, 90 - i * 12), (int(lx - i * 3), int(ly + i * 5 + math.sin(i) * 2), 1, 1))
