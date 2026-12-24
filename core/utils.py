"""Pure helper functions (fonts, text wrapping, panels, light / glow / vignette surfaces)."""
from __future__ import annotations

import math
from typing import Optional

import pygame

from core.config import DARK_ALPHA

# =============================================================================
#  HELPERS
# =============================================================================


def scaled_size(size: tuple[int, int], box: tuple[int, int]) -> tuple[int, int]:
    """Size that fits inside `box` while keeping the aspect ratio."""
    w, h = size
    k = min(box[0] / w, box[1] / h)
    return max(1, int(w * k)), max(1, int(h * k))


def fill_box(surface: pygame.Surface, color, rect, special_flags: int = 0) -> None:
    """surface.fill() for a part of the surface.  pygame 2.6 forgets to shorten rectangles that leave the
    left or upper edge, so they would be painted too large: cut them here."""
    box = pygame.Rect(rect).clip(surface.get_rect())
    if box.w > 0 and box.h > 0:
        surface.fill(color, box, special_flags)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def make_font(size: int, serif: bool = True, bold: bool = False, italic: bool = False) -> pygame.font.Font:
    names = ("georgia,palatinolinotype,garamond,timesnewroman,dejavuserif"
             if serif else "segoeui,calibri,helveticaneue,helvetica,arial,dejavusans")
    try:
        return pygame.font.SysFont(names, size, bold=bold, italic=italic)
    except pygame.error:
        return pygame.font.Font(None, size + 6)


def wrap_text(font: pygame.font.Font, text: str, max_width: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if font.size(trial)[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


_PANEL_CACHE: dict = {}


def draw_panel(target: pygame.Surface, rect: pygame.Rect, fill=(10, 10, 17, 215),
               border: Optional[tuple] = (110, 92, 66), radius: int = 10, width: int = 1) -> None:
    """Rounded translucent panel (cached, so the HUD costs almost nothing per frame)."""
    key = (rect.size, tuple(fill), tuple(border) if border else None, radius, width)
    surf = _PANEL_CACHE.get(key)
    if surf is None:
        if len(_PANEL_CACHE) > 300:
            _PANEL_CACHE.clear()
        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(surf, fill, surf.get_rect(), border_radius=radius)
        if border:
            pygame.draw.rect(surf, border, surf.get_rect(), width, border_radius=radius)
        _PANEL_CACHE[key] = surf
    target.blit(surf, rect.topleft)


def clear_background(surf: pygame.Surface) -> pygame.Surface:
    """Make the white background of a sprite transparent.

    Near-white pixels connected to the image border are removed, plus pure-white
    pixels anywhere (holes in rings / handles). Cream colours inside the art stay."""
    w, h = surf.get_size()
    loose = pygame.mask.from_threshold(surf, (255, 255, 255, 255), (38, 38, 38, 255))
    remove = pygame.mask.from_threshold(surf, (255, 255, 255, 255), (6, 6, 6, 255))
    for comp in loose.connected_components():
        rects = comp.get_bounding_rects()
        if not rects:
            continue
        r = rects[0]
        if r.left <= 0 or r.top <= 0 or r.right >= w or r.bottom >= h:
            remove.draw(comp, (0, 0))
    remove.invert()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    remove.to_surface(out, setsurface=surf, unsetcolor=(0, 0, 0, 0))
    return out


def has_transparency(surf: pygame.Surface) -> bool:
    """True when the picture already has a real alpha channel (no white background to remove)."""
    w, h = surf.get_size()
    return pygame.mask.from_surface(surf, 250).count() < w * h * 0.97


def make_light(radius: int) -> pygame.Surface:
    """Darkness mask: transparent in the centre, DARK_ALPHA at the edge."""
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    surf.fill((0, 0, 0, DARK_ALPHA))
    for r in range(radius, 0, -3):
        a = int(DARK_ALPHA * min(1.0, (r / radius) ** 1.7))
        pygame.draw.circle(surf, (0, 0, 0, a), (radius, radius), r)
    return surf


def make_glow(radius: int) -> pygame.Surface:
    """Soft, neutral white glow (added on top of the scene, no hard edge)."""
    surf = pygame.Surface((radius * 2, radius * 2))
    surf.fill((0, 0, 0))
    for r in range(radius, 0, -2):
        k = (1 - r / radius) ** 1.6
        v = int(26 * k)
        pygame.draw.circle(surf, (v, v, v), (radius, radius), r)
    return surf


def make_color_glow(radius: int, color: tuple[int, int, int]) -> pygame.Surface:
    """Soft coloured glow, meant to be blitted with BLEND_RGB_ADD."""
    surf = pygame.Surface((radius * 2, radius * 2))
    surf.fill((0, 0, 0))
    for r in range(radius, 0, -2):
        k = (1 - r / radius) ** 1.4
        pygame.draw.circle(surf, tuple(int(c * k) for c in color), (radius, radius), r)
    return surf


def make_vignette(size: tuple[int, int], color: tuple[int, int, int] = (0, 0, 0),
                  strength: int = 150) -> pygame.Surface:
    """Soft coloured border around the screen (generated small, then scaled up)."""
    sw, sh = 64, 40
    small = pygame.Surface((sw, sh), pygame.SRCALPHA)
    for x in range(sw):
        for y in range(sh):
            dx, dy = (x / (sw - 1) - 0.5) * 2, (y / (sh - 1) - 0.5) * 2
            d = clamp(math.hypot(dx, dy) / 1.41, 0.0, 1.0)
            small.set_at((x, y), (*color, int(strength * max(0.0, d - 0.45) / 0.55)))
    return pygame.transform.smoothscale(small, size)


def complete_directions(walk: dict, fill_vertical: bool = False) -> dict:
    """Fill missing walking directions: left/right mirror each other,
    and (optionally) up/down fall back to the side view."""
    def flipped(frames: list) -> list:
        return [pygame.transform.flip(f, True, False) for f in frames]

    if not walk.get("left") and walk.get("right"):
        walk["left"] = flipped(walk["right"])
    if not walk.get("right") and walk.get("left"):
        walk["right"] = flipped(walk["left"])
    if fill_vertical:
        side = walk.get("right") or walk.get("left")
        if not walk.get("down"):
            walk["down"] = walk.get("up") or side or []
        if not walk.get("up"):
            walk["up"] = walk.get("down") or side or []
    return walk
