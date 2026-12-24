"""Image / sound loading and caching."""
from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Optional

import pygame

from core.config import ASSET_ROOTS
from core.sounds import SOUND_EXTS, SOUND_NAMES
from core.utils import clamp, clear_background, has_transparency, scaled_size

# =============================================================================
#  ASSET MANAGEMENT
# =============================================================================


class Assets:
    """Loads and caches images and sounds. Files are located by name anywhere
    inside assets/, so the exact sub-folder (sprites, tiles, sounds...) is irrelevant."""

    def __init__(self) -> None:
        self.index: dict[str, Path] = {}
        for root in ASSET_ROOTS:
            if root.exists():
                for path in sorted(root.rglob("*")):
                    if path.is_file():
                        self.index.setdefault(path.name.lower(), path)
        self.images: dict = {}
        self.sounds: dict = {}

    def find(self, name: str) -> Optional[Path]:
        return self.index.get(name.lower())

    def find_any(self, stems: list[str], exts: tuple[str, ...]) -> Optional[Path]:
        for stem in stems:
            for ext in exts:
                path = self.find(stem + ext)
                if path:
                    return path
        return None

    def first(self, *names: str) -> str:
        """The first file name that exists in assets/."""
        return next((n for n in names if self.find(n)), "")

    # ---- images -------------------------------------------------------------
    def background(self, name: str, size: tuple[int, int]) -> Optional[pygame.Surface]:
        key = ("bg", name, size)
        if key not in self.images:
            img, path = None, self.find(name)
            if path:
                try:
                    img = pygame.transform.smoothscale(pygame.image.load(str(path)).convert_alpha(), size)
                except pygame.error:
                    img = None
            self.images[key] = img
        return self.images[key]

    def cover(self, name: str, size: tuple[int, int]) -> Optional[pygame.Surface]:
        """Fill `size` completely, keeping the aspect ratio (the overflow is cropped)."""
        key = ("cover", name, size)
        if key not in self.images:
            img, path = None, self.find(name)
            if path:
                try:
                    raw = pygame.image.load(str(path)).convert()
                    w, h = raw.get_size()
                    if min(min(raw.get_at(p)[:3]) for p in ((2, 2), (w - 3, 2))) > 235:   # drawn on white paper
                        small = raw if w <= 1200 else pygame.transform.smoothscale(raw, (1200, h * 1200 // w))
                        raw = pygame.Surface(small.get_size())
                        raw.blit(clear_background(small.convert_alpha()), (0, 0))
                    k = max(size[0] / raw.get_width(), size[1] / raw.get_height())
                    big = pygame.transform.smoothscale(
                        raw, (int(raw.get_width() * k) + 1, int(raw.get_height() * k) + 1))
                    ox, oy = (big.get_width() - size[0]) // 2, (big.get_height() - size[1]) // 2
                    img = big.subsurface((ox, oy, size[0], size[1])).copy()
                except pygame.error:
                    img = None
            self.images[key] = img
        return self.images[key]

    def stretch(self, name: str, size: tuple[int, int]) -> Optional[pygame.Surface]:
        """Whole picture stretched to exactly `size` (nothing cropped, no black bars)."""
        key = ("stretch", name, size)
        if key not in self.images:
            img, path = None, self.find(name)
            if path:
                try:
                    img = pygame.transform.smoothscale(pygame.image.load(str(path)).convert(), size)
                except pygame.error:
                    img = None
            self.images[key] = img
        return self.images[key]

    def sprite(self, name: str, box: tuple[int, int]) -> Optional[pygame.Surface]:
        """Object sprite: white background removed (only if needed), cropped and fitted into `box`.
        Large pictures are processed at 2x the final size, so houses and trees stay sharp."""
        key = ("sprite", name, box)
        if key in self.images:
            return self.images[key]
        img, path = None, self.find(name)
        if path:
            try:
                raw = pygame.image.load(str(path)).convert_alpha()
                limit = (int(clamp(box[0] * 2, 200, 1024)), int(clamp(box[1] * 2, 200, 1024)))
                if raw.get_width() > limit[0] or raw.get_height() > limit[1]:
                    work = pygame.transform.smoothscale(raw, scaled_size(raw.get_size(), limit))
                else:
                    work = raw
                if not has_transparency(work):
                    work = clear_background(work)
                bounds = work.get_bounding_rect()
                if bounds.width and bounds.height:
                    work = work.subsurface(bounds).copy()
                img = pygame.transform.smoothscale(work, scaled_size(work.get_size(), box))
            except (pygame.error, ValueError):
                img = None
        self.images[key] = img
        return img

    def sprite_any(self, names: str, box: tuple[int, int]) -> Optional[pygame.Surface]:
        """`names` may list fallbacks separated by '|', e.g. 'cassette.png|radio.png'."""
        for name in names.split("|"):
            img = self.sprite(name.strip(), box)
            if img:
                return img
        return None

    # ---- sprite sheets --------------------------------------------------------

    def sheet(self, name: str, hint: int, height: int, explicit: bool = False,
              anchor: str = "centroid", baseline: bool = False) -> list[pygame.Surface]:
        """Cut a one-row sprite sheet into frames of identical size.

        The frame count is detected from the gaps between the figures. `hint` is only used
        when detection fails; `explicit=True` forces exactly `hint` frames.
        anchor   - horizontal alignment of every figure: "centroid" (centre of mass), "bbox", or
                   "upper" (centre of mass of head and torso only, steadiest for walking characters).
        baseline - True: the lowest pixel of every figure sits on the same line (feet stay planted)."""
        key = ("sheet", name, hint, height, explicit, anchor, baseline)
        if key in self.images:
            return self.images[key]
        frames: list[pygame.Surface] = []
        path = self.find(name)
        if path:
            try:
                raw = pygame.image.load(str(path)).convert_alpha()
                work_h = max(560, height * 8)
                if raw.get_height() > work_h:
                    k = work_h / raw.get_height()
                    raw = pygame.transform.smoothscale(raw, (max(1, int(raw.get_width() * k)), work_h))
                work = raw if has_transparency(raw) else clear_background(raw)
                rects = self._detect_frames(work, hint, explicit)
                frames = self._compose(work, rects, height, anchor, baseline)
            except (pygame.error, ValueError):
                frames = []
        self.images[key] = frames
        return frames

    @staticmethod
    def _runs(work: pygame.Surface) -> list[pygame.Rect]:
        mask = pygame.mask.from_surface(work, 20)
        comps = mask.get_bounding_rects()
        if not comps:
            return []
        biggest = max(r.width * r.height for r in comps)
        # specks (JPEG noise, dust) are dropped BEFORE merging, so they can never stretch a frame
        rects = [r for r in comps if r.width * r.height >= max(12, biggest * 0.004)]
        rects.sort(key=lambda r: r.left)
        runs: list[pygame.Rect] = []
        for r in rects:                               # figures that overlap horizontally -> one run
            if runs and r.left <= runs[-1].right + 1:
                runs[-1].union_ip(r)
            else:
                runs.append(r.copy())
        if runs:
            max_w, max_h = max(r.width for r in runs), max(r.height for r in runs)
            runs = [r for r in runs if r.width >= max_w * 0.2 and r.height >= max_h * 0.35]
        return runs

    def _detect_frames(self, work: pygame.Surface, hint: int, explicit: bool) -> list[pygame.Rect]:
        if explicit:                       # frame count known: equal slots, never merge
            return self._even_slots(work, hint)
        runs = self._runs(work)
        widths = [r.width for r in runs]
        plausible = 2 <= len(runs) <= 64 and max(widths) <= min(widths) * 3.2
        return runs if plausible else self._even_slots(work, hint)

    @staticmethod
    def _even_slots(work: pygame.Surface, count: int) -> list[pygame.Rect]:
        w, h = work.get_size()
        count = max(1, count)
        rects = []
        for i in range(count):
            x0, x1 = round(i * w / count), round((i + 1) * w / count)
            slot = pygame.Rect(x0, 0, max(1, x1 - x0), h)
            sub = work.subsurface(slot)
            parts = pygame.mask.from_surface(sub, 40).get_bounding_rects()
            if not parts:
                rects.append(slot)
                continue
            big = max(parts, key=lambda r: r.width * r.height)
            big = big.inflate(6, 6)                       # tiny margin only, no merging with neighbours
            big.clamp_ip(sub.get_rect())
            big.move_ip(x0, 0)
            rects.append(big)
        return rects
    @staticmethod
    def _compose(work: pygame.Surface, rects: list[pygame.Rect], height: int,
                 anchor: str = "centroid", baseline: bool = False) -> list[pygame.Surface]:
        """Place every figure in a same-size cell so that all frames line up (see `sheet`)."""
        if not rects:
            return []
        centres = []
        for r in rects:
            if anchor == "bbox":
                centres.append(r.width / 2)
                continue
            area = r if anchor == "centroid" else pygame.Rect(r.x, r.y, r.width, max(1, int(r.height * 0.55)))
            m = pygame.mask.from_surface(work.subsurface(area), 20)
            centres.append(m.centroid()[0] if m.count() else r.width / 2)
        half = max(max(c, r.width - c) for c, r in zip(centres, rects))
        cell_w = int(math.ceil(half * 2)) + 2
        if baseline:                                   # feet on one line; the head may bob naturally
            cell_h = max(r.height for r in rects)
            ys = [cell_h - r.height for r in rects]
        else:                                          # keep the original vertical positions
            top, bottom = min(r.top for r in rects), max(r.bottom for r in rects)
            cell_h = max(1, bottom - top)
            ys = [r.top - top for r in rects]
        k = height / cell_h
        out_size = (max(1, round(cell_w * k)), height)
        frames = []
        for c, r, y in zip(centres, rects, ys):
            cell = pygame.Surface((cell_w, cell_h), pygame.SRCALPHA)
            cell.blit(work, (round(cell_w / 2 - c), y), r)
            frames.append(pygame.transform.smoothscale(cell, out_size))
        return frames

    def strip_fixed(self, prefix: str, count: int, height: int) -> list[pygame.Surface]:
        """Cut a one-row strip into exactly `count` equal slots. No detection, no merging,
        nothing from a neighbouring frame can ever enter a slot."""
        key = ("fixed", prefix, count, height)
        if key in self.images:
            return self.images[key]
        frames: list[pygame.Surface] = []
        path = self.find(prefix + ".png") or self.find(f"{prefix}_{count}.png")
        if path:
            try:
                raw = pygame.image.load(str(path)).convert_alpha()
                work = raw if has_transparency(raw) else clear_background(raw)
                w, h = work.get_size()
                slots = []
                for i in range(count):
                    x0, x1 = round(i * w / count), round((i + 1) * w / count)
                    slots.append(work.subsurface((x0, 0, x1 - x0, h)).copy())
                # one common crop box for ALL frames: they stay aligned and nothing jitters
                box = None
                for s in slots:
                    b = s.get_bounding_rect()
                    if b.width and b.height:
                        box = b if box is None else box.union(b)
                if box is None:
                    raise ValueError("empty strip")
                k = height / box.height
                size = (max(1, round(box.width * k)), height)
                for s in slots:
                    frames.append(pygame.transform.smoothscale(s.subsurface(box).copy(), size))
            except (pygame.error, ValueError):
                frames = []
        self.images[key] = frames
        return frames

    def strip(self, prefix: str, default_count: int, height: int, force: bool = False,
              anchor: str = "centroid", baseline: bool = False) -> list[pygame.Surface]:
        """Animation strip.  Accepted names:
              <prefix>.png        -> `default_count` frames (detected automatically; with force=True
                                     the strip is cut into exactly `default_count` frames)
              <prefix>_<N>.png    -> exactly N frames   (e.g. watcher_walk_left_16.png)"""
        path, count, explicit = None, default_count, force
        rx = re.compile(rf"^{re.escape(prefix.lower())}_(\d+)\.png$")
        for fname, candidate in self.index.items():
            m = rx.match(fname)
            if m:
                path, count, explicit = candidate, max(1, int(m.group(1))), True
                break
        if not path:
            path = self.find(prefix + ".png")
        if not path:
            return []
        return self.sheet(path.name, count, height, explicit, anchor, baseline)

    # ---- audio --------------------------------------------------------------
    def sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        if name not in self.sounds:
            snd = None
            if pygame.mixer.get_init():
                path = self.find_any(SOUND_NAMES.get(name, [name]), SOUND_EXTS)
                if path:
                    try:
                        snd = pygame.mixer.Sound(str(path))
                    except pygame.error:
                        snd = None
            self.sounds[name] = snd
        return self.sounds[name]
