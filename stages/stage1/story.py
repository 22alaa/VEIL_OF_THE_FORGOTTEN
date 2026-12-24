"""Stage 1 - The Awakening: the forest road, the graveyard, and the gate of Evershade."""
from __future__ import annotations

from core.config import WAKE_TIME
from core.models import Interactable
from stages.base import Stage
from stages.stage1.data import LOOK
from stages.stage1.effects import Stage1Effects
from stages.stage1.maps import Stage1Maps


class Stage1(Stage):
    number = 1
    maps_class, effects_class = Stage1Maps, Stage1Effects
    facing = "right"

    def enter(self) -> None:
        if "woke" not in self.flags:
            self.session.wake_timer = WAKE_TIME
            self.play("bell", 0.9)
            self.play("breath", 0.5)

    def quest(self) -> str:
        f = self.flags
        if "backpack_open" not in f:
            return "Search the abandoned backpack."
        if "lantern_obtained" not in f:
            return "Pick up the Memory Lantern."
        if "radio_obtained" not in f:
            return "Pick up the Signal Radio."
        if "radio_heard" not in f:
            return "Use the Signal Radio (R)."
        if "s1_warning" not in f:
            return "Follow the road north. Keep the lantern on (F)."
        if "note_read" not in f:
            return "Search the graveyard on the left."
        if "footprints_found" not in f:
            return "Find footprints on the road (F)."
        return "Enter the gate at the end of the road."

    def update_always(self, dt: float) -> None:
        self.fx.update_always(dt)

    def use_radio(self) -> None:
        """R key: the first transmission."""
        if "radio_obtained" not in self.flags:
            return
        if "radio_heard" in self.flags:
            self.notify("Only static now.", 2)
            return
        self.flags.add("radio_heard")
        self.play("radio", 0.8)         # radio_static: the interference
        self.play("radio_msg", 0.9)     # radio_message_01: the transmission
        self.say(("Radio", "...krrk... ssshh..."),
                 ("Radio", "Noah... if you can hear this, stay away from the mosque."),
                 ("Radio", "They know you're awake."),
                 then=lambda: (self.play("radio", 0.6), self.session.refresh_quest(), self.save()))

    def _check_gate(self) -> None:
        """After both clues: the camera looks at the gate while it opens by itself."""
        f = self.flags
        if "note_read" in f and "footprints_found" in f and "gate_revealed" not in f:
            f.add("gate_revealed")
            self.save()
            self.fx.start_gate_scene()

    def on_backpack(self, obj: Interactable) -> None:
        f = self.flags
        f.add("backpack_open")
        obj.active = False
        self.stages.reveal("backpack_open")
        self.play("backpack", 0.8)
        self.stages.reveal("lantern")
        self.stages.reveal("radio")
        self.session.refresh_quest()
        self.save()
        self.say("My name is on the label. I have never seen this bag before.",
                 "A lantern and a radio slide out into the mud.")

    def on_lantern(self, obj: Interactable) -> None:
        f = self.flags
        f.add("lantern_obtained")
        obj.active = False
        self.player.lantern_energy = 100.0
        self.player.lantern_on = True
        self.play("lantern_on", 0.8)
        self.session.add_item("Memory Lantern", "A lantern that reveals what the eye cannot see.")
        self.session.refresh_quest()
        self.say("It lights up before I touch the switch. As if it had been waiting.",
                 "F turns it on and off.")

    def on_radio(self, obj: Interactable) -> None:
        f = self.flags
        f.add("radio_obtained")
        obj.active = False
        self.session.add_item("Signal Radio", "A damaged radio tuned to a voice in the static.")
        self.session.refresh_quest()
        self.say("A battered radio. Its dial still glows faintly.", then=self.use_radio)

    def on_note_1(self, obj: Interactable) -> None:
        f = self.flags
        f.add("note_read")
        obj.active = False
        self.session.add_item("Note - Oct 17, 2097", "They all vanished overnight.")
        self.session.refresh_quest()
        self.say(("Note", "October 17, 2097. They all vanished overnight."),
                 ("Note", "The lantern reveals what the eye cannot."), then=self._check_gate)

    def on_footprints(self, obj: Interactable) -> None:
        f = self.flags
        f.add("footprints_found")
        obj.active = False
        self.session.add_item("Footprint Clue", "Bare footprints leading into the village. None come back.")
        self.session.refresh_quest()
        self.say("Footprints, glowing faintly under the lantern.",
                 "They all lead toward the gate... and not one leads back.", then=self._check_gate)

    def on_stage1_exit(self, obj: Interactable) -> None:
        f = self.flags
        if "gate_revealed" not in f:
            self.say("The gate of Evershade. It is sealed shut.", "Somebody must have left a clue around here.")
            return
        self.play("door", 0.9)
        self.game.stage_end.complete()

    def on_other(self, obj: Interactable) -> None:
        action = obj.action
        if action in LOOK:
            self.say(*LOOK[action][2])
