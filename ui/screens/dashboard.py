# """Main Dashboard hub with XP/levels, deterministic Daily Challenge, streak counter, and navigation."""

# import random
# from typing import Any, Dict, List
# import pygame

# from analytics.charts import get_daily_challenge_for_date
# from core.constants import (
#     APP_TITLE,
#     PLAY_MODE_ADAPTIVE,
#     PLAY_MODE_CHALLENGE,
#     PLAY_MODE_TRAINING,
#     SIDEBAR_WIDTH,
#     STATE_ACHIEVEMENTS,
#     STATE_ADAPTATION_HISTORY,
#     STATE_ANALYTICS,
#     STATE_DUAL_TASK,
#     STATE_FOCUS_RUSH,
#     STATE_INSTRUCTIONS,
#     STATE_LOGIC_LAB,
#     STATE_MEMORY_MATRIX,
#     STATE_PROFILE,
#     STATE_SETTINGS,
#     WINDOW_HEIGHT,
#     WINDOW_WIDTH,
# )
# from ui.components import Button, Card, Label, ProgressBar
# from ui.screens import BaseScreen
# from utils.scoring import level_progress


# class DashboardScreen(BaseScreen):
#     """Primary hub offering Adaptive/Training/Challenge modes, Daily Challenge, Dual-Task, and Analytics."""

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.summary: Dict[str, Any] = {}
#         self.history: List[Dict[str, Any]] = []
#         self.memory_best: int = 0
#         self.logic_best: int = 0
#         self.focus_best: int = 0
#         self.dual_best: int = 0
#         self.selected_play_mode: str = PLAY_MODE_TRAINING
#         self.daily_challenge: Dict[str, Any] = get_daily_challenge_for_date()
#         self.daily_completed: bool = False
#         self.rebuild_layout()

#     def on_enter(self) -> None:
#         if self.app.current_player is None:
#             self.app.change_screen(STATE_PROFILE)
#             return
#         pid = int(self.app.current_player["player_id"])
#         refreshed = self.app.db.get_player(pid)
#         if refreshed:
#             self.app.current_player = refreshed
#         self.summary = self.app.db.get_player_summary(pid)
#         self.history = self.app.db.get_history(pid, limit=4)
#         self.memory_best = self.app.db.get_best_score(pid, "Memory Matrix")
#         self.logic_best = self.app.db.get_best_score(pid, "Logic Lab")
#         self.focus_best = self.app.db.get_best_score(pid, "Focus Rush")
#         self.dual_best = self.app.db.get_best_score(pid, "Dual-Task")
#         self.daily_challenge = get_daily_challenge_for_date()
#         self.daily_completed = self.app.db.has_completed_daily_challenge(
#             pid, self.daily_challenge["date_str"], self.daily_challenge["id"]
#         )
#         self.rebuild_layout()

#     def _launch_adaptive_mode(self) -> None:
#         target_state = random.choice(
#             [STATE_MEMORY_MATRIX, STATE_LOGIC_LAB, STATE_FOCUS_RUSH]
#         )
#         screen = self.app.screens.get(target_state)
#         if screen and hasattr(screen, "configure_launch"):
#             screen.configure_launch(
#                 play_mode=PLAY_MODE_ADAPTIVE,
#                 pace_modifier="normal",
#                 auto_start=True,
#             )
#         self.app.change_screen(target_state)

#     def _launch_daily_challenge(self) -> None:
#         dc = self.daily_challenge
#         self.app.active_daily_challenge = dc
#         target_state = dc["game_state"]
#         screen = self.app.screens.get(target_state)
#         if screen is not None:
#             if target_state == STATE_DUAL_TASK and hasattr(screen, "configure_launch"):
#                 screen.configure_launch(mission_key=dc["format_key"], auto_start=True)
#             elif hasattr(screen, "configure_launch"):
#                 screen.configure_launch(
#                     play_mode=PLAY_MODE_CHALLENGE,
#                     fmt=dc["format_key"],
#                     pace_modifier="normal",
#                     auto_start=True,
#                 )
#         self.app.change_screen(target_state)

#     def _launch_module(self, target_state: str) -> None:
#         self.app.active_daily_challenge = None
#         screen = self.app.screens.get(target_state)
#         if screen and hasattr(screen, "configure_launch"):
#             screen.configure_launch(
#                 play_mode=self.selected_play_mode,
#                 pace_modifier="normal",
#                 auto_start=False,
#             )
#         self.app.change_screen(target_state)

#     def _set_play_mode(self, mode: str) -> None:
#         self.selected_play_mode = mode
#         self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         player = self.app.current_player or {
#             "username": "Player",
#             "player_level": 1,
#             "total_xp": 0,
#         }
#         total_xp = int(player.get("total_xp", 0))
#         prog = level_progress(total_xp)

#         # Sidebar
#         self.sidebar_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
#         self.brand_lbl = Label(
#             pygame.Rect(74, 26, 150, 32),
#             APP_TITLE,
#             role="md",
#             bold=True,
#         )
#         self.player_card = Card(pygame.Rect(16, 82, SIDEBAR_WIDTH - 32, 118), accent_key="cyan")
#         self.player_name_lbl = Label(
#             pygame.Rect(28, 94, SIDEBAR_WIDTH - 56, 28),
#             str(player.get("username", "Player")),
#             role="md",
#             bold=True,
#             color_key="cyan",
#         )
#         self.player_lvl_lbl = Label(
#             pygame.Rect(28, 126, SIDEBAR_WIDTH - 56, 22),
#             f"Level {prog['level']}  •  {prog['current_xp']}/{prog['needed_xp']} XP",
#             role="xs",
#             mono=True,
#             color_key="text_sec",
#         )
#         self.xp_bar = ProgressBar(
#             pygame.Rect(28, 158, SIDEBAR_WIDTH - 56, 14),
#             value=prog["current_xp"] / max(1, prog["needed_xp"]),
#             color_key="cyan",
#         )

#         nav_x = 16
#         nav_w = SIDEBAR_WIDTH - 32
#         self.nav_dash_btn = Button(
#             pygame.Rect(nav_x, 222, nav_w, 42),
#             "Dashboard",
#             on_click=lambda: None,
#             variant="primary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="sm",
#             align="left",
#         )
#         self.nav_analytics_btn = Button(
#             pygame.Rect(nav_x, 272, nav_w, 42),
#             "Analytics & Charts",
#             on_click=lambda: self.app.change_screen(STATE_ANALYTICS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#             align="left",
#         )
#         self.nav_ach_btn = Button(
#             pygame.Rect(nav_x, 322, nav_w, 42),
#             "Achievements",
#             on_click=lambda: self.app.change_screen(STATE_ACHIEVEMENTS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#             align="left",
#         )
#         self.nav_adap_hist_btn = Button(
#             pygame.Rect(nav_x, 372, nav_w, 42),
#             "Adaptation History",
#             on_click=lambda: self.app.change_screen(STATE_ADAPTATION_HISTORY),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="circle",
#             role="sm",
#             align="left",
#         )
#         self.nav_guide_btn = Button(
#             pygame.Rect(nav_x, 422, nav_w, 42),
#             "How It Works",
#             on_click=lambda: self.app.change_screen(STATE_INSTRUCTIONS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#             align="left",
#         )
#         self.nav_settings_btn = Button(
#             pygame.Rect(nav_x, 472, nav_w, 42),
#             "Settings",
#             on_click=lambda: self.app.change_screen(STATE_SETTINGS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#             align="left",
#         )
#         self.switch_profile_btn = Button(
#             pygame.Rect(nav_x, WINDOW_HEIGHT - 64, nav_w, 42),
#             "Switch Profile",
#             on_click=lambda: self.app.change_screen(STATE_PROFILE),
#             variant="ghost",
#             sound=self.app.sound,
#             icon_shape="circle",
#             role="sm",
#         )

#         # Main Content Area
#         main_x = SIDEBAR_WIDTH + 28
#         main_w = WINDOW_WIDTH - main_x - 28

#         self.header_lbl = Label(
#             pygame.Rect(main_x, 22, 540, 38),
#             f"Command Center — {player.get('username', 'Player')}",
#             role="xl",
#             bold=True,
#         )
#         self.dual_top_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 498, 22, 200, 44),
#             f"Dual-Task ({self.dual_best:,})",
#             on_click=lambda: self.app.change_screen(STATE_DUAL_TASK),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="sm",
#         )
#         self.adaptive_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 286, 22, 258, 44),
#             "Start Adaptive Mode",
#             on_click=self._launch_adaptive_mode,
#             variant="success",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="sm",
#         )

#         # Top 4 Metric Cards
#         stat_w = (main_w - 36) // 4
#         stats_data = [
#             ("TOTAL SCORE", f"{self.summary.get('total_score', 0):,}", "blue"),
#             ("AVG ACCURACY", f"{self.summary.get('avg_accuracy', 0.0):.1f}%", "cyan"),
#             ("DAILY STREAK", f"{self.summary.get('streak_days', 0)} Days", "success"),
#             ("SESSIONS", f"{self.summary.get('total_sessions', 0)}", "purple"),
#         ]
#         self.stat_cards: List[Card] = []
#         self.stat_labels: List[Label] = []
#         for idx, (cap, val, acc) in enumerate(stats_data):
#             sx = main_x + idx * (stat_w + 12)
#             self.stat_cards.append(Card(pygame.Rect(sx, 78, stat_w, 82), accent_key=acc))
#             self.stat_labels.append(
#                 Label(
#                     pygame.Rect(sx + 16, 88, stat_w - 32, 20),
#                     cap,
#                     role="xs",
#                     bold=True,
#                     color_key="text_sec",
#                 )
#             )
#             self.stat_labels.append(
#                 Label(
#                     pygame.Rect(sx + 16, 114, stat_w - 32, 34),
#                     val,
#                     role="lg",
#                     bold=True,
#                     mono=True,
#                     color_key=acc,
#                 )
#             )

#         # Mode Selector Bar
#         self.modules_lbl = Label(
#             pygame.Rect(main_x, 178, 360, 32),
#             "Modules & Session Mode:",
#             role="lg",
#             bold=True,
#         )
#         self.mode_train_btn = Button(
#             pygame.Rect(main_x + 370, 176, 195, 36),
#             "Training Mode",
#             on_click=lambda: self._set_play_mode(PLAY_MODE_TRAINING),
#             variant="primary" if self.selected_play_mode == PLAY_MODE_TRAINING else "secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="xs",
#         )
#         self.mode_chal_btn = Button(
#             pygame.Rect(main_x + 577, 176, 205, 36),
#             "Challenge Mode",
#             on_click=lambda: self._set_play_mode(PLAY_MODE_CHALLENGE),
#             variant="primary" if self.selected_play_mode == PLAY_MODE_CHALLENGE else "secondary",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="xs",
#         )
#         self.mode_adap_btn = Button(
#             pygame.Rect(main_x + 794, 176, 190, 36),
#             "Adaptive Mode",
#             on_click=lambda: self._set_play_mode(PLAY_MODE_ADAPTIVE),
#             variant="primary" if self.selected_play_mode == PLAY_MODE_ADAPTIVE else "secondary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="xs",
#         )

#         # 3 Playable Game Cards
#         card_w = (main_w - 24) // 3
#         games_spec = [
#             (
#                 "Memory Matrix",
#                 f"Best: {self.memory_best:,} pts  •  Formats: Position, Sequential, Distractor.",
#                 "cyan",
#                 "square",
#                 f"Play ({self.selected_play_mode.title()})",
#                 lambda: self._launch_module(STATE_MEMORY_MATRIX),
#             ),
#             (
#                 "Logic Lab",
#                 f"Best: {self.logic_best:,} pts  •  Formats: Sequence, Missing #, Symbolic.",
#                 "purple",
#                 "diamond",
#                 f"Play ({self.selected_play_mode.title()})",
#                 lambda: self._launch_module(STATE_LOGIC_LAB),
#             ),
#             (
#                 "Focus Rush",
#                 f"Best: {self.focus_best:,} pts  •  Formats: Target Scan, Filter, Rule Shift.",
#                 "blue",
#                 "triangle",
#                 f"Play ({self.selected_play_mode.title()})",
#                 lambda: self._launch_module(STATE_FOCUS_RUSH),
#             ),
#         ]
#         self.game_cards: List[Card] = []
#         self.game_labels: List[Label] = []
#         self.game_buttons: List[Button] = []

#         for idx, (g_title, g_desc, acc, shape, btn_lbl, action) in enumerate(games_spec):
#             gx = main_x + idx * (card_w + 12)
#             self.game_cards.append(Card(pygame.Rect(gx, 224, card_w, 226), accent_key=acc))
#             self.game_labels.append(
#                 Label(
#                     pygame.Rect(gx + 18, 242, card_w - 36, 30),
#                     g_title,
#                     role="lg",
#                     bold=True,
#                     color_key=acc,
#                 )
#             )
#             self.game_labels.append(
#                 Label(
#                     pygame.Rect(gx + 18, 280, card_w - 36, 86),
#                     g_desc,
#                     role="sm",
#                     color_key="text_sec",
#                     wrap=True,
#                 )
#             )
#             btn = Button(
#                 pygame.Rect(gx + 18, 386, card_w - 36, 44),
#                 btn_lbl,
#                 on_click=action,
#                 variant="primary",
#                 sound=self.app.sound,
#                 icon_shape=shape,
#                 role="sm",
#             )
#             self.game_buttons.append(btn)

#         # Bottom Row: Deterministic Daily Challenge (Left) + Recent Game History (Right)
#         bottom_y = 472
#         bottom_h = WINDOW_HEIGHT - bottom_y - 24
#         left_w = int(main_w * 0.46)
#         right_w = main_w - left_w - 14

#         dc = self.daily_challenge
#         self.daily_card = Card(
#             pygame.Rect(main_x, bottom_y, left_w, bottom_h),
#             accent_key="success" if self.daily_completed else "warning",
#         )
#         self.daily_title = Label(
#             pygame.Rect(main_x + 18, bottom_y + 16, left_w - 36, 28),
#             f"Daily Challenge ({dc['date_str']}) — {dc['title']}",
#             role="md",
#             bold=True,
#             color_key="success" if self.daily_completed else "warning",
#         )
#         self.daily_desc = Label(
#             pygame.Rect(main_x + 18, bottom_y + 50, left_w - 36, 84),
#             dc["desc"],
#             role="sm",
#             color_key="text_sec",
#             wrap=True,
#         )
#         self.daily_btn = Button(
#             pygame.Rect(main_x + 18, bottom_y + bottom_h - 56, 280, 42),
#             "Completed Today (+XP Claimed)"
#             if self.daily_completed
#             else f"Play Daily (+{dc['bonus_xp']} XP)",
#             on_click=self._launch_daily_challenge,
#             variant="secondary" if self.daily_completed else "success",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="sm",
#         )

#         rx = main_x + left_w + 14
#         self.activity_card = Card(
#             pygame.Rect(rx, bottom_y, right_w, bottom_h), accent_key="blue"
#         )
#         self.activity_title = Label(
#             pygame.Rect(rx + 18, bottom_y + 16, right_w - 36, 28),
#             "Recent Game History",
#             role="md",
#             bold=True,
#         )

#         self.activity_rows: List[Label] = []
#         if not self.history:
#             self.activity_rows.append(
#                 Label(
#                     pygame.Rect(rx + 18, bottom_y + 58, right_w - 36, 60),
#                     "No completed sessions yet. Complete any module to log performance metrics here.",
#                     role="sm",
#                     color_key="text_sec",
#                     wrap=True,
#                 )
#             )
#         else:
#             for idx, item in enumerate(self.history[:3]):
#                 ry = bottom_y + 54 + idx * 46
#                 clean_mode = str(item["game_mode"]).split("[DAILY:")[0].strip()
#                 line = (
#                     f"{item['game_type']} ({clean_mode})  •  "
#                     f"Score {item['score']:,}  •  {item['accuracy']:.0f}%"
#                 )
#                 self.activity_rows.append(
#                     Label(
#                         pygame.Rect(rx + 18, ry, right_w - 36, 36),
#                         line,
#                         role="sm",
#                         color_key="text_sec",
#                     )
#                 )

#         self.set_focus_list(
#             [
#                 self.dual_top_btn,
#                 self.adaptive_btn,
#                 self.mode_train_btn,
#                 self.mode_chal_btn,
#                 self.mode_adap_btn,
#                 *self.game_buttons,
#                 self.daily_btn,
#                 self.nav_analytics_btn,
#                 self.nav_ach_btn,
#                 self.nav_adap_hist_btn,
#                 self.nav_guide_btn,
#                 self.nav_settings_btn,
#                 self.switch_profile_btn,
#             ]
#         )

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.handle_focus_keys(event):
#             return
#         if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#             self.app.change_screen(STATE_PROFILE)
#             return

#         widgets = [
#             self.dual_top_btn,
#             self.adaptive_btn,
#             self.mode_train_btn,
#             self.mode_chal_btn,
#             self.mode_adap_btn,
#             *self.game_buttons,
#             self.daily_btn,
#             self.nav_dash_btn,
#             self.nav_analytics_btn,
#             self.nav_ach_btn,
#             self.nav_adap_hist_btn,
#             self.nav_guide_btn,
#             self.nav_settings_btn,
#             self.switch_profile_btn,
#         ]
#         for w in widgets:
#             if w.handle_event(event):
#                 return

#     def draw(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         pygame.draw.rect(surface, theme["secondary"], self.sidebar_rect)
#         pygame.draw.line(
#             surface,
#             theme["border"],
#             (SIDEBAR_WIDTH, 0),
#             (SIDEBAR_WIDTH, WINDOW_HEIGHT),
#             1,
#         )

#         logo = assets.get_logo(42)
#         surface.blit(logo, (20, 20))
#         self.brand_lbl.draw(surface, assets, settings)

#         self.player_card.draw(surface, assets, settings)
#         self.player_name_lbl.draw(surface, assets, settings)
#         self.player_lvl_lbl.draw(surface, assets, settings)
#         self.xp_bar.draw(surface, assets, settings)

#         self.nav_dash_btn.draw(surface, assets, settings)
#         self.nav_analytics_btn.draw(surface, assets, settings)
#         self.nav_ach_btn.draw(surface, assets, settings)
#         self.nav_adap_hist_btn.draw(surface, assets, settings)
#         self.nav_guide_btn.draw(surface, assets, settings)
#         self.nav_settings_btn.draw(surface, assets, settings)
#         self.switch_profile_btn.draw(surface, assets, settings)

#         self.header_lbl.draw(surface, assets, settings)
#         self.dual_top_btn.draw(surface, assets, settings)
#         self.adaptive_btn.draw(surface, assets, settings)

#         for card in self.stat_cards:
#             card.draw(surface, assets, settings)
#         for lbl in self.stat_labels:
#             lbl.draw(surface, assets, settings)

#         self.modules_lbl.draw(surface, assets, settings)
#         self.mode_train_btn.draw(surface, assets, settings)
#         self.mode_chal_btn.draw(surface, assets, settings)
#         self.mode_adap_btn.draw(surface, assets, settings)

#         for card in self.game_cards:
#             card.draw(surface, assets, settings)
#         for lbl in self.game_labels:
#             lbl.draw(surface, assets, settings)
#         for btn in self.game_buttons:
#             btn.draw(surface, assets, settings)

#         self.daily_card.draw(surface, assets, settings)
#         self.daily_title.draw(surface, assets, settings)
#         self.daily_desc.draw(surface, assets, settings)
#         self.daily_btn.draw(surface, assets, settings)

#         self.activity_card.draw(surface, assets, settings)
#         self.activity_title.draw(surface, assets, settings)
#         for row in self.activity_rows:
#             row.draw(surface, assets, settings)
"""Main Dashboard hub with XP/levels, deterministic Daily Challenge, streak counter, and navigation."""

import random
from typing import Any, Dict, List
import pygame

from analytics.charts import get_daily_challenge_for_date
from core.constants import (
    APP_TITLE,
    PLAY_MODE_ADAPTIVE,
    PLAY_MODE_CHALLENGE,
    PLAY_MODE_TRAINING,
    SIDEBAR_WIDTH,
    STATE_ACHIEVEMENTS,
    STATE_ADAPTATION_HISTORY,
    STATE_ANALYTICS,
    STATE_DUAL_TASK,
    STATE_FOCUS_RUSH,
    STATE_INSTRUCTIONS,
    STATE_LOGIC_LAB,
    STATE_MEMORY_MATRIX,
    STATE_PROFILE,
    STATE_SETTINGS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, Label, ProgressBar
from ui.screens import BaseScreen
from utils.scoring import level_progress


class DashboardScreen(BaseScreen):
    """Primary hub offering Adaptive/Training/Challenge modes, Daily Challenge, Dual-Task, and Analytics."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.summary: Dict[str, Any] = {}
        self.history: List[Dict[str, Any]] = []
        self.memory_best: int = 0
        self.logic_best: int = 0
        self.focus_best: int = 0
        self.dual_best: int = 0
        self.selected_play_mode: str = PLAY_MODE_TRAINING
        self.daily_challenge: Dict[str, Any] = get_daily_challenge_for_date()
        self.daily_completed: bool = False
        self.rebuild_layout()

    def on_enter(self) -> None:
        if self.app.current_player is None:
            self.app.change_screen(STATE_PROFILE)
            return
        pid = int(self.app.current_player["player_id"])
        refreshed = self.app.db.get_player(pid)
        if refreshed:
            self.app.current_player = refreshed
        self.summary = self.app.db.get_player_summary(pid)
        self.history = self.app.db.get_history(pid, limit=4)
        self.memory_best = self.app.db.get_best_score(pid, "Memory Matrix")
        self.logic_best = self.app.db.get_best_score(pid, "Logic Lab")
        self.focus_best = self.app.db.get_best_score(pid, "Focus Rush")
        self.dual_best = self.app.db.get_best_score(pid, "Dual-Task")
        self.daily_challenge = get_daily_challenge_for_date()
        self.daily_completed = self.app.db.has_completed_daily_challenge(
            pid, self.daily_challenge["date_str"], self.daily_challenge["id"]
        )
        self.rebuild_layout()

    def _launch_adaptive_mode(self) -> None:
        target_state = random.choice(
            [STATE_MEMORY_MATRIX, STATE_LOGIC_LAB, STATE_FOCUS_RUSH]
        )
        screen = self.app.screens.get(target_state)
        if screen and hasattr(screen, "configure_launch"):
            screen.configure_launch(
                play_mode=PLAY_MODE_ADAPTIVE,
                pace_modifier="normal",
                auto_start=True,
            )
        self.app.change_screen(target_state)

    def _launch_daily_challenge(self) -> None:
        dc = self.daily_challenge
        self.app.active_daily_challenge = dc
        target_state = dc["game_state"]
        screen = self.app.screens.get(target_state)
        if screen is not None:
            if target_state == STATE_DUAL_TASK and hasattr(screen, "configure_launch"):
                screen.configure_launch(mission_key=dc["format_key"], auto_start=True)
            elif hasattr(screen, "configure_launch"):
                screen.configure_launch(
                    play_mode=PLAY_MODE_CHALLENGE,
                    fmt=dc["format_key"],
                    pace_modifier="normal",
                    auto_start=True,
                )
        self.app.change_screen(target_state)

    def _launch_module(self, target_state: str) -> None:
        self.app.active_daily_challenge = None
        screen = self.app.screens.get(target_state)
        if screen and hasattr(screen, "configure_launch"):
            screen.configure_launch(
                play_mode=self.selected_play_mode,
                pace_modifier="normal",
                auto_start=False,
            )
        self.app.change_screen(target_state)

    def _set_play_mode(self, mode: str) -> None:
        self.selected_play_mode = mode
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        player = self.app.current_player or {
            "username": "Player",
            "player_level": 1,
            "total_xp": 0,
        }
        total_xp = int(player.get("total_xp", 0))
        prog = level_progress(total_xp)

        # Sidebar
        self.sidebar_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
        self.brand_lbl = Label(
            pygame.Rect(72, 26, 154, 30),
            APP_TITLE,
            role="md",
            bold=True,
        )
        self.player_card = Card(pygame.Rect(16, 78, SIDEBAR_WIDTH - 32, 110), accent_key="cyan")
        self.player_name_lbl = Label(
            pygame.Rect(28, 90, SIDEBAR_WIDTH - 56, 26),
            str(player.get("username", "Player")),
            role="md",
            bold=True,
            color_key="cyan",
        )
        self.player_lvl_lbl = Label(
            pygame.Rect(28, 120, SIDEBAR_WIDTH - 56, 20),
            f"Lvl {prog['level']}  •  {prog['current_xp']}/{prog['needed_xp']} XP",
            role="xs",
            mono=True,
            color_key="text_sec",
        )
        self.xp_bar = ProgressBar(
            pygame.Rect(28, 150, SIDEBAR_WIDTH - 56, 12),
            value=prog["current_xp"] / max(1, prog["needed_xp"]),
            color_key="cyan",
        )

        nav_x = 16
        nav_w = SIDEBAR_WIDTH - 32
        self.nav_dash_btn = Button(
            pygame.Rect(nav_x, 210, nav_w, 40),
            "Dashboard",
            on_click=lambda: None,
            variant="primary",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
            align="left",
        )
        self.nav_analytics_btn = Button(
            pygame.Rect(nav_x, 258, nav_w, 40),
            "Analytics",
            on_click=lambda: self.app.change_screen(STATE_ANALYTICS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
            align="left",
        )
        self.nav_ach_btn = Button(
            pygame.Rect(nav_x, 306, nav_w, 40),
            "Achievements",
            on_click=lambda: self.app.change_screen(STATE_ACHIEVEMENTS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
            align="left",
        )
        self.nav_adap_hist_btn = Button(
            pygame.Rect(nav_x, 354, nav_w, 40),
            "Adaptation Log",
            on_click=lambda: self.app.change_screen(STATE_ADAPTATION_HISTORY),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="circle",
            role="sm",
            align="left",
        )
        self.nav_guide_btn = Button(
            pygame.Rect(nav_x, 402, nav_w, 40),
            "Guide",
            on_click=lambda: self.app.change_screen(STATE_INSTRUCTIONS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
            align="left",
        )
        self.nav_settings_btn = Button(
            pygame.Rect(nav_x, 450, nav_w, 40),
            "Settings",
            on_click=lambda: self.app.change_screen(STATE_SETTINGS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
            align="left",
        )
        self.switch_profile_btn = Button(
            pygame.Rect(nav_x, WINDOW_HEIGHT - 60, nav_w, 40),
            "Switch Profile",
            on_click=lambda: self.app.change_screen(STATE_PROFILE),
            variant="ghost",
            sound=self.app.sound,
            icon_shape="circle",
            role="sm",
        )

        # Main Content Area
        main_x = SIDEBAR_WIDTH + 28
        main_w = WINDOW_WIDTH - main_x - 28

        self.header_lbl = Label(
            pygame.Rect(main_x, 22, 480, 36),
            f"Overview  •  {player.get('username', 'Player')}",
            role="lg",
            bold=True,
        )
        self.dual_top_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 456, 20, 196, 40),
            f"Dual-Task  ({self.dual_best:,})",
            on_click=lambda: self.app.change_screen(STATE_DUAL_TASK),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
        )
        self.adaptive_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 248, 20, 220, 40),
            "Quick Adaptive",
            on_click=self._launch_adaptive_mode,
            variant="success",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
        )

        # Top 4 Metric Cards
        stat_w = (main_w - 36) // 4
        stats_data = [
            ("TOTAL SCORE", f"{self.summary.get('total_score', 0):,}", "blue"),
            ("ACCURACY", f"{self.summary.get('avg_accuracy', 0.0):.1f}%", "cyan"),
            ("STREAK", f"{self.summary.get('streak_days', 0)}d", "success"),
            ("SESSIONS", f"{self.summary.get('total_sessions', 0)}", "purple"),
        ]
        self.stat_cards: List[Card] = []
        self.stat_labels: List[Label] = []
        for idx, (cap, val, acc) in enumerate(stats_data):
            sx = main_x + idx * (stat_w + 12)
            self.stat_cards.append(Card(pygame.Rect(sx, 76, stat_w, 78), accent_key=acc))
            self.stat_labels.append(
                Label(
                    pygame.Rect(sx + 16, 86, stat_w - 32, 18),
                    cap,
                    role="xs",
                    bold=True,
                    color_key="text_sec",
                )
            )
            self.stat_labels.append(
                Label(
                    pygame.Rect(sx + 16, 110, stat_w - 32, 32),
                    val,
                    role="lg",
                    bold=True,
                    mono=True,
                    color_key=acc,
                )
            )

        # Mode Selector Bar
        self.modules_lbl = Label(
            pygame.Rect(main_x, 174, 260, 32),
            "Cognitive Modules",
            role="lg",
            bold=True,
        )
        pill_w = 152
        pill_gap = 10
        pills_start = WINDOW_WIDTH - 28 - (pill_w * 3 + pill_gap * 2)
        self.mode_train_btn = Button(
            pygame.Rect(pills_start, 172, pill_w, 34),
            "Training",
            on_click=lambda: self._set_play_mode(PLAY_MODE_TRAINING),
            variant="primary" if self.selected_play_mode == PLAY_MODE_TRAINING else "secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="xs",
        )
        self.mode_chal_btn = Button(
            pygame.Rect(pills_start + pill_w + pill_gap, 172, pill_w, 34),
            "Challenge",
            on_click=lambda: self._set_play_mode(PLAY_MODE_CHALLENGE),
            variant="primary" if self.selected_play_mode == PLAY_MODE_CHALLENGE else "secondary",
            sound=self.app.sound,
            icon_shape="triangle",
            role="xs",
        )
        self.mode_adap_btn = Button(
            pygame.Rect(pills_start + (pill_w + pill_gap) * 2, 172, pill_w, 34),
            "Adaptive",
            on_click=lambda: self._set_play_mode(PLAY_MODE_ADAPTIVE),
            variant="primary" if self.selected_play_mode == PLAY_MODE_ADAPTIVE else "secondary",
            sound=self.app.sound,
            icon_shape="diamond",
            role="xs",
        )

        # 3 Playable Game Cards
        card_w = (main_w - 24) // 3
        games_spec = [
            (
                "Memory Matrix",
                f"Best: {self.memory_best:,}  •  Position, Sequential, Distractor",
                "cyan",
                "square",
                f"Start {self.selected_play_mode.title()}",
                lambda: self._launch_module(STATE_MEMORY_MATRIX),
            ),
            (
                "Logic Lab",
                f"Best: {self.logic_best:,}  •  Sequence, Missing #, Symbolic",
                "purple",
                "diamond",
                f"Start {self.selected_play_mode.title()}",
                lambda: self._launch_module(STATE_LOGIC_LAB),
            ),
            (
                "Focus Rush",
                f"Best: {self.focus_best:,}  •  Target Scan, Filter, Rule Shift",
                "blue",
                "triangle",
                f"Start {self.selected_play_mode.title()}",
                lambda: self._launch_module(STATE_FOCUS_RUSH),
            ),
        ]
        self.game_cards: List[Card] = []
        self.game_labels: List[Label] = []
        self.game_buttons: List[Button] = []

        for idx, (g_title, g_desc, acc, shape, btn_lbl, action) in enumerate(games_spec):
            gx = main_x + idx * (card_w + 12)
            self.game_cards.append(Card(pygame.Rect(gx, 220, card_w, 198), accent_key=acc))
            self.game_labels.append(
                Label(
                    pygame.Rect(gx + 18, 236, card_w - 36, 28),
                    g_title,
                    role="lg",
                    bold=True,
                    color_key=acc,
                )
            )
            self.game_labels.append(
                Label(
                    pygame.Rect(gx + 18, 272, card_w - 36, 64),
                    g_desc,
                    role="sm",
                    color_key="text_sec",
                    wrap=True,
                )
            )
            btn = Button(
                pygame.Rect(gx + 18, 358, card_w - 36, 42),
                btn_lbl,
                on_click=action,
                variant="primary",
                sound=self.app.sound,
                icon_shape=shape,
                role="sm",
            )
            self.game_buttons.append(btn)

        # Bottom Row: Daily Challenge (Left) + Recent Activity (Right)
        bottom_y = 436
        bottom_h = WINDOW_HEIGHT - bottom_y - 24
        left_w = int(main_w * 0.48)
        right_w = main_w - left_w - 14

        dc = self.daily_challenge
        self.daily_card = Card(
            pygame.Rect(main_x, bottom_y, left_w, bottom_h),
            accent_key="success" if self.daily_completed else "warning",
        )
        self.daily_title = Label(
            pygame.Rect(main_x + 18, bottom_y + 16, left_w - 36, 24),
            f"DAILY CHALLENGE  •  {dc['date_str']}",
            role="xs",
            bold=True,
            color_key="success" if self.daily_completed else "warning",
        )
        self.daily_desc = Label(
            pygame.Rect(main_x + 18, bottom_y + 44, left_w - 36, 120),
            f"{dc['title']}: {dc['desc']}",
            role="sm",
            color_key="text_sec",
            wrap=True,
        )
        self.daily_btn = Button(
            pygame.Rect(main_x + 18, bottom_y + bottom_h - 56, 240, 40),
            "Completed (+XP Claimed)"
            if self.daily_completed
            else f"Play Daily  (+{dc['bonus_xp']} XP)",
            on_click=self._launch_daily_challenge,
            variant="secondary" if self.daily_completed else "success",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
        )

        rx = main_x + left_w + 14
        self.activity_card = Card(
            pygame.Rect(rx, bottom_y, right_w, bottom_h), accent_key="blue"
        )
        self.activity_title = Label(
            pygame.Rect(rx + 18, bottom_y + 16, right_w - 36, 26),
            "Recent Sessions",
            role="md",
            bold=True,
        )

        self.activity_rows: List[Label] = []
        if not self.history:
            self.activity_rows.append(
                Label(
                    pygame.Rect(rx + 18, bottom_y + 54, right_w - 36, 48),
                    "No sessions recorded yet.",
                    role="sm",
                    color_key="text_sec",
                    wrap=True,
                )
            )
        else:
            for idx, item in enumerate(self.history[:4]):
                ry = bottom_y + 52 + idx * 44
                clean_mode = str(item["game_mode"]).split("[DAILY:")[0].strip()
                line = (
                    f"{item['game_type']}  •  {clean_mode}  •  "
                    f"{item['score']:,} pts ({item['accuracy']:.0f}%)"
                )
                self.activity_rows.append(
                    Label(
                        pygame.Rect(rx + 18, ry, right_w - 36, 34),
                        line,
                        role="sm",
                        color_key="text_sec",
                    )
                )

        self.set_focus_list(
            [
                self.dual_top_btn,
                self.adaptive_btn,
                self.mode_train_btn,
                self.mode_chal_btn,
                self.mode_adap_btn,
                *self.game_buttons,
                self.daily_btn,
                self.nav_analytics_btn,
                self.nav_ach_btn,
                self.nav_adap_hist_btn,
                self.nav_guide_btn,
                self.nav_settings_btn,
                self.switch_profile_btn,
            ]
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.handle_focus_keys(event):
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.change_screen(STATE_PROFILE)
            return

        widgets = [
            self.dual_top_btn,
            self.adaptive_btn,
            self.mode_train_btn,
            self.mode_chal_btn,
            self.mode_adap_btn,
            *self.game_buttons,
            self.daily_btn,
            self.nav_dash_btn,
            self.nav_analytics_btn,
            self.nav_ach_btn,
            self.nav_adap_hist_btn,
            self.nav_guide_btn,
            self.nav_settings_btn,
            self.switch_profile_btn,
        ]
        for w in widgets:
            if w.handle_event(event):
                return

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        pygame.draw.rect(surface, theme["secondary"], self.sidebar_rect)
        pygame.draw.line(
            surface,
            theme["border"],
            (SIDEBAR_WIDTH, 0),
            (SIDEBAR_WIDTH, WINDOW_HEIGHT),
            1,
        )

        logo = assets.get_logo(42)
        surface.blit(logo, (20, 20))
        self.brand_lbl.draw(surface, assets, settings)

        self.player_card.draw(surface, assets, settings)
        self.player_name_lbl.draw(surface, assets, settings)
        self.player_lvl_lbl.draw(surface, assets, settings)
        self.xp_bar.draw(surface, assets, settings)

        self.nav_dash_btn.draw(surface, assets, settings)
        self.nav_analytics_btn.draw(surface, assets, settings)
        self.nav_ach_btn.draw(surface, assets, settings)
        self.nav_adap_hist_btn.draw(surface, assets, settings)
        self.nav_guide_btn.draw(surface, assets, settings)
        self.nav_settings_btn.draw(surface, assets, settings)
        self.switch_profile_btn.draw(surface, assets, settings)

        self.header_lbl.draw(surface, assets, settings)
        self.dual_top_btn.draw(surface, assets, settings)
        self.adaptive_btn.draw(surface, assets, settings)

        for card in self.stat_cards:
            card.draw(surface, assets, settings)
        for lbl in self.stat_labels:
            lbl.draw(surface, assets, settings)

        self.modules_lbl.draw(surface, assets, settings)
        self.mode_train_btn.draw(surface, assets, settings)
        self.mode_chal_btn.draw(surface, assets, settings)
        self.mode_adap_btn.draw(surface, assets, settings)

        for card in self.game_cards:
            card.draw(surface, assets, settings)
        for lbl in self.game_labels:
            lbl.draw(surface, assets, settings)
        for btn in self.game_buttons:
            btn.draw(surface, assets, settings)

        self.daily_card.draw(surface, assets, settings)
        self.daily_title.draw(surface, assets, settings)
        self.daily_desc.draw(surface, assets, settings)
        self.daily_btn.draw(surface, assets, settings)

        self.activity_card.draw(surface, assets, settings)
        self.activity_title.draw(surface, assets, settings)
        for row in self.activity_rows:
            row.draw(surface, assets, settings)