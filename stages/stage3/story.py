"""Stage 3 - The Silent Clinic: the grounds, six rooms around one corridor, hidden symbols, The Whisper."""
from __future__ import annotations

from core.models import Interactable
from stages.base import Stage
from stages.stage3.data import (
    CLINIC_STEPS, ENEMY_SPOTS, HALL_LOOK, HALL_START, HIDDEN_LETTERS, PATIENT_FILES, PC_WORD, SYMBOL_ROOMS, YARD_LOOK)
from stages.stage3.effects import Stage3Effects
from stages.stage3.maps import Stage3Maps


class Stage3(Stage):
    number = 3
    maps_class, effects_class = Stage3Maps, Stage3Effects

    def enemy_spots(self) -> list:
        return ENEMY_SPOTS

    def shadow_wanted(self) -> str:
        f = self.flags
        return "whisper" if self.map.area == "hall" and "password_ok" in f and "whisper_defeated" not in f else ""

    def update(self, dt: float) -> None:
        self.fx.update(dt)
        self.game.shadows.update(dt)

    def after_catch(self) -> None:
        self.game.shadows.after_catch()

    def place_sound(self, indoor: bool):
        return "clinic_amb" if indoor else None

    def enter(self) -> None:
        if self.session.first_time("stage3_intro"):
            self.director.start("arrive", 6.6, [(0, 1200, 340), (3.4, 1200, 340), (6.2, 0, None)],
                                lambda: self.say("The clinic. Every window was dark... until I looked at it.",
                                                 "The brass key has a medical symbol stamped on it. It must fit the door."))

    def quest(self) -> str:
        f = self.flags
        files = sum(k in f for k in ("pf_1", "pf_2", "pf_3"))
        marks = sum(k in f for k in HIDDEN_LETTERS)
        if "clinic_open" not in f:
            return "Open the clinic door."
        if files < 3:
            return f"Find the patient files ({files}/3)."
        if "tape" not in f:
            return "Find the tape in the surgery."
        if "recordings_heard" not in f:
            return "Play the tape in Dr. Hale's room."
        if "computer_on" not in f:
            return "Turn on the computer in Records."
        if "password_ok" not in f:
            if marks < 4:
                rooms = [room for k, room in SYMBOL_ROOMS.items() if k not in f]
                return f"Light the wall in {rooms[0]} (F) ({marks}/4)."
            return "Enter the password at the computer."
        if "whisper_seen" in f and "whisper_defeated" not in f:
            return "Hold the light on The Whisper."
        if "freq_paper" not in f:
            return "Take the paper from the printer."
        if "whisper_defeated" not in f:
            return "Hold the light on The Whisper."
        return "Leave by the back door (north-east)."

    def _still_missing(self) -> str:
        f = self.flags
        if sum(k in f for k in ("pf_1", "pf_2", "pf_3")) < 3:
            return "I haven't found all three patient files yet."
        if "recordings_heard" not in f:
            return "The scientists' recordings are still unheard."
        if "password_ok" not in f:
            return "The computer is still guarding its secret."
        if "freq_paper" not in f:
            return "I haven't taken the frequency paper yet."
        if "whisper_defeated" not in f:
            return "Something in this building is still whispering."
        return ""

    def on_clinic_door(self, obj: Interactable) -> None:
        f = self.flags
        if "clinic_open" in f:
            first = "clinic_entered" not in f
            f.add("clinic_entered")
            intro = (lambda: self.say("Cold air and old disinfectant. Six rooms, and not one sound.",
                                      "Whatever happened here, the files must still be somewhere.")) if first else None
            self.game.card.walk_to("hall", HALL_START, "clinic_interior.png", "THE CLINIC", "Reception", then=intro)
        elif "clinic_key" in f:
            self.director.start("clinic_door", 3.4, [(0, 0, None), (1.0, 1200, 500), (2.5, 1200, 500), (3.3, 0, None)],
                                self._door_opened, marks=[(1.0, lambda: self.play("door_metal", 0.9))])
        else:
            self.say("The clinic door is locked tight.",
                     "A medical symbol is stamped above the lock. I need the key from the old house.")

    def on_front_door(self, obj: Interactable) -> None:
        self.play("door_metal", 0.7)
        self.stages.go_area("exterior", CLINIC_STEPS)

    def on_tape(self, obj: Interactable) -> None:
        f = self.flags
        f.add("tape")
        obj.active = False
        self.session.add_item("Scientists' Tape", "A labelled tape: 'Dr. Hale - private logs'.")
        self.session.refresh_quest()
        self.say("A cassette tape, labelled 'Dr. Hale - private logs'.",
                 "There must be a recorder somewhere in this clinic.")

    def on_recorder(self, obj: Interactable) -> None:
        f = self.flags
        if "tape" not in f:
            self.say("An old tape recorder. The deck is empty.",
                     "There must be a cassette somewhere in this clinic.")
        elif "recordings_heard" in f:
            self.say("The tape has run out. Dr. Hale's voice is still in my head.")
        else:
            f.add("recordings_heard")
            self.session.refresh_quest()
            self.save()
            self.play("rec1", 0.9)
            self.say(("Recording", "Dr. Hale, log four. The Veil is not a place. It is a memory the whole village agreed to forget."),
                     ("Recording", "The machine in the records room asks for one word. Four letters. Read the marks that only the lantern can show."),
                     then=lambda: (self.play("rec2", 0.9), self.say(
                         ("Recording", "Log nine. It copies us. It repeats what we say, and says it wrong. If you hear a voice you know, do not follow it."),
                         ("Recording", "Light holds it back. Keep the lantern on it long enough, and it breaks."))))

    def on_computer(self, obj: Interactable) -> None:
        f = self.flags
        if "password_ok" in f:
            self.say("The screen glows: ACCESS GRANTED.",
                     "The printer next to it is still humming." if "freq_paper" not in f
                     else "Everything useful has already been copied.")
        elif "computer_on" in f:
            self._password()
        elif sum(k in f for k in ("pf_1", "pf_2", "pf_3")) < 3:
            self.say("The monitor stays dark. A label under the drive reads: 'BOOT DISK - PATIENT FILES 1 TO 3'.",
                     "I need all three patient files first.")
        else:
            f.add("computer_on")
            self.play("beep", 0.8)
            self.session.refresh_quest()
            self.save()
            self.say(("Computer", "BOOTING... CLINIC RECORDS v2.1"),
                     ("Computer", "PATIENT FILES 1-3 ACCEPTED. PASSWORD REQUIRED."),
                     then=self._password)

    def on_freq_paper(self, obj: Interactable) -> None:
        f = self.flags
        f.add("freq_paper")
        obj.active = False
        self.session.add_item("Frequency Paper", "SIGNAL TOWER - 09.97 MHz.")
        self.session.refresh_quest()
        self.say(("Note", "SIGNAL TOWER - 09.97 MHz."),
                 ("Note", "Tune the old radio. The sealed door will answer."))

    def on_back_door(self, obj: Interactable) -> None:
        missing = self._still_missing()
        if missing:
            self.say("A red lamp burns above the back door. It is sealed.", missing)
        else:
            self.director.start("back_door", 2.2, [(0, 0, None), (2.2, 0, None)], self.game.stage_end.complete,
                                marks=[(0.3, lambda: self.play("door_metal", 0.9))])

    def on_other(self, obj: Interactable) -> None:
        action, f = obj.action, self.flags
        if action in YARD_LOOK or action in HALL_LOOK:
            self.say(*(YARD_LOOK.get(action) or HALL_LOOK[action])[2])
        elif action in PATIENT_FILES:
            title, desc, lines = PATIENT_FILES[action]
            f.add(action)
            obj.active = False
            self.session.add_item(title, desc)
            self.session.refresh_quest()
            self.say(*lines)
        elif action in HIDDEN_LETTERS:
            letter, number = HIDDEN_LETTERS[action]
            f.add(action)
            obj.active = False
            self.session.add_item(f"Hidden Symbol {letter}", f"A glowing mark: '{letter}'. Number {number} is carved beneath it.")
            self.session.refresh_quest()
            found = sum(k in f for k in HIDDEN_LETTERS)
            if found == 4:
                self.say(f"The lantern reveals a mark: '{letter}'. A small number {number} is carved under it.",
                         "That's all four: 1, 2, 3, 4. Read in order, they spell a word.")
            else:
                self.say(f"The lantern reveals a glowing mark on the wall: '{letter}'.",
                         f"A small number {number} is carved beneath it. ({found}/4)")

    def _password(self) -> None:
        """The password can only be typed once all four letters have been found."""
        rooms = [room for k, room in SYMBOL_ROOMS.items() if k not in self.flags]
        if not rooms:
            marks = [f"{number}: {letter}" for letter, number in HIDDEN_LETTERS.values()]
            self.game.code_puzzle.open("CLINIC TERMINAL", "ENTER THE PASSWORD", PC_WORD,
                                       ["HINT: four marks, read in the order of their numbers.", "     ".join(marks)],
                                       self._computer_open, allowed="letters")
            return
        self.session.refresh_quest()
        self.say(("Computer", f"FOUR LETTERS REQUIRED. {4 - len(rooms)} OF 4 FOUND. KEYBOARD LOCKED."),
                 f"The letters are hidden on the walls. I still have to light the wall in: {', '.join(rooms)}.")

    def _computer_open(self) -> None:
        self.flags.add("password_ok")
        self.stages.reveal("freq_paper")
        self.session.refresh_quest()
        self.save()
        self.say(("Computer", "ACCESS GRANTED."),
                 ("Computer", "SUBJECT 001 - TRANSFERRED TO THE OLD MOSQUE BASEMENT."),
                 ("Computer", "SIGNAL TOWER FREQUENCY: 09.97 MHZ.  PRINTING..."),
                 ("Noah", "The printer is warming up. I should take that paper... and be careful. The air just got colder."))

    def _door_opened(self) -> None:
        self.flags.add("clinic_open")
        self.stages.rebuild()
        self.say("The brass key turns. The door screams open.", "Darkness waits inside.")
