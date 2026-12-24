"""Global configuration: paths, tuning constants, colours."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # project root (the folder that holds main.py)
ASSET_ROOTS = [ROOT / "assets", ROOT / "Images", ROOT / "Audio"]
SAVE_PATH = ROOT / "savegame.json"
SETTINGS_PATH = ROOT / "settings.json"
SAVE_VERSION = 3

TITLE = "Veil Of The Forgotten"
WIDTH, HEIGHT = 960, 600
FPS = 60

# ---- Gameplay tuning --------------------------------------------------------
LANTERN_DRAIN = 0.12          # % per second (about 14 minutes of light)
LANTERN_RECOVER = 0.8         # % per second while the lantern is off
DARK_ALPHA = 150              # darkness of the village at night (0-255)
WAKE_TIME = 1.5               # seconds Noah lies on the ground at the start
LIGHT_RADIUS_ON = 210
LIGHT_RADIUS_OFF = 120
INTERACT_DISTANCE = 70.0
MAX_HEARTS = 3
FADE_SPEED = 460.0            # every fade to black / back (alpha per second)
TYPE_SPEED = 62.0             # dialogue characters per second
CAMERA_STIFFNESS = 8.0        # how quickly the camera follows Noah

# ---- Animation --------------------------------------------------------------
PLAYER_HEIGHT = 76            # on-screen height of Noah in pixels
WALK_CYCLE = 0.70             # seconds for one full walking cycle (all frames of the strip)
NOAH_FRAMES = 16              # frames in every noah_walk_<direction>.png strip
PLAYER_ACCEL = 17.0           # how quickly Noah reaches full speed / stops

# ---- The Watcher ------------------------------------------------------------
WATCHER_HEIGHT = 120
WATCHER_FRAMES = 16           # frames of the idle / walk / attack strips
WATCHER_APPEAR_FRAMES = 16    # frames of the appear strip
WATCHER_WALK_CYCLE = 1.05     # seconds per walking cycle
WATCHER_IDLE_CYCLE = 1.6
WATCHER_APPEAR = 2.4          # seconds it needs to materialise (cannot hurt you yet)
WATCHER_CREEP = 70.0          # speed while it has not noticed you
WATCHER_CHASE = 165.0         # speed while chasing (Noah runs at 210)
WATCHER_ACCEL = 240.0         # speed change per second (smooth start / stop)
WATCHER_SIGHT_LIGHT = 520.0   # it notices you from this far when the lantern is ON
WATCHER_SIGHT_DARK = 260.0    # ... and from this far when the lantern is OFF
WATCHER_CATCH = 42.0          # touching distance

# ---- The Whisper (clinic) and the Faceless (cellar) -------------------------
WHISPER_CREEP, WHISPER_CHASE = 60.0, 135.0
WHISPER_SIGHT_LIGHT, WHISPER_SIGHT_DARK = 520.0, 260.0
WHISPER_BANISH_RANGE = 230.0      # lantern must be this close ...
WHISPER_BANISH_TIME = 2.2         # ... for this many seconds
WHISPER_BURN_SLOW = 0.45          # its speed while the light burns it
WHISPER_HITS = 3                  # banishes needed
FACELESS_SPEED = 150.0
FACELESS_HITS = 3                 # live floor plates it must cross
FACELESS_STUN = 3.5
PLATE_RECHARGE = 8.0
CATCH_DISTANCE = 42.0

# ---- Colour palette ---------------------------------------------------------


class C:
    GOLD = (226, 192, 122)
    GOLD_DIM = (150, 124, 80)
    TEXT = (238, 228, 212)
    MUTED = (160, 156, 166)
    DIM = (118, 114, 126)
    ACCENT = (110, 185, 255)
    WARN = (235, 170, 80)
    DANGER = (214, 90, 82)
    RADIO = (120, 205, 255)
    NOTE = (228, 208, 150)
    VOICE = (205, 155, 210)


SPEAKER_COLORS = {
    "Noah": C.TEXT, "Radio": C.RADIO, "Note": C.NOTE, "Recording": C.VOICE, "Whisper": C.VOICE, "Lily": (255, 205, 190),
    "Computer": (120, 235, 150), "Dr. Hale": (170, 200, 235), "Subject 001": (235, 190, 150), "Faceless": (225, 225, 235),
}
