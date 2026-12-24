"""Walls and path-finding, the same for Noah and for everything that hunts him."""
from __future__ import annotations

import math
from collections import deque
from typing import Optional

from core.component import Component
from core.models import feet_box

CELL = 24            # navigation grid cell
EDGE = 40            # same world margin as Noah
REPATH = 0.30        # seconds between path updates


class Navigator(Component):
    def blockers(self) -> list:
        """Everything Noah cannot walk through."""
        return self.map.walls + [o.hit or o.rect for o in self.map.interactables if o.active and o.solid]

    def body_free(self, x: float, y: float, blockers: Optional[list] = None) -> bool:
        st = self.map
        if x < EDGE or y < EDGE or x > st.world_w - EDGE or y > st.world_h - EDGE:
            return False
        blockers = self.blockers() if blockers is None else blockers
        return feet_box(x, y).collidelist(blockers) < 0

    def free_spot(self, spots: list, target: float) -> tuple[int, int]:
        """The spot whose distance to Noah is closest to `target`; blocked spots only when nothing else is left."""
        blockers, p = self.blockers(), self.player
        free = [s for s in spots if self.body_free(s[0], s[1], blockers)] or spots
        return min(free, key=lambda s: abs(math.hypot(s[0] - p.x, s[1] - p.y) - target))

    def move(self, e, dx: float, dy: float, blockers: Optional[list] = None) -> None:
        """Move `e` (has .x .y) one step, sliding along obstacles exactly like Noah does."""
        st = self.map
        blockers = self.blockers() if blockers is None else blockers
        nx = max(EDGE, min(st.world_w - EDGE, e.x + dx))
        if feet_box(nx, e.y).collidelist(blockers) < 0:
            e.x = nx
        ny = max(EDGE, min(st.world_h - EDGE, e.y + dy))
        if feet_box(e.x, ny).collidelist(blockers) < 0:
            e.y = ny

    def _grid(self, blockers: list):
        st = self.map
        sig = hash(tuple((r.x, r.y, r.w, r.h) for r in blockers))
        cached = getattr(st, "nav", None)
        if cached and cached[0] == sig:
            return cached[1]
        cols, rows = st.world_w // CELL + 1, st.world_h // CELL + 1
        free = [[self.body_free(cx * CELL + CELL / 2, cy * CELL + CELL / 2, blockers) for cx in range(cols)]
                for cy in range(rows)]
        grid = (cols, rows, free)
        st.nav = (sig, grid)
        return grid

    @staticmethod
    def _cell(x: float, y: float) -> tuple[int, int]:
        return int(x // CELL), int(y // CELL)

    @staticmethod
    def _nearest_free(grid, c: tuple[int, int], radius: int = 6):
        cols, rows, free = grid
        cx, cy = c
        cx, cy = max(0, min(cols - 1, cx)), max(0, min(rows - 1, cy))
        if free[cy][cx]:
            return cx, cy
        for r in range(1, radius + 1):
            best = None
            for yy in range(cy - r, cy + r + 1):
                for xx in range(cx - r, cx + r + 1):
                    if 0 <= xx < cols and 0 <= yy < rows and free[yy][xx] and max(abs(xx - cx), abs(yy - cy)) == r:
                        d = (xx - cx) ** 2 + (yy - cy) ** 2
                        if best is None or d < best[0]:
                            best = (d, xx, yy)
            if best:
                return best[1], best[2]
        return None

    def _line_clear(self, x0: float, y0: float, x1: float, y1: float, blockers: list) -> bool:
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist // 12))
        for i in range(1, steps + 1):
            k = i / steps
            if not self.body_free(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, blockers):
                return False
        return True

    def _find_path(self, grid, start, goal):
        cols, rows, free = grid
        if start == goal:
            return [start]
        prev = {start: None}
        queue = deque([start])
        while queue:
            cur = queue.popleft()
            if cur == goal:
                break
            cx, cy = cur
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                nx, ny = cx + dx, cy + dy
                if not (0 <= nx < cols and 0 <= ny < rows) or not free[ny][nx] or (nx, ny) in prev:
                    continue
                if dx and dy and not (free[cy][nx] and free[ny][cx]):     # no cutting corners
                    continue
                prev[(nx, ny)] = cur
                queue.append((nx, ny))
        if goal not in prev:
            return []
        path, cur = [], goal
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()
        return path

    def direction(self, e, tx: float, ty: float, dt: float) -> tuple[float, float]:
        """Unit vector in which `e` should walk to reach (tx, ty) without crossing obstacles."""
        blockers = self.blockers()
        if not self.body_free(e.x, e.y, blockers):             # spawned inside furniture: step out
            grid = self._grid(blockers)
            spot = self._nearest_free(grid, self._cell(e.x, e.y), 8)
            if spot:
                e.x, e.y = spot[0] * CELL + CELL / 2, spot[1] * CELL + CELL / 2
        e.repath -= dt
        way = e.way
        if e.repath <= 0 or way is None or math.hypot(way[0] - e.x, way[1] - e.y) < 14:
            e.repath = REPATH
            if self._line_clear(e.x, e.y, tx, ty, blockers):
                way = (tx, ty)
            else:
                grid = self._grid(blockers)
                start = self._nearest_free(grid, self._cell(e.x, e.y))
                goal = self._nearest_free(grid, self._cell(tx, ty))
                path = self._find_path(grid, start, goal) if start and goal else []
                way = (tx, ty)
                if len(path) > 1:
                    # walk to the farthest path cell we can see in a straight line
                    way = (path[1][0] * CELL + CELL / 2, path[1][1] * CELL + CELL / 2)
                    for cell in path[2:10]:
                        px, py = cell[0] * CELL + CELL / 2, cell[1] * CELL + CELL / 2
                        if self._line_clear(e.x, e.y, px, py, blockers):
                            way = (px, py)
                        else:
                            break
            e.way = way
        dx, dy = way[0] - e.x, way[1] - e.y
        d = math.hypot(dx, dy)
        return (dx / d, dy / d) if d > 1 else (0.0, 0.0)

    def step(self, e, tx: float, ty: float, speed: float, dt: float) -> tuple[float, float]:
        """Walk `e` toward (tx, ty) at `speed` obeying every wall; returns the direction it walked."""
        vx, vy = self.direction(e, tx, ty, dt)
        self.move(e, vx * speed * dt, vy * speed * dt)
        return vx, vy
