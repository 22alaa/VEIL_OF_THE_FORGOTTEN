"""The names, lights and words of everything that can catch Noah."""
from __future__ import annotations

# kind -> (name, light, the words of the scene, GAME OVER line)
MONSTERS = {
    "watcher": ("THE WATCHER", (150, 70, 255), "IT FOUND YOU", "It has watched you forget. Now it watches you fall."),
    "whisper": ("THE WHISPER", (90, 170, 255), "IT SPOKE YOUR NAME", "The last voice you heard was your own."),
    "faceless": ("THE FACELESS", (205, 208, 226), "NO FACE. NO MERCY.", "Nobody will remember your face either."),
}

MIMIC_LINES = [      # what the Whisper says to mislead Noah
    ("Radio", "...Noah... turn off the lantern... the light is hurting them..."),
    ("Noah", "I found the way out! Come to the east door... quickly!"),
    ("Dr. Hale", "Do not trust the light. Stay in the dark, where it cannot see you."),
    ("Radio", "...the exit is to the west... run... do not look back..."),
    ("Noah", "Over here... the paper is in the lab... hurry..."),
    ("Recording", "The Whisper is gone. You are safe now. You can rest."),
]
