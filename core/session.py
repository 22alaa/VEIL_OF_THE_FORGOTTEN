"""The adventure that is being played: where Noah is, what he carries and what he already did."""
from __future__ import annotations

from core.component import Component
from core.config import MAX_HEARTS
from core.models import Item, Player


class Session(Component):
    player = flags = map = None          # real values here, no short names

    def __init__(self, game) -> None:
        super().__init__(game)
        self.player = Player()
        self.stage_number = 1
        self.map = None                                    # the StageMap Noah is standing on
        self.flags: set[str] = set()                       # everything that has happened; kept in the save file
        self.inventory: dict[str, Item] = {}
        self.hearts = MAX_HEARTS
        self.catches = 0
        self.quest = ""
        self.wake_timer = 0.0                              # while Noah pushes himself out of the mud
        self.stage_clock = 0.0                             # result page: time, evidence and catches of this stage
        self.stage_items = self.stage_catches = 0

    @property
    def has_progress(self) -> bool:
        return bool(self.flags)

    def refresh_quest(self) -> None:
        self.quest = self.stages.current.quest()

    def add_item(self, name: str, description: str) -> None:
        if name not in self.inventory:
            self.inventory[name] = Item(name, description)
            self.play("pickup", 0.7)
            self.notify(f"Collected: {name}")
            self.save()

    def first_time(self, flag: str) -> bool:
        """True only once: remembers `flag` in the save file."""
        if flag in self.flags:
            return False
        self.flags.add(flag)
        self.save()
        return True

    def count_found(self, prefix: str) -> int:
        """How many of prefix_1, prefix_2, prefix_3 have been found."""
        return sum(f"{prefix}_{i}" in self.flags for i in (1, 2, 3))

    def start_counting(self) -> None:
        """A stage begins: its result page counts from here."""
        self.stage_clock, self.stage_items, self.stage_catches = 0.0, len(self.inventory), self.catches
