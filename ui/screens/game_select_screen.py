"""All Modes & Format Explorer screen allowing direct launch of any game format or Dual-Task mission."""

from __future__ import annotations

import pygame

from core.constants import (
    PLAY_MODE_ADAPTIVE,
    PLAY_MODE_CHALLENGE,
    PLAY_MODE_TRAINING,
    STATE_DASHBOARD,
    STATE_DUAL_TASK,
    STATE_FOCUS_RUSH,
    STATE_LOGIC_LAB,
    STATE_MEMORY_MATRIX,
    WINDOW_WIDTH,
)
from games.dual_task import ALL_DUAL_MISSIONS
from games.focus_rush import (
    ALL_FOCUS_FORMATS,
    FORMAT_CHANGING_RULE,
    FORMAT_INHIBITION_TRIAL,
    FORMAT_RAPID_STREAM,
    FORMAT_TARGET_HUNT,
)
from games.logic_lab import ALL_LOGIC_FORMATS
from games.memory_matrix import ALL_MEMORY_FORMATS
from ui.components import Button, Card, Label
from ui.screens.base_screen import BaseScreen


class GameSelectScreen(BaseScreen):
    """Browse and launch individual formats, mixed sessions, or Dual-Task missions."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.selected_tab: str = "Memory Matrix"
        self.selected_play_mode: str = PLAY_MODE_ADAPTIVE

    def _set_tab(self, tab_name: str) -> None:
        self.selected_tab = tab_name
        self.rebuild()

    def _set_play_mode(self, mode: str) -> None:
        self.selected_play_mode = mode
        self.rebuild()

    def _start_format(self, target_state: str, fmt: str = "", mixed: bool = False) -> None:
        screen = self.app.screens.get(target_state)
        if screen is None:
            return
        if target_state == STATE_DUAL_TASK and hasattr(screen, "configure_mission"):
            screen.configure_mission(fmt or ALL_DUAL_MISSIONS[0])
        elif hasattr(screen, "configure_session"):
            screen.configure_session(
                format_name=fmt,
                mixed=mixed,
                play_mode=self.selected_play_mode,
            )
        self.app.change_screen(target_state)

    def rebuild(self) -> None:
        self.elements.clear()

        self.elements.append(
            Label(
                pygame.Rect(72, 26, 620, 40),
                "All Cognitive Formats & Missions",
                self.assets,
                role="xl",
                bold=True,
            )
        )
        self.elements.append(
            Label(
                pygame.Rect(72, 66, 720, 24),
                "Launch a specific challenge format, a mixed multi-format session, or a Dual-Task mission.",
                self.assets,
                role="sm",
                color_key="cyan",
            )
        )
        self.elements.append(
            Button(
                pygame.Rect(WINDOW_WIDTH - 252, 28, 180, 44),
                "Back to Dashboard",
                self.assets,
                self.sound,
                on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
                variant="secondary",
            )
        )

        # Module Tabs (4 tabs including Dual-Task Missions)
        tabs = [
            ("Memory Matrix", "cyan", "diamond"),
            ("Logic Lab", "purple", "triangle"),
            ("Focus Rush", "blue", "circle"),
            ("Dual-Task Missions", "warning", "diamond"),
        ]
        tab_w = (WINDOW_WIDTH - 144 - 36) // 4
        for idx, (t_name, _accent, badge) in enumerate(tabs):
            tx = 72 + idx * (tab_w + 12)
            active = self.selected_tab == t_name
            self.elements.append(
                Button(
                    pygame.Rect(tx, 104, tab_w, 44),
                    t_name,
                    self.assets,
                    self.sound,
                    on_click=lambda tn=t_name: self._set_tab(tn),
                    variant="primary" if active else "secondary",
                    role="sm",
                    shape_badge=badge,
                )
            )

        # Play Mode Row (for single-task games)
        if self.selected_tab != "Dual-Task Missions":
            mode_bar = pygame.Rect(72, 160, WINDOW_WIDTH - 144, 48)
            self.elements.append(Card(mode_bar, self.assets, accent_key="cyan"))
            self.elements.append(
                Label(
                    pygame.Rect(mode_bar.x + 18, mode_bar.y + 10, 180, 28),
                    "Play Mode:",
                    self.assets,
                    role="sm",
                    bold=True,
                )
            )
            modes = [PLAY_MODE_ADAPTIVE, PLAY_MODE_TRAINING, PLAY_MODE_CHALLENGE]
            for i, m in enumerate(modes):
                self.elements.append(
                    Button(
                        pygame.Rect(mode_bar.x + 190 + i * 190, mode_bar.y + 6, 176, 36),
                        m,
                        self.assets,
                        self.sound,
                        on_click=lambda mk=m: self._set_play_mode(mk),
                        variant="primary" if self.selected_play_mode == m else "secondary",
                        role="sm",
                    )
                )

            # Mixed Mode Quick-Launch Button on right side of bar
            state_map = {
                "Memory Matrix": STATE_MEMORY_MATRIX,
                "Logic Lab": STATE_LOGIC_LAB,
                "Focus Rush": STATE_FOCUS_RUSH,
            }
            target_st = state_map[self.selected_tab]
            self.elements.append(
                Button(
                    pygame.Rect(mode_bar.right - 254, mode_bar.y + 6, 238, 36),
                    "Start Mixed Formats",
                    self.assets,
                    self.sound,
                    on_click=lambda st=target_st: self._start_format(st, mixed=True),
                    variant="primary",
                    role="sm",
                    shape_badge="diamond",
                )
            )

        # Format / Mission Cards Grid
        grid_top = 224 if self.selected_tab != "Dual-Task Missions" else 168
        items_spec: list[tuple[str, str, str, str]] = []

        if self.selected_tab == "Memory Matrix":
            descs = {
                "Classic Grid": "Recall highlighted tile locations on an expanding spatial matrix.",
                "Sequence Memory": "Memorize and tap tiles in the exact numerical order shown.",
                "Reverse Recall": "Reconstruct the highlighted sequence from last tile to first.",
                "Distractor Memory": "Hold your target pattern steady through an interference flash.",
                "Dual-Rule Memory": "Filter symbols and recall only tiles matching the target shape.",
                "Rotated Grid": "Mentally rotate the pattern 90° clockwise before recalling.",
            }
            for fmt in ALL_MEMORY_FORMATS:
                items_spec.append((fmt, descs.get(fmt, ""), STATE_MEMORY_MATRIX, "cyan"))

        elif self.selected_tab == "Logic Lab":
            descs = {
                "Sequence Completion": "Deduce the arithmetic step rule and complete the series.",
                "Matrix Deduction": "Solve row-and-column proportional relationships in a 3×3 grid.",
                "Odd-One-Out": "Spot the number violating the shared divisibility rule.",
                "Rule-Shift Challenge": "Adapt quickly as target selection criteria shift mid-session.",
                "Conditional Logic": "Evaluate IF/THEN expressions under live time pressure.",
            }
            for fmt in ALL_LOGIC_FORMATS:
                items_spec.append((fmt, descs.get(fmt, ""), STATE_LOGIC_LAB, "purple"))

        elif self.selected_tab == "Focus Rush":
            descs = {
                FORMAT_TARGET_HUNT: "Track and click moving shape-color targets while ignoring distractors.",
                FORMAT_CHANGING_RULE: "Pivot immediately when the active target rule flips mid-wave.",
                FORMAT_INHIBITION_TRIAL: "Click all items except the forbidden shape-color combination.",
                FORMAT_RAPID_STREAM: "React with SPACE or click only when the target stimulus flashes.",
            }
            for fmt in ALL_FOCUS_FORMATS:
                items_spec.append((fmt, descs.get(fmt, ""), STATE_FOCUS_RUSH, "blue"))

        else:
            descs = {
                "Memory + Symbol": "Recall spatial grid patterns while pressing SPACE on peripheral symbol matches.",
                "Focus + Count": "Select drifting arena targets while tallying peripheral symbol appearances.",
                "Sequence + Signal": "Solve number sequences while responding to secondary alert badges.",
            }
            for m_name in ALL_DUAL_MISSIONS:
                items_spec.append((m_name, descs.get(m_name, ""), STATE_DUAL_TASK, "warning"))

        cols = 3
        card_w = (WINDOW_WIDTH - 144 - 32) // cols
        card_h = 206
        for idx, (title, desc, target_state, accent) in enumerate(items_spec):
            row = idx // cols
            col = idx % cols
            cx = 72 + col * (card_w + 16)
            cy = grid_top + row * (card_h + 18)
            rect = pygame.Rect(cx, cy, card_w, card_h)
            self.elements.append(Card(rect, self.assets, accent_key=accent))
            self.elements.append(
                Label(
                    pygame.Rect(cx + 20, cy + 16, card_w - 40, 28),
                    title,
                    self.assets,
                    role="md",
                    bold=True,
                )
            )
            self.elements.append(
                Label(
                    pygame.Rect(cx + 20, cy + 50, card_w - 40, 78),
                    desc,
                    self.assets,
                    role="sm",
                    color_key="text_secondary",
                    wrap=True,
                )
            )
            self.elements.append(
                Button(
                    pygame.Rect(cx + 20, rect.bottom - 52, card_w - 40, 38),
                    "Launch",
                    self.assets,
                    self.sound,
                    on_click=lambda st=target_state, fn=title: self._start_format(
                        st, fmt=fn, mixed=False
                    ),
                    variant="primary",
                    role="sm",
                )
            )

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.change_screen(STATE_DASHBOARD)
            return True
        return super().handle_event(event)