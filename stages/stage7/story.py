"""Stage 7 (Chapter 3, last stage) - The Truth Beyond the Veil: four rooms under the tower and the final scene."""
from __future__ import annotations

from core.models import Interactable
from stages.base import Stage
from stages.stage7.data import ANCHORS, ARCS, AREAS, DOCS, DOOR_X, ENEMY_SPOTS, LOOK7, MEMORIES, SOUTH
from stages.stage7.effects import Stage7Effects
from stages.stage7.maps import Stage7Maps
from stages.stage7.views import Stage7Views


class Stage7(Stage):
    number = 7
    maps_class, effects_class = Stage7Maps, Stage7Effects
    hum = "core_ambient"
    hunter_kind = "whisper"
    hunter_height = 176              # in the last stage it has grown
    hunter_eyes = 92
    light_slows_hunter = True

    def __init__(self, game) -> None:
        super().__init__(game)
        self.views = Stage7Views(self)
        self.arc_clock = 0.0

    def prepare(self) -> None:
        self.stages.keep_tower_key()

    def enemy_spots(self) -> list:
        return ENEMY_SPOTS

    def enter(self) -> None:
        if "core_complete" in self.flags:
            self.game.ending.open()
        elif self.session.first_time("core_arrived"):
            self.director.start("arrive", 7.6, [(0, 1200, 720), (3.4, 1200, 720), (4.4, 1200, 860), (7.4, 0, None)],
                                lambda: self.say(("Lily", "You followed the signal. Come down, Noah."),
                                                 ("Noah", "That light... it moves when I move. Lily, is that you?")),
                                marks=[(1.4, self.fx.flash), (2.2, lambda: self.play("radio", 0.4))])

    def quest(self) -> str:
        f = self.flags
        if "seen_core_entry" not in f:
            return "Follow the light to the facility."
        if "core_power" not in f:
            return "Find a fuse and power the vault door."
        docs = sum(d in f for d in DOCS)
        if docs < 4:
            return f"Read the records in the archive ({docs}/4)."
        if "core_timeline" not in f:
            return "Order the records at the board."
        if "core_truth" not in f:
            return "Unlock the console: when did it stop?"
        done = sum(a in f for a in ANCHORS)
        if done < 3:
            return f"Return the memories ({done}/3)."
        return "Turn off the lantern (F). Face it."

    def door_open(self, area: str) -> bool:
        if area == "core_outside":
            return
        return {"core_entry": "core_power", "core_archive": "core_timeline",
                "core_chamber": "core_truth"}[area] in self.flags

    def _go(self, step: int) -> None:
        names = list(AREAS)
        self.hunter.leave()
        area = names[names.index(self.map.area) + step]
        spawn = SOUTH.get(area, (900, 1046)) if step > 0 else (DOOR_X[area], 256)
        self.stages.go_area(area, spawn, then=lambda: self._arrived(area, step))

    def _arrived(self, area: str, step: int) -> None:
        self.player.facing = "up" if step > 0 else "down"
        self.audio.stop_rain()
        self.audio.stop_wind()
        if step < 0 or not self.session.first_time(f"seen_{area}"):
            return
        self.session.refresh_quest()
        if area == "core_entry":
            self.views.open_card(area, self.fx.look_around)
            return
        self.views.open_card(area, lambda: self.say(*{"core_archive": ["Thousands of small lights. It is almost beautiful.", ("Lily", "Those are people, Noah.")],
                                                      "core_chamber": ["Seven beds, one window.", "They sat behind this glass and watched me forget."],
                                                      "core_heart": [("", "There is no floor under the last room. Pieces of the village float in the dark."),
                                                                     ("Lily", "Three memories hold it together. Give them back.")]}[area]))

    def on_core_back(self, obj: Interactable) -> None:
        self._go(-1)

    def on_core_next(self, obj: Interactable) -> None:
        f = self.flags
        if self.map.area == "core_outside" and "seen_core_entry" not in f:
            self.fx.open_gate(lambda: self._go(1))
        elif self.door_open(self.map.area):
            self._go(1)
        else:
            self.say("The vault door does not move. There is something left to do in this room.")

    def on_core_wreck(self, obj: Interactable) -> None:
        self.say("The same transmitter parts as the tower. The signal started down here.")

    def on_core_fuse(self, obj: Interactable) -> None:
        f = self.flags
        f.add("core_has_fuse")
        self.session.add_item("Spare Fuse", "Fits the security fuse box.")
        self.stages.rebuild()

    def on_core_box(self, obj: Interactable) -> None:
        f = self.flags
        if "core_power" in f:
            self.say("The fuse box hums.")
        elif "core_has_fuse" not in f:
            self.say("One fuse is missing. There must be a spare in this room.")
        else:
            f.add("core_power")
            self.play("switch", 1.0)
            self.stages.rebuild()
            self.fx.open_vault("Power returns. Somewhere far below, something starts breathing.")

    def on_core_board(self, obj: Interactable) -> None:
        f = self.flags
        if "core_timeline" in f:
            self.say("Four dates, in order. I was part of this from the start.")
        elif not all(d in f for d in DOCS):
            self.say("Four empty frames. I should read every record first.")
        else:
            self.game.sequence_puzzle.open("TIMELINE BOARD", "Put the records in order, oldest first.",
                                           [("Incident", (190, 70, 70)), ("Admission", (80, 130, 220)),
                                            ("Reset", (150, 100, 200)), ("Consent", (80, 180, 110))],
                                           [1, 3, 0, 2], "The date of every record is in your inventory (I).", self._timeline_ok)

    def on_core_mark(self, obj: Interactable) -> None:
        f = self.flags
        f.add("core_mark")
        self.stages.rebuild()
        self.say(("Note", "THE CLOCKS STOPPED AT 03:17."))

    def on_core_console(self, obj: Interactable) -> None:
        f = self.flags
        if "core_truth" in f:
            self.say("The screen still shows my own face.")
        else:
            self.game.code_puzzle.open("OBSERVATION CONSOLE", "ENTER THE MINUTE IT ALL STOPPED", "0317",
                                       ["Four digits. The lantern may show what the reports left out."], self._code_ok)

    def on_core_self(self, obj: Interactable) -> None:
        if self.player.lantern_on:
            self.say("It flinches from the light. I have been pushing it away long enough.  (F)")
        else:
            self._finale()

    def on_other(self, obj: Interactable) -> None:
        a, f = obj.action, self.flags
        if a in DOCS:
            f.add(a)
            title, text = DOCS[a][:2]
            self.session.add_item(title, text)
            self.stages.rebuild()
            self.say(("Note", text))
        elif a in LOOK7[self.map.area]:
            self.say(*LOOK7[self.map.area][a][2])
        elif a in ANCHORS:
            self._anchor(a)

    def _anchor(self, ident: str) -> None:
        f = self.flags
        if ident in f:
            self.say("This memory is home again.")
            return
        f.add(ident)
        self.play("solved", 0.9)
        done = sum(x in f for x in ANCHORS)
        self.stages.rebuild()
        if done == 3:
            self.hunter.leave()
        self.fx.beam(ident, done, lambda: self.say(("Noah", MEMORIES[done - 1])))

    def _timeline_ok(self) -> None:
        self.flags.add("core_timeline")
        self.play("solved", 0.9)
        self.stages.rebuild()
        self.fx.open_vault("Admission. Consent. Incident. Reset. In that order. I was part of this from the start.", board=True)

    def _code_ok(self) -> None:
        self.flags.add("core_truth")
        self.play("watcher_appear", 0.9)
        self.stages.rebuild()
        self.fx.clear_glass()

    def tell_truth(self) -> None:
        self.say(("Recording", "Subject 001 to 007 are one man. Each reset gave Noah a new number."),
                 ("Recording", "What we cut out of him did not die. It took his voice."),
                 ("", "The glass clears. The Whisper raises its hand exactly when Noah does."),
                 ("Noah", "It was my own voice all along. You are what I refused to remember."),
                 then=self.fx.open_vault)

    def chasing(self) -> bool:
        return (self.map.area == "core_heart"
                and 0 < sum(a in self.flags for a in ANCHORS) < 3)

    def arcs_on(self) -> bool:
        return self.arc_clock % 4.0 < 1.8

    def update(self, dt: float) -> None:
        self.arc_clock += dt
        self.fx.update(dt)
        if not self.chasing() or self.screens.current != "world" or self.screens.fade_phase:
            return
        if self.hunter.watcher is None:
            self.hunter.spawn()
        elif self.arcs_on() and self.player.feet.collidelist(ARCS) >= 0:
            self.fx.push_back()
            self.player.lantern_energy = max(20.0, self.player.lantern_energy - 8)
            self.play("zap", 1.0)
            self.notify("The arc throws you back. Cross when it is dark.", 3)

    def _finale(self) -> None:
        self.say(("", "In the dark, the Whisper does not attack. It kneels."),
                 ("Whisper", "You asked me to keep it. So I did."),
                 ("Noah", "I closed that door. Lily did not leave me. I left her."),
                 ("Lily", "I know. I waited so you would not have to carry it alone."),
                 ("Noah", "I will remember you. All of it."),
                 ("", "The Veil lifts. The last signal goes quiet."),
                 then=self.fx.lift_veil)

    def complete(self) -> None:
        self.flags.update(("core_complete", "game_complete"))
        self.game.stage_end.complete()

    def morning(self) -> None:
        self.audio.play_music("ending_music", 0.6)
        self.game.card.open(self.assets.first("core_ending.png", "stage7_morning.png") or None, "MORNING", "The village remembers its names.",
                            self.game.ending.open)
