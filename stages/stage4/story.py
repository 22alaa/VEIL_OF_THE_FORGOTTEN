"""Stage 4 - The Forgotten Mosque: courtyard, prayer hall with four side rooms, and the cellar of The Faceless."""
from __future__ import annotations

from core.models import Interactable
from stages.base import Stage
from stages.stage4.data import (
    BASEMENT_DOOR, CELLAR_START, ENEMY_SPOTS, FREQ_CODE, HALL4_START, LOOK4, MOSQUE_STEPS, ROMAN, SWITCH_ORDER,
    SYMBOL_INFO)
from stages.stage4.effects import Stage4Effects
from stages.stage4.maps import Stage4Maps


class Stage4(Stage):
    number = 4
    maps_class, effects_class = Stage4Maps, Stage4Effects

    def __init__(self, game) -> None:
        super().__init__(game)
        self.breakers: list = []                    # switches that are up, in the order Noah raised them
        self.plate_wait = [0.0, 0.0, 0.0]           # seconds until each floor plate is charged again

    def reset(self) -> None:
        super().reset()
        self.breakers, self.plate_wait = [], [0.0, 0.0, 0.0]

    def enemy_spots(self) -> list:
        return ENEMY_SPOTS

    def shadow_wanted(self) -> str:
        f = self.flags
        return "faceless" if self.map.area == "basement" and "switches_done" in f and "boss_defeated" not in f else ""

    def update(self, dt: float) -> None:
        self.plate_wait = [max(0.0, t - dt) for t in self.plate_wait]
        self.game.shadows.update(dt)

    def after_catch(self) -> None:
        self.game.shadows.after_catch()

    def place_sound(self, indoor: bool):
        return "mosque_amb"

    def enter(self) -> None:
        if self.session.first_time("stage4_intro"):
            self.director.start("arrive", 8.0, [(0, 1560, 300), (2.2, 1560, 300), (4.6, 1200, 880), (5.6, 1200, 880), (7.8, 0, None)],
                                lambda: self.say("An old mosque. After all this time, its lamps are still burning.",
                                                 "The door is sealed. A rusted speaker is bolted beside it."),
                                marks=[(0.4, lambda: self.play("bell", 0.6))])

    def quest(self) -> str:
        f = self.flags
        syms = sum(f"symbol_{i}" in f for i in (1, 2, 3))

        if "mosque_open" not in f:
            return "Tune the speaker beside the door."
        if "mosque_entered" not in f:
            return "Enter the mosque."
        if syms < 3:
            return f"Find the carved symbols ({syms}/3)."
        if "basement_open" not in f:
            return "Open the basement door (east room)."
        if "subject_read" not in f:
            return "Find the Subject 001 records."
        if "switches_done" not in f:
            return "Switch on the 3 breakers in order."
        if "boss_defeated" not in f:
            return "Lure it over the charged plates!"
        if "tower_key" not in f:
            return "Take the Signal Tower key."
        return "Follow the signal to the tower."

    def _speaker_tuned(self) -> None:
        self.flags.add("mosque_open")
        self.stages.relabel("mosque_door", "Enter The Mosque")
        self.session.refresh_quest()
        self.save()
        self.fx.mosque_opens()

    def symbols_placed(self) -> None:
        self.flags.add("basement_open")
        self.stages.relabel("basement_door", "Descend The Stairs")
        self.play("solved", 0.9)
        self.session.refresh_quest()
        self.save()
        self.fx.basement_opens()

    def on_mosque_door(self, obj: Interactable) -> None:
        f = self.flags
        if "mosque_open" in f:
            # Avoid a second explicit door sound during the transition.
            first = "mosque_entered" not in f
            f.add("mosque_entered")
            self.game.card.walk_to(
                "interior",
                HALL4_START,
                "mosque_interior.png",
                "THE MOSQUE",
                "The Prayer Hall",
                then=(
                    lambda: self.say(
                        "Dust and silence. The carpets have rotted, but the carved arches still stand.",
                        "Three carved symbols hold the basement shut. They must be in the side rooms."
                    )
                ) if first else None,
            )
            self.session.refresh_quest()
        elif "freq_paper" in f:
            self.game.code_puzzle.open("THE DOOR SPEAKER", "Tune the Signal Radio  -  MHz", FREQ_CODE,
                                       ["It waits for one frequency. You have read it before."], self._speaker_tuned,
                                       allowed="digits", green=False, dot=2, denied="Only static answers...")
        else:
            self.say(
                "A rusted speaker is bolted beside the door. Only static.",
                "It is waiting for a frequency. I don't have one yet."
            )

    def on_mosque_exit(self, obj: Interactable) -> None:
        # Avoid a second explicit sound on top of the shared door handler.
        self.stages.go_area("exterior", MOSQUE_STEPS)

    def on_old_book(self, obj: Interactable) -> None:
        f = self.flags
        f.add("book_read")
        self.session.add_item(
            "Old Book",
            "'The Book of the Hours'. It describes an order of three symbols."
        )
        self.say(
            ("Note", "THE BOOK OF THE HOURS"),
            ("Note", "First the lamp is lit in the dark. Beneath the lamp, the star awakens. When the star sleeps, the crescent rises."),
        )

    def on_hidden_drawing(self, obj: Interactable) -> None:
        f = self.flags
        f.add("drawing_found")
        self.say(
            "Faint drawings glow on the wall in the lantern light.",
            "A lamp, then a star, then a crescent. In that order."
        )

    def on_basement_door(self, obj: Interactable) -> None:
        f = self.flags
        have = sum(f"symbol_{i}" in f for i in (1, 2, 3))
        if "basement_open" in f:
            first = "basement_entered" not in f
            f.add("basement_entered")
            self.game.card.walk_to(
                "basement",
                CELLAR_START,
                "mosque_basement.png",
                "THE BASEMENT",
                "Beneath The Mosque",
                then=(lambda: self.say(
                    "Cold air rises from below. Wires hang from the ceiling like roots."
                )) if first else None,
            )
        elif have < 3:
            self.say(
                "Three hollows are carved into the door, shaped like old symbols.",
                f"I only have {have} of them. They must be in the side rooms."
            )
        else:
            self.game.symbol_puzzle.open()

    def on_subject_file(self, obj: Interactable) -> None:
        f = self.flags
        first = "subject_read" not in f
        f.add("subject_read")
        self.session.add_item(
            "Subject 001 Records",
            "A stained file. It describes the order of the breakers."
        )
        self.session.refresh_quest()
        if first:
            self.save()
        self.say(
            ("Subject 001", "Day one. I do not remember my name. They call me Subject 001."),
            ("Subject 001", "Day nine. The Veil takes the memory first, then the village, then the sky."),
            ("Subject 001", "Power sequence for the cellar: the middle breaker first, then the right one. The left breaker last."),
            ("Subject 001", "Something sleeps behind the lights. It has no face. Do not feed it."),
            ("Noah", "October 17, 2097... why do I know this date?"),
        )

    def on_switch(self, obj: Interactable) -> None:
        self._switch(obj)

    def on_tower_key(self, obj: Interactable) -> None:
        f = self.flags
        if "boss_defeated" not in f:
            self.say("The key is trapped beneath the creature's shadow. I need to defeat it first.")
            return

        f.add("tower_key")
        obj.active = False
        self.session.add_item("Signal Tower Key", "A heavy key stamped with a tower.")
        self.session.refresh_quest()
        self.say(
            ("Noah", "A heavy key stamped with a tower."),
            ("Noah", "The Signal Tower is the last place that still answers."),
            then=self.fx.leave,
        )

    def on_basement_exit(self, obj: Interactable) -> None:
        # Return upstairs without triggering a duplicate door sound.
        self.stages.go_area("interior", (BASEMENT_DOOR[0], BASEMENT_DOOR[1] + 36))

    def on_other(self, obj: Interactable) -> None:
        action, f = obj.action, self.flags
        if action in ("symbol_1", "symbol_2", "symbol_3"):
            number = int(action[-1])
            _, desc = SYMBOL_INFO[number]
            f.add(action)
            obj.active = False
            self.session.add_item(f"Old Symbol {ROMAN[number]}", f"A carved stone: {desc}.")
            self.session.refresh_quest()
            have = sum(f"symbol_{i}" in f for i in (1, 2, 3))
            self.say(f"A carved stone: {desc}. It looks very old. ({have}/3)")
        elif action in LOOK4[self.map.area]:
            self.say(*LOOK4[self.map.area][action][2])

    def _switch(self, obj) -> None:
        f = self.flags
        if "switches_done" in f:
            self.say("The breaker is locked in place. Power hums through the floor.")
            return
        if obj.ident in self.breakers:
            self.say("This breaker is already up.")
            return
        self.play("switch", 0.9)
        if obj.ident != SWITCH_ORDER[len(self.breakers)]:
            self.breakers = []
            self.notify("Wrong order! The breakers drop with a bang.", 3)
            return
        self.breakers.append(obj.ident)
        if len(self.breakers) < 3:
            self.notify(f"Breaker engaged ({len(self.breakers)}/3)", 2.5)
            return
        f.add("switches_done")
        self.session.refresh_quest()
        self.save()
        self.say("The last breaker locks. The lights flicker and the whole cellar begins to hum.",
                 "Three glowing plates in the floor are charged with power. If something follows me across them...",
                 then=self.fx.awaken)
