"""
VEIL OF THE FORGOTTEN
=====================
A 2D horror-investigation game built with pygame.   (run:  python main.py)

The story (core/levels.py)
--------------------------
    Chapter 1  The Forgotten Village   stage1 The Awakening            stage2 The Abandoned House
    Chapter 2  The Silent Places       stage3 The Silent Clinic        stage4 The Forgotten Mosque
    Chapter 3  The Signal              stage6 The Final Transmission   stage7 The Truth Beyond the Veil
    (there is no stage 5)

How the code is built
---------------------
The class Game (core/game.py) owns one object of every part.  Every part is a Component: it knows the game
and does one job.  Nothing inherits from everything any more.

    core/        Game, Component, Session (flags, inventory, hearts), ScreenManager, SaveManager, Settings,
                 AudioManager, Assets, UI, HUD, LightFactory, and the numbers and lists of the game
    world/       WorldRenderer, Camera, CutsceneDirector, Weather
    entities/    NoahController, Navigator, Hunter (Watcher / Whisper), Shadow -> Whisper, Faceless
    screens/     Screen -> one class for every page (menu, settings, dialogue, inventory, game over ...)
    puzzles/     Puzzle -> ClockPuzzle, CodePuzzle, SymbolPuzzle, SequencePuzzle
    stages/      Stage, MapBuilder, StageEffects, StageManager and one folder for every stage:
                     data.py     places, words, picture names
                     maps.py     StageNMaps     - builds the maps
                     story.py    StageN         - objectives and what happens when Noah touches something (on_...)
                     effects.py  StageNEffects  - everything that moves
    assets/      pictures and sounds   (files are found by name, any sub-folder works)

Controls
--------
    WASD / Arrows   Move            E / ENTER   Interact / continue
    F               Lantern         R           Signal Radio
    I               Inventory       ESC         Pause / back
    F11             Fullscreen      F3          Show collision boxes
"""
from __future__ import annotations

from core.crash_report import CrashReport
from core.game import Game


def main() -> None:
    report = CrashReport()
    try:
        Game().run()
    except Exception as error:
        report.write(error)
    finally:
        report.close()


if __name__ == "__main__":
    main()
