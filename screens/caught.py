"""The scene when a monster catches Noah and a heart breaks."""
from __future__ import annotations

import random

import pygame

from core.config import C, HEIGHT, MAX_HEARTS, WIDTH
from core.utils import clamp, fill_box, make_color_glow
from entities.monsters import MONSTERS
from screens.base import Screen

CAUGHT_TIME = 3.0


class CaughtScene(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.scene = None                 # dict while a monster has Noah
        self._monster_glow = {}

    def catch(self, kind: str) -> None:
        """Every monster comes here when it touches Noah: one heart is lost."""
        self.audio.stop_whisper()
        self.audio.stop_enemy_audio()
        self.audio.set_loop("watcher_chase", 0)
        self.play("scare", 1.0)
        self.session.catches += 1
        self.session.hearts = max(0, self.session.hearts - 1)
        self.hud.toast_timer = 0.0
        self.player.moving = False
        cx = self.player.x - self.camera.pos.x
        cy = self.player.y - self.camera.pos.y
        self.scene = dict(kind=kind, frame=self.screen.copy(), at=(cx, cy), done=False, dead=self.session.hearts == 0,
                          shards=[(random.uniform(-1, 1), random.uniform(-1.6, -0.2), random.choice((3, 4, 5)))
                                  for _ in range(22)])
        self.save()
        self.screens.show("caught")

    def update(self, dt: float) -> None:
        c = self.scene
        if c and not c["done"] and self.screens.time > CAUGHT_TIME:
            c["done"] = True
            self.screens.transition(self._over)

    def _over(self) -> None:
        """Runs in the dark: wake up again, or GAME OVER."""
        c, self.scene = self.scene, None
        if c["dead"]:
            self.game.game_over.open(c["kind"])
        else:
            self.stages.current.after_catch()

    def monster_glow(self, kind: str) -> pygame.Surface:
        if kind not in self._monster_glow:
            small = make_color_glow(130, tuple(int(v * 0.62) for v in MONSTERS[kind][1]))
            self._monster_glow[kind] = pygame.transform.smoothscale(small, (900, 900))
        return self._monster_glow[kind]

    def monster_portrait(self, kind: str) -> pygame.Surface:
        """Wide monsters fit the screen; tall ones are bigger and are shown from the head down."""
        return self.assets.sprite(f"{kind}.png", (640, 560 if kind == "watcher" else 860))

    def draw(self, dt: float) -> None:
        c, t, s = self.scene, self.screens.time, self.screen
        s.fill((0, 0, 0))
        if not c:
            return
        name, light, words, _ = MONSTERS[c["kind"]]
        if t < 0.55:                                    # 1. time stops, the picture closes in on Noah
            k = clamp(t / 0.55, 0.0, 1.0)
            zoom = 1.0 + 0.55 * k * k
            w, h = WIDTH / zoom, HEIGHT / zoom
            x = clamp(c["at"][0] - w / 2, 0, WIDTH - w)
            y = clamp(c["at"][1] - h / 2, 0, HEIGHT - h)
            s.blit(pygame.transform.smoothscale(c["frame"].subsurface((int(x), int(y), int(w), int(h))),
                                                (WIDTH, HEIGHT)), (0, 0))
            tint = tuple(int(255 - (255 - (60 + v * 0.55)) * k) for v in light)
            s.fill(tint, special_flags=pygame.BLEND_RGB_MULT)
            s.blit(self.ui.vignette, (0, 0))
            self.ui.draw_veil(255 * max(0.0, (k - 0.72) / 0.28))
            return
        t -= 0.55                                       # 2. the monster comes out of the dark
        out = clamp((t - 1.35) / 0.5, 0.0, 1.0)         # 3. ... and sinks back while the heart breaks
        rise = 1.0 - (1.0 - clamp(t / 0.45, 0.0, 1.0)) ** 4
        glow = self.monster_glow(c["kind"])
        glow.set_alpha(int(255 * rise * (1.0 - 0.75 * out)))
        s.blit(glow, glow.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 10)), special_flags=pygame.BLEND_RGB_ADD)
        own = self.assets.first(f"scare_{c['kind']}.png")
        if own:
            pic = self.assets.cover(own, (WIDTH, HEIGHT))
            pic.set_alpha(int(255 * rise * (1.0 - 0.8 * out)))
            s.blit(pic, (0, 0))
            pic.set_alpha(255)
        else:
            img = self.monster_portrait(c["kind"])
            if img:
                k = 0.62 + 0.48 * rise + 0.05 * clamp(t, 0, 1.4)
                big = pygame.transform.smoothscale(img, (int(img.get_width() * k), int(img.get_height() * k)))
                at = big.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 26))
                if img.get_height() > 600:
                    at.top = int(210 - 142 * rise)
                fade = rise * (1.0 - 0.85 * out)
                for side in (-1, 1):                    # two pale echoes that slide into the body
                    big.set_alpha(int(80 * (1.0 - clamp(t / 0.7, 0, 1)) * fade))
                    s.blit(big, at.move(side * int(90 * (1.0 - rise) + 26 * (1 - clamp(t / 0.7, 0, 1))), 0))
                big.set_alpha(int(255 * fade))
                s.blit(big, at)
        rng = random.Random(int(t * 24))                # old-film noise
        for _ in range(26):
            y, v = rng.randrange(HEIGHT), rng.randrange(8, 26)
            fill_box(s, (v, v, v + 5), (0, y, WIDTH, rng.choice((1, 1, 2))), special_flags=pygame.BLEND_RGB_ADD)
        s.blit(self.ui.vignette, (0, 0))
        bar = int(58 * rise)
        fill_box(s, (0, 0, 0), (0, 0, WIDTH, bar))
        fill_box(s, (0, 0, 0), (0, HEIGHT - bar, WIDTH, bar))
        flash = clamp(1.0 - t / 0.22, 0.0, 1.0)
        if flash > 0:
            v = tuple(int(x * 0.5 * flash) for x in light)
            s.fill(v, special_flags=pygame.BLEND_RGB_ADD)
        if t > 1.0:
            self._breaking_hearts(c, t - 1.0, words)

    def _breaking_hearts(self, c: dict, t: float, words: str) -> None:
        a = int(255 * clamp(t / 0.35, 0.0, 1.0))
        self.ui.draw_veil(120 * clamp(t / 0.6, 0.0, 1.0))
        y = HEIGHT // 2 + 6
        self.ui.text(words, (WIDTH // 2, y - 92), self.ui.f_head, C.DANGER, True, alpha=a)
        for i in range(MAX_HEARTS):
            x = WIDTH // 2 + (i - 1) * 104
            if i < self.session.hearts or (i == self.session.hearts and t < 0.45):
                img, k = self.ui.heart(6), 1.0
                if i == self.session.hearts:                    # the lost heart swells, then bursts
                    k = 1.0 + 0.3 * clamp(t / 0.45, 0, 1) ** 2
                img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
            else:
                img = self.ui.heart(6, False)
            img.set_alpha(a)
            self.screen.blit(img, img.get_rect(center=(x, y)))
            img.set_alpha(255)
            if i == self.session.hearts and t >= 0.45:
                q = t - 0.45
                for n, (vx, vy, size) in enumerate(c["shards"]):
                    px, py = x + vx * 190 * q, y + vy * 170 * q + 330 * q * q
                    fade = clamp(1.0 - q / 0.95, 0.0, 1.0)
                    if fade > 0:
                        bit = pygame.Surface((size * 2, size * 2))
                        bit.fill((226, 44, 56) if n % 3 else (255, 150, 154))
                        bit.set_alpha(int(255 * fade))
                        self.screen.blit(bit, (px, py))
        left = self.session.hearts
        line = "No hearts left" if left == 0 else "1 heart left" if left == 1 else f"{left} hearts left"
        self.ui.text(line, (WIDTH // 2, y + 78), self.ui.f_italic, C.TEXT, True, alpha=int(255 * clamp((t - 0.5) / 0.4, 0, 1)))
