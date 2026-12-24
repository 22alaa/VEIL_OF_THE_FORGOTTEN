"""Stage 2 - The Abandoned House: the old street, the house (one big picture map), the hidden room, the Watcher."""
from __future__ import annotations

import random

from core.models import Interactable
from stages.base import Stage
from stages.stage2.data import (
    CLINIC_GATE, DOORSTEP, HALL_SPOTS, HOUSE_START, LOOK, PAPER_CLUES, PASSAGE, PASSAGE_LIGHT, STAIRWELL, STREET_LOOK,
    STREET_SPOTS2, TOWER, VIOLET, VIOLET_SPOTS)
from stages.stage2.effects import Stage2Effects
from stages.stage2.maps import Stage2Maps


class Stage2(Stage):
    number = 2
    maps_class, effects_class = Stage2Maps, Stage2Effects
    floor_sound = "steps_wood"

    def __init__(self, game) -> None:
        super().__init__(game)
        self.noise_timer = 9.0
        self.flash_timer = 0.0

    def enter(self) -> None:
        if self.session.first_time("stage2_intro"):
            self._arrive()

    def _arrive(self) -> None:
        """First look at the village: the big house, its lit window, and somebody behind it."""
        self.director.start("arrive", 6.2, [(0, TOWER[0] - 90, TOWER[1] + 90), (3.2, TOWER[0] - 90, TOWER[1] + 90), (5.9, 0, None)],
                            lambda: self.say("Evershade... everything here is abandoned.",
                                             "But that house at the end of the road. There was a light in the tower.",
                                             "And somebody walked past it."))

    def started(self) -> None:
        if "watcher_seen" in self.flags:
            self.hunter.spawn(announce=False)

    def place_sound(self, indoor: bool):
        return "indoor_amb" if indoor else None

    def quest(self) -> str:
        f = self.flags
        if "house_key" not in f:
            return "Find the key south of the well." if "street_note" in f else "Follow the road to the big house."
        if "house_open" not in f:
            return "Open the big house with the key."
        if "house_entered" not in f:
            return "Enter the abandoned house."
        if "papers_complete" not in f:
            n = sum(f"paper_{i}" in f for i in range(1, 4))
            if n == 2 and "paper_3" not in f:
                return "Light up the kitchen floor (F)."
            return f"Find the clock papers ({n}/3)."
        if "clock_solved" not in f:
            return "Set the great clock in the hall."
        if "chest_open" not in f:
            return ("Search the side stairs." if "secret_entered" not in f else
                    "Open the chest." if "strange_key" in f else "Find the chest key in the library.")
        if "clinic_key" not in f or "old_tape" not in f:
            return "Pick up what was inside the chest."
        if "recording_played" not in f:
            return "Play the tape on the old recorder."
        if "watcher_seen" not in f:
            return "Something is outside..."
        return "Escape! Reach the clinic gate."

    def update(self, dt: float) -> None:
        """Sounds of the empty house, and the short violet tint when the Watcher arrives."""
        self.fx.update(dt)
        f, area = self.flags, self.map.area

        self.flash_timer = max(0.0, self.flash_timer - dt)

        self.noise_timer -= dt
        if self.noise_timer > 0:
            return

        self.noise_timer = random.uniform(12.0, 20.0)
        if area == "street":
            self.play("far_steps", 0.35)
        elif area == "house":
            self.play("floor_creak", 0.5)
            if "s2_chair" not in f:
                f.add("s2_chair")
                self.notify("Footsteps upstairs... but no one is here.", 4)

    def on_street_note(self, obj: Interactable) -> None:
        f = self.flags
        first = "street_note" not in f
        f.add("street_note")
        self.session.refresh_quest()
        self.say(("Note", "Do not open the doors at night. They knock from the inside."),
                 "The only house with a lit window is the big one at the end of the street.")
        if first:
            self.save()

    def on_cassette_street(self, obj: Interactable) -> None:
        f = self.flags
        f.add("s2_radio")
        obj.active = False
        self.session.add_item("Cassette Tape", "A worn tape. A voice whispers on it.")
        # Same two-part radio audio sequence used in Stage 1.
        self.play("radio", 0.7)
        self.play("radio_msg_2", 0.9)
        self.say(("Radio", "...krrk... Noah... you shouldn't have come here."),
                 ("Radio", "This house remembers everything."),
                 ("Radio", "Find the time... before it finds you."))
        self.save()

    def on_key_crate(self, obj: Interactable) -> None:
        f = self.flags
        f.add("house_key")
        obj.active = False
        self.session.add_item("Old House Key", "An old golden key with a blue gem. It must open the big house.")
        self.session.refresh_quest()
        self.save()
        # Picking up the key must not play a door-opening sound.
        self.say("Half buried in the mud, beside the broken fence: an old key.",
                 then=lambda: self.notify("Somewhere close, a door slams shut.", 4))

    def on_house_door(self, obj: Interactable) -> None:
        f = self.flags
        if "house_open" in f:
            first = "house_entered" not in f
            f.add("house_entered")
            self.session.refresh_quest()
            self.save()
            # Door sound is played only at the moment it is unlocked/opened.
            intro = (lambda: self.say("Dust hangs in the air. The rain is only a murmur in here.",
                                      "A fire is burning somewhere. A great clock has stopped. This house remembers something.")) if first else None
            self.game.card.walk_to("house", HOUSE_START, self.assets.first("house_interior.png", "stage2_hall.png"), "THE OLD HOUSE", "The Great Hall", then=intro)
        elif "house_key" not in f:
            self.say("The wooden door will not move.",
                     "Deep scratches cover it... from the inside.")
        else:
            f.add("house_open")
            obj.label = "Enter The House"
            self.play("creak", 0.9)
            self.stages.rebuild()
            self.say("The key turns. The door groans open on a breath of cold air.",
                     "Somewhere inside, a clock has stopped.")

    def on_clinic_exit(self, obj: Interactable) -> None:
        self._clinic_exit()

    def on_house_exit(self, obj: Interactable) -> None:
        self.play("creak", 0.7)
        self.stages.go_area("street", DOORSTEP)

    def on_family_photo(self, obj: Interactable) -> None:
        self.say("A family portrait. The faces are scratched out... except for a little girl.",
                 ("Noah", "I know this girl... but I don't remember her."))

    def on_chair(self, obj: Interactable) -> None:
        self.play("floor_creak", 0.6)
        self.say("The chair is warm. Someone was sitting here a moment ago.")

    def on_painting(self, obj: Interactable) -> None:
        f = self.flags
        if "painting_moved" in f:
            self.say("Behind the painting there is only bare plaster now.")
        else:
            f.add("painting_moved")
            self.stages.reveal("paper_2")
            self.play("floor_creak", 0.6)
            self.say("The painting hangs crooked. Something is taped behind it.",
                     "A folded paper slips out.")

    def on_clock(self, obj: Interactable) -> None:
        f = self.flags
        if "papers_complete" not in f:
            self.say("The clock is stopped. Its hands point at nothing I understand.",
                     "Maybe the papers scattered around the house explain it.")
        elif "clock_solved" in f:
            self.say("The clock ticks softly now. Its secret has been released.")
        else:
            self.game.clock_puzzle.open()

    def on_hidden_door(self, obj: Interactable) -> None:
        f = self.flags
        if "clock_solved" not in f:
            self.say("The stairs go down... and end at a blank wall.",
                     "Cold air comes through the stones. Something in this house must open it.")
        else:
            first = self.session.first_time("secret_entered")
            self.play("creak", 0.6)
            self.game.card.walk_to("house", STAIRWELL, self.assets.first("secret_room_card.png", "stage2_hidden.png"), "THE HIDDEN ROOM", "Below The House",
                                   then=(lambda: self.say("A hidden stairwell. The light beyond the door is violet.",
                                                          "Someone was working here. Until very recently.")) if first else None)

    def on_passage_back(self, obj: Interactable) -> None:
        self.play("creak", 0.6)
        self.stages.go_area("house", PASSAGE)

    def on_table_notes(self, obj: Interactable) -> None:
        self.session.add_item("Experiment Notes", "Transfer successful. The subject remembers nothing of the procedure.")
        self.say(("Note", "EXPERIMENT NOTES: Transfer successful. The subject remembers nothing of the procedure."),
                 ("Note", "Project VEIL continues at the clinic."))

    def on_strange_key(self, obj: Interactable) -> None:
        f = self.flags
        f.add("strange_key")
        obj.active = False
        self.session.add_item("Strange Key", "A key with a violet crystal in its bow. It fits no door in this house.")
        self.say("A strange key, cold as ice. A violet crystal is set in its bow.")

    def on_chest(self, obj: Interactable) -> None:
        f = self.flags
        if "strange_key" not in f:
            self.say("The chest is locked. There is a violet crystal above the keyhole.",
                     "The key must be somewhere in the house. The library, maybe.")
        else:
            f.add("chest_open")
            obj.active = False
            for ident in ("chest_open", "clinic_key", "old_tape", "veil_paper"):
                self.stages.reveal(ident)
            self.play("chest", 0.9)
            self.session.refresh_quest()
            self.save()
            self.say("The lid creaks open. A key, a tape and a folded paper lie inside.",
                     "I should pick them up, one by one.")

    def on_clinic_key(self, obj: Interactable) -> None:
        f = self.flags
        f.add("clinic_key")
        obj.active = False
        self.session.add_item("Clinic Key", "A brass key stamped with a medical symbol.")
        self.session.refresh_quest()
        self.say("A brass key stamped with a medical symbol.")

    def on_old_tape(self, obj: Interactable) -> None:
        f = self.flags
        f.add("old_tape")
        obj.active = False
        self.session.add_item("Old Recording", "A tape labelled: Experiment log.")
        self.session.refresh_quest()
        self.say("A tape labelled 'Experiment log'. The recorder nearby might still work.")

    def on_veil_paper(self, obj: Interactable) -> None:
        f = self.flags
        f.add("veil_paper")
        obj.active = False
        self.session.add_item("Veil Project Symbol", "A strange symbol tied to the VEIL project.")
        self.say("A paper with a strange symbol: the mark of the VEIL project.")

    def on_recorder(self, obj: Interactable) -> None:
        f = self.flags
        if "old_tape" not in f:
            self.say("An old recorder. The deck is empty.")
        elif "recording_played" in f:
            self.say("Only static now.")
        else:
            f.add("recording_played")
            self.session.refresh_quest()
            self.play("recording", 0.9)
            self.say(
                ("Recording", "...krrk... Experiment log... Subject transfer was successful."),
                ("Recording", "The memories were extracted... but something remained."),
                ("Recording", "Move all remaining experiments to the clinic."),
                ("Recording", "Subject 007... is still alive."),
                ("", "A heavy thud shakes the walls. Something is outside."),
                then=self._watch_start
    )

    def on_other(self, obj: Interactable) -> None:
        a, f = obj.action, self.flags
        if a.startswith("paper_"):
            title, clue = PAPER_CLUES[a]
            f.add(a)
            obj.active = False
            self.session.add_item(title, clue)
            found = sum(f"paper_{i}" in f for i in range(1, 4))
            lines = [("Note", clue)]
            if a == "paper_3":
                lines.insert(0, ("Noah", "The words only appear in the lantern light."))
            if found == 3:
                f.add("papers_complete")
                lines.append(("Noah", "A night, a number, a moment when everything disappeared. "
                                      "The stopped clock in the hall must be waiting for it."))
            else:
                self.notify(f"Clock clues found: {found} / 3")
            self.session.refresh_quest()
            self.save()
            self.say(*lines)
        elif a in LOOK:
            self.say(*LOOK[a][2])
        elif a in STREET_LOOK:
            self.say(*STREET_LOOK[a][2])

    def _clinic_exit(self) -> None:
        f = self.flags
        if "clinic_key" not in f:
            self.say("The mark on this gate belongs to the clinic. A chain holds it shut.", "I need its key.")
        elif "watcher_seen" not in f:
            self.say("I have the key. But there is something in that house I haven't heard yet.")
        else:
            self.hunter.leave()                       # it stops where the light of the gate begins
            self.director.start("gate", 2.3, [(0, 0, None), (1.2, CLINIC_GATE[0], CLINIC_GATE[1] - 40)], self.game.stage_end.complete,
                                marks=[(0.3, lambda: self.play("chest", 0.8)), (0.9, lambda: self.play("gate_open", 0.9))])

    def clock_solved(self) -> None:
        self.flags.add("clock_solved")
        self.play("clock_mech", 0.9)
        self.session.refresh_quest()
        self.save()
        self.say("The hands lock into place. Something clicks deep inside the clock.",
                 "A mechanical groan runs through the walls...",
                 then=self._shelf_moves)

    def _shelf_moves(self) -> None:
        """The camera leaves Noah: at the foot of the side stairs a wall opens and violet light comes out."""
        self.stages.rebuild()
        self.fx.passage = 0.0
        self.director.start("passage", 6.0, [(0, 0, None), (1.3, *PASSAGE_LIGHT), (4.4, *PASSAGE_LIGHT), (5.7, 0, None)],
                            lambda: self.say("Stone grinds against stone... at the foot of the side stairs, a wall has opened.",
                                             "A violet glow spills into the hall."),
                            marks=[(1.4, lambda: self.play("shelf", 0.9))])

    def _watch_start(self) -> None:
        """After the recording every light in the house dies; when they return, they are violet and it is here."""
        if "watcher_seen" in self.flags:
            return
        self.flags.add("watcher_seen")
        self.session.refresh_quest()
        self.save()

        def changed() -> None:
            self.map.lights = self.maps.house_lights()

        def arrive() -> None:
            self.flash_timer = 1.8
            self.hunter.spawn(announce=True)
            self.notify("IT HAS FOUND YOU. RUN.", 4.0)

        self.director.start("dark", 2.7, [(0, 0, None), (2.7, 0, None)], arrive,
                            marks=[(0.1, lambda: self.play("branch", 0.8)), (1.0, lambda: self.play("breath", 0.6)), (1.2, changed)])

    def enemy_spots(self) -> list:
        if self.map.area == "street":
            return STREET_SPOTS2
        return VIOLET_SPOTS if self._in_violet() else HALL_SPOTS

    def _in_violet(self) -> bool:
        return self.map.area == "house" and self.player.x > VIOLET[0] and self.player.y > VIOLET[1]
