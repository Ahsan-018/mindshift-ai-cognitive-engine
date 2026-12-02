"""Animated Splash Screen with logo and progress bar."""

import pygame

from core.constants import (
    APP_TITLE,
    APP_VERSION,
    STATE_DASHBOARD,
    STATE_PROFILE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from ui.components import Label, ProgressBar
from ui.screens import BaseScreen


class SplashScreen(BaseScreen):
    """Startup screen introducing MindShift 2.0 before routing to Profile/Dashboard."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.elapsed = 0.0
        self.duration = 1.4
        self.routed = False
        self.rebuild_layout()

    def on_enter(self) -> None:
        self.elapsed = 0.0
        self.routed = False
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        self.title_lbl = Label(
            pygame.Rect(cx - 260, cy + 16, 520, 48),
            APP_TITLE,
            role="title",
            bold=True,
            color_key="text",
            align="center",
        )
        self.sub_lbl = Label(
            pygame.Rect(cx - 320, cy + 68, 640, 28),
            "Adaptive Cognitive Interaction Training Engine",
            role="md",
            color_key="cyan",
            align="center",
        )
        self.status_lbl = Label(
            pygame.Rect(cx - 240, cy + 148, 480, 24),
            "Initializing local SQLite storage & audio synthesizer...",
            role="xs",
            color_key="text_sec",
            align="center",
        )
        self.ver_lbl = Label(
            pygame.Rect(WINDOW_WIDTH - 180, WINDOW_HEIGHT - 36, 160, 24),
            f"v{APP_VERSION} • Offline",
            role="xs",
            mono=True,
            color_key="text_sec",
            align="right",
        )
        self.progress = ProgressBar(
            pygame.Rect(cx - 210, cy + 116, 420, 16), value=0.0, color_key="cyan"
        )

    def _finish(self) -> None:
        if self.routed:
            return
        self.routed = True
        last_id = self.app.settings.get("last_player_id")
        if last_id is not None:
            player = self.app.db.get_player(last_id)
            if player:
                self.app.current_player = player
                self.app.change_screen(STATE_DASHBOARD)
                return
        self.app.change_screen(STATE_PROFILE)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self._finish()

    def update(self, dt: float) -> None:
        if not self.app.settings.get("animations", True):
            self._finish()
            return
        self.elapsed += dt
        ratio = min(1.0, self.elapsed / self.duration)
        self.progress.set_value(ratio)
        if ratio >= 1.0:
            self._finish()

    def draw(self, surface: pygame.Surface) -> None:
        logo = self.app.assets.get_logo(112)
        surface.blit(logo, logo.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 58)))
        self.title_lbl.draw(surface, self.app.assets, self.app.settings)
        self.sub_lbl.draw(surface, self.app.assets, self.app.settings)
        self.progress.draw(surface, self.app.assets, self.app.settings)
        self.status_lbl.draw(surface, self.app.assets, self.app.settings)
        self.ver_lbl.draw(surface, self.app.assets, self.app.settings)