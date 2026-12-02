"""Post-session Results Screen with Dual-Task A/B breakdown, session comparison, and XP progress."""

from typing import Any, Dict, Optional
import pygame

from core.constants import (
    PLAY_MODE_TRAINING,
    STATE_DASHBOARD,
    STATE_MEMORY_MATRIX,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, Label, ProgressBar
from ui.screens import BaseScreen
from utils.scoring import level_progress


class ResultsScreen(BaseScreen):
    """Displays completed session metrics, Dual-Task A/B split when applicable, and Replay/Dashboard actions."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.results: Dict[str, Any] = {}
        self.rebuild_layout()

    def on_enter(self) -> None:
        self.results = getattr(self.app, "last_results", None) or {}
        self.rebuild_layout()

    def _replay(self) -> None:
        target = self.results.get("game_state", STATE_MEMORY_MATRIX)
        fmt = self.results.get("format_key")
        play_mode = self.results.get("play_mode", PLAY_MODE_TRAINING)
        screen = self.app.screens.get(target)
        if screen is not None:
            if target == "dual_task" and hasattr(screen, "configure_launch"):
                screen.configure_launch(mission_key=fmt, auto_start=True)
            elif hasattr(screen, "configure_launch"):
                screen.configure_launch(
                    play_mode=play_mode, fmt=fmt, pace_modifier="normal", auto_start=True
                )
            elif fmt and hasattr(screen, "set_initial_format"):
                screen.set_initial_format(fmt)
        self.app.change_screen(target)

    def rebuild_layout(self) -> None:
        summary = self.results.get(
            "summary",
            {
                "final_score": 0,
                "accuracy": 0.0,
                "average_response_time": 0.0,
                "correct_count": 0,
                "incorrect_count": 0,
                "best_streak": 0,
                "xp_earned": 0,
            },
        )
        dt_split: Optional[Dict[str, Any]] = summary.get("dual_task_breakdown")
        prev: Optional[Dict[str, Any]] = self.results.get("previous_session")
        game_type = self.results.get("game_type", "Memory Matrix")
        fmt_title = self.results.get("format_title", "Standard")

        self.title_lbl = Label(
            pygame.Rect(64, 34, 960, 44),
            f"{game_type} Complete — {fmt_title}",
            role="title",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(64, 84, 760, 26),
            "Session saved locally. Review your trial metrics and progression below.",
            role="sm",
            color_key="cyan",
        )

        grid_w = WINDOW_WIDTH - 128
        card_w = (grid_w - 36) // 4
        metrics = [
            ("COMBINED SCORE", f"{summary.get('final_score', 0):,}", "cyan"),
            ("OVERALL ACCURACY", f"{summary.get('accuracy', 0.0):.1f}%", "success"),
            ("AVG RESPONSE", f"{summary.get('average_response_time', 0.0):.2f}s", "blue"),
            (
                "CORRECT / MISSED",
                f"{summary.get('correct_count', 0)} / {summary.get('incorrect_count', 0)}",
                "purple",
            ),
        ]
        self.metric_cards = []
        self.metric_labels = []
        for idx, (cap, val, acc) in enumerate(metrics):
            mx = 64 + idx * (card_w + 12)
            self.metric_cards.append(Card(pygame.Rect(mx, 134, card_w, 114), accent_key=acc))
            self.metric_labels.append(
                Label(
                    pygame.Rect(mx + 18, 150, card_w - 36, 22),
                    cap,
                    role="xs",
                    bold=True,
                    color_key="text_sec",
                )
            )
            self.metric_labels.append(
                Label(
                    pygame.Rect(mx + 18, 182, card_w - 36, 42),
                    val,
                    role="xl",
                    bold=True,
                    mono=True,
                    color_key=acc,
                )
            )

        half_w = (grid_w - 16) // 2
        self.comp_card = Card(pygame.Rect(64, 272, half_w, 250), accent_key="blue")

        if dt_split is not None:
            self.comp_title = Label(
                pygame.Rect(88, 292, half_w - 48, 30),
                "Dual-Task Split: Task A vs. Task B",
                role="lg",
                bold=True,
                color_key="warning",
            )
            comp_lines = [
                f"Task A ({dt_split['task_a_name']}): {dt_split['task_a_score']:,} pts  •  {dt_split['task_a_accuracy']:.1f}%  •  {dt_split['task_a_rt']:.2f}s",
                f"Task B ({dt_split['task_b_name']}): {dt_split['task_b_score']:,} pts  •  {dt_split['task_b_accuracy']:.1f}%  •  {dt_split['task_b_rt']:.2f}s",
                (
                    "Balanced attention across both streams!"
                    if abs(dt_split["task_a_accuracy"] - dt_split["task_b_accuracy"]) <= 20.0
                    else "Tip: Keep steady visual checks on the side monitor between primary actions."
                ),
            ]
        else:
            self.comp_title = Label(
                pygame.Rect(88, 292, half_w - 48, 30),
                "Comparison vs. Previous Session",
                role="lg",
                bold=True,
                color_key="cyan",
            )
            if prev is None:
                comp_lines = [
                    "Baseline Session Recorded!",
                    "This is your first completed run in this module.",
                    "Play another session to compare score, accuracy, and speed deltas.",
                ]
            else:
                score_diff = int(summary.get("final_score", 0)) - int(prev.get("score", 0))
                acc_diff = float(summary.get("accuracy", 0.0)) - float(prev.get("accuracy", 0.0))
                rt_diff = float(summary.get("average_response_time", 0.0)) - float(
                    prev.get("average_response_time", 0.0)
                )
                comp_lines = [
                    f"Score Delta: {score_diff:+,} pts  (Previous: {int(prev.get('score', 0)):,})",
                    f"Accuracy Delta: {acc_diff:+.1f}%  (Previous: {float(prev.get('accuracy', 0.0)):.1f}%)",
                    f"Response Time Delta: {rt_diff:+.2f}s  (Previous: {float(prev.get('average_response_time', 0.0)):.2f}s)",
                ]

        self.comp_labels = []
        for idx, text in enumerate(comp_lines):
            self.comp_labels.append(
                Label(
                    pygame.Rect(88, 340 + idx * 46, half_w - 48, 40),
                    text,
                    role="sm" if dt_split is not None else "md",
                    color_key="text" if idx < 2 else "cyan",
                    wrap=True,
                )
            )

        rx = 64 + half_w + 16
        self.xp_card = Card(pygame.Rect(rx, 272, half_w, 250), accent_key="success")
        self.xp_title = Label(
            pygame.Rect(rx + 24, 292, half_w - 48, 30),
            "Experience & Level Progress",
            role="lg",
            bold=True,
            color_key="success",
        )

        player = self.app.current_player or {"total_xp": 0, "player_level": 1}
        prog = level_progress(int(player.get("total_xp", 0)))
        self.xp_earned_lbl = Label(
            pygame.Rect(rx + 24, 338, half_w - 48, 32),
            f"+{summary.get('xp_earned', 0)} XP Earned   •   Best Streak: {summary.get('best_streak', 0)}x",
            role="md",
            bold=True,
            color_key="cyan",
        )
        self.lvl_lbl = Label(
            pygame.Rect(rx + 24, 380, half_w - 48, 28),
            f"Player Level {prog['level']}   ({prog['current_xp']} / {prog['needed_xp']} XP to next level)",
            role="sm",
            mono=True,
            color_key="text_sec",
        )
        self.xp_bar = ProgressBar(
            pygame.Rect(rx + 24, 422, half_w - 48, 22),
            value=prog["current_xp"] / max(1, prog["needed_xp"]),
            color_key="success",
            show_label=True,
        )

        cx = WINDOW_WIDTH // 2
        self.replay_btn = Button(
            pygame.Rect(cx - 250, 566, 230, 52),
            "Replay Mission" if dt_split is not None else "Replay Format",
            on_click=self._replay,
            variant="primary",
            sound=self.app.sound,
            icon_shape="diamond",
        )
        self.dash_btn = Button(
            pygame.Rect(cx + 20, 566, 230, 52),
            "Dashboard",
            on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
        )

        self.set_focus_list([self.replay_btn, self.dash_btn])

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.handle_focus_keys(event):
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.change_screen(STATE_DASHBOARD)
            return
        self.replay_btn.handle_event(event)
        self.dash_btn.handle_event(event)

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings

        self.title_lbl.draw(surface, assets, settings)
        self.sub_lbl.draw(surface, assets, settings)

        for card in self.metric_cards:
            card.draw(surface, assets, settings)
        for lbl in self.metric_labels:
            lbl.draw(surface, assets, settings)

        self.comp_card.draw(surface, assets, settings)
        self.comp_title.draw(surface, assets, settings)
        for lbl in self.comp_labels:
            lbl.draw(surface, assets, settings)

        self.xp_card.draw(surface, assets, settings)
        self.xp_title.draw(surface, assets, settings)
        self.xp_earned_lbl.draw(surface, assets, settings)
        self.lvl_lbl.draw(surface, assets, settings)
        self.xp_bar.draw(surface, assets, settings)

        self.replay_btn.draw(surface, assets, settings)
        self.dash_btn.draw(surface, assets, settings)