"""The window itself: golden title bar (Windows 11), icon, fullscreen and size."""
from __future__ import annotations

import ctypes
import sys

import pygame

from core.config import C, HEIGHT, TITLE, WIDTH

TITLE_BAR = C.GOLD                     # the gold of the menus
TITLE_TEXT = (26, 19, 10)
SIZES = (1.0, 1.25, 1.5, 2.0)          # window sizes offered in the settings


def paint_title_bar() -> bool:
    """Windows 11 lets a program choose the colour of its title bar. Older systems ignore it."""
    if sys.platform != "win32":
        return False
    try:
        window = ctypes.c_void_p(pygame.display.get_wm_info()["window"])
        colour = lambda c: ctypes.c_int(c[0] | c[1] << 8 | c[2] << 16)
        dwm = ctypes.windll.dwmapi.DwmSetWindowAttribute
        done = True
        for number, value in ((20, ctypes.c_int(0)), (35, colour(TITLE_BAR)), (36, colour(TITLE_TEXT)), (34, colour(C.GOLD_DIM))):
            result = dwm(window, ctypes.c_uint(number), ctypes.byref(value), ctypes.c_uint(ctypes.sizeof(value)))
            done = done and (result == 0 or number == 20)
        return done
    except (AttributeError, KeyError, OSError, TypeError, ctypes.ArgumentError, pygame.error):
        return False


def open_window(settings: dict, assets) -> pygame.Surface:
    """Opens the window as the player left it, with the icon of the game."""
    pygame.display.set_caption(TITLE)
    pygame.mouse.set_visible(False)
    icon = assets.find("game_icon.png") or assets.find("lantern.png")
    if icon:
        raw = pygame.image.load(str(icon))
        side = max(raw.get_size())
        square = pygame.Surface((side, side), pygame.SRCALPHA)
        square.blit(raw, raw.get_rect(center=(side // 2, side // 2)))
        pygame.display.set_icon(pygame.transform.smoothscale(square, (64, 64)))
    full = pygame.FULLSCREEN if settings["fullscreen"] else 0
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE | full)
    if settings["size"] >= 0 and not full:
        set_window_size(SIZES[settings["size"]])
    paint_title_bar()
    return screen


def set_window_size(scale: float) -> None:
    try:
        from pygame._sdl2.video import Window
        Window.from_display_module().size = (round(WIDTH * scale), round(HEIGHT * scale))
    except (ImportError, AttributeError, pygame.error):
        pass
