"""The base classes of a stage: its story, its maps and its effects.  Every stage overrides only what it needs."""
from __future__ import annotations

import math

import pygame

from core.component import Component
from core.config import DARK_ALPHA
from core.models import Interactable, StageMap
from core.utils import clamp
from stages.props import FOOTPRINT, make_border

R = pygame.Rect


class Stage(Component):
    """The story of one stage: what Noah has to do and what happens when he touches something."""
    number = 0
    maps_class: type = None
    effects_class: type = None
    facing = "up"                    # where Noah looks when the stage begins
    picture = ""                     # full-screen picture behind the dialogue
    floor_sound = "steps_stone"      # his steps inside a building
    hum = ""                         # loop that plays everywhere in this stage
    # what follows Noah in this stage
    hunter_kind = "watcher"
    hunter_height = 120
    hunter_eyes = 40
    light_slows_hunter = False

    def __init__(self, game) -> None:
        super().__init__(game)
        self.maps = self.maps_class(self)
        self.fx = self.effects_class(self)

    # ------------------------------------------------------------ the story
    def prepare(self) -> None:
        """Before the first map is built."""

    def started(self) -> None:
        """The map is ready, the title card comes next."""

    def enter(self) -> None:
        """The title card has closed."""

    def quest(self) -> str:
        raise NotImplementedError

    def interact(self, obj: Interactable) -> None:
        """Noah touches something: the method on_<action> of the stage answers, or on_other."""
        getattr(self, f"on_{obj.action}", self.on_other)(obj)

    def on_other(self, obj: Interactable) -> None:
        """Everything without a method of its own."""

    def use_radio(self) -> None:
        """The R key."""

    def reset(self) -> None:
        """Forgets everything that is not in the save file."""
        self.picture = ""
        self.fx.reset()

    # ------------------------------------------------------------ every frame
    def update(self, dt: float) -> None:
        self.fx.update(dt)

    def update_always(self, dt: float) -> None:
        """Also while a camera scene plays."""

    # ------------------------------------------------------------ enemies and sound
    def enemy_spots(self) -> list:
        """Where an enemy may appear on this map."""
        return []

    def shadow_wanted(self) -> str:
        """The enemy that should be on this map right now ("" = none)."""
        return ""

    def after_catch(self) -> None:
        """Noah wakes up again; runs while the screen is black."""
        self.hunter.after_catch()

    def place_sound(self, indoor: bool):
        """The sound of this place, or None."""
        return None


class StagePart(Component):
    def __init__(self, stage: Stage) -> None:
        super().__init__(stage.game)
        self.stage = stage


class StageEffects(StagePart):
    """Everything that moves in a stage.  (cam_x, cam_y) is the corner of the picture, t the time in seconds."""

    @property
    def holds_noah(self) -> bool:
        """Noah may not walk right now."""
        return False

    def camera_focus(self):
        """A point the camera looks at instead of Noah."""
        return None

    def reset(self) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def scene(self, kind: str, t: float) -> None:
        """Lights and doors during the camera scene `kind`; "" = the scene is over."""

    # ------------------------------------------------------------ light
    def darkness(self) -> int:
        """How dark it is (0-255)."""
        return DARK_ALPHA

    def dim_lights(self, lights: list) -> list:
        """The lights of the map, after the ones that fail have been dimmed."""
        return lights

    def room_art(self):
        """The picture of the whole room when own walls and floors replace the painted ones."""
        return None

    # ------------------------------------------------------------ drawing, from the ground to the glass of the camera
    def draw_floor(self, cam_x: int, cam_y: int, t: float) -> None:
        pass

    def things(self, cam_x: int, cam_y: int, t: float) -> list:
        """More things that stand on the map: (foot, order, draw)."""
        return []

    def draw_front(self, cam_x: int, cam_y: int) -> None:
        """Above Noah, before the darkness."""

    def draw_overlay(self, cam_x: int, cam_y: int, t: float) -> None:
        """After the darkness."""

    def draw_far(self, cam_x: int, cam_y: int) -> None:
        """Behind rain and fog."""

    def draw_air(self, cam_x: int, cam_y: int, t: float) -> None:
        """In front of rain and fog."""

    def draw_text(self) -> None:
        pass

    # ------------------------------------------------------------ hidden marks (lantern only)
    def marks_in_light(self, cam_x: int, cam_y: int, reach: float, least: float) -> list:
        """(object, middle on the screen, colour, strength) of every hidden mark the lantern reaches."""
        out = []
        for o in self.map.interactables if self.player.lantern_on else ():
            if o.active and o.needs_light:
                d = math.hypot(self.player.x - o.rect.centerx, self.player.y - o.rect.centery)
                if d <= reach:
                    a = clamp(1.0 - d / reach, least, 1.0)
                    out.append((o, o.rect.move(-cam_x, -cam_y).center, (int(120 + 100 * a), int(210 + 40 * a), 255), a))
        return out

    def draw_hidden_marks(self, cam_x: int, cam_y: int) -> None:
        for _, c, colour, a in self.marks_in_light(cam_x, cam_y, 180, 0.2):
            pygame.draw.circle(self.screen, colour, c, 20, 2)
            self.ui.text("?", c, self.ui.f_sub, colour, True, shadow=False, alpha=int(255 * a))


class MapBuilder(StagePart):
    """Builds the maps of a stage."""
    _foot_cache: dict = {}           # shared by all stages

    def build(self, area: str) -> StageMap:
        raise NotImplementedError

    def finish(self, st: StageMap, extra_walls) -> None:
        """Drops optional props whose picture is missing and builds the wall list.
        Every solid object without its own `hit` gets a collision box measured from its picture."""
        st.props = [p for p in st.props if not (p.optional and not self.assets.find(p.image))]
        for p in st.props:
            if p.solid and p.hit is None:
                p.hit = self.footprint(p.image, p.rect, p.rect.size, False)
        for o in st.interactables:
            if o.solid and o.draw and o.hit is None:
                o.hit = self.footprint(o.image, o.rect, o.size if o.size[0] else o.rect.size, True)
        st.walls = make_border(st.world_w, st.world_h) + list(extra_walls) + [p.hit for p in st.props if p.solid]
        for p in st.props:                                          # every street lamp really shines
            if p.image == "lamp_post.png":
                st.lights.append((p.rect.centerx, p.rect.y + 18, 120, (120, 84, 40)))

    def footprint(self, image: str, rect: pygame.Rect, size, centred: bool) -> pygame.Rect:
        """The part of a picture that touches the ground, in world pixels."""
        name = next((n.strip() for n in image.split("|") if self.assets.find(n.strip())), "")
        img = self.assets.sprite(name, tuple(size)) if name else None
        if not img:
            return rect.copy()
        key = (name, tuple(size))
        if key not in self._foot_cache:
            w, h = img.get_size()
            deep = max(12, int(h * FOOTPRINT.get(name.rsplit(".", 1)[0].lower(), 0.5)))
            parts = pygame.mask.from_surface(img.subsurface((0, h - deep, w, deep)), 90).get_bounding_rects()
            parts = [q for q in parts if q.w * q.h > 60] or [R(0, 0, w, deep)]
            box = parts[0].unionall(parts[1:])
            inset = min(6, box.w // 8)
            self._foot_cache[key] = (box.x + inset - w // 2, -deep, box.w - 2 * inset, deep - 3)
        dx, dy, w, h = self._foot_cache[key]
        base = rect.centery + img.get_height() // 2 if centred else rect.bottom
        return R(rect.centerx + dx, base + dy, w, h)
