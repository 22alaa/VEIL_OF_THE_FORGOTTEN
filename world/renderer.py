"""Draws the world: ground, things, light, rain and everything above them."""
from __future__ import annotations

import math
import random
from typing import Callable

import pygame

from core.component import Component
from core.config import C, HEIGHT, LIGHT_RADIUS_OFF, LIGHT_RADIUS_ON, WAKE_TIME, WIDTH
from core.models import Interactable, Prop
from core.utils import clamp, fill_box, make_glow, make_light, make_vignette


class WorldRenderer(Component):
    """What belongs to one stage only is drawn by the effects of that stage (stages/stageN/effects.py)."""

    def __init__(self, game) -> None:
        super().__init__(game)
        self.debug_walls = False                           # F3: show the collision boxes
        self.rain = [(random.randrange(WIDTH), random.randrange(HEIGHT), random.randrange(8, 22)) for _ in range(180)]
        self.dark = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.light_big = make_light(LIGHT_RADIUS_ON)
        self.light_small = make_light(LIGHT_RADIUS_OFF)
        self.glow = make_glow(190)
        self.danger = make_vignette((WIDTH, HEIGHT), (80, 10, 120), 235)
        self._dust: list = []

    # ------------------------------------------------------------ the whole picture
    def draw(self, dt: float) -> None:
        if self.stages.current.picture:                    # a full-screen picture behind the dialogue
            art = self.assets.cover(self.stages.current.picture, (WIDTH, HEIGHT))
            self.screen.blit(art or self.ui.veil, (0, 0))
            return
        cam_x, cam_y = self.camera.follow(dt)
        t = pygame.time.get_ticks() / 1000.0
        self._draw_map(cam_x, cam_y, t)
        lights = self._draw_darkness(cam_x, cam_y)
        self._draw_glows(lights, cam_x, cam_y, t)
        self._draw_weather(dt, cam_x, cam_y, t)
        self._draw_above(cam_x, cam_y)

    def _draw_map(self, cam_x: int, cam_y: int, t: float) -> None:
        """Ground, things and everyone who walks."""
        fx = self.stages.current.fx
        self.screen.fill((9, 11, 15) if self.map.indoor else (22, 28, 34))
        ground = self.stages.ground_picture()
        if ground:
            self.screen.blit(ground, (-cam_x, -cam_y))
        for p in self.map.props:
            if p.flat:
                self.draw_prop(p, cam_x, cam_y)
        fx.draw_floor(cam_x, cam_y, t)

        # depth sorting: everything is drawn from the back (top) to the front (bottom)
        things: list[tuple[float, float, Callable[[], None]]] = []
        for p in self.map.props:
            if not p.flat:
                things.append(((p.hit or p.rect).bottom, 0, lambda p=p: self.draw_prop(p, cam_x, cam_y)))
        for o in self.map.interactables:
            if o.active and o.draw:
                things.append(((o.hit or o.rect).bottom, 1, lambda o=o: self.draw_object(o, cam_x, cam_y)))
        things.append((self.player.feet.bottom, 2, lambda: self.game.noah.draw(cam_x, cam_y)))
        if self.hunter.watcher:
            things.append((self.hunter.watcher.y + 24, 3, lambda: self.hunter.draw(cam_x, cam_y, t)))
        things += fx.things(cam_x, cam_y, t)
        things += self.game.shadows.things(cam_x, cam_y, t)
        things.sort(key=lambda d: (d[0], d[1]))
        for _, _, draw in things:
            draw()
        fx.draw_front(cam_x, cam_y)

    def _draw_darkness(self, cam_x: int, cam_y: int) -> list:
        """Night, with a soft hole of light around Noah and around every lamp."""
        middle = self.player.rect.move(-cam_x, -cam_y).center
        self.dark.fill((0, 0, 0, self.stages.current.fx.darkness()))
        light = self.light_big if self.player.lantern_on else self.light_small
        self.dark.blit(light, light.get_rect(center=middle), special_flags=pygame.BLEND_RGBA_MIN)
        lights = self.visible_lights(cam_x, cam_y)
        for x, y, r, color in lights:
            hole = self.lights.pair(r, color)[0]
            self.dark.blit(hole, (x - r, y - r), special_flags=pygame.BLEND_RGBA_MIN)
        self.screen.blit(self.dark, (0, 0))
        return lights

    def _draw_glows(self, lights: list, cam_x: int, cam_y: int, t: float) -> None:
        for i, (x, y, r, color) in enumerate(lights):
            glow = self.lights.pair(r, color)[1]
            glow.set_alpha(int(150 + 30 * math.sin(t * 7.1 + x * 0.01 + i) * math.sin(t * 3.3 + i * 2)))
            self.screen.blit(glow, (x - r, y - r), special_flags=pygame.BLEND_RGB_ADD)
        if self.player.lantern_on:                         # steady soft white light around Noah
            middle = self.player.rect.move(-cam_x, -cam_y).center
            self.screen.blit(self.glow, self.glow.get_rect(center=middle), special_flags=pygame.BLEND_RGB_ADD)
        self.hunter.draw_eyes(cam_x, cam_y)
        self.stages.current.fx.draw_overlay(cam_x, cam_y, t)
        for obj in self.map.interactables:                 # soft pulsing beacons: important objects in the dark
            if not (obj.active and obj.beacon):
                continue
            c = obj.rect.move(-cam_x, -cam_y).center
            if -60 < c[0] < WIDTH + 60 and -60 < c[1] < HEIGHT + 60:
                level = int((0.5 + 0.5 * math.sin(t * 2.5 + obj.rect.x)) * 7)
                glow = self.lights.beacon(obj.beacon, level)
                self.screen.blit(glow, glow.get_rect(center=c), special_flags=pygame.BLEND_RGB_ADD)

    def _draw_weather(self, dt: float, cam_x: int, cam_y: int, t: float) -> None:
        fx = self.stages.current.fx
        if self.map.indoor:
            self.draw_dust(t, cam_x, cam_y)
        else:
            self._draw_rain(dt)
            fx.draw_far(cam_x, cam_y)
            self.weather.draw_air(cam_x, cam_y, t)
        fx.draw_air(cam_x, cam_y, t)
        self.screen.blit(self.ui.vignette, (0, 0))

    def _draw_rain(self, dt: float) -> None:
        for i, (x, y, length) in enumerate(self.rain):
            shade = 58 + length * 3                          # far drops are short, slow and dark
            pygame.draw.line(self.screen, (shade, int(shade * 1.2), int(shade * 1.34)), (x, y), (x - length * 0.25, y + length), 1)
            self.rain[i] = ((x - (90 + length * 5) * dt) % WIDTH, (y + (330 + length * 20) * dt) % HEIGHT, length)

    def _draw_above(self, cam_x: int, cam_y: int) -> None:
        """Warnings, the prompt, the bar at the top and the film bars."""
        self.hunter.draw_dread()
        if self.debug_walls:
            for r in self.nav.blockers():
                pygame.draw.rect(self.screen, (255, 60, 60), r.move(-cam_x, -cam_y), 1)
            pygame.draw.rect(self.screen, (60, 255, 60), self.player.feet.move(-cam_x, -cam_y), 2)
        waking = self.session.wake_timer
        target = self.game.noah.nearest()
        if target and self.screens.current == "world" and waking <= 0 and self.camera.bars < 0.3:
            self.hud.draw_prompt(target)
        if waking > 0:                                     # fade in from black while Noah wakes up
            self.ui.draw_veil(255 * max(0.0, (waking - 0.8) / (WAKE_TIME - 0.8)))
        self.stages.current.fx.draw_text()
        if self.screens.current != "outro":
            if self.director.time_of("breach") < 0:
                self.hud.draw()
            if not self.director.locked:
                self.hud.draw_hearts()
        self.camera.draw_bars()

    def draw_danger(self, distance: float) -> float:
        """Purple dread closes in as something gets near; returns how strong it is (0..1)."""
        k = clamp(1.0 - distance / 420.0, 0.0, 1.0)
        if k > 0:
            self.danger.set_alpha(int(255 * k))
            self.screen.blit(self.danger, (0, 0))
        return k

    # ------------------------------------------------------------ parts
    def visible_lights(self, cam_x: int, cam_y: int) -> list:
        return [(int(x - cam_x), int(y - cam_y), r, c) for x, y, r, c in
                self.stages.current.fx.dim_lights(self.map.lights)
                if r > 5 and -r < x - cam_x < WIDTH + r and -r < y - cam_y < HEIGHT + r]

    def draw_dust(self, t: float, cam_x: int, cam_y: int) -> None:
        if not self._dust:
            rng = random.Random(3)
            self._dust = [(rng.random() * WIDTH, rng.random() * HEIGHT, rng.uniform(4, 13), rng.random() * 6.3,
                           rng.choice((1, 1, 2))) for _ in range(46)]
        for x, y, v, ph, size in self._dust:
            px = (x + math.sin(t * 0.4 + ph) * 26 + t * v * 0.5 - cam_x * 0.9) % WIDTH
            py = (y - t * v + math.cos(t * 0.3 + ph) * 14 - cam_y * 0.9) % HEIGHT
            a = int(40 + 34 * math.sin(t * 0.9 + ph))
            fill_box(self.screen, (a, a, int(a * 0.86)), (px, py, size, size), special_flags=pygame.BLEND_RGB_ADD)

    def draw_object(self, obj: Interactable, cam_x: int, cam_y: int) -> None:
        r = obj.rect.move(-cam_x, -cam_y)
        if r.right < -80 or r.left > WIDTH + 80 or r.bottom < -80 or r.top > HEIGHT + 80:
            return
        img = self.assets.sprite_any(obj.image, obj.size or obj.rect.size) if obj.image else None
        if img:
            self.ui.draw_shadow((r.centerx, r.centery + img.get_height() // 2 - 2), img.get_width())
            self.screen.blit(img, img.get_rect(center=r.center))
        else:
            pygame.draw.rect(self.screen, obj.color, r, border_radius=8)
            pygame.draw.rect(self.screen, (210, 195, 160), r, 2, border_radius=8)
            self.ui.text(obj.label, (r.centerx, r.top - 14), self.ui.f_small, C.TEXT, True)

    def draw_prop(self, p: Prop, cam_x: int, cam_y: int) -> None:
        r = p.rect.move(-cam_x, -cam_y)
        if r.right < 0 or r.left > WIDTH or r.bottom < 0 or r.top > HEIGHT:
            return
        img = self.assets.sprite(p.image, p.rect.size) if p.image else None
        if p.flat:
            if img:
                self.screen.blit(img, img.get_rect(center=r.center))
            else:
                pygame.draw.rect(self.screen, p.color, r, border_radius=14)
                pygame.draw.rect(self.screen, (120, 90, 60), r.inflate(-16, -16), 2, border_radius=10)
            return
        if img:
            if not p.solid or p.rect.width < 120:
                self.ui.draw_shadow((r.centerx, r.bottom - 2), img.get_width())
            self.screen.blit(img, img.get_rect(midbottom=(r.centerx, r.bottom)))
        elif p.solid and p.rect.width >= 120:
            pass   # houses without an image stay as plain walls
        else:
            box = (p.hit or p.rect).move(-cam_x, -cam_y)   # e.g. a tree without art: only the trunk
            pygame.draw.rect(self.screen, p.color, box, border_radius=6)
            pygame.draw.rect(self.screen, (20, 18, 20), box, 2, border_radius=6)
