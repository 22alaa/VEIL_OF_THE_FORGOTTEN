"""The order of the story.  THE ONLY place that knows which stages exist and which chapter they belong to.

Chapter 1: stage1 -> stage2      Chapter 2: stage3 -> stage4      Chapter 3: stage6 -> stage7
There is no stage 5.  On screen every stage is shown by its place inside the chapter
("CHAPTER 03 . STAGE 01"), so the player never sees a gap in the numbers.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Chapter:
    number: int
    word: str
    name: str
    stages: tuple
    done_flag: str            # set when the last stage of the chapter is finished


CHAPTERS = {
    1: Chapter(1, "ONE", "The Forgotten Village", (1, 2), "level01_complete"),
    2: Chapter(2, "TWO", "The Silent Places", (3, 4), "level02_complete"),
    3: Chapter(3, "THREE", "The Signal", (6, 7), "level03_complete"),
}
STAGE_ORDER = tuple(s for c in CHAPTERS.values() for s in c.stages)

# the area in which every stage begins
START_AREAS = {1: "street", 2: "street", 3: "exterior", 4: "exterior", 6: "tower_out", 7: "core_outside"}

# picture behind the title card of every stage ('a|b' = first one that exists)
STAGE_CARDS = {1: "stage1_card.png|stage1_gate_closed.png", 2: "stage2_card.png|stage2_manor.png",
               3: "clinic_exterior.png", 4: "mosque_exterior.png",
               6: "stage6_complete.png", 7: "core_intro.png|stage7_descent.png"}


def valid_stage(number: int) -> int:
    """Turns any saved number into a stage that exists (old saves with 5 -> 6)."""
    return next((s for s in STAGE_ORDER if s >= number), STAGE_ORDER[-1])


def chapter_of(stage: int) -> Chapter:
    return next((c for c in CHAPTERS.values() if stage in c.stages), CHAPTERS[1])


def next_stage(stage: int):
    i = STAGE_ORDER.index(stage) + 1
    return STAGE_ORDER[i] if i < len(STAGE_ORDER) else None


def is_last_stage(stage: int) -> bool:
    return chapter_of(stage).stages[-1] == stage


def stage_label(stage: int) -> str:
    c = chapter_of(stage)
    return f"CHAPTER {c.number:02d}  \u00b7  STAGE {c.stages.index(stage) + 1:02d}"


# ---- replaying a chapter: what Noah already knows / carries when it starts --------------------
_CH1_FLAGS = """woke backpack_open lantern_obtained radio_obtained radio_heard s1_warning note_read footprints_found
gate_revealed stage01_complete stage2_intro street_note s2_radio house_key house_open house_entered painting_moved
paper_1 paper_2 paper_3 papers_complete s2_chair clock_solved secret_entered strange_key chest_open clinic_key
old_tape veil_paper recording_played watcher_seen stage02_complete""".split()
_CH2_FLAGS = """stage3_intro clinic_open clinic_entered pf_1 pf_2 pf_3 tape recordings_heard computer_on password_ok
sym_v sym_e sym_i sym_l freq_paper whisper_seen whisper_defeated stage03_complete stage4_intro mosque_open
mosque_entered symbol_1 symbol_2 symbol_3 basement_open basement_entered book_read drawing_found subject_read
switches_done boss_defeated tower_key stage04_complete""".split()
_CH2_ITEMS = ("Patient File", "Scientists' Tape", "Hidden Symbol", "Frequency Paper", "Old Symbol", "Old Book",
              "Subject 001 Records", "Signal Tower Key")
_CH3_ITEMS = ("Access Card", "Capacitor", "Coil", "Crystal", "Spare Fuse", "Admission Log", "Consent Form",
              "Incident Report", "Reset Order")
_KEEP = {c.done_flag for c in CHAPTERS.values()} | {"game_complete"}      # chapters stay unlocked


def chapter_start_state(number: int, flags: set, items: dict) -> tuple[set, dict]:
    """Flags and inventory as they were when chapter `number` began."""
    known = set(_KEEP) | (set(_CH1_FLAGS) if number > 1 else set()) | (set(_CH2_FLAGS) if number > 2 else set())
    drop = _CH3_ITEMS + (_CH2_ITEMS if number < 3 else ())
    if number == 1:
        return flags & known, {}
    return flags & known, {n: i for n, i in items.items() if not n.startswith(drop)}
