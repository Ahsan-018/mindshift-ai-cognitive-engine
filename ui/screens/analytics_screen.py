# """Offline Matplotlib Analytics screen with 1-frame non-blocking loader, tabs, and Surface caching."""

# from typing import Any, Dict, List
# import pygame

# from analytics.charts import AnalyticsChartCache
# from core.constants import (
#     SIDEBAR_WIDTH,
#     STATE_ACHIEVEMENTS,
#     STATE_ADAPTATION_HISTORY,
#     STATE_DASHBOARD,
#     STATE_INSTRUCTIONS,
#     STATE_PROFILE,
#     STATE_SETTINGS,
#     WINDOW_HEIGHT,
#     WINDOW_WIDTH,
# )
# from ui.components import Button, Card, Label
# from ui.screens import BaseScreen


# class AnalyticsScreen(BaseScreen):
#     """Displays 6 cached Matplotlib charts across 2 tabbed pages without blocking the UI thread."""

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.chart_cache = AnalyticsChartCache()
#         self.charts: Dict[str, pygame.Surface] = {}
#         self.active_tab: int = 0  # 0 = Trends (Score, Accuracy, RT), 1 = Breakdown (Games, Formats, Adaptations)
#         self.loading_pending: bool = False
#         self.summary: Dict[str, Any] = {}
#         self.rebuild_layout()

#     def on_enter(self) -> None:
#         if self.app.current_player is None:
#             self.app.change_screen(STATE_PROFILE)
#             return
#         pid = int(self.app.current_player["player_id"])
#         self.summary = self.app.db.get_player_summary(pid)
#         # Render a crisp "Loading..." frame first so screen transition never freezes
#         self.loading_pending = True
#         self.rebuild_layout()

#     def _build_charts_now(self) -> None:
#         if self.app.current_player is None:
#             return
#         pid = int(self.app.current_player["player_id"])
#         sig = self.app.db.get_analytics_signature(pid)
#         payload = self.app.db.get_analytics_payload(pid)
#         hc = bool(self.app.settings.get("high_contrast", False))
#         self.charts = self.chart_cache.get_charts(
#             player_id=pid,
#             data_signature=sig,
#             analytics_data=payload,
#             high_contrast=hc,
#             size=(470, 224),
#         )

#     def update(self, dt: float) -> None:
#         if self.loading_pending:
#             self.loading_pending = False
#             self._build_charts_now()

#     def _set_tab(self, tab_idx: int) -> None:
#         self.active_tab = tab_idx
#         self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         nav_x = 16
#         nav_w = SIDEBAR_WIDTH - 32
#         self.sidebar_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)

#         self.nav_dash_btn = Button(
#             pygame.Rect(nav_x, 96, nav_w, 42),
#             "Dashboard",
#             on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="sm",
#             align="left",
#         )
#         self.nav_analytics_btn = Button(
#             pygame.Rect(nav_x, 146, nav_w, 42),
#             "Analytics",
#             on_click=lambda: None,
#             variant="primary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#             align="left",
#         )
#         self.nav_ach_btn = Button(
#             pygame.Rect(nav_x, 196, nav_w, 42),
#             "Achievements",
#             on_click=lambda: self.app.change_screen(STATE_ACHIEVEMENTS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#             align="left",
#         )
#         self.nav_adap_btn = Button(
#             pygame.Rect(nav_x, 246, nav_w, 42),
#             "Adaptation Log",
#             on_click=lambda: self.app.change_screen(STATE_ADAPTATION_HISTORY),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="circle",
#             role="sm",
#             align="left",
#         )
#         self.nav_guide_btn = Button(
#             pygame.Rect(nav_x, 296, nav_w, 42),
#             "How It Works",
#             on_click=lambda: self.app.change_screen(STATE_INSTRUCTIONS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#             align="left",
#         )
#         self.nav_settings_btn = Button(
#             pygame.Rect(nav_x, 346, nav_w, 42),
#             "Settings",
#             on_click=lambda: self.app.change_screen(STATE_SETTINGS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#             align="left",
#         )

#         main_x = SIDEBAR_WIDTH + 28
#         main_w = WINDOW_WIDTH - main_x - 28

#         self.title_lbl = Label(
#             pygame.Rect(main_x, 22, 620, 38),
#             "Cognitive Performance Analytics",
#             role="xl",
#             bold=True,
#         )
#         self.sub_lbl = Label(
#             pygame.Rect(main_x, 62, 740, 24),
#             (
#                 f"Sessions: {self.summary.get('total_sessions', 0)}  •  "
#                 f"Avg Accuracy: {self.summary.get('avg_accuracy', 0.0):.1f}%  •  "
#                 f"Avg Response: {self.summary.get('avg_rt', 0.0):.2f}s"
#             ),
#             role="sm",
#             color_key="cyan",
#         )

#         self.tab_trends_btn = Button(
#             pygame.Rect(main_x, 100, 260, 42),
#             "1. Trends (Score / Acc / RT)",
#             on_click=lambda: self._set_tab(0),
#             variant="primary" if self.active_tab == 0 else "secondary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="sm",
#         )
#         self.tab_break_btn = Button(
#             pygame.Rect(main_x + 274, 100, 290, 42),
#             "2. Breakdown (Games / Formats)",
#             on_click=lambda: self._set_tab(1),
#             variant="primary" if self.active_tab == 1 else "secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )

#         col_w = (main_w - 16) // 2
#         row_h = 248
#         self.chart_slots: List[Tuple[pygame.Rect, str]] = []
#         keys = (
#             ["score_trend", "accuracy_trend", "rt_trend"]
#             if self.active_tab == 0
#             else ["game_comparison", "format_performance", "adaptation_breakdown"]
#         )
#         positions = [
#             (main_x, 160),
#             (main_x + col_w + 16, 160),
#             (main_x, 160 + row_h + 16),
#         ]
#         for (cx, cy), key in zip(positions, keys):
#             self.chart_slots.append((pygame.Rect(cx, cy, col_w, row_h), key))

#         # Summary insight card in bottom-right slot
#         self.insight_rect = pygame.Rect(main_x + col_w + 16, 160 + row_h + 16, col_w, row_h)
#         self.insight_card = Card(self.insight_rect, accent_key="cyan")
#         self.insight_title = Label(
#             pygame.Rect(self.insight_rect.left + 20, self.insight_rect.top + 18, col_w - 40, 30),
#             "Telemetry Summary",
#             role="lg",
#             bold=True,
#             color_key="cyan",
#         )
#         self.insight_body = Label(
#             pygame.Rect(self.insight_rect.left + 20, self.insight_rect.top + 58, col_w - 40, 160),
#             (
#                 "• Charts render offline via Matplotlib and cache automatically until new session data is saved.\n"
#                 "• Switch between Tabs 1 and 2 to inspect longitudinal speed/accuracy curves and format mastery.\n"
#                 "• Complete Dual-Task missions to benchmark divided-attention gains."
#             ),
#             role="sm",
#             color_key="text_sec",
#             wrap=True,
#         )

#         self.set_focus_list(
#             [
#                 self.tab_trends_btn,
#                 self.tab_break_btn,
#                 self.nav_dash_btn,
#                 self.nav_ach_btn,
#                 self.nav_adap_btn,
#                 self.nav_guide_btn,
#                 self.nav_settings_btn,
#             ]
#         )

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.handle_focus_keys(event):
#             return
#         if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#             self.app.change_screen(STATE_DASHBOARD)
#             return

#         for w in [
#             self.tab_trends_btn,
#             self.tab_break_btn,
#             self.nav_dash_btn,
#             self.nav_analytics_btn,
#             self.nav_ach_btn,
#             self.nav_adap_btn,
#             self.nav_guide_btn,
#             self.nav_settings_btn,
#         ]:
#             if w.handle_event(event):
#                 return

#     def draw(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         pygame.draw.rect(surface, theme["secondary"], self.sidebar_rect)
#         pygame.draw.line(
#             surface, theme["border"], (SIDEBAR_WIDTH, 0), (SIDEBAR_WIDTH, WINDOW_HEIGHT), 1
#         )
#         surface.blit(assets.get_logo(42), (20, 20))
#         brand = Label(pygame.Rect(74, 26, 150, 32), "MindShift AI", role="md", bold=True)
#         brand.draw(surface, assets, settings)

#         for btn in [
#             self.nav_dash_btn,
#             self.nav_analytics_btn,
#             self.nav_ach_btn,
#             self.nav_adap_btn,
#             self.nav_guide_btn,
#             self.nav_settings_btn,
#         ]:
#             btn.draw(surface, assets, settings)

#         self.title_lbl.draw(surface, assets, settings)
#         self.sub_lbl.draw(surface, assets, settings)
#         self.tab_trends_btn.draw(surface, assets, settings)
#         self.tab_break_btn.draw(surface, assets, settings)

#         if self.loading_pending or not self.charts:
#             load_card = Card(
#                 pygame.Rect(SIDEBAR_WIDTH + 28, 160, WINDOW_WIDTH - SIDEBAR_WIDTH - 56, 510),
#                 accent_key="cyan",
#             )
#             load_card.draw(surface, assets, settings)
#             load_lbl = Label(
#                 pygame.Rect(SIDEBAR_WIDTH + 48, 390, WINDOW_WIDTH - SIDEBAR_WIDTH - 96, 42),
#                 "Loading analytics charts...",
#                 role="xl",
#                 bold=True,
#                 color_key="cyan",
#                 align="center",
#             )
#             load_lbl.draw(surface, assets, settings)
#             return

#         for rect, key in self.chart_slots:
#             card = Card(rect, accent_key="blue")
#             card.draw(surface, assets, settings)
#             surf = self.charts.get(key)
#             if surf is not None:
#                 surface.blit(surf, (rect.left + 8, rect.top + 10))

#         self.insight_card.draw(surface, assets, settings)
#         self.insight_title.draw(surface, assets, settings)
#         self.insight_body.draw(surface, assets, settings)
"""Offline Matplotlib Analytics screen with 1-frame non-blocking loader, tabs, and Surface caching."""

from typing import Any, Dict, List, Tuple
import pygame

from analytics.charts import AnalyticsChartCache
from core.constants import (
    SIDEBAR_WIDTH,
    STATE_ACHIEVEMENTS,
    STATE_ADAPTATION_HISTORY,
    STATE_DASHBOARD,
    STATE_INSTRUCTIONS,
    STATE_PROFILE,
    STATE_SETTINGS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, Label
from ui.screens import BaseScreen


class AnalyticsScreen(BaseScreen):
    """Displays 6 cached Matplotlib charts across 2 tabbed pages without blocking the UI thread."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.chart_cache = AnalyticsChartCache()
        self.charts: Dict[str, pygame.Surface] = {}
        self.active_tab: int = 0  # 0 = Trends, 1 = Breakdown
        self.loading_pending: bool = False
        self.summary: Dict[str, Any] = {}
        self.rebuild_layout()

    def on_enter(self) -> None:
        if self.app.current_player is None:
            self.app.change_screen(STATE_PROFILE)
            return
        pid = int(self.app.current_player["player_id"])
        self.summary = self.app.db.get_player_summary(pid)
        self.loading_pending = True
        self.rebuild_layout()

    def _build_charts_now(self) -> None:
        if self.app.current_player is None:
            return
        pid = int(self.app.current_player["player_id"])
        sig = self.app.db.get_analytics_signature(pid)
        payload = self.app.db.get_analytics_payload(pid)
        hc = bool(self.app.settings.get("high_contrast", False))
        self.charts = self.chart_cache.get_charts(
            player_id=pid,
            data_signature=sig,
            analytics_data=payload,
            high_contrast=hc,
            size=(470, 224),
        )

    def update(self, dt: float) -> None:
        if self.loading_pending:
            self.loading_pending = False
            self._build_charts_now()

    def _set_tab(self, tab_idx: int) -> None:
        self.active_tab = tab_idx
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        nav_x = 16
        nav_w = SIDEBAR_WIDTH - 32
        self.sidebar_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)

        self.nav_dash_btn = Button(
            pygame.Rect(nav_x, 96, nav_w, 40),
            "Dashboard",
            on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
            align="left",
        )
        self.nav_analytics_btn = Button(
            pygame.Rect(nav_x, 144, nav_w, 40),
            "Analytics",
            on_click=lambda: None,
            variant="primary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
            align="left",
        )
        self.nav_ach_btn = Button(
            pygame.Rect(nav_x, 192, nav_w, 40),
            "Achievements",
            on_click=lambda: self.app.change_screen(STATE_ACHIEVEMENTS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
            align="left",
        )
        self.nav_adap_btn = Button(
            pygame.Rect(nav_x, 240, nav_w, 40),
            "Adaptation Log",
            on_click=lambda: self.app.change_screen(STATE_ADAPTATION_HISTORY),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="circle",
            role="sm",
            align="left",
        )
        self.nav_guide_btn = Button(
            pygame.Rect(nav_x, 288, nav_w, 40),
            "Guide",
            on_click=lambda: self.app.change_screen(STATE_INSTRUCTIONS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
            align="left",
        )
        self.nav_settings_btn = Button(
            pygame.Rect(nav_x, 336, nav_w, 40),
            "Settings",
            on_click=lambda: self.app.change_screen(STATE_SETTINGS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
            align="left",
        )

        main_x = SIDEBAR_WIDTH + 28
        main_w = WINDOW_WIDTH - main_x - 28

        self.title_lbl = Label(
            pygame.Rect(main_x, 22, 540, 36),
            "Performance Analytics",
            role="lg",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(main_x, 60, 740, 24),
            (
                f"Sessions: {self.summary.get('total_sessions', 0)}  •  "
                f"Accuracy: {self.summary.get('avg_accuracy', 0.0):.1f}%  •  "
                f"Avg Speed: {self.summary.get('avg_rt', 0.0):.2f}s"
            ),
            role="sm",
            color_key="cyan",
        )

        self.tab_trends_btn = Button(
            pygame.Rect(main_x, 98, 210, 38),
            "Trends",
            on_click=lambda: self._set_tab(0),
            variant="primary" if self.active_tab == 0 else "secondary",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
        )
        self.tab_break_btn = Button(
            pygame.Rect(main_x + 222, 98, 220, 38),
            "Breakdown",
            on_click=lambda: self._set_tab(1),
            variant="primary" if self.active_tab == 1 else "secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )

        col_w = (main_w - 16) // 2
        row_h = 250
        self.chart_slots: List[Tuple[pygame.Rect, str]] = []
        keys = (
            ["score_trend", "accuracy_trend", "rt_trend"]
            if self.active_tab == 0
            else ["game_comparison", "format_performance", "adaptation_breakdown"]
        )
        positions = [
            (main_x, 154),
            (main_x + col_w + 16, 154),
            (main_x, 154 + row_h + 16),
        ]
        for (cx, cy), key in zip(positions, keys):
            self.chart_slots.append((pygame.Rect(cx, cy, col_w, row_h), key))

        # Summary insight card in bottom-right slot (separate rows prevent text overlap)
        self.insight_rect = pygame.Rect(main_x + col_w + 16, 154 + row_h + 16, col_w, row_h)
        self.insight_card = Card(self.insight_rect, accent_key="cyan")
        self.insight_title = Label(
            pygame.Rect(self.insight_rect.left + 20, self.insight_rect.top + 18, col_w - 40, 28),
            "Key Takeaways",
            role="md",
            bold=True,
            color_key="cyan",
        )

        total_score = int(self.summary.get("total_score", 0))
        streak = int(self.summary.get("streak_days", 0))
        bullets = [
            f"• Cumulative Score: {total_score:,} pts  •  Active Streak: {streak}d",
            "• Trends track session score, accuracy, and response speed over time.",
            "• Breakdown compares module mastery and adaptive engine choices.",
        ]
        self.insight_rows: List[Label] = []
        for idx, text in enumerate(bullets):
            ry = self.insight_rect.top + 56 + idx * 56
            self.insight_rows.append(
                Label(
                    pygame.Rect(self.insight_rect.left + 20, ry, col_w - 40, 48),
                    text,
                    role="sm",
                    color_key="text_sec",
                    wrap=True,
                )
            )

        self.set_focus_list(
            [
                self.tab_trends_btn,
                self.tab_break_btn,
                self.nav_dash_btn,
                self.nav_ach_btn,
                self.nav_adap_btn,
                self.nav_guide_btn,
                self.nav_settings_btn,
            ]
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.handle_focus_keys(event):
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.change_screen(STATE_DASHBOARD)
            return

        for w in [
            self.tab_trends_btn,
            self.tab_break_btn,
            self.nav_dash_btn,
            self.nav_analytics_btn,
            self.nav_ach_btn,
            self.nav_adap_btn,
            self.nav_guide_btn,
            self.nav_settings_btn,
        ]:
            if w.handle_event(event):
                return

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        pygame.draw.rect(surface, theme["secondary"], self.sidebar_rect)
        pygame.draw.line(
            surface, theme["border"], (SIDEBAR_WIDTH, 0), (SIDEBAR_WIDTH, WINDOW_HEIGHT), 1
        )
        surface.blit(assets.get_logo(42), (20, 20))
        brand = Label(pygame.Rect(72, 26, 154, 30), "MindShift AI", role="md", bold=True)
        brand.draw(surface, assets, settings)

        for btn in [
            self.nav_dash_btn,
            self.nav_analytics_btn,
            self.nav_ach_btn,
            self.nav_adap_btn,
            self.nav_guide_btn,
            self.nav_settings_btn,
        ]:
            btn.draw(surface, assets, settings)

        self.title_lbl.draw(surface, assets, settings)
        self.sub_lbl.draw(surface, assets, settings)
        self.tab_trends_btn.draw(surface, assets, settings)
        self.tab_break_btn.draw(surface, assets, settings)

        if self.loading_pending or not self.charts:
            load_card = Card(
                pygame.Rect(SIDEBAR_WIDTH + 28, 154, WINDOW_WIDTH - SIDEBAR_WIDTH - 56, 516),
                accent_key="cyan",
            )
            load_card.draw(surface, assets, settings)
            load_lbl = Label(
                pygame.Rect(SIDEBAR_WIDTH + 48, 390, WINDOW_WIDTH - SIDEBAR_WIDTH - 96, 36),
                "Loading analytics...",
                role="lg",
                bold=True,
                color_key="cyan",
                align="center",
            )
            load_lbl.draw(surface, assets, settings)
            return

        for rect, key in self.chart_slots:
            card = Card(rect, accent_key="blue")
            card.draw(surface, assets, settings)
            surf = self.charts.get(key)
            if surf is not None:
                surface.blit(surf, (rect.left + 8, rect.top + 10))

        self.insight_card.draw(surface, assets, settings)
        self.insight_title.draw(surface, assets, settings)
        for row in self.insight_rows:
            row.draw(surface, assets, settings)