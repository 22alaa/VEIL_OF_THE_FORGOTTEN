"""Save, load, new game and replay of a chapter."""
from __future__ import annotations

import json

from core.component import Component
from core.config import SAVE_PATH, SAVE_VERSION
from core.levels import CHAPTERS, chapter_of, chapter_start_state, valid_stage
from core.models import Item, Player
from core.utils import clamp


class SaveManager(Component):
    def save(self) -> bool:
        data = {
            "version": SAVE_VERSION,
            "stage": self.session.stage_number,
            "flags": sorted(self.flags),
            "hearts": self.session.hearts,
            "lantern_energy": round(self.player.lantern_energy, 2),
            "inventory": {name: item.description for name, item in self.session.inventory.items()},
        }
        try:
            SAVE_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return True
        except OSError:
            return False

    def load(self) -> None:
        if not SAVE_PATH.exists():
            return
        try:
            data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
            self.session.stage_number = valid_stage(int(data.get("stage", 1)))
            self.session.flags = set(data.get("flags", []))
            if self.flags:
                self.flags.add(f"started_{chapter_of(self.session.stage_number).number}")
            if "stage04_complete" in self.flags:          # older saves did not always store this one
                self.flags.add("level02_complete")
            self.player.lantern_energy = float(clamp(float(data.get("lantern_energy", 100.0)), 0.0, 100.0))
            self.session.hearts = int(clamp(int(data.get("hearts", 3)), 1, 3))
            inventory = data.get("inventory", {})
            if isinstance(inventory, list):
                inventory = {name: "Collected evidence" for name in inventory}
            for name, description in inventory.items():
                if name != "Access Card":                 # belonged to the removed stage 5
                    self.session.inventory[name] = Item(name, description)
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def new_game(self) -> None:
        self.flags.clear()
        self.session.inventory.clear()
        self.session.stage_number, self.session.hearts = 1, 3
        self.session.player = Player()
        self.session.catches = 0
        self.hunter.leave()
        self.stages.reset()
        try:
            SAVE_PATH.unlink(missing_ok=True)
        except OSError:
            pass

    def replay_chapter(self, number: int) -> None:
        """Start a finished chapter again; the chapters that are already unlocked stay unlocked."""
        self.session.flags, self.session.inventory = chapter_start_state(number, self.flags, self.session.inventory)
        self.session.catches, self.session.hearts = 0, 3
        self.stages.begin(CHAPTERS[number].stages[0])
