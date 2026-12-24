"""Stage 6 (Chapter 3, first stage) - The Final Transmission: the compound, the station, the chase, the ending."""
from __future__ import annotations

from core.models import Interactable, Watcher
from stages.base import Stage
from stages.stage6.data import (
    CHASE_START, CHASE_TIME, CHASE_WATCHER, COLORS, ENEMY_SPOTS, GATE6, INSIDE, LOOK6, NAMES, STATION_STEPS)
from stages.stage6.effects import Stage6Effects
from stages.stage6.maps import Stage6Maps


class Stage6(Stage):
    number = 6
    maps_class, effects_class = Stage6Maps, Stage6Effects
    hum = "tower_ambient"
    hunter_kind = "whisper"

    def __init__(self, game) -> None:
        super().__init__(game)
        self.chase = None  # {"t", "dur"} while the transmission runs

    def reset(self) -> None:
        super().reset()
        self.chase = None

    def prepare(self) -> None:
        self.stages.keep_tower_key()

    def enemy_spots(self) -> list:
        return ENEMY_SPOTS

    def after_catch(self) -> None:
        self._respawn_chase()

    def enter(self) -> None:
        if self.session.first_time("s6_arrived"):
            self.director.start("arrive", 8.4, [(0, 1060, 300), (2.8, 1060, 300), (5.2, 1400, 960), (6.0, 1400, 960), (8.2, 0, None)],
                                lambda: self.say(("", "The Signal Tower. Its beacon beats slowly, like a heart."),
                                                 ("Noah", "The voice on the radio came from here. The key from the mosque should open the gate.")),
                                marks=[(1.2, self.fx.strike), (2.0, lambda: self.play("radio", 0.5))])

    def quest(self) -> str:
        f, n = self.flags, self.session.count_found("component")
        if "gate_open" not in f:
            return "Open the gate of the compound."
        if n < 3:
            return (f"Collect the components ({n}/3)." if self.map.area == "tower_in" else "Enter the station beside the tower.")
        if "panel_installed" not in f:
            return "Install them in the control desk."
        if "tower_gen_on" not in f:
            return "Start the tower generator."
        if "code_ok" not in f:
            return "Enter the code at the control desk."
        if "transmission_started" not in f:
            return "Start the final transmission."
        if "chase_done" not in f:
            return "Survive until the transmission ends!"
        return "Look at the control desk."

    def interact(self, obj: Interactable) -> None:
        if not self.chase:
            super().interact(obj)

    def on_tower_gate(self, obj: Interactable) -> None:
        self.director.start("tower_gate", 3.6, [(0, 0, None), (0.8, GATE6.centerx, 1400), (2.8, GATE6.centerx, 1400), (3.5, 0, None)],
                            self._gate_opened, marks=[(0.5, lambda: self.play("gate_open", 0.9))])

    def on_tower_door(self, obj: Interactable) -> None:
        f = self.flags
        first = "s6_inside" not in f
        f.add("s6_inside")
        self.play("door", 0.9)
        self.stages.go_area("tower_in", INSIDE, then=(lambda: self.say(
            "Dust, cold metal, and one lamp that never went out.",
            "Someone took the transmitter apart. The pieces must be in this room.")) if first else None)

    def on_tower_exit(self, obj: Interactable) -> None:
        self.play("door", 0.7)
        self.stages.go_area("tower_out", STATION_STEPS)

    def on_control_panel(self, obj: Interactable) -> None:
        self._panel()

    def on_tower_gen(self, obj: Interactable) -> None:
        f = self.flags
        if "panel_installed" not in f:
            self.say("There is nothing to power yet.")
        elif "tower_gen_on" in f:
            self.say("The tower generator roars steadily.")
        else:
            f.add("tower_gen_on")
            self.play("generator_start", 0.9)
            self.audio.set_ambience()
            self.director.start("power", 4.6, [(0, 0, None), (1.4, 0, None), (2.6, 900, 300), (3.6, 900, 300), (4.5, 0, None)],
                                lambda: self.say("The generator shakes the floor. One by one, the lights come on."),
                                marks=[(1.0, self.stages.rebuild)])

    def on_other(self, obj: Interactable) -> None:
        a, f = obj.action, self.flags
        if a in LOOK6[self.map.area]:
            self.say(*LOOK6[self.map.area][a][2])
        elif a.startswith("component_"):
            f.add(a)
            self.session.add_item(NAMES[int(a[-1])], "A component for the transmitter.")
            self.stages.rebuild()
            n = self.session.count_found("component")
            if n == 3:
                self.say("Capacitor, coil, crystal. That is everything the control desk needs.")
            else:
                self.notify(f"Components: {n} / 3")

    def _panel(self) -> None:
        f = self.flags
        if self.session.count_found("component") < 3:
            self.say("The panel has three empty slots.", "Components are missing.")
        elif "panel_installed" not in f:
            self.game.sequence_puzzle.open("CONTROL PANEL", "Install the components along the signal path.",
                                           [(NAMES[i], COLORS[i]) for i in (1, 2, 3)], [2, 1, 0],
                                           "Signal path:  IN  >  CRYSTAL  >  COIL  >  CAPACITOR  >  OUT", self._components_ok)
        elif "tower_gen_on" not in f:
            self.say("The components are in, but the panel has no power.", "The generator is in the north-east corner.")
        elif "code_ok" not in f:
            self.game.code_puzzle.open("CONTROL PANEL", "ENTER THE ACTIVATION CODE", "VEIL03",
                                       ["The word from the clinic, then the hour it all began: 03."], self._code_ok)
        elif "transmission_started" not in f:
            f.add("transmission_started")
            self.play("transmission", 1.0)
            self.say(("", "TRANSMISSION STARTED"),
                     ("Noah", "It is sending. Now I only have to..."),
                     ("Whisper", "...Noah...? Noah...?"),
                     ("Noah", "No. I burned that voice. In the clinic."), then=self.fx.breach)
        elif "chase_done" not in f:            # the game was closed during the chase
            self.say("The transmission was interrupted. I have to start it again.", then=self.start_chase)
        else:
            self.show_ending()

    def _components_ok(self) -> None:
        self.flags.add("panel_installed")
        self.play("component_install", 0.9)
        self.stages.rebuild()
        self.say("The components lock in. Now the panel needs power: the generator is in the north-east corner.")

    def _code_ok(self) -> None:
        self.flags.add("code_ok")
        self.stages.rebuild()
        self.say(("Computer", "CODE ACCEPTED."),
                 ("Noah", "Everything is ready. One press and the transmission starts."))

    def _gate_opened(self) -> None:
        self.flags.add("gate_open")
        self.stages.rebuild()
        self.say("The tower key turns. The gate slides away with a scream of metal.")

    def start_chase(self) -> None:
        self.chase = {"t": 0.0, "dur": CHASE_TIME}
        self.fx.broken = True
        self.hunter.watcher = Watcher(*CHASE_WATCHER, "hunt", top_speed=118.0)
        self.audio.start_whisper()
        self.audio.set_loop("watcher_chase", 0.7)
        self.session.refresh_quest()

    def _respawn_chase(self) -> None:
        self.game.dialogue.lines, self.game.dialogue.then = [], None
        self.player.x, self.player.y = CHASE_START
        self.player.vel.update(0, 0)
        self.camera.snap()
        self.screens.show("world")
        self.start_chase()

    def update(self, dt: float) -> None:
        c = self.chase
        if not c or self.screens.current != "world" or self.screens.fade_phase:
            return
        c["t"] += dt
        self.fx.surge(c["t"])
        if self.hunter.watcher:
            self.hunter.watcher.top_speed = min(172.0, 118.0 + c["t"] * 2.3)     # it gets faster
        if c["t"] >= c["dur"]:
            x, y = (self.hunter.watcher.x, self.hunter.watcher.y) if self.hunter.watcher else CHASE_WATCHER
            self.chase = self.hunter.leave()
            self.audio.set_loop("watcher_chase", 0)
            self.flags.add("chase_done")
            self.save()
            self.fx.erase(x, y)

    def _show(self, picture: str, *lines, then) -> None:
        """Dialogue over a full-screen picture, reached through a fade."""
        self.picture = picture
        self.say(*lines, then=lambda: self.screens.transition(then))

    def show_ending(self) -> None:
        self._show("watcher_static.png",
                   ("", "The Whisper dissolves into static as the transmission reaches its end."),
                   then=self._ending_file)

    def _ending_file(self) -> None:
        self._show("subject_monitor.png",
                   ("", "A monitor wakes up on its own and opens an old file."),
                   then=self._ending_subject)

    def _ending_subject(self) -> None:
        self._show("subject_007.png",
                   ("Recording", "SUBJECT 007.  Memory suppression: complete.  Status: dormant."),
                   ("Recording", "Subject name: NOAH."),
                   ("Noah", "Subject 007 was never someone else. It was me."),
                   ("Noah", "I was not investigating this village. I was the experiment."),
                   then=self._ending_lily)

    def _ending_lily(self) -> None:
        self._show("lily_scene.png",
                   ("", "One last voice rides the signal, small and warm."),
                   ("Lily", "Noah? ...Is it really you?"),
                   ("Noah", "Lily... I remember you."),
                   ("Lily", "You promised you would come back. Follow the signal down. I am waiting."),
                   ("Noah", "I am coming."),
                   then=self._leave)

    def _leave(self) -> None:
        self.picture = ""
        self.game.stage_end.complete()
