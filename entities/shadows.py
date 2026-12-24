"""The enemies of chapter 2: the Whisper of the clinic (light burns it) and the Faceless of the cellar (electricity does)."""
from __future__ import annotations

import math
import random
from typing import Optional

import pygame

from core.component import Component
from core.config import (
    C, CATCH_DISTANCE, FACELESS_HITS, FACELESS_SPEED, FACELESS_STUN, HEIGHT, PLATE_RECHARGE, WHISPER_BANISH_RANGE,
    WHISPER_BANISH_TIME, WHISPER_BURN_SLOW, WHISPER_CHASE, WHISPER_CREEP, WHISPER_HITS, WHISPER_SIGHT_DARK,
    WHISPER_SIGHT_LIGHT, WIDTH)
from core.utils import clamp, complete_directions, make_color_glow
from entities.hunter import face
from entities.monsters import MIMIC_LINES


class Shadow(Component):
    """What both have in common: they appear slowly, hunt Noah and walk around walls."""
    kind = ""
    height = 120
    hits = 3                      # how often it must be hurt
    appear_time = 2.4
    eye_colour = (120, 40, 220)

    def __init__(self, game, x: float, y: float) -> None:
        super().__init__(game)
        self.x, self.y = float(x), float(y)
        self.state = "appear"     # appear -> hunt (-> stun / away)
        self.timer = 0.0
        self.facing = "down"
        self.anim = 0.0
        self.speed = 0.0
        self.hp = self.hits
        self.charge = 0.0         # Whisper: how long the lantern has burned it
        self.repath = 0.0         # path-finding (entities/navigation.py)
        self.way: Optional[tuple] = None

    @property
    def keeper(self) -> ShadowKeeper:
        return self.game.shadows

    # ------------------------------------------------------------ life
    def arrive(self) -> None:
        """Right after it has been created."""

    def hunt(self, dt: float) -> None:
        raise NotImplementedError

    def update(self, dt: float) -> None:
        if self.state == "appear":
            self.timer += dt
            self.anim = (self.anim + dt / 1.6) % 1.0
            if self.timer >= self.appear_time:
                self.state = "hunt"
        else:
            self.hunt(dt)

    def appear_again(self) -> None:
        self.x, self.y = self.keeper.spot(650)
        self.state, self.timer, self.speed, self.charge = "appear", 0.0, 0.0, 0.0

    def move(self, target_speed: float, dt: float, accel: float) -> float:
        """One step toward Noah; returns the distance before the step."""
        p = self.player
        dist = math.hypot(p.x - self.x, p.y - self.y)
        self.speed += clamp(target_speed - self.speed, -accel * dt, accel * dt)
        if dist > 1:
            face(self, *self.nav.step(self, p.x, p.y, self.speed, dt))
        self.anim = (self.anim + dt / (1.1 if self.speed > 8 else 1.6)) % 1.0
        return dist

    # ------------------------------------------------------------ drawing
    def image(self):
        art = self.keeper.art_for(self.kind)
        frames = (art["walk"].get(self.facing) if self.speed > 8 else None) or art["idle"] or art["walk"].get(self.facing)
        return frames[int(self.anim * len(frames)) % len(frames)] if frames else art["static"]

    def draw(self, cam_x: int, cam_y: int, t: float) -> None:
        img = self.image()
        if not img:
            return
        bob = int(round(5 * math.sin(t * 2.2)))
        fade = clamp(self.timer / 2.4, 0.0, 1.0) if self.state == "appear" else 1.0
        rect = img.get_rect(midbottom=(int(round(self.x - cam_x)), int(round(self.y - cam_y)) + img.get_height() // 2 + bob))
        self.ui.draw_shadow((rect.centerx, rect.bottom - 4), int(img.get_width() * 0.7), int(70 * fade))
        if fade < 1.0 or self.state == "stun":
            img = img.copy()
            img.set_alpha(int(255 * fade) if self.state == "appear" else 120 if int(t * 12) % 2 else 255)
        self.screen.blit(img, rect)

    def draw_overlay(self, cam_x: int, cam_y: int) -> None:
        """The light of its eyes, after the darkness."""
        if self.state != "appear" or self.timer > 1.0:
            glow = self.keeper.eye_glow(self.eye_colour)
            self.screen.blit(glow, glow.get_rect(center=(int(self.x - cam_x), int(self.y - cam_y - 18))), special_flags=pygame.BLEND_RGB_ADD)


class Whisper(Shadow):
    """It speaks with voices Noah knows.  Hold the lantern on it."""
    kind = "whisper"
    height = 120
    hits = WHISPER_HITS

    def arrive(self) -> None:
        self.play("wh1", 0.9)
        if "whisper_seen" not in self.flags:
            self.flags.add("whisper_seen")
            self.session.refresh_quest()
            self.say(("Whisper", "Noah...?"),
                     ("Noah", "That voice... it's mine."),
                     ("Noah", "It copies voices. Whatever it says, I can't trust it. The tape said light breaks it."))

    def hunt(self, dt: float) -> None:
        if self.state == "away":
            self.timer -= dt
            if self.timer <= 0:
                self.state, self.timer = "appear", 0.0
            return
        p = self.player
        dist = math.hypot(p.x - self.x, p.y - self.y)
        sight = WHISPER_SIGHT_LIGHT if p.lantern_on else WHISPER_SIGHT_DARK
        burning = p.lantern_on and dist < WHISPER_BANISH_RANGE
        speed = WHISPER_CHASE * WHISPER_BURN_SLOW if burning else WHISPER_CHASE if dist < sight else WHISPER_CREEP
        self.move(speed, dt, 420.0 if burning else 220.0)
        if burning:                                        # the light burns it
            self.charge = min(1.0, self.charge + dt / WHISPER_BANISH_TIME)
        else:
            self.charge = max(0.0, self.charge - dt * 0.9)
        if self.charge >= 1.0:
            self._burned()
            return
        self.keeper.whisper_lies(dt)
        if dist < CATCH_DISTANCE:
            self.game.caught.catch(self.kind)

    def _burned(self) -> None:
        self.hp -= 1
        self.charge = 0.0
        if self.hp <= 0:
            self.flags.add("whisper_defeated")
            self.keeper.remove()
            self.play("solved", 0.9)
            self.session.refresh_quest()
            self.save()
            self.say(("Whisper", "N...o...a...h..."),
                     ("Noah", "It's gone. All it ever had was my own voice."),
                     ("Noah", "Something unlocked at the end of the corridor."), then=self.stages[3].fx.exit_opens)
            return
        self.state, self.timer = "away", 6.0
        self.x, self.y = self.keeper.spot(700)
        self.speed = 0.0
        self.keeper.fake_voice = None
        self.notify(f"The Whisper recoils from the light ({self.hits - self.hp}/{self.hits})", 3)

    def draw_overlay(self, cam_x: int, cam_y: int) -> None:
        if self.state == "away":
            return
        super().draw_overlay(cam_x, cam_y)
        if self.state == "hunt" and self.charge > 0:       # how far the lantern has burned it
            bar = pygame.Rect(0, 0, 100, 7)
            bar.midbottom = (int(self.x - cam_x), int(self.y - cam_y) - self.height + 5)
            pygame.draw.rect(self.screen, (18, 14, 25), bar, border_radius=4)
            fill = bar.copy()
            fill.width = int(bar.width * clamp(self.charge, 0.0, 1.0))
            if fill.width > 0:
                pygame.draw.rect(self.screen, (130, 215, 255), fill, border_radius=4)
                if fill.width > 6:
                    pygame.draw.line(self.screen, (235, 250, 255), (fill.x + 3, fill.y + 2), (fill.right - 3, fill.y + 2), 1)
            pygame.draw.rect(self.screen, (190, 220, 245), bar, 1, border_radius=4)


class Faceless(Shadow):
    """It follows warmth and does not understand electricity.  Lure it over the charged plates."""
    kind = "faceless"
    height = 140
    hits = FACELESS_HITS
    appear_time = 2.5
    eye_colour = (210, 210, 235)

    def arrive(self) -> None:
        if self.stages[4].fx.first:                        # the first time it steps out of its cell
            self.stages[4].fx.first, self.x, self.y = False, 1166.0, 250.0
        self.audio.start_boss_music()
        self.audio.start_faceless_sound()
        self.notify("THE FACELESS AWAKENS", 3.5)

    def appear_again(self) -> None:
        super().appear_again()
        self.audio.start_faceless_sound()

    def hunt(self, dt: float) -> None:
        if self.state == "stun":
            self.timer -= dt
            self.speed = 0.0
            self.anim = (self.anim + dt / 0.5) % 1.0
            if self.timer <= 0:
                self.state = "hunt"
            return
        dist = self.move(FACELESS_SPEED, dt, 300.0)
        self.audio.update_faceless_sound(dist)
        wait = self.stages[4].plate_wait
        for i, plate in enumerate(self.map.plates):
            if wait[i] <= 0 and plate.collidepoint(self.x, self.y):
                wait[i] = PLATE_RECHARGE
                self._shocked()
                return
        if dist < CATCH_DISTANCE + 4:
            self.game.caught.catch(self.kind)

    def _shocked(self) -> None:
        self.hp -= 1
        self.state, self.timer = "stun", FACELESS_STUN
        self.play("zap", 1.0)
        if self.hp > 0:
            self.notify(f"The Faceless is shocked! ({self.hits - self.hp}/{self.hits})", 3)
            return
        self.flags.add("boss_defeated")
        self.stages[4].fx.burst(self.x, self.y)
        self.keeper.remove()
        self.stages.reveal("tower_key")
        self.play("solved", 1.0)
        self.play("monster_death", 0.9)
        self.session.refresh_quest()
        self.save()
        self.say(("Faceless", "..."),
                 ("Noah", "It's falling apart, thread by thread."),
                 ("Noah", "Something shines in the middle of the room."), then=self.stages[4].fx.key_shines)

    def draw_overlay(self, cam_x: int, cam_y: int) -> None:
        super().draw_overlay(cam_x, cam_y)
        bar = pygame.Rect(0, 0, 360, 14)                   # its health at the lower edge
        bar.midtop = (WIDTH // 2, HEIGHT - 40)
        self.ui.spaced_text("THE FACELESS", (WIDTH // 2, HEIGHT - 54), self.ui.f_hud_label, C.TEXT, 3, align="center")
        pygame.draw.rect(self.screen, (24, 22, 30), bar, border_radius=7)
        fill = bar.copy()
        fill.width = int(bar.width * max(0, self.hp) / self.hits)
        if fill.width > 0:
            pygame.draw.rect(self.screen, (200, 80, 90), fill, border_radius=7)
        pygame.draw.rect(self.screen, (110, 96, 80), bar, 1, border_radius=7)


class ShadowKeeper(Component):
    """Creates the enemy that belongs to the map, keeps its pictures and the voices the Whisper imitates."""
    KINDS = {"whisper": Whisper, "faceless": Faceless}

    def __init__(self, game) -> None:
        super().__init__(game)
        self.enemy: Optional[Shadow] = None
        self.fake_voice: Optional[list] = None             # [who, words, seconds left]
        self.next_voice = 8.0
        self._art: dict = {}
        self._glows: dict = {}

    def reset(self) -> None:
        self.enemy, self.fake_voice, self.next_voice = None, None, 8.0

    def art_for(self, kind: str) -> dict:
        if kind not in self._art:
            a, h = self.assets, self.KINDS[kind].height
            walk = {d: a.strip_fixed(f"{kind}_walk_{d}", 16, h) for d in ("down", "up", "left", "right")}
            self._art[kind] = {"idle": a.strip_fixed(f"{kind}_idle", 16, h), "walk": complete_directions(walk, fill_vertical=True),
                               "static": a.sprite(f"{kind}.png", (int(h * 0.85), h))}
        return self._art[kind]

    def eye_glow(self, colour) -> pygame.Surface:
        if colour not in self._glows:
            self._glows[colour] = make_color_glow(70, colour)
        return self._glows[colour]

    def spot(self, target: float) -> tuple[int, int]:
        return self.nav.free_spot(self.stages.current.enemy_spots(), target)

    def remove(self) -> None:
        self.enemy = self.fake_voice = None
        self.audio.stop_enemy_audio()

    # ------------------------------------------------------------ every frame
    def update(self, dt: float) -> None:
        if self.fake_voice:
            self.fake_voice[2] -= dt
            if self.fake_voice[2] <= 0:
                self.fake_voice = None
        self._keep_wanted()
        if self.enemy:
            self.enemy.update(dt)

    def _keep_wanted(self) -> None:
        """The stage says which enemy belongs here right now."""
        want = self.stages.current.shadow_wanted()
        if self.enemy and self.enemy.kind != want:
            self.remove()
        if not want or self.enemy:
            return
        if want == "whisper" and "whisper_seen" not in self.flags and self.stages[3].fx.blackout():
            return                                         # first the lamps go out
        self.enemy = self.KINDS[want](self.game, *self.spot(450))
        self.next_voice = 6.0
        self.enemy.arrive()

    def whisper_lies(self, dt: float) -> None:
        """From time to time a voice Noah knows gives him bad advice."""
        self.next_voice -= dt
        if self.next_voice <= 0:
            self.next_voice = random.uniform(7.0, 12.0)
            who, text = random.choice(MIMIC_LINES)
            self.fake_voice = [who, text, 4.5]
            self.play(random.choice(("wh1", "wh2")), 0.7)

    def after_catch(self) -> None:
        """Runs while the screen is black after one of them took a heart."""
        self.game.noah.stand_at(self.map.player_start)
        self.camera.snap()
        if self.enemy:
            self.enemy.appear_again()
        self.screens.show("world")
        self.say("...That cold. I can't let it touch me. Keep moving.")

    # ------------------------------------------------------------ drawing
    def things(self, cam_x: int, cam_y: int, t: float) -> list:
        e = self.enemy
        return [(e.y + 24, 3, lambda: e.draw(cam_x, cam_y, t))] if e and e.state != "away" else []

    def draw_overlay(self, cam_x: int, cam_y: int) -> None:
        e = self.enemy
        if e:
            if e.state != "away":
                self.game.world.draw_danger(math.hypot(e.x - self.player.x, e.y - self.player.y))
            e.draw_overlay(cam_x, cam_y)
        if self.fake_voice:
            who, text, left = self.fake_voice
            self.ui.text(f"{who}:  {text}", (WIDTH // 2 + random.randint(-1, 1), 142), self.ui.f_italic, C.VOICE, True,
                         alpha=int(255 * clamp(left / 0.6, 0.0, 1.0)))
