"""Main game controller, state machine, global achievement/daily helper, and delta-time loop."""

from typing import Any, Dict, List, Optional
import pygame

from adaptive.challenge_engine import AdaptiveChallengeEngine
from adaptive.tracker import SessionTracker
from core.asset_manager import AssetManager
from core.constants import (
    APP_TITLE,
    FPS,
    STATE_ACHIEVEMENTS,
    STATE_ADAPTATION_HISTORY,
    STATE_ANALYTICS,
    STATE_DASHBOARD,
    STATE_DUAL_TASK,
    STATE_FOCUS_RUSH,
    STATE_INSTRUCTIONS,
    STATE_LOGIC_LAB,
    STATE_MEMORY_MATRIX,
    STATE_PROFILE,
    STATE_RESULTS,
    STATE_SETTINGS,
    STATE_SPLASH,
    TRANSITION_DURATION,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from core.settings import SettingsManager
from core.sound import SoundManager
from database.db_manager import DatabaseManager
from games.dual_task import DualTaskScreen
from games.focus_rush import FocusRushScreen
from games.logic_lab import LogicLabScreen
from games.memory_matrix import MemoryMatrixScreen
from ui.components import ToastManager
from ui.screens import BaseScreen
from ui.screens.achievements_screen import AchievementsScreen
from ui.screens.adaptation_history import AdaptationHistoryScreen
from ui.screens.analytics_screen import AnalyticsScreen
from ui.screens.dashboard import DashboardScreen
from ui.screens.instructions import InstructionsScreen
from ui.screens.profile import ProfileScreen
from ui.screens.results_screen import ResultsScreen
from ui.screens.settings_screen import SettingsScreen
from ui.screens.splash import SplashScreen


class GameApp:
    """Top-level application managing the 60 FPS loop, screens, and shared services."""

    def __init__(self) -> None:
        pygame.init()
        pygame.font.init()

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(APP_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.settings = SettingsManager()
        self.assets = AssetManager(self.settings)
        self.sound = SoundManager(self.settings)
        self.db = DatabaseManager()
        self.toast = ToastManager()

        self.adaptive_tracker = SessionTracker()
        self.adaptive_engine = AdaptiveChallengeEngine()

        self.current_player: Optional[Dict[str, Any]] = None
        self.last_results: Dict[str, Any] = {}
        self.active_daily_challenge: Optional[Dict[str, Any]] = None

        self._fade_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
        self._fade_surface.fill((0, 0, 0))

        self._transition_active = False
        self._transition_timer = 0.0
        self._transition_half = TRANSITION_DURATION / 2.0
        self._transition_switched = False
        self._pending_state: Optional[str] = None

        self.screens: Dict[str, BaseScreen] = {
            STATE_SPLASH: SplashScreen(self),
            STATE_PROFILE: ProfileScreen(self),
            STATE_DASHBOARD: DashboardScreen(self),
            STATE_SETTINGS: SettingsScreen(self),
            STATE_INSTRUCTIONS: InstructionsScreen(self),
            STATE_MEMORY_MATRIX: MemoryMatrixScreen(self),
            STATE_LOGIC_LAB: LogicLabScreen(self),
            STATE_FOCUS_RUSH: FocusRushScreen(self),
            STATE_DUAL_TASK: DualTaskScreen(self),
            STATE_RESULTS: ResultsScreen(self),
            STATE_ADAPTATION_HISTORY: AdaptationHistoryScreen(self),
            STATE_ANALYTICS: AnalyticsScreen(self),
            STATE_ACHIEVEMENTS: AchievementsScreen(self),
        }

        self.current_state = STATE_SPLASH
        self.active_screen: BaseScreen = self.screens[STATE_SPLASH]
        self.active_screen.on_enter()

    def process_post_session_progression(
        self,
        player_id: int,
        game_type: str,
        format_key: str,
        best_streak: int,
    ) -> List[str]:
        """Awards Daily Challenge bonus XP if matched and unlocks any new DB achievements with toasts."""
        unlocked: List[str] = []
        if best_streak >= 5 and self.db.unlock_achievement(player_id, "5x Hot Streak"):
            unlocked.append("5x Hot Streak")

        dc = self.active_daily_challenge
        if dc is not None and dc.get("format_key") == format_key:
            already = self.db.has_completed_daily_challenge(
                player_id, dc["date_str"], dc["id"]
            )
            if not already:
                updated = self.db.add_player_xp(player_id, int(dc.get("bonus_xp", 120)))
                if updated:
                    self.current_player = updated
                self.toast.show(
                    f"Daily Challenge Complete! +{dc.get('bonus_xp', 120)} Bonus XP",
                    kind="success",
                )
            self.active_daily_challenge = None

        unlocked.extend(self.db.evaluate_and_unlock_achievements(player_id))
        if unlocked:
            self.toast.show(
                f"Achievement Unlocked: {unlocked[0]}!", kind="success"
            )
        return unlocked

    def change_screen(self, target_state: str) -> None:
        if target_state not in self.screens:
            return
        if not self.settings.get("animations", True):
            self._switch_now(target_state)
            return
        if self._transition_active:
            self._pending_state = target_state
            return
        self._transition_active = True
        self._transition_timer = 0.0
        self._transition_switched = False
        self._pending_state = target_state

    def _switch_now(self, target_state: str) -> None:
        if self.active_screen:
            self.active_screen.on_exit()
        self.current_state = target_state
        self.active_screen = self.screens[target_state]
        self.active_screen.on_enter()

    def quit(self) -> None:
        self.running = False

    def _update_transition(self, dt: float) -> None:
        if not self._transition_active:
            return
        self._transition_timer += dt
        if (
            not self._transition_switched
            and self._transition_timer >= self._transition_half
        ):
            self._transition_switched = True
            if self._pending_state:
                self._switch_now(self._pending_state)
        if self._transition_timer >= TRANSITION_DURATION:
            self._transition_active = False
            self._transition_timer = 0.0
            self._pending_state = None

    def run(self) -> None:
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                if not self._transition_active:
                    self.active_screen.handle_event(event)

            self._update_transition(dt)
            self.active_screen.update(dt)
            self.toast.update(dt)

            bg = self.assets.get_background(bool(self.settings.get("high_contrast")))
            self.screen.blit(bg, (0, 0))
            self.active_screen.draw(self.screen)
            self.toast.draw(self.screen, self.assets, self.settings)

            if self._transition_active:
                if self._transition_timer <= self._transition_half:
                    alpha = int(
                        255 * (self._transition_timer / max(0.001, self._transition_half))
                    )
                else:
                    rem = TRANSITION_DURATION - self._transition_timer
                    alpha = int(255 * max(0.0, rem / max(0.001, self._transition_half)))
                self._fade_surface.set_alpha(max(0, min(255, alpha)))
                self.screen.blit(self._fade_surface, (0, 0))

            pygame.display.flip()

        self.db.close()
        pygame.quit()