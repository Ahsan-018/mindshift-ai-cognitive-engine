"""Achievements showcase screen displaying all 12 persistent milestones and unlock timestamps."""

from typing import Dict, List
import pygame

from core.constants import (
    ACHIEVEMENTS_CATALOG,
    STATE_DASHBOARD,
    STATE_PROFILE,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, Label, ProgressBar, draw_shape_badge
from ui.screens import BaseScreen


class AchievementsScreen(BaseScreen):
    """Displays unlocked and locked achievements stored in SQLite for the active player."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.unlocked_map: Dict[str, str] = {}
        self.rebuild_layout()

    def on_enter(self) -> None:
        if self.app.current_player is None:
            self.app.change_screen(STATE_PROFILE)
            return
        pid = int(self.app.current_player["player_id"])
        self.app.db.evaluate_and_unlock_achievements(pid)
        rows = self.app.db.get_achievements(pid)
        self.unlocked_map = {str(r["title"]): str(r["unlocked_at"]) for r in rows}
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        total = len(ACHIEVEMENTS_CATALOG)
        unlocked_count = sum(
            1 for item in ACHIEVEMENTS_CATALOG if item["title"] in self.unlocked_map
        )

        self.title_lbl = Label(
            pygame.Rect(64, 30, 520, 40),
            "Achievements",
            role="xl",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(64, 74, 420, 24),
            f"{unlocked_count} of {total} Milestones Unlocked",
            role="sm",
            bold=True,
            color_key="success",
        )
        self.prog_bar = ProgressBar(
            pygame.Rect(64, 104, 420, 18),
            value=unlocked_count / max(1, total),
            color_key="success",
            show_label=True,
        )
        self.back_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 204, 34, 140, 40),
            "Back",
            on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )

        cols = 3
        grid_w = WINDOW_WIDTH - 128
        card_w = (grid_w - 32) // cols
        card_h = 124
        self.cards: List[Card] = []
        self.labels: List[Label] = []
        self.badges: List[tuple] = []

        for idx, item in enumerate(ACHIEVEMENTS_CATALOG):
            r = idx // cols
            c = idx % cols
            cx = 64 + c * (card_w + 16)
            cy = 144 + r * (card_h + 14)
            is_unlocked = item["title"] in self.unlocked_map
            acc = item["accent"] if is_unlocked else "border"
            self.cards.append(
                Card(pygame.Rect(cx, cy, card_w, card_h), accent_key=acc, elevated=is_unlocked)
            )
            self.badges.append(
                (item["shape"], (cx + 28, cy + 32), acc if is_unlocked else "text_muted")
            )
            self.labels.append(
                Label(
                    pygame.Rect(cx + 48, cy + 16, card_w - 64, 28),
                    item["title"],
                    role="md",
                    bold=True,
                    color_key=item["accent"] if is_unlocked else "text",
                )
            )
            self.labels.append(
                Label(
                    pygame.Rect(cx + 18, cy + 48, card_w - 36, 44),
                    item["desc"],
                    role="xs",
                    color_key="text" if is_unlocked else "text_sec",
                    wrap=True,
                )
            )
            status_txt = (
                f"UNLOCKED  •  {self.unlocked_map[item['title']][:10]}"
                if is_unlocked
                else "LOCKED"
            )
            self.labels.append(
                Label(
                    pygame.Rect(cx + 18, cy + 96, card_w - 36, 18),
                    status_txt,
                    role="xs",
                    bold=is_unlocked,
                    mono=True,
                    color_key="success" if is_unlocked else "text_muted",
                )
            )

        self.set_focus_list([self.back_btn])

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.handle_focus_keys(event):
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.change_screen(STATE_DASHBOARD)
            return
        self.back_btn.handle_event(event)

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        self.title_lbl.draw(surface, assets, settings)
        self.sub_lbl.draw(surface, assets, settings)
        self.prog_bar.draw(surface, assets, settings)
        self.back_btn.draw(surface, assets, settings)

        for card in self.cards:
            card.draw(surface, assets, settings)
        for shape, pos, col_key in self.badges:
            draw_shape_badge(surface, shape, pos, theme[col_key], radius=10)
        for lbl in self.labels:
            lbl.draw(surface, assets, settings)