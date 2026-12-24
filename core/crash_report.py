"""When something goes wrong: error.txt beside main.py says where, and the window shows it instead of just closing."""
from __future__ import annotations

import faulthandler
import platform
import sys
import traceback

import pygame

from core.config import ROOT

REPORT_PATH = ROOT / "error.txt"
SLOW = 20            # seconds; if the start takes longer, the place where it hangs is written down


class CrashReport:
    def __init__(self) -> None:
        self.file = open(REPORT_PATH, "w", encoding="utf-8")
        self.file.write(f"Python {sys.version}\npygame {pygame.version.ver}  SDL {pygame.version.SDL}\n{platform.platform()}\n\n")
        self.file.flush()
        self.kept = False
        faulthandler.enable(self.file)
        faulthandler.dump_traceback_later(SLOW, repeat=True, file=self.file)

    @staticmethod
    def started() -> None:
        """The game has reached its menu: nothing hangs."""
        faulthandler.cancel_dump_traceback_later()

    def write(self, error: BaseException) -> None:
        self.kept = True
        faulthandler.cancel_dump_traceback_later()
        words = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        self.file.write(words)
        self.file.flush()
        print(words, file=sys.stderr)
        self._show(words)

    def _show(self, words: str) -> None:
        """The last lines of the error on the screen, until a key is pressed."""
        screen = pygame.display.get_surface() if pygame.display.get_init() else None
        if not screen:
            return
        font = pygame.font.Font(None, 22)
        lines = ["The game had to stop. Please send the file error.txt (beside main.py).", ""]
        lines += [part[i:i + 105] for part in words.strip().split("\n")[-18:] for i in range(0, max(1, len(part)), 105)]
        while not any(e.type in (pygame.QUIT, pygame.KEYDOWN) for e in pygame.event.get()):
            screen.fill((12, 10, 16))
            for n, line in enumerate(lines[:24]):
                screen.blit(font.render(line, True, (226, 192, 122) if n == 0 else (225, 220, 210)), (24, 24 + n * 23))
            pygame.display.flip()
            pygame.time.wait(30)

    def close(self) -> None:
        """A game that ended normally leaves no report behind."""
        faulthandler.cancel_dump_traceback_later()
        faulthandler.disable()
        self.file.close()
        if not self.kept:
            REPORT_PATH.unlink(missing_ok=True)
