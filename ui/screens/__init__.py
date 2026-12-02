"""Base Screen interface and screen registry exports."""

from typing import TYPE_CHECKING, List
import pygame

if TYPE_CHECKING:
    from core.game import GameApp
    from ui.components import UIWidget


class BaseScreen:
    """Base class for all application screens with built-in Tab focus cycling."""

    def __init__(self, app: "GameApp") -> None:
        self.app = app
        self.focus_list: List["UIWidget"] = []
        self.focus_index: int = -1

    def on_enter(self) -> None:
        """Called whenever this screen becomes active."""
        self.rebuild_layout()

    def on_exit(self) -> None:
        """Called before leaving this screen."""
        pass

    def rebuild_layout(self) -> None:
        """Construct/reposition widgets when theme or text size changes."""
        pass

    def set_focus_list(self, widgets: List["UIWidget"]) -> None:
        self.focus_list = [w for w in widgets if w.focusable and w.visible]
        for w in self.focus_list:
            w.focused = False
        self.focus_index = -1

    def cycle_focus(self, reverse: bool = False) -> None:
        self.focus_list = [w for w in self.focus_list if w.focusable and w.visible]
        if not self.focus_list:
            return
        for w in self.focus_list:
            w.focused = False
        step = -1 if reverse else 1
        self.focus_index = (self.focus_index + step) % len(self.focus_list)
        self.focus_list[self.focus_index].focused = True

    def handle_focus_keys(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
            reverse = bool(event.mod & pygame.KMOD_SHIFT)
            self.cycle_focus(reverse=reverse)
            return True
        return False

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        pass