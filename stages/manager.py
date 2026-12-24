"""Knows all stages, starts them, changes the map under Noah's feet and hands every touch to the right stage."""
from __future__ import annotations

from typing import Callable, Optional

from core.component import Component
from core.levels import START_AREAS, chapter_of, valid_stage
from core.models import Item, StageMap
from stages.areas import AREA_ART
from stages.base import Stage
from stages.stage1.story import Stage1
from stages.stage2.story import Stage2
from stages.stage3.story import Stage3
from stages.stage4.story import Stage4
from stages.stage6.story import Stage6
from stages.stage7.story import Stage7

# things that disappear for good once collected (the flag has the same name as the object)
PICKUPS = {"pf_1", "pf_2", "pf_3", "tape", "freq_paper", "sym_v", "sym_e", "sym_i", "sym_l",
           "symbol_1", "symbol_2", "symbol_3", "tower_key"}
# objects that are gone once their flag is set (the flag has another name)
GONE = {"lantern": "lantern_obtained", "radio": "radio_obtained", "footprints": "footprints_found",
        "house_key": "house_key", "paper_1": "paper_1", "paper_2": "paper_2", "paper_3": "paper_3"}
# doors that have another name when they are open
OPEN_DOORS = {"house_door": ("house_open", "Enter The House"), "clinic_door": ("clinic_open", "Enter The Clinic"),
              "mosque_door": ("mosque_open", "Enter The Mosque"), "basement_door": ("basement_open", "Descend The Stairs")}


class StageManager(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.all = {stage.number: stage for stage in (cls(game) for cls in (Stage1, Stage2, Stage3, Stage4, Stage6, Stage7))}

    def __getitem__(self, number: int) -> Stage:
        return self.all[number]

    @property
    def current(self) -> Stage:
        return self.all[self.session.stage_number]

    # ------------------------------------------------------------ maps
    def build(self, number: int, area: str = "") -> StageMap:
        area = area or START_AREAS[number]
        new = self.all[number].maps.build(area)
        new.area = area
        self._remember(new)
        return new

    def rebuild(self) -> None:
        """Builds the current map again (doors / pickups changed), updates the objective and saves."""
        self.session.map = self.build(self.session.stage_number, self.map.area)
        self.session.refresh_quest()
        self.save()

    def _remember(self, new: StageMap) -> None:
        """Hide objects that were already collected and relabel doors that are already open."""
        f = self.flags
        for o in new.interactables:
            if GONE.get(o.ident) in f or (o.ident in PICKUPS and o.ident in f):
                o.active = False
            elif o.ident == "freq_paper":
                o.active = "password_ok" in f
            elif o.ident == "tower_key":
                o.active = "boss_defeated" in f
            elif o.ident in OPEN_DOORS and OPEN_DOORS[o.ident][0] in f:
                o.label = OPEN_DOORS[o.ident][1]

    def area_key(self) -> str:
        """The name of the current map in AREA_ART and VIEW_INSET, e.g. "4_interior"."""
        return f"{self.session.stage_number}_{self.map.area}"

    def ground_picture(self):
        """One picture for the whole map."""
        own = self.current.fx.room_art()
        if own:
            return own
        name = self.assets.first(*AREA_ART[self.area_key()])
        return self.assets.background(name, (self.map.world_w, self.map.world_h)) if name else None

    def reveal(self, ident: str) -> None:
        for obj in self.map.interactables:
            if obj.ident == ident:
                obj.active = True

    def relabel(self, ident: str, label: str) -> None:
        for obj in self.map.interactables:
            if obj.ident == ident:
                obj.label = label

    # ------------------------------------------------------------ playing
    def begin(self, number: int = 1) -> None:
        """Start (or continue) a stage.  Runs while the screen is black."""
        session, number = self.session, valid_stage(number)
        session.stage_number = number
        stage = self.current
        self.flags.add(f"started_{chapter_of(number).number}")
        if number > 1:
            self.flags.add("lantern_obtained")
        stage.prepare()
        self.hunter.leave()
        self.reset()
        self.game.dialogue.clear()
        session.wake_timer = 0.0

        session.map = self.build(number)
        p = self.player
        self.game.noah.stand_at(self.map.player_start)
        p.facing = stage.facing
        p.lantern_energy = 100.0                           # every stage starts with a full lantern
        p.lantern_on = "lantern_obtained" in self.flags
        session.refresh_quest()
        self.camera.snap()
        session.start_counting()
        stage.started()
        self.audio.enter_place()
        self.save()
        self.game.card.stage_card()

    def enter_world(self) -> None:
        """Runs when the title card has closed."""
        self.camera.bars = 1.0                             # opens like a film
        self.screens.show("world")
        self.current.enter()

    def go_area(self, area: str, spawn: tuple[int, int], then: Optional[Callable] = None) -> None:
        """Walk through a door: fade out, swap the map, fade in."""
        def swap() -> None:
            self.session.map = self.build(self.session.stage_number, area)
            self.game.noah.stand_at(spawn)
            self.player.facing = "down" if area == START_AREAS[self.session.stage_number] else "up"
            self.camera.snap()
            if self.hunter.watcher:
                self.hunter.watcher.x, self.hunter.watcher.y = self.hunter.spot(600)
            self.audio.set_ambience()
            self.session.refresh_quest()
            self.screens.show("world")
            if then:
                then()
        self.screens.transition(swap)

    def interact(self) -> None:
        obj = self.game.noah.nearest()
        if obj:
            self.current.interact(obj)

    def keep_tower_key(self) -> None:
        """The key that opens the tower gate; chapter 3 can also be started from the chapter page."""
        self.flags.add("tower_key")
        self.session.inventory.setdefault("Signal Tower Key", Item("Signal Tower Key", "A heavy key stamped with a tower."))

    def reset(self) -> None:
        """Clears enemies, timers and temporary state of every stage."""
        self.game.shadows.reset()
        self.weather.reset()
        self.director.scene = None
        for stage in self.all.values():
            stage.reset()
        self.audio.stop_place_audio()

    def quiet(self) -> None:
        """Noah has left the world."""
        self.audio.stop_rain()
        self.audio.stop_wind()
        self.reset()
