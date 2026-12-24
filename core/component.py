"""The base class of every part of the game: it knows the game and gives short names to what all parts share."""
from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from core.game import Game


class Component:
    def __init__(self, game: Game) -> None:
        self.game = game

    # ------------------------------------------------------------ what everybody needs
    @property
    def screen(self) -> pygame.Surface:
        return self.game.screen

    @property
    def assets(self):
        return self.game.assets

    @property
    def ui(self):
        return self.game.ui

    @property
    def hud(self):
        return self.game.hud

    @property
    def audio(self):
        return self.game.audio

    @property
    def screens(self):
        return self.game.screens

    @property
    def stages(self):
        return self.game.stages

    @property
    def camera(self):
        return self.game.camera

    @property
    def director(self):
        return self.game.director

    @property
    def weather(self):
        return self.game.weather

    @property
    def lights(self):
        return self.game.lights

    @property
    def nav(self):
        return self.game.nav

    @property
    def world(self):
        return self.game.world

    @property
    def hunter(self):
        return self.game.hunter

    # ------------------------------------------------------------ the adventure so far
    @property
    def session(self):
        return self.game.session

    @property
    def player(self):
        return self.game.session.player

    @property
    def flags(self) -> set:
        return self.game.session.flags

    @property
    def map(self):
        """The map Noah is standing on."""
        return self.game.session.map

    # ------------------------------------------------------------ what everybody does
    def say(self, *lines, then=None) -> None:
        self.game.dialogue.say(*lines, then=then)

    def notify(self, message: str, seconds: float = 3.0) -> None:
        self.game.hud.notify(message, seconds)

    def play(self, name: str, volume: float = 1.0) -> None:
        self.game.audio.play(name, volume)

    def save(self) -> bool:
        return self.game.saves.save()
