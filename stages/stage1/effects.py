"""Stage 1 - The Awakening: everything that moves."""
from __future__ import annotations

import math
import random

import pygame

from core.config import C, LIGHT_RADIUS_ON, WIDTH
from core.utils import clamp, fill_box
from stages.base import StageEffects
from stages.stage1.data import GATE, GATE_TIME, SHADOWS, TRAIL, WARN, WINDOWS

R = pygame.Rect


class Stage1Effects(StageEffects):
    def __init__(self, stage) -> None:
        super().__init__(stage)
        self.warning = None              # {"t", "whisper", "at"} while something follows him
        self.gate_scene = None           # {"t"} while the gate opens by itself

    def darkness(self) -> int:
        return 134

    def scene_lights(self, st, is_open: bool) -> None:
        st.lights = [(p.rect.centerx, p.rect.y + 24, 150, (128, 90, 44)) for p in st.props if p.image == "lamp_post.png"]
        st.lights += [(x, y, r, (92, 58, 20)) for x, y, r in WINDOWS]
        st.lights.append((1765, 560, 70, (30, 46, 80)))
        if is_open:
            st.lights.append((GATE[0], GATE[1] - 60, 130, (70, 92, 120)))

    def start_gate_scene(self) -> None:
        self.gate_scene = {"t": 0.0, "sound": False}
        self.player.vel.update(0, 0)
        self.player.moving = False
        self.notify("Something moves at the end of the road...", 2.5)

    def _update_gate_scene(self, dt: float) -> None:
        c = self.gate_scene
        c["t"] += dt
        self.camera.bars = min(1.0, max(self.camera.bars, clamp(c["t"] / 0.6, 0, 1)))
        if c["t"] > 1.5 and not c["sound"]:
            c["sound"] = True
            self.play("gate_open", 0.9)
        k = round(clamp((c["t"] - 1.6) / 1.6, 0.0, 1.0) * 10) / 10          # cold light grows between the doors
        if k > c.get("light", 0.0):
            if c.get("light"):
                self.map.lights.pop()
            c["light"] = k
            self.map.lights.append((GATE[0], GATE[1] - 60, 130, (int(70 * k), int(92 * k), int(120 * k))))
        if c["t"] >= GATE_TIME:
            self.gate_scene = None
            self.camera.bars = 1.0
            self.session.map = self.stages.build(1)
            self.say("The gate... it opened by itself.", "Nobody is behind it.")

    def _draw_gate(self, cam_x: int, cam_y: int) -> None:
        size = (210, 258)
        closed, opened = (self.assets.sprite(f"village_gate_{k}.png", size) for k in ("closed", "open"))
        foot = (GATE[0] - cam_x, GATE[1] - cam_y)
        k = 1.0 if "gate_revealed" in self.flags else 0.0
        if self.gate_scene:
            k = clamp((self.gate_scene["t"] - 1.5) / 1.7, 0.0, 1.0)
        for img, a in ((opened, 1.0 if k > 0 else 0.0), (closed, 1.0 - k)):      # the closed doors melt away
            if img and a > 0:
                at = img.get_rect(midbottom=foot)
                if img is opened:                              # darkness behind the open doors
                    pygame.draw.rect(self.screen, (5, 7, 13), R(at.x + 48, at.y + 96, at.w - 96, at.h - 104))
                img.set_alpha(int(255 * a))
                self.screen.blit(img, at)
                img.set_alpha(255)
        if 0.0 < k < 1.0:                                      # dust falls from the arch
            rng = random.Random(4)
            t = self.gate_scene["t"]
            for _ in range(60):
                x, v, ph = rng.uniform(-80, 80), rng.uniform(40, 110), rng.random()
                y = -190 + ((t * v + ph * 190) % 190)
                g = int(70 * math.sin(math.pi * k))
                fill_box(self.screen, (g, g, int(g * 0.9)), (foot[0] + x, foot[1] + y, 2, 2), special_flags=pygame.BLEND_RGB_ADD)

    @property
    def holds_noah(self) -> bool:
        return self.gate_scene is not None

    def camera_focus(self):
        c = self.gate_scene
        return (GATE[0], GATE[1] - 20) if c and c["t"] <= GATE_TIME - 1.5 else None

    def reset(self) -> None:
        self.warning = self.gate_scene = None

    def update_always(self, dt: float) -> None:
        if self.gate_scene:
            self._update_gate_scene(dt)
        self._update_warning(dt)

    def _update_warning(self, dt: float) -> None:
        """On the way north something follows him for the first time."""
        w = self.warning
        if w is None:
            if "radio_heard" in self.flags and "s1_warning" not in self.flags:
                x, y, r = WARN
                if math.hypot(self.player.x - x, self.player.y - y) < r:
                    self.flags.add("s1_warning")
                    spot = max(SHADOWS, key=lambda s: abs(s[0] - self.player.x))
                    self.warning = {"t": 0.0, "whisper": False, "at": spot}
                    self.weather.flash = 1.0
                    self.play("branch", 0.8)
            return
        w["t"] += dt
        if w["t"] < 5.0:
            wind = self.assets.sound("wind")
            if wind:
                self.audio.set_vol(wind, 0.08, "ambience")
        if w["t"] >= 1.4 and not w["whisper"]:
            w["whisper"] = True
            self.play("whisper_far", 0.6)
            self.play("heartbeat", 0.7)
            self.session.refresh_quest()
        if w["t"] >= 5.0:
            self.audio.set_ambience()
            self.warning = None
            self.save()

    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        """Between the ground and the things that stand on it."""
        self.weather.draw_mud_prints(cam_x, cam_y)
        if self.player.lantern_on:                             # the glowing trail to the gate
            n = 0
            for (x0, y0), (x1, y1) in zip(TRAIL, TRAIL[1:]):
                for k in (0.0, 0.5):
                    n += 1
                    dx, dy = x1 - x0, y1 - y0
                    d = math.hypot(dx, dy) or 1.0
                    side = 8 if n % 2 else -8
                    x, y = x0 + dx * k - dy / d * side, y0 + dy * k + dx / d * side
                    far = math.hypot(self.player.x - x, self.player.y - y)
                    a = 1.0 - far / (LIGHT_RADIUS_ON + 10)
                    if a > 0:
                        mark = self.weather.print_mark(False, (150, 225, 255))
                        mark.set_alpha(int(240 * a * (0.8 + 0.2 * math.sin(t * 3 + n))))
                        self.screen.blit(mark, mark.get_rect(center=(x - cam_x, y - cam_y)))
        self._draw_gate(cam_x, cam_y)

    def draw_far(self, cam_x: int, cam_y: int) -> None:
        """During the warning something stands between the trees, looks, and is gone."""
        w = self.warning
        if not w or not self.hunter.watcher_art:
            return
        t = w["t"] - 0.5
        a = clamp(t / 0.5, 0, 1) * clamp((2.9 - t) / 0.7, 0, 1)
        art = self.hunter.watcher_art
        frames = art.get("idle") or (art.get("walk") or {}).get("down", [])[:1] or [art.get("static")]
        if a <= 0 or not frames[0]:
            return
        img = frames[int(t * 9) % len(frames)].copy()
        img.fill((120, 108, 165, 255), special_flags=pygame.BLEND_RGBA_MULT)
        img.set_alpha(int(215 * a))
        at = img.get_rect(midbottom=(w["at"][0] - cam_x, w["at"][1] - cam_y))
        self.screen.blit(img, at)
        glow = self.lights.beacon((120, 60, 220), 6)
        glow.set_alpha(int(255 * a))
        self.screen.blit(glow, glow.get_rect(center=(at.centerx, at.y + 30)), special_flags=pygame.BLEND_RGB_ADD)
        glow.set_alpha(255)

    def draw_text(self) -> None:
        w = self.warning
        if not w or w["t"] < 1.4:
            return
        t = w["t"] - 1.4
        a = int(255 * max(0.0, min(1.0, t / 0.6, (3.6 - t) / 0.6)))
        self.ui.text("SOMETHING IS FOLLOWING YOU.", (WIDTH // 2, 168), self.ui.f_head, C.DANGER, True, alpha=a)
