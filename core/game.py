"""The Game: owns every part, runs the main loop and hands keys to the open page."""
from __future__ import annotations

import pygame

from core.assets import Assets
from core.audio import AudioManager
from core.config import FPS
from core.hud import HUD
from core.lights import LightFactory
from core.save import SaveManager
from core.screens import ScreenManager
from core.session import Session
from core.settings import Settings
from core.ui import UI
from core.window import open_window
from entities.hunter import Hunter
from entities.navigation import Navigator
from entities.noah import NoahController
from entities.shadows import ShadowKeeper
from puzzles.clock import ClockPuzzle
from puzzles.code import CodePuzzle
from puzzles.sequence import SequencePuzzle
from puzzles.symbols import SymbolPuzzle
from screens.backdrop import MenuBackdrop
from screens.base import CONFIRM
from screens.cards import ResultPage, TitleCard
from screens.caught import CaughtScene
from screens.chapter_select import ChapterSelect
from screens.dialogue import DialogueBox
from screens.ending import EndPage
from screens.game_over import GameOverPage
from screens.intro import ChapterIntro
from screens.inventory import InventoryPage
from screens.loading import LoadingScreen
from screens.menu import MainMenu
from screens.menu_pages import CreditsPage, InstructionsPage
from screens.pause import PauseMenu
from screens.settings import SettingsPage
from screens.stage_end import StageEnd
from screens.wake import WakeCinematic
from screens.world import WorldPage
from stages.manager import StageManager
from world.camera import Camera
from world.cutscene import CutsceneDirector
from world.renderer import WorldRenderer
from world.weather import Weather


class Game:
    def __init__(self) -> None:
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass
        self.running = True
        self.clock = pygame.time.Clock()
        self.assets = Assets()
        self.settings = Settings(self)
        self.screen = open_window(self.settings.values, self.assets)

        # what all parts use
        self.session = Session(self)
        self.saves = SaveManager(self)
        self.audio = AudioManager(self)
        self.ui = UI(self)
        self.hud = HUD(self)
        self.lights = LightFactory(self)
        self.screens = ScreenManager(self)

        # the world
        self.camera = Camera(self)
        self.director = CutsceneDirector(self)
        self.world = WorldRenderer(self)
        self.weather = Weather(self)
        self.nav = Navigator(self)
        self.noah = NoahController(self)
        self.hunter = Hunter(self)
        self.shadows = ShadowKeeper(self)
        self.stages = StageManager(self)

        # the pages
        self.backdrop = MenuBackdrop(self)
        self.loading = LoadingScreen(self)
        self.menu = MainMenu(self)
        self.settings_page = SettingsPage(self)
        self.chapter_select = ChapterSelect(self)
        self.intro = ChapterIntro(self)
        self.wake = WakeCinematic(self)
        self.card = TitleCard(self)
        self.dialogue = DialogueBox(self)
        self.pause = PauseMenu(self)
        self.inventory_page = InventoryPage(self)
        self.caught = CaughtScene(self)
        self.game_over = GameOverPage(self)
        self.stage_end = StageEnd(self)
        self.results = ResultPage(self)
        self.ending = EndPage(self)
        self.clock_puzzle = ClockPuzzle(self)
        self.code_puzzle = CodePuzzle(self)
        self.symbol_puzzle = SymbolPuzzle(self)
        self.sequence_puzzle = SequencePuzzle(self)
        self.puzzles = (self.clock_puzzle, self.code_puzzle, self.symbol_puzzle, self.sequence_puzzle)
        self.screens.pages = {
            "loading": self.loading, "menu": self.menu, "instructions": InstructionsPage(self), "credits": CreditsPage(self),
            "settings": self.settings_page, "chapter_select": self.chapter_select, "intro": self.intro, "wake": self.wake,
            "card": self.card, "world": WorldPage(self), "dialogue": self.dialogue, "pause": self.pause,
            "inventory": self.inventory_page, "caught": self.caught, "game_over": self.game_over,
            "outro": self.stage_end, "result": self.results, "ending": self.ending,
            "clock": self.clock_puzzle, "code": self.code_puzzle, "symbols": self.symbol_puzzle, "sequence": self.sequence_puzzle}
        self.saves.load()

    # ------------------------------------------------------------ one frame
    def update(self, dt: float) -> None:
        self.screens.time += dt
        self.hud.update(dt)
        for puzzle in self.puzzles:
            puzzle.cool_down(dt)
        self.screens.update_fade(dt)
        self.screens.page.update(dt)
        self.audio.update_footsteps()

    def draw(self, dt: float) -> None:
        self.screens.draw(dt)
        self.settings.apply_brightness()

    def handle_key(self, key: int, char: str) -> None:
        if key == pygame.K_F11:
            self.settings.toggle_fullscreen()
        elif self.screens.fade_phase != "out":
            self.screens.page.key(key, char, key in CONFIRM)

    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick_busy_loop(FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key, event.unicode)
            self.update(dt)
            self.draw(dt)
            pygame.display.flip()
        if self.session.map is not None and self.screens.current != "loading":
            self.saves.save()
        pygame.quit()
