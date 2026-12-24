"""Short camera scenes inside the world: Noah stands still, film bars close and the camera looks at something."""
from __future__ import annotations

from core.component import Component
from core.config import HEIGHT, WIDTH
from core.utils import clamp


def ease(k: float) -> float:
    k = clamp(k, 0.0, 1.0)
    return k * k * (3 - 2 * k)


class CutsceneDirector(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self.scene = None  # {"t", "dur", "path", "marks", "then", "kind"} while a scene plays

    def start(self, kind: str, dur: float, path: list, then=None, marks: tuple = ()) -> None:
        """path = [(time, x, y)]; y None = where Noah stands.  marks = [(time, function)], for sounds and changes."""
        points = []
        left, top, right, bottom = self.camera.view_edges()
        for t, x, y in path:
            if y is None:
                x, y = self.player.x, self.player.y
            points.append((t, clamp(x, left + WIDTH / 2, right - WIDTH / 2), clamp(y, top + HEIGHT / 2, bottom - HEIGHT / 2)))
        self.player.vel.update(0, 0)
        self.player.moving = False
        self.scene = {"t": 0.0, "dur": dur, "path": points, "then": then, "marks": list(marks), "kind": kind}

    def time_of(self, kind: str) -> float:
        """Seconds since the scene `kind` began, or -1 when it is not playing."""
        c = self.scene
        return c["t"] if c and c["kind"] == kind else -1.0

    def look(self) -> tuple:
        path, t = self.scene["path"], self.scene["t"]
        for (t0, x0, y0), (t1, x1, y1) in zip(path, path[1:]):
            if t < t1:
                k = ease((t - t0) / max(0.01, t1 - t0))
                return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        return path[-1][1:]

    def update(self, dt: float) -> None:
        c = self.scene
        c["t"] += dt
        self.camera.bars = min(1.0, max(self.camera.bars, clamp(c["t"] / 0.5, 0, 1)))
        while c["marks"] and c["t"] >= c["marks"][0][0]:
            c["marks"].pop(0)[1]()
        moves = self.stages.current.fx.scene                                # lights and doors of this stage
        moves(c["kind"], c["t"])
        if c["t"] >= c["dur"]:
            self.scene = None
            moves("", 0.0)
            if c["then"]:
                c["then"]()

    @property
    def locked(self) -> bool:
        """Noah stands still while a scene plays."""
        return self.scene is not None or self.stages.current.fx.holds_noah

    def focus(self):
        """The point the camera looks at instead of Noah (None = Noah)."""
        return self.look() if self.scene else self.stages.current.fx.camera_focus()
