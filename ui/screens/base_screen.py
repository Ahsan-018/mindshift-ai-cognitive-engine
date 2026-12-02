"""Abstract base screen providing shared access to app services and UI element dispatch."""

from __future__ import annotations

from typing import TYPE_CHECKING
import pygame

from ui.components import UIElement

if TYPE_CHECKING:
    from core.asset_manager import AssetManager
    from core.game import GameApp
    from core.sound import SoundManager
    from database.db_manager import DatabaseManager
    from ui.components import ToastManager


class BaseScreen:
    """Common lifecycle and event/draw dispatch for all MindShift 2.0 screens."""

    def __init__(self, app: GameApp) -> None:
        self.app = app
        self.elements: list[UIElement] = []

    @property
    def assets(self) -> AssetManager:
        return self.app.assets

    @property
    def sound(self) -> SoundManager:
        return self.app.sound

    @property
    def db(self) -> DatabaseManager:
        return self.app.db

    @property
    def toast(self) -> ToastManager:
        return self.app.toast

    def on_enter(self) -> None:
        """Called whenever this screen becomes active."""
        self.rebuild()

    def rebuild(self) -> None:
        """Construct or refresh screen UI elements."""
        self.elements.clear()

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Forward input events to UI elements in top-to-bottom order."""
        for element in reversed(self.elements):
            if element.handle_event(event):
                return True
        return False

    def update(self, dt: float) -> None:
        """Advance animations and timers for all active UI elements."""
        for element in self.elements:
            element.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        """Clear background and render all registered UI elements."""
        surface.fill(self.assets.colors["bg"])
        for element in self.elements:
            element.draw(surface)