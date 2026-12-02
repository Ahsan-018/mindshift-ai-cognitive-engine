# """Local player profile creation and selection screen."""

# from typing import Any, Dict, List
# import pygame

# from core.constants import (
#     STATE_DASHBOARD,
#     STATE_INSTRUCTIONS,
#     STATE_SETTINGS,
#     WINDOW_WIDTH,
# )
# from ui.components import Button, Card, Label, draw_shape_badge
# from ui.screens import BaseScreen


# class ProfileScreen(BaseScreen):
#     """Allows creating a new local profile or selecting an existing one."""

#     MAX_NAME_LEN = 18

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.players: List[Dict[str, Any]] = []
#         self.input_text: str = ""
#         self.input_active: bool = True
#         self.cursor_timer: float = 0.0
#         self.profile_buttons: List[Button] = []
#         self.rebuild_layout()

#     def on_enter(self) -> None:
#         self.players = self.app.db.list_players()
#         self.input_active = True
#         self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         self.players = self.app.db.list_players()

#         self.header_lbl = Label(
#             pygame.Rect(124, 42, 600, 44),
#             "Player Profiles",
#             role="title",
#             bold=True,
#         )
#         self.sub_lbl = Label(
#             pygame.Rect(64, 92, 760, 26),
#             "Select an existing local profile or create a new one. All data stays offline on this PC.",
#             role="sm",
#             color_key="text_sec",
#         )

#         self.settings_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 290, 48, 108, 40),
#             "Settings",
#             on_click=lambda: self.app.change_screen(STATE_SETTINGS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )
#         self.help_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 170, 48, 106, 40),
#             "Guide",
#             on_click=lambda: self.app.change_screen(STATE_INSTRUCTIONS),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="circle",
#             role="sm",
#         )

#         # Left column: Create New Profile
#         self.create_card = Card(pygame.Rect(64, 148, 490, 480), accent_key="cyan")
#         self.create_title = Label(
#             pygame.Rect(114, 174, 408, 32),
#             "Create New Profile",
#             role="lg",
#             bold=True,
#             color_key="cyan",
#         )
#         self.name_prompt = Label(
#             pygame.Rect(92, 222, 430, 24),
#             "Enter Player Name (2-18 characters):",
#             role="sm",
#             color_key="text_sec",
#         )
#         self.input_rect = pygame.Rect(92, 256, 434, 46)
#         self.hint_lbl = Label(
#             pygame.Rect(92, 312, 434, 44),
#             "Tip: Type your name and press Enter, or click Create Profile.",
#             role="xs",
#             color_key="text_sec",
#             wrap=True,
#         )
#         self.create_btn = Button(
#             pygame.Rect(92, 372, 220, 46),
#             "Create Profile",
#             on_click=self._create_profile,
#             variant="primary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#         )

#         # Right column: Existing Profiles
#         self.list_card = Card(pygame.Rect(584, 148, 632, 480), accent_key="blue")
#         self.list_title = Label(
#             pygame.Rect(634, 174, 548, 32),
#             f"Saved Profiles ({len(self.players)})",
#             role="lg",
#             bold=True,
#             color_key="text",
#         )
#         self.empty_lbl = Label(
#             pygame.Rect(612, 236, 560, 48),
#             "No profiles saved yet. Create your first profile on the left to begin.",
#             role="sm",
#             color_key="text_sec",
#             wrap=True,
#         )

#         self.profile_buttons = []
#         for idx, p in enumerate(self.players[:6]):
#             row_y = 224 + idx * 62
#             label = f"{p['username']}   •   Level {p['player_level']} ({p['total_xp']} XP)"
#             btn = Button(
#                 pygame.Rect(612, row_y, 576, 50),
#                 label,
#                 on_click=lambda pl=p: self._select_player(pl),
#                 variant="secondary",
#                 sound=self.app.sound,
#                 icon_shape="circle",
#                 align="left",
#             )
#             self.profile_buttons.append(btn)

#         self.set_focus_list(
#             [self.create_btn] + self.profile_buttons + [self.settings_btn, self.help_btn]
#         )

#     def _create_profile(self) -> None:
#         clean = self.input_text.strip()
#         if len(clean) < 2:
#             self.app.sound.play("wrong")
#             self.app.toast.show("Please enter at least 2 characters.", kind="warning")
#             return
#         created = self.app.db.create_player(clean)
#         if created is None:
#             self.app.sound.play("wrong")
#             self.app.toast.show("Profile name already exists or is invalid.", kind="error")
#             return
#         self.input_text = ""
#         self.app.sound.play("correct")
#         self._select_player(created)

#     def _select_player(self, player: Dict[str, Any]) -> None:
#         self.app.current_player = player
#         self.app.settings.set("last_player_id", int(player["player_id"]))
#         self.app.toast.show(f"Welcome, {player['username']}!", kind="success")
#         self.app.change_screen(STATE_DASHBOARD)

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.handle_focus_keys(event):
#             return

#         if event.type == pygame.KEYDOWN:
#             if event.key == pygame.K_ESCAPE:
#                 if self.app.current_player is not None:
#                     self.app.change_screen(STATE_DASHBOARD)
#                 else:
#                     self.app.quit()
#                 return

#             if self.input_active:
#                 if event.key == pygame.K_BACKSPACE:
#                     self.input_text = self.input_text[:-1]
#                     return
#                 if event.key == pygame.K_RETURN and not any(
#                     w.focused for w in self.focus_list
#                 ):
#                     self._create_profile()
#                     return
#                 if (
#                     event.unicode
#                     and event.unicode.isprintable()
#                     and len(self.input_text) < self.MAX_NAME_LEN
#                 ):
#                     if event.unicode.isalnum() or event.unicode in (" ", "_", "-"):
#                         self.input_text += event.unicode
#                         return

#         if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
#             self.input_active = self.input_rect.collidepoint(event.pos)

#         self.create_btn.handle_event(event)
#         self.settings_btn.handle_event(event)
#         self.help_btn.handle_event(event)
#         for btn in self.profile_buttons:
#             if btn.handle_event(event):
#                 return

#     def update(self, dt: float) -> None:
#         self.cursor_timer = (self.cursor_timer + dt) % 1.0

#     def draw(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         logo = assets.get_logo(48)
#         surface.blit(logo, (64, 38))
#         self.header_lbl.draw(surface, assets, settings)
#         self.sub_lbl.draw(surface, assets, settings)

#         self.settings_btn.draw(surface, assets, settings)
#         self.help_btn.draw(surface, assets, settings)

#         # Left card
#         self.create_card.draw(surface, assets, settings)
#         draw_shape_badge(surface, "diamond", (98, 190), theme["cyan"], radius=6)
#         self.create_title.draw(surface, assets, settings)
#         self.name_prompt.draw(surface, assets, settings)

#         # Text input box
#         border_col = theme["cyan"] if self.input_active else theme["border"]
#         box_panel = assets.get_rounded_panel(
#             self.input_rect.width,
#             self.input_rect.height,
#             theme["secondary"],
#             border_col,
#             border_width=2,
#             radius=8,
#         )
#         surface.blit(box_panel, self.input_rect.topleft)

#         font = assets.get_font("md", bold=False)
#         cursor = "|" if (self.input_active and self.cursor_timer < 0.55) else ""
#         if self.input_text:
#             txt = font.render(self.input_text + cursor, True, theme["text"])
#         else:
#             txt = font.render("Type player name..." + cursor, True, theme["text_sec"])
#         surface.blit(
#             txt,
#             (self.input_rect.left + 14, self.input_rect.centery - txt.get_height() // 2),
#         )

#         self.hint_lbl.draw(surface, assets, settings)
#         self.create_btn.draw(surface, assets, settings)

#         # Right card
#         self.list_card.draw(surface, assets, settings)
#         draw_shape_badge(surface, "circle", (618, 190), theme["blue"], radius=6)
#         self.list_title.draw(surface, assets, settings)
#         if not self.profile_buttons:
#             self.empty_lbl.draw(surface, assets, settings)
#         else:
#             for btn in self.profile_buttons:
#                 btn.draw(surface, assets, settings)

"""Local player profile creation and selection screen."""

from typing import Any, Dict, List
import pygame

from core.constants import (
    STATE_DASHBOARD,
    STATE_INSTRUCTIONS,
    STATE_SETTINGS,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, Label, draw_shape_badge
from ui.screens import BaseScreen


class ProfileScreen(BaseScreen):
    """Allows creating a new local profile or selecting an existing one."""

    MAX_NAME_LEN = 18

    def __init__(self, app) -> None:
        super().__init__(app)
        self.players: List[Dict[str, Any]] = []
        self.input_text: str = ""
        self.input_active: bool = True
        self.cursor_timer: float = 0.0
        self.profile_buttons: List[Button] = []
        self.rebuild_layout()

    def on_enter(self) -> None:
        self.players = self.app.db.list_players()
        self.input_active = True
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        self.players = self.app.db.list_players()

        self.header_lbl = Label(
            pygame.Rect(122, 34, 540, 40),
            "Player Profiles",
            role="xl",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(122, 74, 540, 24),
            "Select a local profile or create a new one.",
            role="sm",
            color_key="cyan",
        )

        self.settings_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 294, 40, 112, 40),
            "Settings",
            on_click=lambda: self.app.change_screen(STATE_SETTINGS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )
        self.help_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 170, 40, 106, 40),
            "Guide",
            on_click=lambda: self.app.change_screen(STATE_INSTRUCTIONS),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="circle",
            role="sm",
        )

        card_y = 126
        card_h = 468

        # Left column: Create New Profile
        self.create_card = Card(pygame.Rect(64, card_y, 490, card_h), accent_key="cyan")
        self.create_title = Label(
            pygame.Rect(114, card_y + 24, 408, 30),
            "New Profile",
            role="lg",
            bold=True,
            color_key="cyan",
        )
        self.name_prompt = Label(
            pygame.Rect(92, card_y + 72, 430, 24),
            "Player Name (2–18 characters)",
            role="sm",
            color_key="text_sec",
        )
        self.input_rect = pygame.Rect(92, card_y + 104, 434, 46)
        self.hint_lbl = Label(
            pygame.Rect(92, card_y + 160, 434, 24),
            "Press Enter or click Create Profile.",
            role="xs",
            color_key="text_sec",
        )
        self.create_btn = Button(
            pygame.Rect(92, card_y + 206, 210, 44),
            "Create Profile",
            on_click=self._create_profile,
            variant="primary",
            sound=self.app.sound,
            icon_shape="diamond",
            role="sm",
        )

        # Right column: Existing Profiles
        self.list_card = Card(pygame.Rect(584, card_y, 632, card_h), accent_key="blue")
        self.list_title = Label(
            pygame.Rect(634, card_y + 24, 548, 30),
            f"Saved Profiles ({len(self.players)})",
            role="lg",
            bold=True,
            color_key="text",
        )
        self.empty_lbl = Label(
            pygame.Rect(612, card_y + 78, 560, 44),
            "No saved profiles yet. Create one on the left to start.",
            role="sm",
            color_key="text_sec",
            wrap=True,
        )

        self.profile_buttons = []
        for idx, p in enumerate(self.players[:6]):
            row_y = card_y + 74 + idx * 60
            label = f"{p['username']}   •   Lvl {p['player_level']} ({p['total_xp']:,} XP)"
            btn = Button(
                pygame.Rect(612, row_y, 576, 48),
                label,
                on_click=lambda pl=p: self._select_player(pl),
                variant="secondary",
                sound=self.app.sound,
                icon_shape="circle",
                align="left",
                role="sm",
            )
            self.profile_buttons.append(btn)

        self.set_focus_list(
            [self.create_btn] + self.profile_buttons + [self.settings_btn, self.help_btn]
        )

    def _create_profile(self) -> None:
        clean = self.input_text.strip()
        if len(clean) < 2:
            self.app.sound.play("wrong")
            self.app.toast.show("Enter at least 2 characters.", kind="warning")
            return
        res = self.app.db.create_player(clean)
        if isinstance(res, tuple):
            ok, msg, created = res
        else:
            created = res
            ok = created is not None
            msg = "Profile name already exists or is invalid."
        if not ok or created is None:
            self.app.sound.play("wrong")
            self.app.toast.show(msg, kind="error")
            return
        self.input_text = ""
        self.app.sound.play("correct")
        self._select_player(created)

    def _select_player(self, player: Dict[str, Any]) -> None:
        self.app.current_player = player
        self.app.settings.set("last_player_id", int(player["player_id"]))
        self.app.toast.show(f"Welcome, {player['username']}!", kind="success")
        self.app.change_screen(STATE_DASHBOARD)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.handle_focus_keys(event):
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.app.current_player is not None:
                    self.app.change_screen(STATE_DASHBOARD)
                else:
                    self.app.quit()
                return

            if self.input_active:
                if event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                    return
                if event.key == pygame.K_RETURN and not any(
                    w.focused for w in self.focus_list
                ):
                    self._create_profile()
                    return
                if (
                    event.unicode
                    and event.unicode.isprintable()
                    and len(self.input_text) < self.MAX_NAME_LEN
                ):
                    if event.unicode.isalnum() or event.unicode in (" ", "_", "-"):
                        self.input_text += event.unicode
                        return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.input_active = self.input_rect.collidepoint(event.pos)

        self.create_btn.handle_event(event)
        self.settings_btn.handle_event(event)
        self.help_btn.handle_event(event)
        for btn in self.profile_buttons:
            if btn.handle_event(event):
                return

    def update(self, dt: float) -> None:
        self.cursor_timer = (self.cursor_timer + dt) % 1.0

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        logo = assets.get_logo(46)
        surface.blit(logo, (64, 38))
        self.header_lbl.draw(surface, assets, settings)
        self.sub_lbl.draw(surface, assets, settings)

        self.settings_btn.draw(surface, assets, settings)
        self.help_btn.draw(surface, assets, settings)

        # Left card
        self.create_card.draw(surface, assets, settings)
        draw_shape_badge(surface, "diamond", (98, 166), theme["cyan"], radius=6)
        self.create_title.draw(surface, assets, settings)
        self.name_prompt.draw(surface, assets, settings)

        # Text input box
        border_col = theme["cyan"] if self.input_active else theme["border"]
        box_panel = assets.get_rounded_panel(
            self.input_rect.width,
            self.input_rect.height,
            theme["secondary"],
            border_col,
            border_width=2,
            radius=8,
        )
        surface.blit(box_panel, self.input_rect.topleft)

        font = assets.get_font("md", bold=False)
        cursor = "|" if (self.input_active and self.cursor_timer < 0.55) else ""
        if self.input_text:
            txt = font.render(self.input_text + cursor, True, theme["text"])
        else:
            txt = font.render("Type player name..." + cursor, True, theme["text_sec"])
        surface.blit(
            txt,
            (self.input_rect.left + 14, self.input_rect.centery - txt.get_height() // 2),
        )

        self.hint_lbl.draw(surface, assets, settings)
        self.create_btn.draw(surface, assets, settings)

        # Right card
        self.list_card.draw(surface, assets, settings)
        draw_shape_badge(surface, "circle", (618, 166), theme["blue"], radius=6)
        self.list_title.draw(surface, assets, settings)
        if not self.profile_buttons:
            self.empty_lbl.draw(surface, assets, settings)
        else:
            for btn in self.profile_buttons:
                btn.draw(surface, assets, settings)