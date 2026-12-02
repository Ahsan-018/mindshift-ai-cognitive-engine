# """Accessibility, Audio, Adaptive Engine, and Data Management Settings screen."""

# from typing import List, Optional
# import pygame

# from core.constants import (
#     STATE_DASHBOARD,
#     STATE_PROFILE,
#     WINDOW_WIDTH,
# )
# from ui.components import Button, Card, ConfirmDialog, Label, Slider, Toggle
# from ui.screens import BaseScreen


# class SettingsScreen(BaseScreen):
#     """Provides immediate control over accessibility, audio, animations, and progress reset."""

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.confirm_dialog: Optional[ConfirmDialog] = None
#         self.size_buttons: List[Button] = []
#         self.rebuild_layout()

#     def on_enter(self) -> None:
#         self.confirm_dialog = None
#         self.rebuild_layout()

#     def _go_back(self) -> None:
#         if self.app.current_player is not None:
#             self.app.change_screen(STATE_DASHBOARD)
#         else:
#             self.app.change_screen(STATE_PROFILE)

#     def _on_toggle_sound(self, val: bool) -> None:
#         self.app.settings.set("sound", val)
#         self.app.sound.sync_settings()

#     def _on_toggle_music(self, val: bool) -> None:
#         self.app.settings.set("music", val)
#         self.app.sound.sync_settings()

#     def _on_volume_change(self, val: float) -> None:
#         self.app.settings.set("volume", val)
#         self.app.sound.sync_settings()

#     def _on_toggle_hc(self, val: bool) -> None:
#         self.app.settings.set("high_contrast", val)
#         self.app.assets.clear_surface_cache()
#         self.rebuild_layout()

#     def _on_set_text_size(self, size_key: str) -> None:
#         self.app.settings.set("text_size", size_key)
#         self.rebuild_layout()

#     def _on_toggle_anim(self, val: bool) -> None:
#         self.app.settings.set("animations", val)

#     def _on_toggle_adaptive(self, val: bool) -> None:
#         self.app.settings.set("adaptive_suggestions", val)

#     def _open_reset_confirm(self) -> None:
#         if self.app.current_player is None:
#             self.app.toast.show("Select a player profile first.", kind="warning")
#             return
#         name = self.app.current_player["username"]
#         self.confirm_dialog = ConfirmDialog(
#             title="Reset Player Progress?",
#             message=(
#                 f"This permanently deletes all sessions, attempts, adaptations, and XP "
#                 f"for '{name}'. This action cannot be undone."
#             ),
#             confirm_label="Reset Data",
#             cancel_label="Cancel",
#             on_confirm=self._confirm_reset,
#             on_cancel=self._close_confirm,
#             sound=self.app.sound,
#         )

#     def _close_confirm(self) -> None:
#         self.confirm_dialog = None

#     def _confirm_reset(self) -> None:
#         self.confirm_dialog = None
#         if self.app.current_player is None:
#             return
#         pid = int(self.app.current_player["player_id"])
#         ok = self.app.db.reset_player_progress(pid)
#         if ok:
#             self.app.current_player = self.app.db.get_player(pid)
#             self.app.sound.play("complete")
#             self.app.toast.show("Player progress has been reset.", kind="success")
#         else:
#             self.app.sound.play("wrong")
#             self.app.toast.show("Unable to reset progress.", kind="error")

#     def rebuild_layout(self) -> None:
#         s = self.app.settings

#         self.title_lbl = Label(
#             pygame.Rect(64, 36, 480, 44),
#             "Settings & Accessibility",
#             role="title",
#             bold=True,
#         )
#         self.back_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 204, 42, 140, 42),
#             "Back (Esc)",
#             on_click=self._go_back,
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )

#         # Left Column: Audio & Engine
#         self.left_card = Card(pygame.Rect(64, 108, 560, 548), accent_key="blue")
#         self.audio_hdr = Label(
#             pygame.Rect(92, 130, 500, 30),
#             "Audio & Adaptive Engine",
#             role="lg",
#             bold=True,
#             color_key="cyan",
#         )

#         self.sound_lbl = Label(pygame.Rect(92, 180, 320, 32), "UI & Feedback Sound Effects", role="md")
#         self.sound_toggle = Toggle(
#             pygame.Rect(450, 180, 68, 32),
#             value=bool(s.get("sound", True)),
#             on_change=self._on_toggle_sound,
#             sound=self.app.sound,
#         )

#         self.music_lbl = Label(pygame.Rect(92, 236, 320, 32), "Ambient Focus Audio", role="md")
#         self.music_toggle = Toggle(
#             pygame.Rect(450, 236, 68, 32),
#             value=bool(s.get("music", True)),
#             on_change=self._on_toggle_music,
#             sound=self.app.sound,
#         )

#         self.vol_lbl = Label(pygame.Rect(92, 294, 220, 32), "Master Volume", role="md")
#         self.vol_slider = Slider(
#             pygame.Rect(310, 294, 210, 32),
#             value=float(s.get("volume", 0.75)),
#             on_change=self._on_volume_change,
#         )

#         self.adaptive_lbl = Label(
#             pygame.Rect(92, 362, 340, 32),
#             "Adaptive Format Suggestions",
#             role="md",
#         )
#         self.adaptive_toggle = Toggle(
#             pygame.Rect(450, 362, 68, 32),
#             value=bool(s.get("adaptive_suggestions", True)),
#             on_change=self._on_toggle_adaptive,
#             sound=self.app.sound,
#         )
#         self.adaptive_hint = Label(
#             pygame.Rect(92, 400, 490, 44),
#             "Recommends alternative interaction formats with transparent reasoning and player choice.",
#             role="xs",
#             color_key="text_sec",
#             wrap=True,
#         )

#         # Danger Zone inside Left Card
#         self.reset_lbl = Label(
#             pygame.Rect(92, 482, 490, 26),
#             "Profile Data Management",
#             role="md",
#             bold=True,
#             color_key="error",
#         )
#         has_player = self.app.current_player is not None
#         self.reset_btn = Button(
#             pygame.Rect(92, 520, 250, 44),
#             "Reset Player Progress",
#             on_click=self._open_reset_confirm,
#             variant="danger",
#             disabled=not has_player,
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#         )

#         # Right Column: Visual & Accessibility
#         self.right_card = Card(pygame.Rect(656, 108, 560, 548), accent_key="cyan")
#         self.a11y_hdr = Label(
#             pygame.Rect(684, 130, 500, 30),
#             "Visual & Accessibility",
#             role="lg",
#             bold=True,
#             color_key="cyan",
#         )

#         self.hc_lbl = Label(
#             pygame.Rect(684, 180, 340, 32),
#             "High-Contrast Mode",
#             role="md",
#         )
#         self.hc_toggle = Toggle(
#             pygame.Rect(1042, 180, 68, 32),
#             value=bool(s.get("high_contrast", False)),
#             on_change=self._on_toggle_hc,
#             sound=self.app.sound,
#         )
#         self.hc_hint = Label(
#             pygame.Rect(684, 218, 490, 42),
#             "Maximizes luminance contrast, sharpens borders, and pairs shapes with color cues.",
#             role="xs",
#             color_key="text_sec",
#             wrap=True,
#         )

#         self.anim_lbl = Label(
#             pygame.Rect(684, 280, 340, 32),
#             "Screen Fade Animations",
#             role="md",
#         )
#         self.anim_toggle = Toggle(
#             pygame.Rect(1042, 280, 68, 32),
#             value=bool(s.get("animations", True)),
#             on_change=self._on_toggle_anim,
#             sound=self.app.sound,
#         )

#         self.text_lbl = Label(
#             pygame.Rect(684, 346, 480, 30),
#             "Interface Text Size (Applies Immediately)",
#             role="md",
#             bold=True,
#         )

#         current_size = s.get("text_size", "medium")
#         self.size_buttons = []
#         for idx, (key, display) in enumerate(
#             [("small", "Small"), ("medium", "Medium"), ("large", "Large")]
#         ):
#             bx = 684 + idx * 164
#             btn = Button(
#                 pygame.Rect(bx, 390, 150, 46),
#                 display,
#                 on_click=lambda k=key: self._on_set_text_size(k),
#                 variant="primary" if current_size == key else "secondary",
#                 sound=self.app.sound,
#                 icon_shape="diamond" if current_size == key else None,
#                 role="sm",
#             )
#             self.size_buttons.append(btn)

#         self.kbd_lbl = Label(
#             pygame.Rect(684, 468, 490, 150),
#             "Keyboard Controls: Press Tab / Shift+Tab to move focus across controls, "
#             "Enter or Space to activate switches and buttons, Left/Right arrows on sliders, "
#             "and Esc to return.",
#             role="sm",
#             color_key="text_sec",
#             wrap=True,
#         )

#         self.set_focus_list(
#             [
#                 self.sound_toggle,
#                 self.music_toggle,
#                 self.vol_slider,
#                 self.adaptive_toggle,
#                 self.reset_btn,
#                 self.hc_toggle,
#                 self.anim_toggle,
#                 *self.size_buttons,
#                 self.back_btn,
#             ]
#         )

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.confirm_dialog is not None:
#             self.confirm_dialog.handle_event(event)
#             return

#         if self.handle_focus_keys(event):
#             return

#         if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#             self._go_back()
#             return

#         widgets = [
#             self.back_btn,
#             self.sound_toggle,
#             self.music_toggle,
#             self.vol_slider,
#             self.adaptive_toggle,
#             self.reset_btn,
#             self.hc_toggle,
#             self.anim_toggle,
#             *self.size_buttons,
#         ]
#         for w in widgets:
#             if w.handle_event(event):
#                 return

#     def draw(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings

#         self.title_lbl.draw(surface, assets, settings)
#         self.back_btn.draw(surface, assets, settings)

#         self.left_card.draw(surface, assets, settings)
#         self.audio_hdr.draw(surface, assets, settings)
#         self.sound_lbl.draw(surface, assets, settings)
#         self.sound_toggle.draw(surface, assets, settings)
#         self.music_lbl.draw(surface, assets, settings)
#         self.music_toggle.draw(surface, assets, settings)
#         self.vol_lbl.draw(surface, assets, settings)
#         self.vol_slider.draw(surface, assets, settings)
#         self.adaptive_lbl.draw(surface, assets, settings)
#         self.adaptive_toggle.draw(surface, assets, settings)
#         self.adaptive_hint.draw(surface, assets, settings)
#         self.reset_lbl.draw(surface, assets, settings)
#         self.reset_btn.draw(surface, assets, settings)

#         self.right_card.draw(surface, assets, settings)
#         self.a11y_hdr.draw(surface, assets, settings)
#         self.hc_lbl.draw(surface, assets, settings)
#         self.hc_toggle.draw(surface, assets, settings)
#         self.hc_hint.draw(surface, assets, settings)
#         self.anim_lbl.draw(surface, assets, settings)
#         self.anim_toggle.draw(surface, assets, settings)
#         self.text_lbl.draw(surface, assets, settings)
#         for btn in self.size_buttons:
#             btn.draw(surface, assets, settings)
#         self.kbd_lbl.draw(surface, assets, settings)

#         if self.confirm_dialog is not None:
#             self.confirm_dialog.draw(surface, assets, settings)
"""Accessibility, Audio, Adaptive Engine, and Data Management Settings screen."""

from typing import List, Optional
import pygame

from core.constants import (
    STATE_DASHBOARD,
    STATE_PROFILE,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, ConfirmDialog, Label, Slider, Toggle
from ui.screens import BaseScreen


class SettingsScreen(BaseScreen):
    """Provides immediate control over accessibility, audio, animations, and progress reset."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.confirm_dialog: Optional[ConfirmDialog] = None
        self.size_buttons: List[Button] = []
        self.rebuild_layout()

    def on_enter(self) -> None:
        self.confirm_dialog = None
        self.rebuild_layout()

    def _go_back(self) -> None:
        if self.app.current_player is not None:
            self.app.change_screen(STATE_DASHBOARD)
        else:
            self.app.change_screen(STATE_PROFILE)

    def _on_toggle_sound(self, val: bool) -> None:
        self.app.settings.set("sound", val)
        self.app.sound.sync_settings()

    def _on_toggle_music(self, val: bool) -> None:
        self.app.settings.set("music", val)
        self.app.sound.sync_settings()

    def _on_volume_change(self, val: float) -> None:
        self.app.settings.set("volume", val)
        self.app.sound.sync_settings()

    def _on_toggle_hc(self, val: bool) -> None:
        self.app.settings.set("high_contrast", val)
        self.app.assets.clear_surface_cache()
        self.rebuild_layout()

    def _on_set_text_size(self, size_key: str) -> None:
        self.app.settings.set("text_size", size_key)
        self.rebuild_layout()

    def _on_toggle_anim(self, val: bool) -> None:
        self.app.settings.set("animations", val)

    def _on_toggle_adaptive(self, val: bool) -> None:
        self.app.settings.set("adaptive_suggestions", val)

    def _open_reset_confirm(self) -> None:
        if self.app.current_player is None:
            self.app.toast.show("Select a player profile first.", kind="warning")
            return
        name = self.app.current_player["username"]
        self.confirm_dialog = ConfirmDialog(
            title="Reset Player Progress?",
            message=(
                f"Permanently delete all sessions, scores, adaptations, and XP "
                f"for '{name}'? This cannot be undone."
            ),
            confirm_label="Reset Data",
            cancel_label="Cancel",
            on_confirm=self._confirm_reset,
            on_cancel=self._close_confirm,
            sound=self.app.sound,
        )

    def _close_confirm(self) -> None:
        self.confirm_dialog = None

    def _confirm_reset(self) -> None:
        self.confirm_dialog = None
        if self.app.current_player is None:
            return
        pid = int(self.app.current_player["player_id"])
        ok = self.app.db.reset_player_progress(pid)
        if ok:
            self.app.current_player = self.app.db.get_player(pid)
            self.app.sound.play("complete")
            self.app.toast.show("Player progress reset.", kind="success")
        else:
            self.app.sound.play("wrong")
            self.app.toast.show("Unable to reset progress.", kind="error")

    def rebuild_layout(self) -> None:
        s = self.app.settings

        self.title_lbl = Label(
            pygame.Rect(64, 30, 480, 40),
            "Settings",
            role="xl",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(64, 72, 560, 24),
            "Configure audio, adaptive engine behavior, and accessibility.",
            role="sm",
            color_key="cyan",
        )
        self.back_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 204, 34, 140, 40),
            "Back",
            on_click=self._go_back,
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )

        card_y = 114
        card_h = 508

        # Left Column: Audio & Engine
        self.left_card = Card(pygame.Rect(64, card_y, 560, card_h), accent_key="blue")
        self.audio_hdr = Label(
            pygame.Rect(92, card_y + 20, 500, 28),
            "Audio & Engine",
            role="md",
            bold=True,
            color_key="cyan",
        )

        self.sound_lbl = Label(pygame.Rect(92, card_y + 66, 320, 32), "Sound Effects", role="md")
        self.sound_toggle = Toggle(
            pygame.Rect(450, card_y + 66, 68, 32),
            value=bool(s.get("sound", True)),
            on_change=self._on_toggle_sound,
            sound=self.app.sound,
        )

        self.music_lbl = Label(pygame.Rect(92, card_y + 118, 320, 32), "Ambient Audio", role="md")
        self.music_toggle = Toggle(
            pygame.Rect(450, card_y + 118, 68, 32),
            value=bool(s.get("music", True)),
            on_change=self._on_toggle_music,
            sound=self.app.sound,
        )

        self.vol_lbl = Label(pygame.Rect(92, card_y + 172, 200, 32), "Master Volume", role="md")
        self.vol_slider = Slider(
            pygame.Rect(310, card_y + 172, 210, 32),
            value=float(s.get("volume", 0.75)),
            on_change=self._on_volume_change,
        )

        self.adaptive_lbl = Label(
            pygame.Rect(92, card_y + 234, 340, 32),
            "Adaptive Suggestions",
            role="md",
        )
        self.adaptive_toggle = Toggle(
            pygame.Rect(450, card_y + 234, 68, 32),
            value=bool(s.get("adaptive_suggestions", True)),
            on_change=self._on_toggle_adaptive,
            sound=self.app.sound,
        )
        self.adaptive_hint = Label(
            pygame.Rect(92, card_y + 270, 490, 38),
            "Suggests tailored challenge formats between rounds with transparent reasoning.",
            role="xs",
            color_key="text_sec",
            wrap=True,
        )

        # Danger Zone inside Left Card
        self.left_divider_y = card_y + 332
        self.reset_lbl = Label(
            pygame.Rect(92, card_y + 350, 490, 26),
            "Data Management",
            role="md",
            bold=True,
            color_key="error",
        )
        self.reset_hint = Label(
            pygame.Rect(92, card_y + 380, 490, 34),
            "Clear all saved sessions, scores, and XP for the active profile.",
            role="xs",
            color_key="text_sec",
            wrap=True,
        )
        has_player = self.app.current_player is not None
        self.reset_btn = Button(
            pygame.Rect(92, card_y + 424, 224, 42),
            "Reset Progress",
            on_click=self._open_reset_confirm,
            variant="danger",
            disabled=not has_player,
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
        )

        # Right Column: Visual & Accessibility
        self.right_card = Card(pygame.Rect(656, card_y, 560, card_h), accent_key="cyan")
        self.a11y_hdr = Label(
            pygame.Rect(684, card_y + 20, 500, 28),
            "Display & Accessibility",
            role="md",
            bold=True,
            color_key="cyan",
        )

        self.hc_lbl = Label(
            pygame.Rect(684, card_y + 66, 340, 32),
            "High Contrast",
            role="md",
        )
        self.hc_toggle = Toggle(
            pygame.Rect(1042, card_y + 66, 68, 32),
            value=bool(s.get("high_contrast", False)),
            on_change=self._on_toggle_hc,
            sound=self.app.sound,
        )
        self.hc_hint = Label(
            pygame.Rect(684, card_y + 102, 490, 38),
            "Maximizes luminance contrast, sharpens borders, and pairs shapes with color cues.",
            role="xs",
            color_key="text_sec",
            wrap=True,
        )

        self.anim_lbl = Label(
            pygame.Rect(684, card_y + 162, 340, 32),
            "Screen Transitions",
            role="md",
        )
        self.anim_toggle = Toggle(
            pygame.Rect(1042, card_y + 162, 68, 32),
            value=bool(s.get("animations", True)),
            on_change=self._on_toggle_anim,
            sound=self.app.sound,
        )

        self.text_lbl = Label(
            pygame.Rect(684, card_y + 224, 480, 28),
            "Text Scale",
            role="md",
            bold=True,
        )

        current_size = s.get("text_size", "medium")
        self.size_buttons = []
        for idx, (key, display) in enumerate(
            [("small", "Small"), ("medium", "Medium"), ("large", "Large")]
        ):
            bx = 684 + idx * 164
            btn = Button(
                pygame.Rect(bx, card_y + 262, 150, 42),
                display,
                on_click=lambda k=key: self._on_set_text_size(k),
                variant="primary" if current_size == key else "secondary",
                sound=self.app.sound,
                icon_shape="diamond" if current_size == key else None,
                role="sm",
            )
            self.size_buttons.append(btn)

        self.right_divider_y = card_y + 332
        self.kbd_hdr = Label(
            pygame.Rect(684, card_y + 350, 490, 26),
            "Keyboard Navigation",
            role="md",
            bold=True,
            color_key="text",
        )
        self.kbd_row1 = Label(
            pygame.Rect(684, card_y + 382, 490, 24),
            "Tab / Shift+Tab: Move focus   •   Enter / Space: Activate",
            role="xs",
            color_key="text_sec",
        )
        self.kbd_row2 = Label(
            pygame.Rect(684, card_y + 408, 490, 24),
            "Left / Right: Adjust sliders   •   Esc: Go back or pause",
            role="xs",
            color_key="text_sec",
        )

        self.set_focus_list(
            [
                self.sound_toggle,
                self.music_toggle,
                self.vol_slider,
                self.adaptive_toggle,
                self.reset_btn,
                self.hc_toggle,
                self.anim_toggle,
                *self.size_buttons,
                self.back_btn,
            ]
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.confirm_dialog is not None:
            self.confirm_dialog.handle_event(event)
            return

        if self.handle_focus_keys(event):
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._go_back()
            return

        widgets = [
            self.back_btn,
            self.sound_toggle,
            self.music_toggle,
            self.vol_slider,
            self.adaptive_toggle,
            self.reset_btn,
            self.hc_toggle,
            self.anim_toggle,
            *self.size_buttons,
        ]
        for w in widgets:
            if w.handle_event(event):
                return

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        self.title_lbl.draw(surface, assets, settings)
        self.sub_lbl.draw(surface, assets, settings)
        self.back_btn.draw(surface, assets, settings)

        self.left_card.draw(surface, assets, settings)
        pygame.draw.line(
            surface,
            theme["border"],
            (92, self.left_divider_y),
            (596, self.left_divider_y),
            1,
        )
        self.audio_hdr.draw(surface, assets, settings)
        self.sound_lbl.draw(surface, assets, settings)
        self.sound_toggle.draw(surface, assets, settings)
        self.music_lbl.draw(surface, assets, settings)
        self.music_toggle.draw(surface, assets, settings)
        self.vol_lbl.draw(surface, assets, settings)
        self.vol_slider.draw(surface, assets, settings)
        self.adaptive_lbl.draw(surface, assets, settings)
        self.adaptive_toggle.draw(surface, assets, settings)
        self.adaptive_hint.draw(surface, assets, settings)
        self.reset_lbl.draw(surface, assets, settings)
        self.reset_hint.draw(surface, assets, settings)
        self.reset_btn.draw(surface, assets, settings)

        self.right_card.draw(surface, assets, settings)
        pygame.draw.line(
            surface,
            theme["border"],
            (684, self.right_divider_y),
            (1188, self.right_divider_y),
            1,
        )
        self.a11y_hdr.draw(surface, assets, settings)
        self.hc_lbl.draw(surface, assets, settings)
        self.hc_toggle.draw(surface, assets, settings)
        self.hc_hint.draw(surface, assets, settings)
        self.anim_lbl.draw(surface, assets, settings)
        self.anim_toggle.draw(surface, assets, settings)
        self.text_lbl.draw(surface, assets, settings)
        for btn in self.size_buttons:
            btn.draw(surface, assets, settings)
        self.kbd_hdr.draw(surface, assets, settings)
        self.kbd_row1.draw(surface, assets, settings)
        self.kbd_row2.draw(surface, assets, settings)

        if self.confirm_dialog is not None:
            self.confirm_dialog.draw(surface, assets, settings)