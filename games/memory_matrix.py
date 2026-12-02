# """Memory Matrix module supporting Training, Adaptive (between-round recommendations), and Challenge modes."""

# from datetime import datetime, timezone
# import random
# from typing import Any, Dict, List, Optional, Tuple
# import pygame

# from core.constants import (
#     PLAY_MODE_ADAPTIVE,
#     PLAY_MODE_CHALLENGE,
#     PLAY_MODE_TRAINING,
#     STATE_DASHBOARD,
#     STATE_RESULTS,
#     WINDOW_WIDTH,
# )
# from ui.components import (
#     AdaptiveRecommendationCard,
#     Button,
#     Card,
#     ConfirmDialog,
#     Label,
#     ProgressBar,
#     draw_shape_badge,
# )
# from ui.screens import BaseScreen
# from utils.scoring import compute_session_summary, compute_trial_points


# FORMAT_POSITION = "position_recall"
# FORMAT_SEQUENTIAL = "sequential_recall"
# FORMAT_DISTRACTOR = "distractor_memory"

# FORMAT_META: Dict[str, Dict[str, str]] = {
#     FORMAT_POSITION: {
#         "title": "Position Recall",
#         "short": "Position",
#         "accent": "cyan",
#         "shape": "diamond",
#         "desc": "Memorize all highlighted target tiles on the grid, then click every target tile once hidden.",
#     },
#     FORMAT_SEQUENTIAL: {
#         "title": "Sequential Recall",
#         "short": "Sequential",
#         "accent": "purple",
#         "shape": "circle",
#         "desc": "Watch tiles light up one by one in sequence, then reproduce the exact order from first to last.",
#     },
#     FORMAT_DISTRACTOR: {
#         "title": "Distractor Memory",
#         "short": "Distractor",
#         "accent": "warning",
#         "shape": "triangle",
#         "desc": "Select ONLY the Cyan Diamond target tiles and ignore Amber Triangle distractors.",
#     },
# }

# ROUND_CONFIGS = [
#     {"grid": 3, "targets": 3, "memorize": 2.2, "distractors": 2, "recall_limit": 14.0},
#     {"grid": 3, "targets": 4, "memorize": 2.3, "distractors": 2, "recall_limit": 15.0},
#     {"grid": 4, "targets": 4, "memorize": 2.5, "distractors": 3, "recall_limit": 16.0},
#     {"grid": 4, "targets": 5, "memorize": 2.6, "distractors": 4, "recall_limit": 18.0},
#     {"grid": 5, "targets": 6, "memorize": 2.8, "distractors": 5, "recall_limit": 20.0},
#     {"grid": 6, "targets": 7, "memorize": 3.0, "distractors": 6, "recall_limit": 22.0},
# ]


# class MemoryMatrixScreen(BaseScreen):
#     """Playable Memory Matrix screen with Adaptive Mode, Training Mode, and Challenge Mode."""

#     TOTAL_ROUNDS = 6

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.selected_format: str = FORMAT_POSITION
#         self.play_mode: str = PLAY_MODE_TRAINING
#         self.pace_modifier: str = "normal"  # normal | relaxed
#         self.phase: str = "select"  # select | tutorial | memorize | recall | feedback | adaptive_prompt | paused
#         self.previous_phase: str = "recall"

#         # Round & Challenge Mode state
#         self.round_index: int = 0
#         self.score: int = 0
#         self.streak: int = 0
#         self.best_streak: int = 0
#         self.lives_remaining: int = 2
#         self.attempts: List[Dict[str, Any]] = []
#         self.session_started_at: str = ""

#         # Grid & tile state
#         self.grid_size: int = 3
#         self.target_cells: List[Tuple[int, int]] = []
#         self.distractor_cells: List[Tuple[int, int]] = []
#         self.selected_cells: List[Tuple[int, int]] = []
#         self.tile_rects: Dict[Tuple[int, int], pygame.Rect] = {}
#         self.tile_anim: Dict[Tuple[int, int], float] = {}

#         # Timing state
#         self.phase_timer: float = 0.0
#         self.memorize_duration: float = 2.2
#         self.recall_time_limit: float = 15.0
#         self.recall_elapsed: float = 0.0
#         self.seq_step_index: int = 0
#         self.seq_step_duration: float = 0.75

#         # Feedback & Modals
#         self.feedback_text: str = ""
#         self.feedback_color_key: str = "success"
#         self.feedback_timer: float = 0.0
#         self.exit_dialog: Optional[ConfirmDialog] = None
#         self.adaptive_card: Optional[AdaptiveRecommendationCard] = None
#         self.format_buttons: List[Button] = []
#         self.rebuild_layout()

#     def configure_launch(
#         self,
#         play_mode: str = PLAY_MODE_TRAINING,
#         fmt: Optional[str] = None,
#         pace_modifier: str = "normal",
#         auto_start: bool = False,
#     ) -> None:
#         self.play_mode = play_mode
#         self.pace_modifier = pace_modifier
#         if fmt and fmt in FORMAT_META:
#             self.selected_format = fmt
#         self._auto_start_pending = auto_start

#     def set_initial_format(self, fmt: str) -> None:
#         if fmt in FORMAT_META:
#             self.selected_format = fmt

#     def on_enter(self) -> None:
#         self.exit_dialog = None
#         self.adaptive_card = None
#         if getattr(self, "_auto_start_pending", False):
#             self._auto_start_pending = False
#             self._start_session()
#             return
#         self.phase = "select"
#         self.rebuild_layout()

#     def _start_session(self) -> None:
#         self.round_index = 0
#         self.score = 0
#         self.streak = 0
#         self.best_streak = 0
#         self.lives_remaining = 2
#         self.attempts = []
#         self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
#         self.app.adaptive_tracker.reset()

#         if not self.app.settings.get("tutorial_seen_memory_matrix", False):
#             self.phase = "tutorial"
#             self.rebuild_layout()
#         else:
#             self._begin_round()

#     def _dismiss_tutorial(self, never_show_again: bool = True) -> None:
#         if never_show_again:
#             self.app.settings.set("tutorial_seen_memory_matrix", True)
#         self._begin_round()

#     def _begin_round(self) -> None:
#         # Challenge mode shifts difficulty faster (+1 tier) and tightens recall timers
#         tier_offset = 1 if self.play_mode == PLAY_MODE_CHALLENGE else 0
#         cfg = ROUND_CONFIGS[min(self.round_index + tier_offset, len(ROUND_CONFIGS) - 1)]

#         pace_mult = 1.35 if self.pace_modifier == "relaxed" else (
#             0.80 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
#         )

#         self.grid_size = cfg["grid"]
#         self.memorize_duration = round(cfg["memorize"] * (1.2 if self.pace_modifier == "relaxed" else 1.0), 2)
#         self.recall_time_limit = round(cfg["recall_limit"] * pace_mult, 1)
#         self.recall_elapsed = 0.0
#         self.phase_timer = 0.0
#         self.selected_cells = []
#         self.tile_anim = {}

#         all_cells = [
#             (r, c) for r in range(self.grid_size) for c in range(self.grid_size)
#         ]
#         random.shuffle(all_cells)
#         num_targets = min(cfg["targets"], len(all_cells) - 1)
#         self.target_cells = all_cells[:num_targets]

#         if self.selected_format == FORMAT_DISTRACTOR:
#             rem = all_cells[num_targets:]
#             num_dist = min(cfg["distractors"], len(rem))
#             self.distractor_cells = rem[:num_dist]
#         else:
#             self.distractor_cells = []

#         if self.selected_format == FORMAT_SEQUENTIAL:
#             self.seq_step_index = 0
#             self.seq_step_duration = max(0.55, self.memorize_duration / max(1, num_targets))

#         self.phase = "memorize"
#         self._compute_grid_rects()
#         self.rebuild_layout()

#     def _compute_grid_rects(self) -> None:
#         self.tile_rects.clear()
#         area_size = 432
#         gap = 10 if self.grid_size <= 4 else 8
#         tile_size = (area_size - gap * (self.grid_size - 1)) // self.grid_size
#         total_w = tile_size * self.grid_size + gap * (self.grid_size - 1)
#         start_x = (WINDOW_WIDTH - total_w) // 2
#         start_y = 176

#         for r in range(self.grid_size):
#             for c in range(self.grid_size):
#                 x = start_x + c * (tile_size + gap)
#                 y = start_y + r * (tile_size + gap)
#                 self.tile_rects[(r, c)] = pygame.Rect(x, y, tile_size, tile_size)

#     def _handle_tile_click(self, cell: Tuple[int, int]) -> None:
#         if self.phase != "recall":
#             return
#         if cell in self.selected_cells:
#             return

#         self.tile_anim[cell] = 0.18
#         self.app.sound.play("click")

#         if self.selected_format == FORMAT_SEQUENTIAL:
#             expected_idx = len(self.selected_cells)
#             expected_cell = self.target_cells[expected_idx]
#             self.selected_cells.append(cell)

#             if cell != expected_cell:
#                 err_cat = (
#                     "order_error" if cell in self.target_cells else "position_error"
#                 )
#                 self._complete_trial(correct=False, error_category=err_cat)
#                 return

#             if len(self.selected_cells) == len(self.target_cells):
#                 self._complete_trial(correct=True, error_category="none")
#             return

#         self.selected_cells.append(cell)
#         if cell not in self.target_cells:
#             err_cat = (
#                 "distractor_error"
#                 if (self.selected_format == FORMAT_DISTRACTOR and cell in self.distractor_cells)
#                 else "position_error"
#             )
#             self._complete_trial(correct=False, error_category=err_cat)
#             return

#         if len(self.selected_cells) == len(self.target_cells):
#             self._complete_trial(correct=True, error_category="none")

#     def _complete_trial(self, correct: bool, error_category: str) -> None:
#         rt = round(max(0.15, self.recall_elapsed), 2)
#         attempt = {
#             "challenge_type": self.selected_format,
#             "interaction_type": self.selected_format,
#             "correct": 1 if correct else 0,
#             "response_time": rt,
#             "error_category": error_category,
#         }
#         self.attempts.append(attempt)
#         self.app.adaptive_tracker.record_attempt(
#             "memory_matrix", self.selected_format, correct, rt, error_category
#         )
#         self.app.adaptive_tracker.mark_round_completed()

#         if correct:
#             self.streak += 1
#             self.best_streak = max(self.best_streak, self.streak)
#             pts = compute_trial_points(True, rt, self.streak, target_time=6.0)
#             self.score += pts["total"]
#             self.feedback_text = f"Correct! +{pts['total']} pts (Speed +{pts['speed']}, Streak +{pts['streak']})"
#             self.feedback_color_key = "success"
#             self.app.sound.play("correct")
#         else:
#             self.streak = 0
#             if self.play_mode == PLAY_MODE_CHALLENGE:
#                 self.lives_remaining = max(0, self.lives_remaining - 1)
#             reason_map = {
#                 "order_error": "Wrong sequence order — follow the exact lighting order.",
#                 "distractor_error": "Selected a distractor triangle — select Cyan Diamonds only.",
#                 "timeout": "Time limit reached before completing pattern.",
#                 "position_error": "Tile was not part of the target pattern.",
#             }
#             self.feedback_text = f"Missed: {reason_map.get(error_category, 'Incorrect tile.')}"
#             self.feedback_color_key = "error"
#             self.app.sound.play("wrong")

#         self.phase = "feedback"
#         self.feedback_timer = 1.15 if self.app.settings.get("animations", True) else 0.55

#     def _advance_after_feedback(self) -> None:
#         self.round_index += 1
#         # Challenge mode ends early if lives reach 0
#         if self.play_mode == PLAY_MODE_CHALLENGE and self.lives_remaining <= 0:
#             self._finish_session(completed_all=False)
#             return

#         if self.round_index >= self.TOTAL_ROUNDS:
#             self._finish_session(completed_all=True)
#             return

#         # In Adaptive Mode, evaluate rules between rounds (respecting cooldown & settings)
#         if self.play_mode == PLAY_MODE_ADAPTIVE and self._try_trigger_adaptive_prompt():
#             return

#         self._begin_round()

#     def _try_trigger_adaptive_prompt(self) -> bool:
#         past_adaps = []
#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             past_adaps = self.app.db.get_adaptation_history(pid, limit=6)

#         candidates = self.app.adaptive_engine.evaluate(
#             game_type="Memory Matrix",
#             current_format=self.selected_format,
#             recent_attempts=self.app.adaptive_tracker.get_recent(8),
#             rounds_since_last_prompt=self.app.adaptive_tracker.rounds_since_last_prompt(),
#             past_adaptations=past_adaps,
#             adaptive_enabled=bool(self.app.settings.get("adaptive_suggestions", True)),
#         )
#         if not candidates:
#             return False

#         self.app.adaptive_tracker.mark_recommendation_shown()
#         self.adaptive_card = AdaptiveRecommendationCard(
#             candidates=candidates,
#             on_decision=self._handle_adaptive_decision,
#             sound=self.app.sound,
#         )
#         self.phase = "adaptive_prompt"
#         return True

#     def _handle_adaptive_decision(
#         self, decision: str, rec: Dict[str, Any]
#     ) -> None:
#         self.adaptive_card = None
#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             self.app.db.save_adaptation(
#                 player_id=pid,
#                 previous_challenge=rec.get("previous_challenge", ""),
#                 recommended_challenge=rec.get("recommended_challenge", ""),
#                 reason=rec.get("reason", ""),
#                 player_decision=decision,
#             )

#         if decision == "accepted":
#             target_state = rec.get("target_game_state", "memory_matrix")
#             target_fmt = rec.get("target_format", self.selected_format)
#             pace = rec.get("pace_modifier", "normal")

#             if target_state == "dual_task":
#                 dt_screen = self.app.screens.get("dual_task")
#                 if dt_screen and hasattr(dt_screen, "configure_launch"):
#                     dt_screen.configure_launch(mission_key="memory_symbol", auto_start=True)
#                     self.app.change_screen("dual_task")
#                     return

#             if target_state == "memory_matrix" and target_fmt in FORMAT_META:
#                 self.selected_format = target_fmt
#                 self.pace_modifier = pace
#                 self.app.toast.show(
#                     f"Switched format to {FORMAT_META[target_fmt]['title']}.",
#                     kind="success",
#                 )
#                 self._begin_round()
#                 return

#             # Cross-game transition if recommended
#             target_screen = self.app.screens.get(target_state)
#             if target_screen and hasattr(target_screen, "configure_launch"):
#                 target_screen.configure_launch(
#                     play_mode=PLAY_MODE_ADAPTIVE,
#                     fmt=target_fmt,
#                     pace_modifier=pace,
#                     auto_start=True,
#                 )
#                 self.app.change_screen(target_state)
#                 return

#         self.app.toast.show("Keeping current format.", kind="info")
#         self._begin_round()

#     def _finish_session(self, completed_all: bool = True) -> None:
#         summary = compute_session_summary(
#             self.attempts, completed=completed_all, target_time=6.0
#         )
#         self.score = summary["final_score"]
#         self.app.sound.play("complete")

#         # Tag game_mode if this run was launched from today's Daily Challenge
#         dc = getattr(self.app, "active_daily_challenge", None)
#         mode_label = f"{FORMAT_META[self.selected_format]['title']} [{self.play_mode.title()}]"
#         if dc is not None and dc.get("format_key") == self.selected_format:
#             mode_label = f"{mode_label} [DAILY:{dc['id']}]"

#         prev_session = None

#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             prev_session = self.app.db.get_previous_session(pid, "Memory Matrix")
#             session_id = self.app.db.save_session(
#                 player_id=pid,
#                 game_type="Memory Matrix",
#                 game_mode=mode_label,
#                 score=summary["final_score"],
#                 accuracy=summary["accuracy"],
#                 average_response_time=summary["average_response_time"],
#                 started_at=self.session_started_at,
#             )
#             if session_id is not None:
#                 self.app.db.save_attempts_batch(session_id, self.attempts)
#             updated_player = self.app.db.add_player_xp(pid, summary["xp_earned"])
#             if updated_player:
#                 self.app.current_player = updated_player

#             # Award Daily Challenge bonus XP & unlock any new DB achievements with toasts
#             self.app.process_post_session_progression(
#                 player_id=pid,
#                 game_type="Memory Matrix",
#                 format_key=self.selected_format,
#                 best_streak=max(self.best_streak, summary.get("best_streak", 0)),
#             )

#         self.app.last_results = {
#             "game_type": "Memory Matrix",
#             "game_state": "memory_matrix",
#             "play_mode": self.play_mode,
#             "format_key": self.selected_format,
#             "format_title": mode_label,
#             "summary": summary,
#             "previous_session": prev_session,
#             "attempts": list(self.attempts),
#         }
#         self.app.change_screen(STATE_RESULTS)

#     def _request_exit(self) -> None:
#         if self.phase == "select":
#             self.app.change_screen(STATE_DASHBOARD)
#             return
#         self.exit_dialog = ConfirmDialog(
#             title="Exit Current Session?",
#             message="Your current round progress will not be saved if you exit now.",
#             confirm_label="Exit to Hub",
#             cancel_label="Stay",
#             on_confirm=self._confirm_exit,
#             on_cancel=self._cancel_exit,
#             sound=self.app.sound,
#         )

#     def _confirm_exit(self) -> None:
#         self.exit_dialog = None
#         self.app.change_screen(STATE_DASHBOARD)

#     def _cancel_exit(self) -> None:
#         self.exit_dialog = None

#     def _toggle_pause(self) -> None:
#         if self.phase in ("memorize", "recall", "feedback"):
#             self.previous_phase = self.phase
#             self.phase = "paused"
#             self.rebuild_layout()
#         elif self.phase == "paused":
#             self.phase = self.previous_phase
#             self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         pid = (
#             int(self.app.current_player["player_id"])
#             if self.app.current_player
#             else -1
#         )
#         best_score = self.app.db.get_best_score(pid, "Memory Matrix") if pid > 0 else 0

#         self.sel_title = Label(
#             pygame.Rect(64, 36, 720, 44),
#             f"Memory Matrix — {self.play_mode.title()} Mode",
#             role="title",
#             bold=True,
#         )
#         self.sel_sub = Label(
#             pygame.Rect(64, 86, 820, 26),
#             f"Best Score: {best_score:,} pts  •  Select starting format below",
#             role="sm",
#             color_key="cyan",
#         )
#         self.sel_back_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 204, 42, 140, 42),
#             "Back (Esc)",
#             on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )

#         col_w = (WINDOW_WIDTH - 128 - 32) // 3
#         self.fmt_cards: List[Card] = []
#         self.fmt_labels: List[Label] = []
#         self.format_buttons = []

#         for idx, fmt_key in enumerate(
#             [FORMAT_POSITION, FORMAT_SEQUENTIAL, FORMAT_DISTRACTOR]
#         ):
#             meta = FORMAT_META[fmt_key]
#             fx = 64 + idx * (col_w + 16)
#             is_sel = self.selected_format == fmt_key
#             self.fmt_cards.append(
#                 Card(
#                     pygame.Rect(fx, 144, col_w, 380),
#                     accent_key=meta["accent"],
#                     elevated=is_sel,
#                 )
#             )
#             self.fmt_labels.append(
#                 Label(
#                     pygame.Rect(fx + 22, 168, col_w - 44, 32),
#                     meta["title"],
#                     role="lg",
#                     bold=True,
#                     color_key=meta["accent"],
#                 )
#             )
#             self.fmt_labels.append(
#                 Label(
#                     pygame.Rect(fx + 22, 214, col_w - 44, 150),
#                     meta["desc"],
#                     role="sm",
#                     color_key="text",
#                     wrap=True,
#                 )
#             )
#             btn = Button(
#                 pygame.Rect(fx + 22, 454, col_w - 44, 46),
#                 "Selected Format" if is_sel else "Choose Format",
#                 on_click=lambda k=fmt_key: self._select_format(k),
#                 variant="primary" if is_sel else "secondary",
#                 sound=self.app.sound,
#                 icon_shape=meta["shape"],
#                 role="sm",
#             )
#             self.format_buttons.append(btn)

#         self.start_btn = Button(
#             pygame.Rect((WINDOW_WIDTH - 280) // 2, 566, 280, 52),
#             "Start Session",
#             on_click=self._start_session,
#             variant="success",
#             sound=self.app.sound,
#             icon_shape="diamond",
#             role="md",
#         )
#         self.tutorial_btn = Button(
#             pygame.Rect(64, 572, 210, 44),
#             "View Tutorial",
#             on_click=self._open_tutorial_preview,
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="circle",
#             role="sm",
#         )

#         # In-Game HUD
#         self.hud_bar = Card(pygame.Rect(36, 16, WINDOW_WIDTH - 72, 74), accent_key="cyan")
#         self.hud_pause_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 284, 30, 110, 44),
#             "Pause",
#             on_click=self._toggle_pause,
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )
#         self.hud_exit_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 162, 30, 110, 44),
#             "Exit",
#             on_click=self._request_exit,
#             variant="danger",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#         )
#         self.timer_bar = ProgressBar(
#             pygame.Rect((WINDOW_WIDTH - 432) // 2, 144, 432, 16),
#             value=1.0,
#             color_key="cyan",
#         )

#         self.tut_start_btn = Button(
#             pygame.Rect((WINDOW_WIDTH - 240) // 2, 514, 240, 48),
#             "Got It — Start",
#             on_click=lambda: self._dismiss_tutorial(True),
#             variant="primary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#         )

#         px = (WINDOW_WIDTH - 280) // 2
#         self.pause_resume_btn = Button(
#             pygame.Rect(px, 286, 280, 48),
#             "Resume Session",
#             on_click=self._toggle_pause,
#             variant="primary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#         )
#         self.pause_restart_btn = Button(
#             pygame.Rect(px, 348, 280, 48),
#             "Restart Session",
#             on_click=self._start_session,
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="circle",
#         )
#         self.pause_quit_btn = Button(
#             pygame.Rect(px, 410, 280, 48),
#             "Quit to Dashboard",
#             on_click=self._request_exit,
#             variant="danger",
#             sound=self.app.sound,
#             icon_shape="triangle",
#         )

#         if self.phase == "select":
#             self.set_focus_list(
#                 [*self.format_buttons, self.start_btn, self.tutorial_btn, self.sel_back_btn]
#             )
#         elif self.phase == "tutorial":
#             self.set_focus_list([self.tut_start_btn])
#         elif self.phase == "paused":
#             self.set_focus_list(
#                 [self.pause_resume_btn, self.pause_restart_btn, self.pause_quit_btn]
#             )
#         else:
#             self.set_focus_list([self.hud_pause_btn, self.hud_exit_btn])

#     def _select_format(self, fmt_key: str) -> None:
#         self.selected_format = fmt_key
#         self.rebuild_layout()

#     def _open_tutorial_preview(self) -> None:
#         self.round_index = 0
#         self.score = 0
#         self.streak = 0
#         self.best_streak = 0
#         self.attempts = []
#         self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
#         self.phase = "tutorial"
#         self.rebuild_layout()

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.exit_dialog is not None:
#             self.exit_dialog.handle_event(event)
#             return

#         if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
#             self.adaptive_card.handle_event(event)
#             return

#         if self.handle_focus_keys(event):
#             return

#         if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
#             if self.phase == "select":
#                 self.app.change_screen(STATE_DASHBOARD)
#             elif self.phase == "tutorial":
#                 self._dismiss_tutorial(True)
#             else:
#                 self._toggle_pause()
#             return

#         if self.phase == "select":
#             for btn in self.format_buttons:
#                 if btn.handle_event(event):
#                     return
#             self.start_btn.handle_event(event)
#             self.tutorial_btn.handle_event(event)
#             self.sel_back_btn.handle_event(event)
#             return

#         if self.phase == "tutorial":
#             self.tut_start_btn.handle_event(event)
#             return

#         if self.phase == "paused":
#             self.pause_resume_btn.handle_event(event)
#             self.pause_restart_btn.handle_event(event)
#             self.pause_quit_btn.handle_event(event)
#             return

#         self.hud_pause_btn.handle_event(event)
#         self.hud_exit_btn.handle_event(event)

#         if (
#             self.phase == "recall"
#             and event.type == pygame.MOUSEBUTTONDOWN
#             and event.button == 1
#         ):
#             for cell, rect in self.tile_rects.items():
#                 if rect.collidepoint(event.pos):
#                     self._handle_tile_click(cell)
#                     return

#     def update(self, dt: float) -> None:
#         if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
#             self.adaptive_card.update(dt)
#             return

#         expired = []
#         for cell, rem in self.tile_anim.items():
#             rem -= dt
#             if rem <= 0.0:
#                 expired.append(cell)
#             else:
#                 self.tile_anim[cell] = rem
#         for cell in expired:
#             del self.tile_anim[cell]

#         if self.phase == "memorize":
#             self.phase_timer += dt
#             if self.selected_format == FORMAT_SEQUENTIAL:
#                 total_seq_time = self.seq_step_duration * len(self.target_cells)
#                 self.seq_step_index = min(
#                     len(self.target_cells) - 1,
#                     int(self.phase_timer / max(0.1, self.seq_step_duration)),
#                 )
#                 ratio = max(0.0, 1.0 - (self.phase_timer / max(0.1, total_seq_time)))
#                 self.timer_bar.set_value(ratio)
#                 if self.phase_timer >= total_seq_time:
#                     self.phase = "recall"
#                     self.recall_elapsed = 0.0
#             else:
#                 ratio = max(0.0, 1.0 - (self.phase_timer / max(0.1, self.memorize_duration)))
#                 self.timer_bar.set_value(ratio)
#                 if self.phase_timer >= self.memorize_duration:
#                     self.phase = "recall"
#                     self.recall_elapsed = 0.0

#         elif self.phase == "recall":
#             self.recall_elapsed += dt
#             rem_ratio = max(
#                 0.0, 1.0 - (self.recall_elapsed / max(1.0, self.recall_time_limit))
#             )
#             self.timer_bar.set_value(rem_ratio)
#             if self.recall_elapsed >= self.recall_time_limit:
#                 self._complete_trial(correct=False, error_category="timeout")

#         elif self.phase == "feedback":
#             self.feedback_timer -= dt
#             if self.feedback_timer <= 0.0:
#                 self._advance_after_feedback()

#     def draw(self, surface: pygame.Surface) -> None:
#         if self.phase == "select":
#             self._draw_select(surface)
#         elif self.phase == "tutorial":
#             self._draw_tutorial(surface)
#         else:
#             self._draw_gameplay(surface)
#             if self.phase == "paused":
#                 self._draw_pause_overlay(surface)
#             elif self.phase == "adaptive_prompt" and self.adaptive_card is not None:
#                 self.adaptive_card.draw(surface, self.app.assets, self.app.settings)

#         if self.exit_dialog is not None:
#             self.exit_dialog.draw(surface, self.app.assets, self.app.settings)

#     def _draw_select(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         self.sel_title.draw(surface, assets, settings)
#         self.sel_sub.draw(surface, assets, settings)
#         self.sel_back_btn.draw(surface, assets, settings)

#         for idx, card in enumerate(self.fmt_cards):
#             card.draw(surface, assets, settings)
#             meta = FORMAT_META[
#                 [FORMAT_POSITION, FORMAT_SEQUENTIAL, FORMAT_DISTRACTOR][idx]
#             ]
#             draw_shape_badge(
#                 surface,
#                 meta["shape"],
#                 (card.rect.centerx, card.rect.top + 246),
#                 theme[meta["accent"]],
#                 radius=16,
#             )

#         for lbl in self.fmt_labels:
#             lbl.draw(surface, assets, settings)
#         for btn in self.format_buttons:
#             btn.draw(surface, assets, settings)

#         self.tutorial_btn.draw(surface, assets, settings)
#         self.start_btn.draw(surface, assets, settings)

#     def _draw_tutorial(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         box = pygame.Rect((WINDOW_WIDTH - 680) // 2, 120, 680, 470)
#         card = Card(box, accent_key="cyan", elevated=True)
#         card.draw(surface, assets, settings)

#         title = Label(
#             pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 36),
#             f"Quick Guide: {FORMAT_META[self.selected_format]['title']}",
#             role="xl",
#             bold=True,
#             color_key="cyan",
#         )
#         body = Label(
#             pygame.Rect(box.left + 32, box.top + 82, box.width - 64, 150),
#             "1. Observe the highlighted pattern while the cyan timer bar counts down.\n"
#             "2. Every target tile pairs color with a geometric shape (Diamond = Target, Triangle = Distractor).\n"
#             "3. Once tiles hide, click the remembered targets accurately and quickly for speed & streak bonuses.",
#             role="md",
#             color_key="text",
#             wrap=True,
#         )
#         title.draw(surface, assets, settings)
#         body.draw(surface, assets, settings)

#         ly = box.top + 286
#         draw_shape_badge(surface, "diamond", (box.left + 72, ly), theme["cyan"], radius=12)
#         lbl1 = Label(
#             pygame.Rect(box.left + 98, ly - 14, 220, 28),
#             "Cyan Diamond = Target",
#             role="sm",
#             bold=True,
#         )
#         draw_shape_badge(
#             surface, "triangle", (box.left + 360, ly), theme["warning"], radius=12
#         )
#         lbl2 = Label(
#             pygame.Rect(box.left + 386, ly - 14, 250, 28),
#             "Amber Triangle = Distractor",
#             role="sm",
#             bold=True,
#         )
#         lbl1.draw(surface, assets, settings)
#         lbl2.draw(surface, assets, settings)
#         self.tut_start_btn.draw(surface, assets, settings)

#     def _draw_gameplay(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         meta = FORMAT_META[self.selected_format]

#         self.hud_bar.draw(surface, assets, settings)
#         mode_tag = self.play_mode.upper()
#         fmt_lbl = Label(
#             pygame.Rect(56, 26, 320, 26),
#             f"MEMORY MATRIX • {meta['short'].upper()} [{mode_tag}]",
#             role="xs",
#             bold=True,
#             color_key=meta["accent"],
#         )
#         rnd_lbl = Label(
#             pygame.Rect(56, 52, 320, 28),
#             f"Round {min(self.round_index + 1, self.TOTAL_ROUNDS)} / {self.TOTAL_ROUNDS}   •   Grid {self.grid_size}x{self.grid_size}",
#             role="md",
#             bold=True,
#         )
#         score_lbl = Label(
#             pygame.Rect(390, 36, 220, 34),
#             f"Score: {self.score:,}",
#             role="lg",
#             bold=True,
#             mono=True,
#             color_key="cyan",
#         )
#         status_right = (
#             f"Lives: {self.lives_remaining}/2"
#             if self.play_mode == PLAY_MODE_CHALLENGE
#             else f"Streak: {self.streak}x"
#         )
#         streak_lbl = Label(
#             pygame.Rect(620, 36, 210, 34),
#             status_right,
#             role="md",
#             bold=True,
#             mono=True,
#             color_key="warning" if self.play_mode == PLAY_MODE_CHALLENGE else "success",
#         )
#         fmt_lbl.draw(surface, assets, settings)
#         rnd_lbl.draw(surface, assets, settings)
#         score_lbl.draw(surface, assets, settings)
#         streak_lbl.draw(surface, assets, settings)

#         self.hud_pause_btn.draw(surface, assets, settings)
#         self.hud_exit_btn.draw(surface, assets, settings)

#         if self.phase == "memorize":
#             prompt = (
#                 "WATCH THE SEQUENCE ORDER..."
#                 if self.selected_format == FORMAT_SEQUENTIAL
#                 else "MEMORIZE TARGET DIAMOND POSITIONS..."
#             )
#             p_color = "cyan"
#         elif self.phase == "recall":
#             rem_clicks = len(self.target_cells) - len(self.selected_cells)
#             prompt = f"SELECT {rem_clicks} TARGET TILE(S) ({self.recall_time_limit - self.recall_elapsed:.1f}s)"
#             p_color = "text"
#         elif self.phase == "feedback":
#             prompt = self.feedback_text
#             p_color = self.feedback_color_key
#         elif self.phase == "adaptive_prompt":
#             prompt = "ADAPTIVE ENGINE REVIEWING RECENT PERFORMANCE..."
#             p_color = "cyan"
#         else:
#             prompt = "SESSION PAUSED"
#             p_color = "warning"

#         prompt_lbl = Label(
#             pygame.Rect(120, 104, WINDOW_WIDTH - 240, 32),
#             prompt,
#             role="md",
#             bold=True,
#             color_key=p_color,
#             align="center",
#         )
#         prompt_lbl.draw(surface, assets, settings)
#         self.timer_bar.draw(surface, assets, settings)

#         for cell, rect in self.tile_rects.items():
#             self._draw_tile(surface, cell, rect)

#     def _draw_tile(
#         self, surface: pygame.Surface, cell: Tuple[int, int], rect: pygame.Rect
#     ) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         fill = theme["card"]
#         border = theme["border"]
#         shape = None
#         shape_color = theme["text"]
#         badge_num: Optional[int] = None

#         is_target = cell in self.target_cells
#         is_distractor = cell in self.distractor_cells
#         is_selected = cell in self.selected_cells

#         if self.phase == "memorize":
#             if self.selected_format == FORMAT_SEQUENTIAL:
#                 if (
#                     0 <= self.seq_step_index < len(self.target_cells)
#                     and self.target_cells[self.seq_step_index] == cell
#                 ):
#                     fill = theme["purple"]
#                     border = theme["text"]
#                     shape = "circle"
#                     badge_num = self.seq_step_index + 1
#             else:
#                 if is_target:
#                     fill = theme["blue"]
#                     border = theme["cyan"]
#                     shape = "diamond"
#                 elif is_distractor:
#                     fill = theme["secondary"]
#                     border = theme["warning"]
#                     shape = "triangle"
#                     shape_color = theme["warning"]

#         elif self.phase == "recall":
#             if is_selected:
#                 fill = theme["success"]
#                 border = theme["text"]
#                 shape = "diamond"
#                 if self.selected_format == FORMAT_SEQUENTIAL:
#                     badge_num = self.selected_cells.index(cell) + 1

#         elif self.phase == "feedback":
#             if is_target and is_selected:
#                 fill = theme["success"]
#                 border = theme["text"]
#                 shape = "diamond"
#             elif is_target and not is_selected:
#                 fill = theme["blue"]
#                 border = theme["cyan"]
#                 shape = "diamond"
#             elif is_selected and not is_target:
#                 fill = theme["error"]
#                 border = theme["text"]
#                 shape = "triangle"

#         draw_rect = rect
#         if cell in self.tile_anim and settings.get("animations", True):
#             draw_rect = rect.inflate(-6, -6)

#         bw = 2 if settings.get("high_contrast") else 1
#         panel = assets.get_rounded_panel(
#             draw_rect.width, draw_rect.height, fill, border, border_width=bw, radius=10
#         )
#         surface.blit(panel, draw_rect.topleft)

#         if shape is not None:
#             r = max(10, draw_rect.width // 5)
#             draw_shape_badge(surface, shape, draw_rect.center, shape_color, radius=r)

#         if badge_num is not None:
#             num_font = assets.get_font("md", bold=True, mono=True)
#             num_surf = num_font.render(
#                 str(badge_num),
#                 True,
#                 (0, 0, 0) if settings.get("high_contrast") else theme["text"],
#             )
#             surface.blit(num_surf, (draw_rect.left + 10, draw_rect.top + 6))

#     def _draw_pause_overlay(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         box = pygame.Rect((WINDOW_WIDTH - 420) // 2, 200, 420, 300)
#         card = Card(box, accent_key="warning", elevated=True)
#         card.draw(surface, assets, settings)

#         title = Label(
#             pygame.Rect(box.left + 24, box.top + 24, box.width - 48, 36),
#             "Session Paused",
#             role="xl",
#             bold=True,
#             color_key="warning",
#             align="center",
#         )
#         title.draw(surface, assets, settings)
#         self.pause_resume_btn.draw(surface, assets, settings)
#         self.pause_restart_btn.draw(surface, assets, settings)
#         self.pause_quit_btn.draw(surface, assets, settings)
"""Memory Matrix module supporting Training, Adaptive (between-round recommendations), and Challenge modes."""

from datetime import datetime, timezone
import random
from typing import Any, Dict, List, Optional, Tuple
import pygame

from core.constants import (
    PLAY_MODE_ADAPTIVE,
    PLAY_MODE_CHALLENGE,
    PLAY_MODE_TRAINING,
    STATE_DASHBOARD,
    STATE_RESULTS,
    WINDOW_WIDTH,
)
from ui.components import (
    AdaptiveRecommendationCard,
    Button,
    Card,
    ConfirmDialog,
    Label,
    ProgressBar,
    draw_shape_badge,
)
from ui.screens import BaseScreen
from utils.scoring import compute_session_summary, compute_trial_points


FORMAT_POSITION = "position_recall"
FORMAT_SEQUENTIAL = "sequential_recall"
FORMAT_DISTRACTOR = "distractor_memory"

FORMAT_META: Dict[str, Dict[str, str]] = {
    FORMAT_POSITION: {
        "title": "Position Recall",
        "short": "Position",
        "accent": "cyan",
        "shape": "diamond",
        "desc": "Memorize all highlighted target tiles on the grid, then click every target once hidden.",
    },
    FORMAT_SEQUENTIAL: {
        "title": "Sequential Recall",
        "short": "Sequential",
        "accent": "purple",
        "shape": "circle",
        "desc": "Watch tiles light up one by one, then reproduce the exact order from first to last.",
    },
    FORMAT_DISTRACTOR: {
        "title": "Distractor Memory",
        "short": "Distractor",
        "accent": "warning",
        "shape": "triangle",
        "desc": "Select only Cyan Diamond targets while ignoring Amber Triangle distractors.",
    },
}

ROUND_CONFIGS = [
    {"grid": 3, "targets": 3, "memorize": 2.2, "distractors": 2, "recall_limit": 14.0},
    {"grid": 3, "targets": 4, "memorize": 2.3, "distractors": 2, "recall_limit": 15.0},
    {"grid": 4, "targets": 4, "memorize": 2.5, "distractors": 3, "recall_limit": 16.0},
    {"grid": 4, "targets": 5, "memorize": 2.6, "distractors": 4, "recall_limit": 18.0},
    {"grid": 5, "targets": 6, "memorize": 2.8, "distractors": 5, "recall_limit": 20.0},
    {"grid": 6, "targets": 7, "memorize": 3.0, "distractors": 6, "recall_limit": 22.0},
]


class MemoryMatrixScreen(BaseScreen):
    """Playable Memory Matrix screen with Adaptive Mode, Training Mode, and Challenge Mode."""

    TOTAL_ROUNDS = 6

    def __init__(self, app) -> None:
        super().__init__(app)
        self.selected_format: str = FORMAT_POSITION
        self.play_mode: str = PLAY_MODE_TRAINING
        self.pace_modifier: str = "normal"  # normal | relaxed
        self.phase: str = "select"  # select | tutorial | memorize | recall | feedback | adaptive_prompt | paused
        self.previous_phase: str = "recall"

        # Round & Challenge Mode state
        self.round_index: int = 0
        self.score: int = 0
        self.streak: int = 0
        self.best_streak: int = 0
        self.lives_remaining: int = 2
        self.attempts: List[Dict[str, Any]] = []
        self.session_started_at: str = ""

        # Grid & tile state
        self.grid_size: int = 3
        self.target_cells: List[Tuple[int, int]] = []
        self.distractor_cells: List[Tuple[int, int]] = []
        self.selected_cells: List[Tuple[int, int]] = []
        self.tile_rects: Dict[Tuple[int, int], pygame.Rect] = {}
        self.tile_anim: Dict[Tuple[int, int], float] = {}

        # Timing state
        self.phase_timer: float = 0.0
        self.memorize_duration: float = 2.2
        self.recall_time_limit: float = 15.0
        self.recall_elapsed: float = 0.0
        self.seq_step_index: int = 0
        self.seq_step_duration: float = 0.75

        # Feedback & Modals
        self.feedback_text: str = ""
        self.feedback_color_key: str = "success"
        self.feedback_timer: float = 0.0
        self.exit_dialog: Optional[ConfirmDialog] = None
        self.adaptive_card: Optional[AdaptiveRecommendationCard] = None
        self.format_buttons: List[Button] = []
        self.rebuild_layout()

    def configure_launch(
        self,
        play_mode: str = PLAY_MODE_TRAINING,
        fmt: Optional[str] = None,
        pace_modifier: str = "normal",
        auto_start: bool = False,
    ) -> None:
        self.play_mode = play_mode
        self.pace_modifier = pace_modifier
        if fmt and fmt in FORMAT_META:
            self.selected_format = fmt
        self._auto_start_pending = auto_start

    def set_initial_format(self, fmt: str) -> None:
        if fmt in FORMAT_META:
            self.selected_format = fmt

    def on_enter(self) -> None:
        self.exit_dialog = None
        self.adaptive_card = None
        if getattr(self, "_auto_start_pending", False):
            self._auto_start_pending = False
            self._start_session()
            return
        self.phase = "select"
        self.rebuild_layout()

    def _start_session(self) -> None:
        self.round_index = 0
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.lives_remaining = 2
        self.attempts = []
        self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        self.app.adaptive_tracker.reset()

        if not self.app.settings.get("tutorial_seen_memory_matrix", False):
            self.phase = "tutorial"
            self.rebuild_layout()
        else:
            self._begin_round()

    def _dismiss_tutorial(self, never_show_again: bool = True) -> None:
        if never_show_again:
            self.app.settings.set("tutorial_seen_memory_matrix", True)
        self._begin_round()

    def _begin_round(self) -> None:
        tier_offset = 1 if self.play_mode == PLAY_MODE_CHALLENGE else 0
        cfg = ROUND_CONFIGS[min(self.round_index + tier_offset, len(ROUND_CONFIGS) - 1)]

        pace_mult = 1.35 if self.pace_modifier == "relaxed" else (
            0.80 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
        )

        self.grid_size = cfg["grid"]
        self.memorize_duration = round(cfg["memorize"] * (1.2 if self.pace_modifier == "relaxed" else 1.0), 2)
        self.recall_time_limit = round(cfg["recall_limit"] * pace_mult, 1)
        self.recall_elapsed = 0.0
        self.phase_timer = 0.0
        self.selected_cells = []
        self.tile_anim = {}

        all_cells = [
            (r, c) for r in range(self.grid_size) for c in range(self.grid_size)
        ]
        random.shuffle(all_cells)
        num_targets = min(cfg["targets"], len(all_cells) - 1)
        self.target_cells = all_cells[:num_targets]

        if self.selected_format == FORMAT_DISTRACTOR:
            rem = all_cells[num_targets:]
            num_dist = min(cfg["distractors"], len(rem))
            self.distractor_cells = rem[:num_dist]
        else:
            self.distractor_cells = []

        if self.selected_format == FORMAT_SEQUENTIAL:
            self.seq_step_index = 0
            self.seq_step_duration = max(0.55, self.memorize_duration / max(1, num_targets))

        self.phase = "memorize"
        self._compute_grid_rects()
        self.rebuild_layout()

    def _compute_grid_rects(self) -> None:
        self.tile_rects.clear()
        area_size = 432
        gap = 10 if self.grid_size <= 4 else 8
        tile_size = (area_size - gap * (self.grid_size - 1)) // self.grid_size
        total_w = tile_size * self.grid_size + gap * (self.grid_size - 1)
        start_x = (WINDOW_WIDTH - total_w) // 2
        start_y = 176

        for r in range(self.grid_size):
            for c in range(self.grid_size):
                x = start_x + c * (tile_size + gap)
                y = start_y + r * (tile_size + gap)
                self.tile_rects[(r, c)] = pygame.Rect(x, y, tile_size, tile_size)

    def _handle_tile_click(self, cell: Tuple[int, int]) -> None:
        if self.phase != "recall":
            return
        if cell in self.selected_cells:
            return

        self.tile_anim[cell] = 0.18
        self.app.sound.play("click")

        if self.selected_format == FORMAT_SEQUENTIAL:
            expected_idx = len(self.selected_cells)
            expected_cell = self.target_cells[expected_idx]
            self.selected_cells.append(cell)

            if cell != expected_cell:
                err_cat = (
                    "order_error" if cell in self.target_cells else "position_error"
                )
                self._complete_trial(correct=False, error_category=err_cat)
                return

            if len(self.selected_cells) == len(self.target_cells):
                self._complete_trial(correct=True, error_category="none")
            return

        self.selected_cells.append(cell)
        if cell not in self.target_cells:
            err_cat = (
                "distractor_error"
                if (self.selected_format == FORMAT_DISTRACTOR and cell in self.distractor_cells)
                else "position_error"
            )
            self._complete_trial(correct=False, error_category=err_cat)
            return

        if len(self.selected_cells) == len(self.target_cells):
            self._complete_trial(correct=True, error_category="none")

    def _complete_trial(self, correct: bool, error_category: str) -> None:
        rt = round(max(0.15, self.recall_elapsed), 2)
        attempt = {
            "challenge_type": self.selected_format,
            "interaction_type": self.selected_format,
            "correct": 1 if correct else 0,
            "response_time": rt,
            "error_category": error_category,
        }
        self.attempts.append(attempt)
        self.app.adaptive_tracker.record_attempt(
            "memory_matrix", self.selected_format, correct, rt, error_category
        )
        self.app.adaptive_tracker.mark_round_completed()

        if correct:
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            pts = compute_trial_points(True, rt, self.streak, target_time=6.0)
            self.score += pts["total"]
            self.feedback_text = f"Correct! +{pts['total']} pts (Speed +{pts['speed']}, Streak +{pts['streak']})"
            self.feedback_color_key = "success"
            self.app.sound.play("correct")
        else:
            self.streak = 0
            if self.play_mode == PLAY_MODE_CHALLENGE:
                self.lives_remaining = max(0, self.lives_remaining - 1)
            reason_map = {
                "order_error": "Wrong sequence order — follow the exact lighting order.",
                "distractor_error": "Selected a distractor triangle — select Cyan Diamonds only.",
                "timeout": "Time limit reached before completing pattern.",
                "position_error": "Tile was not part of the target pattern.",
            }
            self.feedback_text = f"Missed: {reason_map.get(error_category, 'Incorrect tile.')}"
            self.feedback_color_key = "error"
            self.app.sound.play("wrong")

        self.phase = "feedback"
        self.feedback_timer = 1.15 if self.app.settings.get("animations", True) else 0.55

    def _advance_after_feedback(self) -> None:
        self.round_index += 1
        if self.play_mode == PLAY_MODE_CHALLENGE and self.lives_remaining <= 0:
            self._finish_session(completed_all=False)
            return

        if self.round_index >= self.TOTAL_ROUNDS:
            self._finish_session(completed_all=True)
            return

        if self.play_mode == PLAY_MODE_ADAPTIVE and self._try_trigger_adaptive_prompt():
            return

        self._begin_round()

    def _try_trigger_adaptive_prompt(self) -> bool:
        past_adaps = []
        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            past_adaps = self.app.db.get_adaptation_history(pid, limit=6)

        candidates = self.app.adaptive_engine.evaluate(
            game_type="Memory Matrix",
            current_format=self.selected_format,
            recent_attempts=self.app.adaptive_tracker.get_recent(8),
            rounds_since_last_prompt=self.app.adaptive_tracker.rounds_since_last_prompt(),
            past_adaptations=past_adaps,
            adaptive_enabled=bool(self.app.settings.get("adaptive_suggestions", True)),
        )
        if not candidates:
            return False

        self.app.adaptive_tracker.mark_recommendation_shown()
        self.adaptive_card = AdaptiveRecommendationCard(
            candidates=candidates,
            on_decision=self._handle_adaptive_decision,
            sound=self.app.sound,
        )
        self.phase = "adaptive_prompt"
        return True

    def _handle_adaptive_decision(
        self, decision: str, rec: Dict[str, Any]
    ) -> None:
        self.adaptive_card = None
        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            self.app.db.save_adaptation(
                player_id=pid,
                previous_challenge=rec.get("previous_challenge", ""),
                recommended_challenge=rec.get("recommended_challenge", ""),
                reason=rec.get("reason", ""),
                player_decision=decision,
            )

        if decision == "accepted":
            target_state = rec.get("target_game_state", "memory_matrix")
            target_fmt = rec.get("target_format", self.selected_format)
            pace = rec.get("pace_modifier", "normal")

            if target_state == "dual_task":
                dt_screen = self.app.screens.get("dual_task")
                if dt_screen and hasattr(dt_screen, "configure_launch"):
                    dt_screen.configure_launch(mission_key="memory_symbol", auto_start=True)
                    self.app.change_screen("dual_task")
                    return

            if target_state == "memory_matrix" and target_fmt in FORMAT_META:
                self.selected_format = target_fmt
                self.pace_modifier = pace
                self.app.toast.show(
                    f"Switched format to {FORMAT_META[target_fmt]['title']}.",
                    kind="success",
                )
                self._begin_round()
                return

            target_screen = self.app.screens.get(target_state)
            if target_screen and hasattr(target_screen, "configure_launch"):
                target_screen.configure_launch(
                    play_mode=PLAY_MODE_ADAPTIVE,
                    fmt=target_fmt,
                    pace_modifier=pace,
                    auto_start=True,
                )
                self.app.change_screen(target_state)
                return

        self.app.toast.show("Keeping current format.", kind="info")
        self._begin_round()

    def _finish_session(self, completed_all: bool = True) -> None:
        summary = compute_session_summary(
            self.attempts, completed=completed_all, target_time=6.0
        )
        self.score = summary["final_score"]
        self.app.sound.play("complete")

        dc = getattr(self.app, "active_daily_challenge", None)
        mode_label = f"{FORMAT_META[self.selected_format]['title']} [{self.play_mode.title()}]"
        if dc is not None and dc.get("format_key") == self.selected_format:
            mode_label = f"{mode_label} [DAILY:{dc['id']}]"

        prev_session = None

        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            prev_session = self.app.db.get_previous_session(pid, "Memory Matrix")
            session_id = self.app.db.save_session(
                player_id=pid,
                game_type="Memory Matrix",
                game_mode=mode_label,
                score=summary["final_score"],
                accuracy=summary["accuracy"],
                average_response_time=summary["average_response_time"],
                started_at=self.session_started_at,
            )
            if session_id is not None:
                self.app.db.save_attempts_batch(session_id, self.attempts)
            updated_player = self.app.db.add_player_xp(pid, summary["xp_earned"])
            if updated_player:
                self.app.current_player = updated_player

            self.app.process_post_session_progression(
                player_id=pid,
                game_type="Memory Matrix",
                format_key=self.selected_format,
                best_streak=max(self.best_streak, summary.get("best_streak", 0)),
            )

        self.app.last_results = {
            "game_type": "Memory Matrix",
            "game_state": "memory_matrix",
            "play_mode": self.play_mode,
            "format_key": self.selected_format,
            "format_title": mode_label,
            "summary": summary,
            "previous_session": prev_session,
            "attempts": list(self.attempts),
        }
        self.app.change_screen(STATE_RESULTS)

    def _request_exit(self) -> None:
        if self.phase == "select":
            self.app.change_screen(STATE_DASHBOARD)
            return
        self.exit_dialog = ConfirmDialog(
            title="Exit Current Session?",
            message="Your current round progress will not be saved if you exit now.",
            confirm_label="Exit to Hub",
            cancel_label="Stay",
            on_confirm=self._confirm_exit,
            on_cancel=self._cancel_exit,
            sound=self.app.sound,
        )

    def _confirm_exit(self) -> None:
        self.exit_dialog = None
        self.app.change_screen(STATE_DASHBOARD)

    def _cancel_exit(self) -> None:
        self.exit_dialog = None

    def _toggle_pause(self) -> None:
        if self.phase in ("memorize", "recall", "feedback"):
            self.previous_phase = self.phase
            self.phase = "paused"
            self.rebuild_layout()
        elif self.phase == "paused":
            self.phase = self.previous_phase
            self.rebuild_layout()

    def rebuild_layout(self) -> None:
        pid = (
            int(self.app.current_player["player_id"])
            if self.app.current_player
            else -1
        )
        best_score = self.app.db.get_best_score(pid, "Memory Matrix") if pid > 0 else 0

        self.sel_title = Label(
            pygame.Rect(64, 30, 560, 40),
            "Memory Matrix",
            role="xl",
            bold=True,
        )
        self.sel_sub = Label(
            pygame.Rect(64, 72, 680, 24),
            f"{self.play_mode.title()} Mode   •   Best Score: {best_score:,} pts",
            role="sm",
            color_key="cyan",
        )
        self.sel_back_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 204, 34, 140, 40),
            "Back",
            on_click=lambda: self.app.change_screen(STATE_DASHBOARD),
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )

        col_w = (WINDOW_WIDTH - 128 - 32) // 3
        card_y = 128
        card_h = 330
        self.fmt_cards: List[Card] = []
        self.fmt_labels: List[Label] = []
        self.format_buttons = []

        for idx, fmt_key in enumerate(
            [FORMAT_POSITION, FORMAT_SEQUENTIAL, FORMAT_DISTRACTOR]
        ):
            meta = FORMAT_META[fmt_key]
            fx = 64 + idx * (col_w + 16)
            is_sel = self.selected_format == fmt_key
            self.fmt_cards.append(
                Card(
                    pygame.Rect(fx, card_y, col_w, card_h),
                    accent_key=meta["accent"],
                    elevated=is_sel,
                )
            )
            self.fmt_labels.append(
                Label(
                    pygame.Rect(fx + 22, card_y + 22, col_w - 44, 30),
                    meta["title"],
                    role="lg",
                    bold=True,
                    color_key=meta["accent"],
                )
            )
            self.fmt_labels.append(
                Label(
                    pygame.Rect(fx + 22, card_y + 62, col_w - 44, 96),
                    meta["desc"],
                    role="sm",
                    color_key="text_sec",
                    wrap=True,
                )
            )
            btn = Button(
                pygame.Rect(fx + 22, card_y + 260, col_w - 44, 44),
                "Selected" if is_sel else "Select Format",
                on_click=lambda k=fmt_key: self._select_format(k),
                variant="primary" if is_sel else "secondary",
                sound=self.app.sound,
                icon_shape=meta["shape"],
                role="sm",
            )
            self.format_buttons.append(btn)

        action_y = 502
        total_action_w = 180 + 16 + 260
        start_x = (WINDOW_WIDTH - total_action_w) // 2
        self.tutorial_btn = Button(
            pygame.Rect(start_x, action_y, 180, 48),
            "Tutorial",
            on_click=self._open_tutorial_preview,
            variant="secondary",
            sound=self.app.sound,
            icon_shape="circle",
            role="sm",
        )
        self.start_btn = Button(
            pygame.Rect(start_x + 196, action_y, 260, 48),
            "Start Session",
            on_click=self._start_session,
            variant="success",
            sound=self.app.sound,
            icon_shape="diamond",
            role="md",
        )

        # In-Game HUD
        self.hud_bar = Card(pygame.Rect(36, 16, WINDOW_WIDTH - 72, 74), accent_key="cyan")
        self.hud_pause_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 284, 30, 110, 44),
            "Pause",
            on_click=self._toggle_pause,
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )
        self.hud_exit_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 162, 30, 110, 44),
            "Exit",
            on_click=self._request_exit,
            variant="danger",
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
        )
        self.timer_bar = ProgressBar(
            pygame.Rect((WINDOW_WIDTH - 432) // 2, 144, 432, 16),
            value=1.0,
            color_key="cyan",
        )

        self.tut_start_btn = Button(
            pygame.Rect((WINDOW_WIDTH - 240) // 2, 502, 240, 46),
            "Got It — Start",
            on_click=lambda: self._dismiss_tutorial(True),
            variant="primary",
            sound=self.app.sound,
            icon_shape="diamond",
        )

        px = (WINDOW_WIDTH - 280) // 2
        self.pause_resume_btn = Button(
            pygame.Rect(px, 286, 280, 48),
            "Resume Session",
            on_click=self._toggle_pause,
            variant="primary",
            sound=self.app.sound,
            icon_shape="diamond",
        )
        self.pause_restart_btn = Button(
            pygame.Rect(px, 348, 280, 48),
            "Restart Session",
            on_click=self._start_session,
            variant="secondary",
            sound=self.app.sound,
            icon_shape="circle",
        )
        self.pause_quit_btn = Button(
            pygame.Rect(px, 410, 280, 48),
            "Quit to Dashboard",
            on_click=self._request_exit,
            variant="danger",
            sound=self.app.sound,
            icon_shape="triangle",
        )

        if self.phase == "select":
            self.set_focus_list(
                [*self.format_buttons, self.tutorial_btn, self.start_btn, self.sel_back_btn]
            )
        elif self.phase == "tutorial":
            self.set_focus_list([self.tut_start_btn])
        elif self.phase == "paused":
            self.set_focus_list(
                [self.pause_resume_btn, self.pause_restart_btn, self.pause_quit_btn]
            )
        else:
            self.set_focus_list([self.hud_pause_btn, self.hud_exit_btn])

    def _select_format(self, fmt_key: str) -> None:
        self.selected_format = fmt_key
        self.rebuild_layout()

    def _open_tutorial_preview(self) -> None:
        self.round_index = 0
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.attempts = []
        self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        self.phase = "tutorial"
        self.rebuild_layout()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.exit_dialog is not None:
            self.exit_dialog.handle_event(event)
            return

        if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
            self.adaptive_card.handle_event(event)
            return

        if self.handle_focus_keys(event):
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.phase == "select":
                self.app.change_screen(STATE_DASHBOARD)
            elif self.phase == "tutorial":
                self._dismiss_tutorial(True)
            else:
                self._toggle_pause()
            return

        if self.phase == "select":
            for btn in self.format_buttons:
                if btn.handle_event(event):
                    return
            self.start_btn.handle_event(event)
            self.tutorial_btn.handle_event(event)
            self.sel_back_btn.handle_event(event)
            return

        if self.phase == "tutorial":
            self.tut_start_btn.handle_event(event)
            return

        if self.phase == "paused":
            self.pause_resume_btn.handle_event(event)
            self.pause_restart_btn.handle_event(event)
            self.pause_quit_btn.handle_event(event)
            return

        self.hud_pause_btn.handle_event(event)
        self.hud_exit_btn.handle_event(event)

        if (
            self.phase == "recall"
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            for cell, rect in self.tile_rects.items():
                if rect.collidepoint(event.pos):
                    self._handle_tile_click(cell)
                    return

    def update(self, dt: float) -> None:
        if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
            self.adaptive_card.update(dt)
            return

        expired = []
        for cell, rem in self.tile_anim.items():
            rem -= dt
            if rem <= 0.0:
                expired.append(cell)
            else:
                self.tile_anim[cell] = rem
        for cell in expired:
            del self.tile_anim[cell]

        if self.phase == "memorize":
            self.phase_timer += dt
            if self.selected_format == FORMAT_SEQUENTIAL:
                total_seq_time = self.seq_step_duration * len(self.target_cells)
                self.seq_step_index = min(
                    len(self.target_cells) - 1,
                    int(self.phase_timer / max(0.1, self.seq_step_duration)),
                )
                ratio = max(0.0, 1.0 - (self.phase_timer / max(0.1, total_seq_time)))
                self.timer_bar.set_value(ratio)
                if self.phase_timer >= total_seq_time:
                    self.phase = "recall"
                    self.recall_elapsed = 0.0
            else:
                ratio = max(0.0, 1.0 - (self.phase_timer / max(0.1, self.memorize_duration)))
                self.timer_bar.set_value(ratio)
                if self.phase_timer >= self.memorize_duration:
                    self.phase = "recall"
                    self.recall_elapsed = 0.0

        elif self.phase == "recall":
            self.recall_elapsed += dt
            rem_ratio = max(
                0.0, 1.0 - (self.recall_elapsed / max(1.0, self.recall_time_limit))
            )
            self.timer_bar.set_value(rem_ratio)
            if self.recall_elapsed >= self.recall_time_limit:
                self._complete_trial(correct=False, error_category="timeout")

        elif self.phase == "feedback":
            self.feedback_timer -= dt
            if self.feedback_timer <= 0.0:
                self._advance_after_feedback()

    def draw(self, surface: pygame.Surface) -> None:
        if self.phase == "select":
            self._draw_select(surface)
        elif self.phase == "tutorial":
            self._draw_tutorial(surface)
        else:
            self._draw_gameplay(surface)
            if self.phase == "paused":
                self._draw_pause_overlay(surface)
            elif self.phase == "adaptive_prompt" and self.adaptive_card is not None:
                self.adaptive_card.draw(surface, self.app.assets, self.app.settings)

        if self.exit_dialog is not None:
            self.exit_dialog.draw(surface, self.app.assets, self.app.settings)

    def _draw_select(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        self.sel_title.draw(surface, assets, settings)
        self.sel_sub.draw(surface, assets, settings)
        self.sel_back_btn.draw(surface, assets, settings)

        for idx, card in enumerate(self.fmt_cards):
            card.draw(surface, assets, settings)
            meta = FORMAT_META[
                [FORMAT_POSITION, FORMAT_SEQUENTIAL, FORMAT_DISTRACTOR][idx]
            ]
            draw_shape_badge(
                surface,
                meta["shape"],
                (card.rect.centerx, card.rect.top + 206),
                theme[meta["accent"]],
                radius=16,
            )

        for lbl in self.fmt_labels:
            lbl.draw(surface, assets, settings)
        for btn in self.format_buttons:
            btn.draw(surface, assets, settings)

        self.tutorial_btn.draw(surface, assets, settings)
        self.start_btn.draw(surface, assets, settings)

    def _draw_tutorial(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        box = pygame.Rect((WINDOW_WIDTH - 680) // 2, 132, 680, 444)
        card = Card(box, accent_key="cyan", elevated=True)
        card.draw(surface, assets, settings)

        title = Label(
            pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 34),
            f"Quick Guide: {FORMAT_META[self.selected_format]['title']}",
            role="lg",
            bold=True,
            color_key="cyan",
        )
        steps = [
            "1. Observe the highlighted pattern before the timer bar runs out.",
            "2. Target tiles use Cyan Diamonds; distractors use Amber Triangles.",
            "3. Once hidden, click the target tiles quickly for speed and streak bonuses.",
        ]
        title.draw(surface, assets, settings)
        for i, line in enumerate(steps):
            step_lbl = Label(
                pygame.Rect(box.left + 32, box.top + 82 + i * 52, box.width - 64, 44),
                line,
                role="sm",
                color_key="text",
                wrap=True,
            )
            step_lbl.draw(surface, assets, settings)

        ly = box.top + 276
        draw_shape_badge(surface, "diamond", (box.left + 72, ly), theme["cyan"], radius=11)
        lbl1 = Label(
            pygame.Rect(box.left + 98, ly - 13, 220, 26),
            "Cyan Diamond = Target",
            role="sm",
            bold=True,
        )
        draw_shape_badge(
            surface, "triangle", (box.left + 360, ly), theme["warning"], radius=11
        )
        lbl2 = Label(
            pygame.Rect(box.left + 386, ly - 13, 250, 26),
            "Amber Triangle = Distractor",
            role="sm",
            bold=True,
        )
        lbl1.draw(surface, assets, settings)
        lbl2.draw(surface, assets, settings)
        self.tut_start_btn.draw(surface, assets, settings)

    def _draw_gameplay(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        meta = FORMAT_META[self.selected_format]

        self.hud_bar.draw(surface, assets, settings)
        mode_tag = self.play_mode.upper()
        fmt_lbl = Label(
            pygame.Rect(56, 26, 320, 26),
            f"MEMORY MATRIX • {meta['short'].upper()} [{mode_tag}]",
            role="xs",
            bold=True,
            color_key=meta["accent"],
        )
        rnd_lbl = Label(
            pygame.Rect(56, 52, 320, 28),
            f"Round {min(self.round_index + 1, self.TOTAL_ROUNDS)} / {self.TOTAL_ROUNDS}   •   Grid {self.grid_size}x{self.grid_size}",
            role="md",
            bold=True,
        )
        score_lbl = Label(
            pygame.Rect(390, 36, 220, 34),
            f"Score: {self.score:,}",
            role="lg",
            bold=True,
            mono=True,
            color_key="cyan",
        )
        status_right = (
            f"Lives: {self.lives_remaining}/2"
            if self.play_mode == PLAY_MODE_CHALLENGE
            else f"Streak: {self.streak}x"
        )
        streak_lbl = Label(
            pygame.Rect(620, 36, 210, 34),
            status_right,
            role="md",
            bold=True,
            mono=True,
            color_key="warning" if self.play_mode == PLAY_MODE_CHALLENGE else "success",
        )
        fmt_lbl.draw(surface, assets, settings)
        rnd_lbl.draw(surface, assets, settings)
        score_lbl.draw(surface, assets, settings)
        streak_lbl.draw(surface, assets, settings)

        self.hud_pause_btn.draw(surface, assets, settings)
        self.hud_exit_btn.draw(surface, assets, settings)

        if self.phase == "memorize":
            prompt = (
                "WATCH THE SEQUENCE ORDER..."
                if self.selected_format == FORMAT_SEQUENTIAL
                else "MEMORIZE TARGET DIAMOND POSITIONS..."
            )
            p_color = "cyan"
        elif self.phase == "recall":
            rem_clicks = len(self.target_cells) - len(self.selected_cells)
            prompt = f"SELECT {rem_clicks} TARGET TILE(S) ({self.recall_time_limit - self.recall_elapsed:.1f}s)"
            p_color = "text"
        elif self.phase == "feedback":
            prompt = self.feedback_text
            p_color = self.feedback_color_key
        elif self.phase == "adaptive_prompt":
            prompt = "ADAPTIVE ENGINE REVIEWING RECENT PERFORMANCE..."
            p_color = "cyan"
        else:
            prompt = "SESSION PAUSED"
            p_color = "warning"

        prompt_lbl = Label(
            pygame.Rect(120, 104, WINDOW_WIDTH - 240, 32),
            prompt,
            role="md",
            bold=True,
            color_key=p_color,
            align="center",
        )
        prompt_lbl.draw(surface, assets, settings)
        self.timer_bar.draw(surface, assets, settings)

        for cell, rect in self.tile_rects.items():
            self._draw_tile(surface, cell, rect)

    def _draw_tile(
        self, surface: pygame.Surface, cell: Tuple[int, int], rect: pygame.Rect
    ) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        fill = theme["card"]
        border = theme["border"]
        shape = None
        shape_color = theme["text"]
        badge_num: Optional[int] = None

        is_target = cell in self.target_cells
        is_distractor = cell in self.distractor_cells
        is_selected = cell in self.selected_cells

        if self.phase == "memorize":
            if self.selected_format == FORMAT_SEQUENTIAL:
                if (
                    0 <= self.seq_step_index < len(self.target_cells)
                    and self.target_cells[self.seq_step_index] == cell
                ):
                    fill = theme["purple"]
                    border = theme["text"]
                    shape = "circle"
                    badge_num = self.seq_step_index + 1
            else:
                if is_target:
                    fill = theme["blue"]
                    border = theme["cyan"]
                    shape = "diamond"
                elif is_distractor:
                    fill = theme["secondary"]
                    border = theme["warning"]
                    shape = "triangle"
                    shape_color = theme["warning"]

        elif self.phase == "recall":
            if is_selected:
                fill = theme["success"]
                border = theme["text"]
                shape = "diamond"
                if self.selected_format == FORMAT_SEQUENTIAL:
                    badge_num = self.selected_cells.index(cell) + 1

        elif self.phase == "feedback":
            if is_target and is_selected:
                fill = theme["success"]
                border = theme["text"]
                shape = "diamond"
            elif is_target and not is_selected:
                fill = theme["blue"]
                border = theme["cyan"]
                shape = "diamond"
            elif is_selected and not is_target:
                fill = theme["error"]
                border = theme["text"]
                shape = "triangle"

        draw_rect = rect
        if cell in self.tile_anim and settings.get("animations", True):
            draw_rect = rect.inflate(-6, -6)

        bw = 2 if settings.get("high_contrast") else 1
        panel = assets.get_rounded_panel(
            draw_rect.width, draw_rect.height, fill, border, border_width=bw, radius=10
        )
        surface.blit(panel, draw_rect.topleft)

        if shape is not None:
            r = max(10, draw_rect.width // 5)
            draw_shape_badge(surface, shape, draw_rect.center, shape_color, radius=r)

        if badge_num is not None:
            num_font = assets.get_font("md", bold=True, mono=True)
            num_surf = num_font.render(
                str(badge_num),
                True,
                (0, 0, 0) if settings.get("high_contrast") else theme["text"],
            )
            surface.blit(num_surf, (draw_rect.left + 10, draw_rect.top + 6))

    def _draw_pause_overlay(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        box = pygame.Rect((WINDOW_WIDTH - 420) // 2, 200, 420, 300)
        card = Card(box, accent_key="warning", elevated=True)
        card.draw(surface, assets, settings)

        title = Label(
            pygame.Rect(box.left + 24, box.top + 24, box.width - 48, 36),
            "Session Paused",
            role="xl",
            bold=True,
            color_key="warning",
            align="center",
        )
        title.draw(surface, assets, settings)
        self.pause_resume_btn.draw(surface, assets, settings)
        self.pause_restart_btn.draw(surface, assets, settings)
        self.pause_quit_btn.draw(surface, assets, settings)