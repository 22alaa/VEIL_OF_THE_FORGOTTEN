"""Everything that can be heard: music, effects, loops and the sound of the places."""
from __future__ import annotations

import pygame

from core.component import Component
from core.sounds import AMBIENCE_VOLUME, BOSS_MUSIC_VOLUME, MUSIC_NAMES, MUSIC_VOLUME, SOUND_EXTS
from core.utils import clamp

HUMS = ("tower_ambient", "core_ambient")          # loops of chapter 3 (Stage.hum)


class AudioManager(Component):
    def __init__(self, game) -> None:
        super().__init__(game)
        self._volumes = {}  # sound -> (volume chosen by the game, kind), so a new setting can be applied at once
        self._music = 0.0
        self._steps_on = None  # the footstep loop that is playing
        self.raining = False
        self.wind_on = False
        self.whisper_on = False
        self.place_sound = None
        self.boss_music = False
        self._loops_on = set()

    def set_vol(self, snd, volume: float, kind: str) -> None:
        self._volumes[id(snd)] = (snd, volume, kind)
        snd.set_volume(clamp(volume * self.game.settings.values[kind] / 8, 0.0, 1.0))

    def music_volume(self, volume: float) -> None:
        self._music = volume
        pygame.mixer.music.set_volume(clamp(volume * self.game.settings.values["music"] / 8, 0.0, 1.0))

    def apply_volumes(self) -> None:
        for snd, volume, kind in list(self._volumes.values()):
            self.set_vol(snd, volume, kind)
        if pygame.mixer.get_init():
            self.music_volume(self._music)

    def play_music(self, name: str, volume: float) -> bool:
        """Music from a file, when that file exists."""
        return self._play_file(self.assets.find_any([name], SOUND_EXTS), volume)

    def _play_file(self, path, volume: float) -> bool:
        if not path or not pygame.mixer.get_init():
            return False
        try:
            pygame.mixer.music.load(str(path))
            self.music_volume(volume)
            pygame.mixer.music.play(-1)
            return True
        except pygame.error:
            return False

    def fade_music(self, milliseconds: int) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.fadeout(milliseconds)

    def start_music(self) -> None:
        """The music of the menu."""
        self._play_file(self.assets.find_any(MUSIC_NAMES, SOUND_EXTS), MUSIC_VOLUME)

    def play(self, name: str, volume: float = 1.0) -> None:
        snd = self.assets.sound(name)
        if snd:
            self.set_vol(snd, volume, "effects")
            snd.play()

    def set_loop(self, name: str, volume: float) -> None:
        """Starts / stops a looping sound and sets its volume (volume <= 0 stops it)."""
        snd = self.assets.sound(name)
        if not snd:
            return
        if volume <= 0:
            if name in self._loops_on:
                snd.stop()
                self._loops_on.discard(name)
            return
        self.set_vol(snd, volume, "ambience" if name.endswith("ambient") else "effects")
        if name not in self._loops_on:
            snd.play(-1)
            self._loops_on.add(name)

    def set_ambience(self) -> None:
        """Rain and wind are quieter inside the house."""
        indoor = bool(self.map and self.map.indoor)
        rain, wind = self.assets.sound("rain"), self.assets.sound("wind")
        if rain:
            self.set_vol(rain, 0.14 if indoor else 0.45, "ambience")
        if wind:
            self.set_vol(wind, 0.12 if indoor else 0.4, "ambience")
        stage = self.stages.current
        self.set_place_sound(stage.place_sound(indoor))
        for name in HUMS:
            self.set_loop(name, (0.4 if indoor else 0.12) if stage.hum == name else 0)

    def enter_place(self) -> None:
        """A stage begins: the music goes, the weather comes."""
        self.fade_music(1000)
        if self.map.indoor:
            self.stop_rain()
            self.stop_wind()
        else:
            self.start_rain()
            self.start_wind()
        self.set_ambience()

    def set_place_sound(self, name) -> None:
        if self.place_sound == name:
            return
        if self.place_sound:
            snd = self.assets.sound(self.place_sound)
            if snd:
                snd.stop()
        self.place_sound = name
        if name:
            snd = self.assets.sound(name)
            if snd:
                self.set_vol(snd, AMBIENCE_VOLUME, "ambience")
                snd.play(-1)

    def update_footsteps(self) -> None:
        """Footsteps loop while Noah walks: mud outside, wood in the old house, stone in the other buildings."""
        walking = self.screens.current == "world" and self.session.wake_timer <= 0 and self.player.moving and self.map is not None
        want = None
        if walking:
            want = "steps" if not self.map.indoor else self.stages.current.floor_sound
        if want == self._steps_on:
            return
        if self._steps_on:
            old = self.assets.sound(self._steps_on)
            if old:
                old.fadeout(150)
        self._steps_on = want
        snd = self.assets.sound(want) if want else None
        if snd:
            self.set_vol(snd, 0.5, "effects")
            snd.play(-1, fade_ms=120)

    def start_rain(self) -> None:
        if self.raining:
            return
        snd = self.assets.sound("rain")
        if snd:
            self.set_vol(snd, 0.45, "ambience")
            snd.play(-1)
            self.raining = True

    def stop_rain(self) -> None:
        snd = self.assets.sound("rain")
        if snd:
            snd.stop()
        self.raining = False

    def start_wind(self) -> None:
        if self.wind_on:
            return
        snd = self.assets.sound("wind")
        if snd:
            self.set_vol(snd, 0.4, "ambience")
            snd.play(-1)
            self.wind_on = True

    def stop_wind(self) -> None:
        snd = self.assets.sound("wind")
        if snd:
            snd.stop()
        self.wind_on = False

    def start_whisper(self) -> None:
        if self.whisper_on:
            return
        snd = self.assets.sound("whisper")
        if snd:
            self.set_vol(snd, 0.1, "effects")
            snd.play(-1)
            self.whisper_on = True

    def stop_whisper(self) -> None:
        snd = self.assets.sound("whisper")
        if snd:
            snd.stop()
        self.whisper_on = False

    def update_whisper(self, dist: float) -> None:
        if self.whisper_on:
            snd = self.assets.sound("whisper")
            if snd:
                self.set_vol(snd, clamp(1.0 - dist / 700.0, 0.05, 0.9), "effects")

    def start_boss_music(self) -> None:
        self.boss_music = self.play_music("boss_music", BOSS_MUSIC_VOLUME) or self.boss_music

    def start_faceless_sound(self) -> None:
        snd = self.assets.sound("faceless_wh")
        if snd:
            self.set_vol(snd, 0.2, "effects")
            snd.play(-1)

    def update_faceless_sound(self, dist: float) -> None:
        snd = self.assets.sound("faceless_wh")
        if snd:
            self.set_vol(snd, clamp(1.0 - dist / 800.0, 0.05, 0.9), "effects")

    def stop_enemy_audio(self) -> None:
        snd = self.assets.sound("faceless_wh")
        if snd:
            snd.stop()
        if self.boss_music:
            self.fade_music(1200)
            self.boss_music = False

    def stop_place_audio(self) -> None:
        """Enemy sounds, boss music and the location ambience."""
        self.stop_enemy_audio()
        self.set_place_sound(None)
        for name in (*HUMS, "watcher_chase"):
            self.set_loop(name, 0)
