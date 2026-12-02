# """Transparent Adaptation History log showing past recommendations, reasons, and player decisions."""

# from typing import Any, Dict, List
# import pygame

# from core.constants import STATE_DASHBOARD, WINDOW_WIDTH
# from ui.components import Button, Card, Label, draw_shape_badge
# from ui.screens import BaseScreen


# class AdaptationHistoryScreen(BaseScreen):
#     """Displays recorded Adaptive Challenge Engine suggestions and player choices."""

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.records: List[Dict[str, Any]] = []
#         self.rebuild_layout()

#     def on_enter(self) -> None:
#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             self.records = self.app.db.get_adaptations(pid, limit=7)
#         else:
#             self.records = []
#         self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         self.title_lbl = Label(
#             pygame.Rect(64, 36, 680, 44),
#             "Adaptation Decision History",
#             role="title",
#             bold=True,
#         )
#         self.sub_lbl = Label(
#             pygame.Rect(64, 86, 820, 26),
#             "Every adaptive format suggestion, its rule explanation, and your chosen response are logged here.",
#             role="sm",
#             color_key="cyan",
#         )
#         self.back_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 204, 42, 140, 42),
#             "Back (Esc)",
#             on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )

#         self.row_cards: List[Card] = []
#         self.row_labels: List[Label] = []
#         self.row_badges: List[tuple] = []

#         if not self.records:
#             self.empty_card = Card(
#                 pygame.Rect(64, 148, WINDOW_WIDTH - 128, 160), accent_key="blue"
#             )
#             self.empty_lbl = Label(
#                 pygame.Rect(92, 196, WINDOW_WIDTH - 184, 60),
#                 "No adaptive recommendations logged yet. Play a session in Adaptive Mode to generate personalized format suggestions.",
#                 role="md",
#                 color_key="text_sec",
#                 wrap=True,
#             )
#         else:
#             for idx, rec in enumerate(self.records[:6]):
#                 ry = 136 + idx * 90
#                 decision = str(rec.get("player_decision", "rejected")).lower()
#                 is_acc = decision == "accepted"
#                 acc_key = "success" if is_acc else "warning"
#                 shape = "circle" if is_acc else "square"
#                 dec_text = "ACCEPTED" if is_acc else "KEPT CURRENT"

#                 self.row_cards.append(
#                     Card(pygame.Rect(64, ry, WINDOW_WIDTH - 128, 78), accent_key=acc_key)
#                 )
#                 self.row_badges.append((90, ry + 26, shape, acc_key))
#                 header = (
#                     f"{rec.get('previous_challenge', '')}  ->  "
#                     f"{rec.get('recommended_challenge', '')}   [{dec_text}]"
#                 )
#                 self.row_labels.append(
#                     Label(
#                         pygame.Rect(110, ry + 10, WINDOW_WIDTH - 340, 26),
#                         header,
#                         role="sm",
#                         bold=True,
#                         color_key="text",
#                     )
#                 )
#                 self.row_labels.append(
#                     Label(
#                         pygame.Rect(WINDOW_WIDTH - 230, ry + 10, 146, 26),
#                         str(rec.get("created_at", "")),
#                         role="xs",
#                         mono=True,
#                         color_key="text_sec",
#                         align="right",
#                     )
#                 )
#                 self.row_labels.append(
#                     Label(
#                         pygame.Rect(110, ry + 38, WINDOW_WIDTH - 196, 30),
#                         str(rec.get("reason", "")),
#                         role="xs",
#                         color_key="text_sec",
#                     )
#                 )

#         self.set_focus_list([self.back_btn])

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.handle_focus_keys(event):
#             return
#         if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#             self.app.change_screen(STATE_DASHBOARD)
#             return
#         self.back_btn.handle_event(event)

#     def draw(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         self.title_lbl.draw(surface, assets, settings)
#         self.sub_lbl.draw(surface, assets, settings)
#         self.back_btn.draw(surface, assets, settings)

#         if not self.records:
#             self.empty_card.draw(surface, assets, settings)
#             self.empty_lbl.draw(surface, assets, settings)
#             return

#         for card in self.row_cards:
#             card.draw(surface, assets, settings)
#         for bx, by, shape, acc_key in self.row_badges:
#             draw_shape_badge(surface, shape, (bx, by), theme[acc_key], radius=6)
#         for lbl in self.row_labels:
#             lbl.draw(surface, assets, settings)
"""Transparent Adaptation History log showing past recommendations, reasons, and player decisions."""

from typing import Any, Dict, List
import pygame

from core.constants import STATE_DASHBOARD, WINDOW_WIDTH
from ui.components import Button, Card, Label, draw_shape_badge
from ui.screens import BaseScreen


def _format_challenge_label(raw: str) -> str:
    text = str(raw or "").strip()
    if not text:
        return "Standard"
    if ":" in text:
        mod, fmt = text.split(":", 1)
        mod_clean = mod.replace("_", " ").title()
        fmt_clean = fmt.replace("_", " ").title()
        return f"{mod_clean} ({fmt_clean})"
    if "(" in text and text.endswith(")"):
        head, tail = text[:-1].split("(", 1)
        return f"{head.strip()} ({tail.replace('_', ' ').title()})"
    return text.replace("_", " ").title()


class AdaptationHistoryScreen(BaseScreen):
    """Displays recorded Adaptive Challenge Engine suggestions and player choices."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.records: List[Dict[str, Any]] = []
        self.rebuild_layout()

    def on_enter(self) -> None:
        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            self.records = self.app.db.get_adaptations(pid, limit=6)
        else:
            self.records = []
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        accepted_cnt = sum(
            1 for r in self.records if str(r.get("player_decision", "")).lower() == "accepted"
        )
        sub_text = (
            f"{len(self.records)} Logged Recommendations  •  {accepted_cnt} Accepted"
            if self.records
            else "Transparent audit log of Adaptive Engine recommendations and decisions."
        )

        self.title_lbl = Label(
            pygame.Rect(64, 30, 560, 40),
            "Adaptation Log",
            role="xl",
            bold=True,
        )
        self.sub_lbl = Label(
            pygame.Rect(64, 74, 760, 24),
            sub_text,
            role="sm",
            color_key="cyan",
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

        self.row_cards: List[Card] = []
        self.row_labels: List[Label] = []
        self.row_badges: List[tuple] = []

        if not self.records:
            self.empty_card = Card(
                pygame.Rect(64, 124, WINDOW_WIDTH - 128, 120), accent_key="blue"
            )
            self.empty_lbl = Label(
                pygame.Rect(92, 162, WINDOW_WIDTH - 184, 44),
                "No adaptations logged yet. Play any module in Adaptive Mode to receive tailored challenge suggestions.",
                role="sm",
                color_key="text_sec",
                wrap=True,
            )
        else:
            for idx, rec in enumerate(self.records[:6]):
                ry = 122 + idx * 96
                decision = str(rec.get("player_decision", "rejected")).lower()
                is_acc = decision == "accepted"
                acc_key = "success" if is_acc else "warning"
                shape = "circle" if is_acc else "square"
                dec_text = "ACCEPTED" if is_acc else "KEPT CURRENT"

                prev_str = _format_challenge_label(rec.get("previous_challenge", ""))
                next_str = _format_challenge_label(rec.get("recommended_challenge", ""))
                ts_str = str(rec.get("timestamp") or rec.get("created_at") or "")

                self.row_cards.append(
                    Card(pygame.Rect(64, ry, WINDOW_WIDTH - 128, 84), accent_key=acc_key)
                )
                self.row_badges.append((88, ry + 26, shape, acc_key))
                self.row_labels.append(
                    Label(
                        pygame.Rect(108, ry + 12, WINDOW_WIDTH - 460, 26),
                        f"{prev_str}   →   {next_str}",
                        role="sm",
                        bold=True,
                        color_key="text",
                    )
                )
                self.row_labels.append(
                    Label(
                        pygame.Rect(WINDOW_WIDTH - 340, ry + 12, 118, 26),
                        dec_text,
                        role="xs",
                        bold=True,
                        mono=True,
                        color_key=acc_key,
                        align="right",
                    )
                )
                self.row_labels.append(
                    Label(
                        pygame.Rect(WINDOW_WIDTH - 214, ry + 12, 132, 26),
                        ts_str[:16],
                        role="xs",
                        mono=True,
                        color_key="text_sec",
                        align="right",
                    )
                )
                self.row_labels.append(
                    Label(
                        pygame.Rect(108, ry + 42, WINDOW_WIDTH - 192, 34),
                        str(rec.get("reason", "")),
                        role="xs",
                        color_key="text_sec",
                        wrap=True,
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
        self.back_btn.draw(surface, assets, settings)

        if not self.records:
            self.empty_card.draw(surface, assets, settings)
            self.empty_lbl.draw(surface, assets, settings)
            return

        for card in self.row_cards:
            card.draw(surface, assets, settings)
        for bx, by, shape, acc_key in self.row_badges:
            draw_shape_badge(surface, shape, (bx, by), theme[acc_key], radius=6)
        for lbl in self.row_labels:
            lbl.draw(surface, assets, settings)