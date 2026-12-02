# """Learnability and system transparency instructions screen."""

# import pygame

# from core.constants import (
#     STATE_DASHBOARD,
#     STATE_PROFILE,
#     WINDOW_WIDTH,
# )
# from ui.components import Button, Card, Label
# from ui.screens import BaseScreen


# class InstructionsScreen(BaseScreen):
#     """Explains the three cognitive modules, adaptive interaction engine, and HCI controls."""

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.rebuild_layout()

#     def _go_back(self) -> None:
#         if self.app.current_player is not None:
#             self.app.change_screen(STATE_DASHBOARD)
#         else:
#             self.app.change_screen(STATE_PROFILE)

#     def rebuild_layout(self) -> None:
#         self.title_lbl = Label(
#             pygame.Rect(64, 36, 620, 44),
#             "How MindShift 2.0 Works",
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

#         # Top banner card: Adaptive Challenge Engine
#         self.engine_card = Card(pygame.Rect(64, 108, WINDOW_WIDTH - 128, 168), accent_key="cyan")
#         self.engine_title = Label(
#             pygame.Rect(92, 126, WINDOW_WIDTH - 184, 30),
#             "Transparent Adaptive Challenge Engine (Player-Controlled)",
#             role="lg",
#             bold=True,
#             color_key="cyan",
#         )
#         self.engine_body = Label(
#             pygame.Rect(92, 164, WINDOW_WIDTH - 184, 96),
#             "Instead of silently raising speed or grid size, MindShift observes gameplay patterns "
#             "(such as response latency, sequence order slips, or distraction errors) and recommends "
#             "a new interaction format—like Reverse Recall, Rule-Switch Prompts, or Dual-Task Checks. "
#             "Every recommendation states why it was suggested and lets you Accept, Keep Current, or Try Another.",
#             role="sm",
#             color_key="text",
#             wrap=True,
#         )

#         # 3 Module Cards
#         col_w = (WINDOW_WIDTH - 128 - 32) // 3
#         modules = [
#             (
#                 "1. Memory Matrix",
#                 "Observe highlighted grid tiles and reconstruct patterns. Adapts across "
#                 "Standard Recall, Reverse Order, and Distractor-Filtered formats.",
#                 "cyan",
#             ),
#             (
#                 "2. Logic Lab",
#                 "Evaluate symbolic rules, sequence progressions, and relational grids. "
#                 "Adapts across Deduction, Rule-Inversion, and Missing-Operator formats.",
#                 "purple",
#             ),
#             (
#                 "3. Focus Rush",
#                 "Respond to target shapes and cues while inhibiting distractors. "
#                 "Adapts across Go/No-Go, Stroop Conflict, and Tempo-Shift formats.",
#                 "blue",
#             ),
#         ]
#         self.mod_cards = []
#         self.mod_labels = []
#         for idx, (m_title, m_desc, acc) in enumerate(modules):
#             mx = 64 + idx * (col_w + 16)
#             self.mod_cards.append(Card(pygame.Rect(mx, 300, col_w, 204), accent_key=acc))
#             self.mod_labels.append(
#                 Label(
#                     pygame.Rect(mx + 20, 318, col_w - 40, 30),
#                     m_title,
#                     role="lg",
#                     bold=True,
#                     color_key=acc,
#                 )
#             )
#             self.mod_labels.append(
#                 Label(
#                     pygame.Rect(mx + 20, 356, col_w - 40, 130),
#                     m_desc,
#                     role="sm",
#                     color_key="text_sec",
#                     wrap=True,
#                 )
#             )

#         # Bottom Accessibility & Controls Card
#         self.ctrl_card = Card(pygame.Rect(64, 526, WINDOW_WIDTH - 128, 130), accent_key="success")
#         self.ctrl_title = Label(
#             pygame.Rect(92, 544, 600, 28),
#             "Accessibility & Keyboard Shortcuts",
#             role="md",
#             bold=True,
#             color_key="success",
#         )
#         self.ctrl_body = Label(
#             pygame.Rect(92, 578, WINDOW_WIDTH - 184, 66),
#             "• High-Contrast Mode & 3 Text Sizes in Settings apply immediately across all screens.   "
#             "• All visual cues pair distinct geometric shapes with color.   "
#             "• Navigation: Tab / Shift+Tab to focus, Enter / Space to select, Esc to go back or pause.",
#             role="sm",
#             color_key="text",
#             wrap=True,
#         )

#         self.set_focus_list([self.back_btn])

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.handle_focus_keys(event):
#             return
#         if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#             self._go_back()
#             return
#         self.back_btn.handle_event(event)

#     def draw(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings

#         self.title_lbl.draw(surface, assets, settings)
#         self.back_btn.draw(surface, assets, settings)

#         self.engine_card.draw(surface, assets, settings)
#         self.engine_title.draw(surface, assets, settings)
#         self.engine_body.draw(surface, assets, settings)

#         for card in self.mod_cards:
#             card.draw(surface, assets, settings)
#         for lbl in self.mod_labels:
#             lbl.draw(surface, assets, settings)

#         self.ctrl_card.draw(surface, assets, settings)
#         self.ctrl_title.draw(surface, assets, settings)
#         self.ctrl_body.draw(surface, assets, settings)

"""Learnability and system transparency instructions screen."""

import pygame

from core.constants import (
    STATE_DASHBOARD,
    STATE_PROFILE,
    WINDOW_WIDTH,
)
from ui.components import Button, Card, Label
from ui.screens import BaseScreen


class InstructionsScreen(BaseScreen):
    """Explains the cognitive modules, adaptive interaction engine, and HCI controls."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.rebuild_layout()

    def _go_back(self) -> None:
        if self.app.current_player is not None:
            self.app.change_screen(STATE_DASHBOARD)
        else:
            self.app.change_screen(STATE_PROFILE)

    def rebuild_layout(self) -> None:
        self.title_lbl = Label(
            pygame.Rect(64, 30, 520, 40),
            "How MindShift AI Works",
            role="xl",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(64, 72, 620, 24),
            "Adaptive cognitive training with transparent player control.",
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

        # Top banner card: Adaptive Challenge Engine
        self.engine_card = Card(pygame.Rect(64, 114, WINDOW_WIDTH - 128, 126), accent_key="cyan")
        self.engine_title = Label(
            pygame.Rect(88, 128, WINDOW_WIDTH - 176, 28),
            "Adaptive Challenge Engine",
            role="md",
            bold=True,
            color_key="cyan",
        )
        self.engine_body = Label(
            pygame.Rect(88, 160, WINDOW_WIDTH - 176, 68),
            "Tracks accuracy, latency, and error types across rounds to suggest a new challenge format "
            "with a clear explanation. You stay in control: Accept, Keep Current, or Try Another.",
            role="sm",
            color_key="text_sec",
            wrap=True,
        )

        # 4 Cognitive Module Cards
        col_w = (WINDOW_WIDTH - 128 - 42) // 4
        modules = [
            (
                "Memory Matrix",
                "Reconstruct spatial and ordered tile patterns.\n\nFormats: Position, Sequential, Distractor.",
                "cyan",
            ),
            (
                "Logic Lab",
                "Deduce numeric rules and dual shape-color cycles.\n\nFormats: Sequence, Missing #, Symbolic.",
                "purple",
            ),
            (
                "Focus Rush",
                "React to target cues while filtering distractors.\n\nFormats: Target Scan, Filter, Rule Shift.",
                "blue",
            ),
            (
                "Dual-Task",
                "Pair a primary cognitive task with live side-panel monitoring to train divided attention.",
                "warning",
            ),
        ]
        self.mod_cards = []
        self.mod_labels = []
        for idx, (m_title, m_desc, acc) in enumerate(modules):
            mx = 64 + idx * (col_w + 14)
            self.mod_cards.append(Card(pygame.Rect(mx, 258, col_w, 214), accent_key=acc))
            self.mod_labels.append(
                Label(
                    pygame.Rect(mx + 18, 274, col_w - 36, 28),
                    m_title,
                    role="md",
                    bold=True,
                    color_key=acc,
                )
            )
            clean_desc = m_desc.replace("\n\n", " ")
            self.mod_labels.append(
                Label(
                    pygame.Rect(mx + 18, 310, col_w - 36, 146),
                    clean_desc,
                    role="sm",
                    color_key="text_sec",
                    wrap=True,
                )
            )

        # Bottom Accessibility & Controls Card
        self.ctrl_card = Card(pygame.Rect(64, 490, WINDOW_WIDTH - 128, 134), accent_key="success")
        self.ctrl_title = Label(
            pygame.Rect(88, 506, 600, 26),
            "Accessibility & Controls",
            role="md",
            bold=True,
            color_key="success",
        )
        self.ctrl_rows = [
            Label(
                pygame.Rect(88, 538, WINDOW_WIDTH - 176, 24),
                "• Display: High-contrast palette and 3 text scales apply immediately in Settings.",
                role="sm",
                color_key="text_sec",
            ),
            Label(
                pygame.Rect(88, 566, WINDOW_WIDTH - 176, 24),
                "• Dual Coding: Every status and target cue pairs distinct geometric shapes with color.",
                role="sm",
                color_key="text_sec",
            ),
            Label(
                pygame.Rect(88, 594, WINDOW_WIDTH - 176, 24),
                "• Keyboard: Tab / Shift+Tab to focus, Enter / Space to activate, Esc to pause or return.",
                role="sm",
                color_key="text_sec",
            ),
        ]

        self.set_focus_list([self.back_btn])

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.handle_focus_keys(event):
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._go_back()
            return
        self.back_btn.handle_event(event)

    def draw(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings

        self.title_lbl.draw(surface, assets, settings)
        self.sub_lbl.draw(surface, assets, settings)
        self.back_btn.draw(surface, assets, settings)

        self.engine_card.draw(surface, assets, settings)
        self.engine_title.draw(surface, assets, settings)
        self.engine_body.draw(surface, assets, settings)

        for card in self.mod_cards:
            card.draw(surface, assets, settings)
        for lbl in self.mod_labels:
            lbl.draw(surface, assets, settings)

        self.ctrl_card.draw(surface, assets, settings)
        self.ctrl_title.draw(surface, assets, settings)
        for row in self.ctrl_rows:
            row.draw(surface, assets, settings)