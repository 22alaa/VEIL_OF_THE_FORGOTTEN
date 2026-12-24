"""The end of a stage and of a chapter: Noah walks out, the result page comes, the next stage begins."""
from __future__ import annotations

from core.levels import chapter_of, is_last_stage, next_stage
from screens.base import Screen

# the direction in which Noah leaves the stage (the other stages end with a scene of their own)
WALK_OUT = {1: (0, -1), 2: (0, -1), 3: (0, -1)}
END_PICTURES = {1: "stage1_gate_open.png", 2: "stage2_gate_open.png", 3: "stage3_back_door.png", 4: "stage4_minaret.png",
                6: "stage6_complete.png", 7: "stage7_heart.png"}          # used until stageN_end.png exists
END_LINES = {1: "The gate closed behind him. Nobody had touched it.",
             2: "The house let him go. It already had what it wanted.",
             3: "The voice was gone. It had been his own.",
             4: "It had no face, because nobody remembered it.",
             6: "The signal was never a call for help. It was a way home.",
             7: "He opened the door he had kept closed."}


class StageEnd(Screen):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.outro = None

    def complete(self) -> None:
        """Every stage ends here: save, then fade into the next one (or back to the chapter page)."""
        n, following = self.session.stage_number, next_stage(self.session.stage_number)
        chapter = chapter_of(n)
        self.flags.add(f"stage{n:02d}_complete")
        if is_last_stage(n):
            self.flags.add(chapter.done_flag)
        self.hunter.leave()
        if following is not None:
            self.session.stage_number = following        # "Continue" already starts at the next stage
        self.save()
        self.session.stage_number = n
        if n in WALK_OUT and self.screens.current in ("world", "dialogue"):
            self.outro = {"t": 0.0, "dir": WALK_OUT[n]}
            self.screens.show("outro")
        else:
            self.screens.transition(self._stage_result)

    def _stage_result(self) -> None:
        """The result page, then the next stage (or the chapter page)."""
        n, following = self.session.stage_number, next_stage(self.session.stage_number)
        self.outro = None
        self.stages.quiet()
        if following is None:
            then = self.stages[7].morning
        elif is_last_stage(n):
            def then() -> None:                             # back to the chapters: the next door opens
                self.session.stage_number = following
                self.game.chapter_select.open(unlock=True)
        else:
            def then() -> None:
                self.stages.begin(following)
        self.game.results.open(self.assets.first(f"stage{n}_end.png", END_PICTURES[n]), END_LINES[n], then)

    def update(self, dt: float) -> None:
        """Noah walks out by himself while the picture closes like a film."""
        o, p = self.outro, self.player
        if not o:
            return
        o["t"] += dt
        dx, dy = o["dir"]
        p.facing = "right" if dx > 0 else "left" if dx < 0 else "up" if dy < 0 else "down"
        p.moving = True
        p.anim = (p.anim + dt / 0.85) % 1.0
        p.x += dx * 85 * dt
        p.y += dy * 85 * dt
        self.camera.bars = min(1.0, self.camera.bars + dt * 1.6)
        if o["t"] > 1.1:
            self.screens.transition(self._stage_result)

    def draw(self, dt: float) -> None:
        self.world.draw(dt)
