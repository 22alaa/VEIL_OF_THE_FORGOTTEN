"""The loading screen: every picture and sound is prepared here once, so the game itself never stutters."""
from __future__ import annotations

import math
import random
import threading
import time

import pygame

from core.crash_report import CrashReport
from core.config import C, HEIGHT, WIDTH
from core.levels import STAGE_CARDS
from core.models import Player
from core.sounds import SOUND_NAMES
from core.utils import clamp, fill_box, make_color_glow, make_font
from screens.base import Screen
from stages.areas import AREA_ART

# one sentence at a time under the bar: the voice of the village, not a manual
LINES = ["They did not leave the village. They were forgotten.",
         "Never answer the voice that sounds like you.",
         "03:17. The minute nobody remembers.",
         "The light does not show the way. It shows what follows.",
         "Some doors are knocked on from the inside.",
         "He came to find the truth. The truth remembers him."]
LINE_TIME = 4.4

# Noah in loading_bg.png (screen pixels): these parts are drawn again IN FRONT of the title and of the bar
HEAD = [(731.2, 183.2), (725.6, 175.2), (721.6, 167.2), (719.2, 160.0), (714.4, 155.2), (711.2, 148.0),
        (712.0, 140.8), (715.2, 132.8), (720.8, 126.4), (727.2, 121.6), (734.4, 119.2), (742.4, 119.2),
        (749.6, 121.6), (754.4, 125.6), (757.6, 132.0), (759.2, 140.0), (758.4, 148.0), (760.8, 156.0),
        (759.2, 162.4), (757.6, 168.0), (766.4, 167.2), (772.8, 170.4), (784.0, 168.8), (789.6, 178.4),
        (794.4, 188.8), (796.0, 198.4), (796.0, 213.6), (737.6, 213.6), (735.2, 192.0)]
FRONT_LEG = [(711, 392), (707, 410), (705, 424), (702, 432), (702, 444), (703, 456), (704, 464), (705, 476), (705, 488),
             (702, 500), (701, 508), (702, 516), (699, 522), (700, 532), (701, 540), (727, 544), (729, 536), (731, 524),
             (733, 516), (733, 504), (734, 488), (735, 472), (734, 464), (735, 452), (734, 442), (739, 437), (740, 426),
             (744, 424), (752, 408), (760, 392)]
LAMP = (686, 286)            # the lantern in his hand: it lights the letters
BAR = pygame.Rect(180, 470, 600, 14)

AREAS = {1: ("street",), 2: ("street", "house"), 3: ("exterior", "hall"), 4: ("exterior", "interior", "basement"),
         6: ("tower_out", "tower_in"), 7: ("core_outside", "core_entry", "core_archive", "core_chamber", "core_heart")}
CARDS = ("clinic_interior.png", "mosque_interior.png", "mosque_basement.png", "watcher_static.png",
         "subject_monitor.png", "subject_007.png", "lily_scene.png", "house_interior.png", "secret_room_card.png",
         "core_ending.png")


class LoadingScreen(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.jobs: list = []
        self.done = 0
        self.shown = 0.0  # the bar moves smoothly toward the real progress
        self.thread = None
        self.error = None
        self._lamp_light = None
        self._scene = None  # (background, words, lit words, Noah's head, his leg, shadow on the words)
        self._line_start = None
        self._hand_glow = None
        self._f_loading = None
        self._f_line = None

    def _make_jobs(self) -> list:
        a, size = self.assets, (WIDTH, HEIGHT)
        jobs = [self.game.noah.load_art,
                self.game.backdrop.art, lambda: a.background("intro_bg.png", size),
                lambda: a.stretch("chapters_bg.png", size), self.game.chapter_select.art]
        jobs += [lambda d=d: a.strip_fixed(f"watcher_{d}", 16, 120)
                 for d in ("walk_down", "walk_up", "walk_left", "walk_right", "idle", "appear")]
        jobs += [self.hunter.load_art, self.game.wake.load_frames]
        jobs += [lambda k=k: self.game.shadows.art_for(k) for k in ("whisper", "faceless")]
        jobs += [lambda n=n, r=r: self._load_area(n, r) for n, areas in AREAS.items() for r in areas]
        jobs += [lambda n=n: a.cover(n, size) for n in
                 [x for names in STAGE_CARDS.values() for x in names.split("|")] + list(CARDS) if a.find(n)]
        jobs += [lambda k=k: self.game.caught.monster_portrait(k) for k in ("watcher", "whisper", "faceless")]
        jobs += [lambda n=n: a.cover(n, size) for n in [f"{p}_{k}.png" for p in ("lose", "scare")
                 for k in ("watcher", "whisper", "faceless")] + [f"stage{n}_end.png" for n in STAGE_CARDS] if a.find(n)]
        jobs += [lambda n=n: a.sound(n) for n in SOUND_NAMES]
        return jobs

    def _load_area(self, number: int, area: str) -> None:
        """Builds one map and draws its pictures once, so that they are all in the cache."""
        keep = (self.session.stage_number, self.map)
        self.session.stage_number = number
        self.session.map = st = self.stages.build(number, area)
        name = self.assets.first(*AREA_ART[f"{number}_{area}"])
        if name:
            self.assets.background(name, (st.world_w, st.world_h))
        for p in st.props:
            self.assets.sprite(p.image, p.rect.size)
        for o in st.interactables:
            if o.image:
                self.assets.sprite_any(o.image, o.size if o.size[0] else o.rect.size)
        self.session.stage_number, self.session.map = keep

    def _load_everything(self) -> None:
        """Runs beside the picture, so the lantern keeps swinging smoothly."""
        try:
            for job in self.jobs:
                job()
                self.done += 1
                time.sleep(0.002)
        except Exception as error:                       # shown by the main loop
            self.error = error

    def update(self, dt: float) -> None:
        if self._scene is None:                            # first show the picture, then begin to load
            return
        if self.thread is None:
            self.jobs = self._make_jobs()
            self.thread = threading.Thread(target=self._load_everything, daemon=True)
            self.thread.start()
        if self.error:
            raise self.error
        real = self.done / len(self.jobs)
        self.shown = min(real, self.shown + dt * max(0.25, (real - self.shown) * 3))
        if self.shown >= 1.0 and self.screens.time > 3.0:
            self.screens.transition(self._finish)

    def _finish(self) -> None:
        self.session.player = Player(lantern_energy=self.player.lantern_energy)
        self.audio.start_music()
        self.screens.show("menu")
        CrashReport.started()

    def _gold_words(self, value: str, width: int) -> tuple:
        """The title in worn gold (light above, bronze below, a dark edge) and its plain letters."""
        font = next((f for f in (make_font(n, bold=True) for n in range(66, 30, -2)) if f.size(value)[0] <= width))
        w, h = font.size(value)
        out = pygame.Surface((w + 16, h + 16), pygame.SRCALPHA)
        edge = font.render(value, True, (20, 12, 6))
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (3, 4), (2, 5)):
            out.blit(edge, (8 + dx, 8 + dy))
        light = font.render(value, True, (255, 240, 196))
        out.blit(light, (8, 7))
        gold = font.render(value, True, (255, 255, 255))
        for y in range(h):
            k = clamp((y / h - 0.2) / 0.62, 0.0, 1.0)
            a, b, q = ((250, 220, 150), (214, 164, 84), k * 2) if k < 0.5 else ((214, 164, 84), (138, 92, 40), k * 2 - 1)
            color = tuple(int(u + (v - u) * q) for u, v in zip(a, b))
            fill_box(gold, (*color, 255), (0, y, w, 1), special_flags=pygame.BLEND_RGBA_MULT)
        out.blit(gold, (8, 8))
        plain = pygame.Surface(out.get_size(), pygame.SRCALPHA)
        plain.blit(font.render(value, True, (255, 255, 255)), (8, 8))
        return out, plain

    def _cut(self, scene: pygame.Surface, points: list, hair=None) -> pygame.Surface:
        """A part of the picture with a soft edge.  Around the hair every dark strand is found in the picture."""
        z = 2
        big = pygame.Surface((WIDTH * z, HEIGHT * z), pygame.SRCALPHA)
        shape = [(x * z, y * z) for x, y in points]
        pygame.draw.polygon(big, (255, 255, 255, 255), shape)
        if hair:
            near = big.copy()
            pygame.draw.lines(near, (255, 255, 255, 255), True, shape, 28)
            around = pygame.mask.from_surface(near, 127)
            wide = pygame.transform.smoothscale(hair, near.get_size())
            dark = pygame.mask.from_threshold(wide, (7, 7, 9, 255), (13, 12, 13, 255))
            top = pygame.Mask(near.get_size())
            top.draw(pygame.mask.Mask((WIDTH * z, 168 * z), fill=True), (0, 0))
            strands = around.overlap_mask(dark, (0, 0)).overlap_mask(top, (0, 0))
            strands.to_surface(big, setcolor=(255, 255, 255, 255), unsetcolor=None)
        stencil = pygame.transform.smoothscale(big, (WIDTH, HEIGHT))
        part = scene.convert_alpha()
        part.blit(stencil, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return part

    def _build_scene(self) -> tuple:
        name = self.assets.first("loading_bg.png", "stage01_ground.png")
        bg = self.assets.background(name, (WIDTH, HEIGHT)) if name else None
        scene = pygame.Surface((WIDTH, HEIGHT))
        scene.fill((4, 5, 9))
        if bg:
            scene.blit(bg, (0, 0))
            veil = pygame.Surface((WIDTH, HEIGHT))
            veil.set_alpha(24 if name == "loading_bg.png" else 120)
            scene.blit(veil, (0, 0))
        scene.blit(self.ui.vignette, (0, 0))
        words = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        title, plain = self._gold_words("VEIL OF THE FORGOTTEN", 884)
        words.blit(title, title.get_rect(center=(WIDTH // 2, 130)))
        head = leg = lit = shadow = None
        if name == "loading_bg.png":
            skin = pygame.transform.average_color(scene, (728, 150, 9, 9))
            cloth = pygame.transform.average_color(scene, (714, 440, 10, 10))
            if skin[0] > skin[2] - 6 and skin[0] > cloth[0] + 8:          # Noah really stands there
                head, leg = self._cut(scene, HEAD, bg), self._cut(scene, FRONT_LEG)
                # the shadow of his head on the letters
                dark = head.copy()
                dark.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
                dark = pygame.transform.smoothscale(pygame.transform.smoothscale(dark, (WIDTH // 8, HEIGHT // 8)), (WIDTH, HEIGHT))
                shadow = words.copy()
                shadow.fill((0, 0, 0, 255), special_flags=pygame.BLEND_RGBA_MULT)
                shadow.blit(dark, (-7, 5), special_flags=pygame.BLEND_RGBA_MULT)
                # the blue light of his lantern on the letters
                lit = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                for r in range(330, 20, -6):
                    k = (1 - r / 330) ** 1.5
                    pygame.draw.circle(lit, (110, 180, 255, int(235 * k)), LAMP, r)
                white = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                white.blit(plain, plain.get_rect(center=(WIDTH // 2, 130)))
                lit.blit(white, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return scene, words, lit, head, leg, shadow

    def draw(self, dt: float) -> None:
        t, s, cx = self.screens.time, self.screen, WIDTH // 2
        if self._scene is None:
            self._scene = self._build_scene()
            self._line_start = random.randrange(len(LINES))
            self._f_loading = pygame.font.SysFont("papyrus,perpetuatitlingmt,felixtitling,palatinolinotype,georgia,dejavuserif", 25)
            self._f_line = next(f for f in (make_font(n, italic=True) for n in range(24, 12, -1))
                                if max(f.size(x)[0] for x in LINES) <= 488)
        scene, words, lit, head, leg, shadow = self._scene
        flame = 0.80 + 0.13 * math.sin(t * 2.3) * math.sin(t * 1.1) + 0.05 * math.sin(t * 9.0)
        s.blit(scene, (0, 0))
        # ---- behind Noah: the words, lit by the lantern in his hand
        fade = self.ui.title_fade(0.2, 1.3)
        words.set_alpha(fade)
        s.blit(words, (0, 0))
        if lit:
            lit.set_alpha(int(fade * flame))
            s.blit(lit, (0, 0))
            s.blit(shadow, (0, 0))
        self.ui.divider(180, 420)
        # ---- behind his leg: the bar
        k, bar = self.shown, BAR
        pygame.draw.rect(s, (8, 8, 13), bar.inflate(10, 10), border_radius=12)
        pygame.draw.rect(s, (92, 74, 46), bar.inflate(10, 10), 1, border_radius=12)
        pygame.draw.rect(s, (26, 23, 26), bar, border_radius=7)
        fill = pygame.Rect(bar.x, bar.y, max(10, int(bar.w * k)), bar.h)
        pygame.draw.rect(s, (150, 102, 46), fill, border_radius=7)
        pygame.draw.rect(s, (214, 164, 84), (fill.x + 1, fill.y + 1, fill.w - 2, bar.h // 2), border_radius=5)
        pygame.draw.rect(s, (252, 226, 160), (fill.x + 4, fill.y + 3, max(2, fill.w - 8), 2), border_radius=1)
        for x in (bar.x + bar.w // 4, bar.centerx, bar.x + bar.w * 3 // 4):       # quarter marks
            pygame.draw.line(s, (62, 46, 28), (x, bar.y + 3), (x, bar.bottom - 4))
        spark = self.lights.beacon((255, 190, 100), 7)
        s.blit(spark, spark.get_rect(center=(fill.right - 2, bar.centery)), special_flags=pygame.BLEND_RGB_ADD)
        # ---- Noah comes to the front
        if head:
            s.blit(head, (0, 0))
            s.blit(leg, (0, 0))
            glow = self._hand_glow or pygame.transform.smoothscale(make_color_glow(80, (44, 92, 150)), (300, 300))
            self._hand_glow = glow
            glow.set_alpha(int(190 * flame))
            s.blit(glow, glow.get_rect(center=LAMP), special_flags=pygame.BLEND_RGB_ADD)
        # ---- the chain lantern in the middle
        self._draw_chain_lantern(t, cx)
        # ---- small words
        label = "LOADING"
        glyph_x = bar.x
        for n, ch in enumerate(label):                                             # a slow shimmer runs through it
            shine = max(0.0, math.sin(t * 2.4 - n * 0.55)) ** 3
            color = tuple(int(u + (v - u) * shine) for u, v in zip((196, 160, 100), (255, 244, 208)))
            glyph_x = self.ui.text(ch, (glyph_x, bar.y - 42), self._f_loading, color).right + 4
        number = f"{int(k * 100)}%"
        self.ui.text(number, (690 - self._f_loading.size(number)[0], bar.y - 42), self._f_loading, C.TEXT)
        phase = t % LINE_TIME
        a = max(0.0, min(1.0, phase / 0.8, (LINE_TIME - phase) / 0.8))
        line = LINES[(self._line_start + int(t // LINE_TIME)) % len(LINES)]
        y = bar.bottom + 22
        pygame.draw.polygon(s, tuple(int(v * (0.35 + 0.65 * a)) for v in C.GOLD), [(bar.x + 4, y + 9), (bar.x + 9, y + 14), (bar.x + 4, y + 19), (bar.x - 1, y + 14)])
        self.ui.text(line, (bar.x + 20, y), self._f_line, (226, 218, 204), alpha=int(245 * a))

    def _draw_chain_lantern(self, t: float, cx: int) -> None:
        level = int(4 + 3 * math.sin(t * 2.3) * math.sin(t * 1.1))
        angle = math.radians(15.0) * math.sin(t * 1.75)
        hook, length = (cx, 196), 74
        end = (hook[0] + math.sin(angle) * length, hook[1] + math.cos(angle) * length)
        light = self.lights.beacon((90, 160, 255), level)
        body = (end[0] + math.sin(angle) * 57, end[1] + math.cos(angle) * 57)
        if self._lamp_light is None or self._lamp_light[0] != level:
            self._lamp_light = (level, pygame.transform.smoothscale(light, (360, 360)))
        big = self._lamp_light[1]
        self.screen.blit(big, big.get_rect(center=body), special_flags=pygame.BLEND_RGB_ADD)
        links = 7
        for n in range(links):                              # links, alternately from the front and from the side
            k = (n + 0.5) / links
            p = (hook[0] + (end[0] - hook[0]) * k, hook[1] + (end[1] - hook[1]) * k)
            link = pygame.Surface((14, 18), pygame.SRCALPHA)
            if n % 2:
                pygame.draw.line(link, (24, 22, 26), (7, 1), (7, 16), 5)
                pygame.draw.line(link, (150, 146, 156), (7, 2), (7, 15), 2)
            else:
                pygame.draw.ellipse(link, (24, 22, 26), (1, 0, 12, 18), 5)
                pygame.draw.ellipse(link, (166, 162, 172), (2, 1, 10, 16), 2)
            link = pygame.transform.rotozoom(link, math.degrees(angle), 1.0)
            self.screen.blit(link, link.get_rect(center=p))
        pygame.draw.circle(self.screen, (28, 26, 30), hook, 9)
        pygame.draw.circle(self.screen, C.GOLD_DIM, hook, 9, 2)
        lantern = self.assets.sprite("lantern.png", (118, 118))
        if lantern:
            img = pygame.transform.rotozoom(lantern, math.degrees(angle), 1.0)
            self.screen.blit(img, img.get_rect(center=body))
