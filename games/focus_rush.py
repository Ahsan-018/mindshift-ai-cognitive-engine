# """Focus Rush module supporting Training, Adaptive (between-wave recommendations), and Challenge modes."""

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


# FORMAT_TARGET = "target_selection"
# FORMAT_DISTRACTOR = "distractor_filtering"
# FORMAT_RULE_SWITCH = "changing_rule"

# FORMAT_META: Dict[str, Dict[str, str]] = {
#     FORMAT_TARGET: {
#         "title": "Target Selection",
#         "short": "Target Scan",
#         "accent": "blue",
#         "shape": "triangle",
#         "desc": "Scan the arena and click every target matching the active shape and color rule.",
#     },
#     FORMAT_DISTRACTOR: {
#         "title": "Distractor Filtering",
#         "short": "Filter",
#         "accent": "cyan",
#         "shape": "diamond",
#         "desc": "Select true targets while inhibiting near-match distractors (same shape or same color).",
#     },
#     FORMAT_RULE_SWITCH: {
#         "title": "Changing Rule",
#         "short": "Rule Shift",
#         "accent": "warning",
#         "shape": "circle",
#         "desc": "Adapt quickly when a mid-round warning banner shifts the active target shape and color.",
#     },
# }

# RULE_SPECS = [
#     ("Cyan Diamonds", "diamond", "cyan"),
#     ("Purple Circles", "circle", "purple"),
#     ("Amber Triangles", "triangle", "warning"),
#     ("Green Squares", "square", "success"),
# ]

# MAX_ARENA_OBJECTS = 25


# class FocusRushScreen(BaseScreen):
#     """Playable Focus Rush screen with Adaptive Mode, Training Mode, and Challenge Mode."""

#     TOTAL_WAVES = 4

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.selected_format: str = FORMAT_TARGET
#         self.play_mode: str = PLAY_MODE_TRAINING
#         self.pace_modifier: str = "normal"
#         self.phase: str = "select"  # select | tutorial | playing | wave_feedback | adaptive_prompt | paused
#         self.previous_phase: str = "playing"

#         self.wave_index: int = 0
#         self.score: int = 0
#         self.streak: int = 0
#         self.best_streak: int = 0
#         self.correct_hits: int = 0
#         self.wrong_clicks: int = 0
#         self.missed_targets: int = 0
#         self.lives_remaining: int = 3
#         self.attempts: List[Dict[str, Any]] = []
#         self.session_started_at: str = ""

#         self.arena_rect = pygame.Rect(72, 168, WINDOW_WIDTH - 144, 512)
#         self.objects: List[Dict[str, Any]] = []
#         self.active_rule: Tuple[str, str, str] = RULE_SPECS[0]
#         self.pending_rule: Optional[Tuple[str, str, str]] = None
#         self.wave_duration: float = 13.0
#         self.wave_elapsed: float = 0.0
#         self.rule_switched: bool = False
#         self.switch_warning_active: bool = False
#         self.feedback_timer: float = 0.0
#         self.wave_summary_text: str = ""
#         self.wave_summary_color: str = "success"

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
#         self.wave_index = 0
#         self.score = 0
#         self.streak = 0
#         self.best_streak = 0
#         self.correct_hits = 0
#         self.wrong_clicks = 0
#         self.missed_targets = 0
#         self.lives_remaining = 3
#         self.attempts = []
#         self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
#         self.app.adaptive_tracker.reset()

#         if not self.app.settings.get("tutorial_seen_focus_rush", False):
#             self.phase = "tutorial"
#             self.rebuild_layout()
#         else:
#             self._begin_wave()

#     def _dismiss_tutorial(self, save_flag: bool = True) -> None:
#         if save_flag:
#             self.app.settings.set("tutorial_seen_focus_rush", True)
#         self._begin_wave()

#     def _begin_wave(self) -> None:
#         self.wave_elapsed = 0.0
#         base_dur = max(10.0, 13.5 - self.wave_index * 0.8)
#         pace_mult = 1.3 if self.pace_modifier == "relaxed" else (
#             0.82 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
#         )
#         self.wave_duration = round(base_dur * pace_mult, 1)
#         self.rule_switched = False
#         self.switch_warning_active = False

#         rule_idx = self.wave_index % len(RULE_SPECS)
#         self.active_rule = RULE_SPECS[rule_idx]
#         self.pending_rule = RULE_SPECS[(rule_idx + 1) % len(RULE_SPECS)]

#         self._spawn_arena_objects()
#         self.phase = "playing"
#         self.rebuild_layout()

#     def _spawn_arena_objects(self) -> None:
#         self.objects.clear()
#         tier_boost = 2 if self.play_mode == PLAY_MODE_CHALLENGE else 0
#         total_count = min(MAX_ARENA_OBJECTS, 14 + (self.wave_index + tier_boost) * 3)
#         target_count = max(5, total_count // 3)

#         _, t_shape, t_color = self.active_rule
#         _, next_shape, next_color = self.pending_rule or RULE_SPECS[1]

#         specs: List[Tuple[str, str]] = [(t_shape, t_color) for _ in range(target_count)]

#         if self.selected_format == FORMAT_RULE_SWITCH:
#             for _ in range(target_count):
#                 specs.append((next_shape, next_color))

#         while len(specs) < total_count:
#             if self.selected_format == FORMAT_DISTRACTOR:
#                 if random.random() < 0.5:
#                     other_colors = [c for (_, _, c) in RULE_SPECS if c != t_color]
#                     specs.append((t_shape, random.choice(other_colors)))
#                 else:
#                     other_shapes = [s for (_, s, _) in RULE_SPECS if s != t_shape]
#                     specs.append((random.choice(other_shapes), t_color))
#             else:
#                 other_rules = [
#                     (s, c)
#                     for (_, s, c) in RULE_SPECS
#                     if (s, c) != (t_shape, t_color)
#                     and (
#                         self.selected_format != FORMAT_RULE_SWITCH
#                         or (s, c) != (next_shape, next_color)
#                     )
#                 ]
#                 specs.append(random.choice(other_rules))

#         random.shuffle(specs)
#         radius = 24
#         margin = radius + 12
#         speed_mult = 0.6 if self.pace_modifier == "relaxed" else (
#             1.35 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
#         )
#         speed_base = (
#             (24.0 + self.wave_index * 8.0) * speed_mult
#             if self.app.settings.get("animations", True)
#             else 0.0
#         )

#         for shape, color_key in specs[:MAX_ARENA_OBJECTS]:
#             placed = False
#             for _ in range(40):
#                 px = random.uniform(
#                     self.arena_rect.left + margin, self.arena_rect.right - margin
#                 )
#                 py = random.uniform(
#                     self.arena_rect.top + margin, self.arena_rect.bottom - margin
#                 )
#                 if all(
#                     (px - o["x"]) ** 2 + (py - o["y"]) ** 2 >= (radius * 2.3) ** 2
#                     for o in self.objects
#                 ):
#                     placed = True
#                     break
#             if not placed:
#                 px = random.uniform(
#                     self.arena_rect.left + margin, self.arena_rect.right - margin
#                 )
#                 py = random.uniform(
#                     self.arena_rect.top + margin, self.arena_rect.bottom - margin
#                 )

#             vx = random.choice([-1, 1]) * random.uniform(0.6, 1.0) * speed_base
#             vy = random.choice([-1, 1]) * random.uniform(0.6, 1.0) * speed_base
#             self.objects.append(
#                 {
#                     "x": px,
#                     "y": py,
#                     "vx": vx,
#                     "vy": vy,
#                     "radius": radius,
#                     "shape": shape,
#                     "color_key": color_key,
#                     "spawn_time": self.wave_elapsed,
#                     "active": True,
#                 }
#             )

#     def _is_target(self, obj: Dict[str, Any]) -> bool:
#         _, t_shape, t_color = self.active_rule
#         return obj["shape"] == t_shape and obj["color_key"] == t_color

#     def _remaining_targets(self) -> int:
#         return sum(1 for o in self.objects if o["active"] and self._is_target(o))

#     def _handle_arena_click(self, pos: Tuple[int, int]) -> None:
#         if self.phase != "playing":
#             return

#         clicked_obj = None
#         for obj in reversed(self.objects):
#             if not obj["active"]:
#                 continue
#             dx = pos[0] - obj["x"]
#             dy = pos[1] - obj["y"]
#             if dx * dx + dy * dy <= (obj["radius"] + 5) ** 2:
#                 clicked_obj = obj
#                 break

#         if clicked_obj is None:
#             return

#         rt = round(max(0.12, self.wave_elapsed - clicked_obj["spawn_time"]), 2)
#         if self._is_target(clicked_obj):
#             clicked_obj["active"] = False
#             self.correct_hits += 1
#             self.streak += 1
#             self.best_streak = max(self.best_streak, self.streak)
#             pts = compute_trial_points(True, min(rt, 3.5), self.streak, target_time=4.0)
#             self.score += pts["total"]
#             self.attempts.append(
#                 {
#                     "challenge_type": self.selected_format,
#                     "interaction_type": self.selected_format,
#                     "correct": 1,
#                     "response_time": rt,
#                     "error_category": "none",
#                 }
#             )
#             self.app.adaptive_tracker.record_attempt(
#                 "focus_rush", self.selected_format, True, rt, "none"
#             )
#             self.app.sound.play("correct")

#             if self._remaining_targets() == 0 and (
#                 self.selected_format != FORMAT_RULE_SWITCH or self.rule_switched
#             ):
#                 self._complete_wave()
#         else:
#             self.wrong_clicks += 1
#             self.streak = 0
#             if self.play_mode == PLAY_MODE_CHALLENGE:
#                 self.lives_remaining = max(0, self.lives_remaining - 1)
#             err_cat = (
#                 "rule_switch_error"
#                 if (self.selected_format == FORMAT_RULE_SWITCH and self.rule_switched)
#                 else "distractor_click"
#             )
#             self.attempts.append(
#                 {
#                     "challenge_type": self.selected_format,
#                     "interaction_type": self.selected_format,
#                     "correct": 0,
#                     "response_time": rt,
#                     "error_category": err_cat,
#                 }
#             )
#             self.app.adaptive_tracker.record_attempt(
#                 "focus_rush", self.selected_format, False, rt, err_cat
#             )
#             self.app.sound.play("wrong")

#             if self.play_mode == PLAY_MODE_CHALLENGE and self.lives_remaining <= 0:
#                 self._finish_session(completed_all=False)

#     def _complete_wave(self) -> None:
#         missed_now = 0
#         for obj in self.objects:
#             if obj["active"] and self._is_target(obj):
#                 obj["active"] = False
#                 missed_now += 1
#                 self.missed_targets += 1
#                 self.attempts.append(
#                     {
#                         "challenge_type": self.selected_format,
#                         "interaction_type": self.selected_format,
#                         "correct": 0,
#                         "response_time": round(self.wave_duration, 2),
#                         "error_category": "missed_target",
#                     }
#                 )
#                 self.app.adaptive_tracker.record_attempt(
#                     "focus_rush",
#                     self.selected_format,
#                     False,
#                     round(self.wave_duration, 2),
#                     "missed_target",
#                 )

#         self.app.adaptive_tracker.mark_round_completed()

#         if missed_now == 0:
#             self.wave_summary_text = f"Wave {self.wave_index + 1} Cleared! 0 Targets Missed."
#             self.wave_summary_color = "success"
#         else:
#             self.wave_summary_text = (
#                 f"Wave {self.wave_index + 1} Complete — {missed_now} Target(s) Missed."
#             )
#             self.wave_summary_color = "warning"

#         self.phase = "wave_feedback"
#         self.feedback_timer = 1.15 if self.app.settings.get("animations", True) else 0.5

#     def _advance_after_feedback(self) -> None:
#         self.wave_index += 1
#         if self.wave_index >= self.TOTAL_WAVES:
#             self._finish_session(completed_all=True)
#             return
#         if self.play_mode == PLAY_MODE_ADAPTIVE and self._try_trigger_adaptive_prompt():
#             return
#         self._begin_wave()

#     def _try_trigger_adaptive_prompt(self) -> bool:
#         past_adaps = []
#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             past_adaps = self.app.db.get_adaptation_history(pid, limit=6)

#         candidates = self.app.adaptive_engine.evaluate(
#             game_type="Focus Rush",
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

#     def _handle_adaptive_decision(self, decision: str, rec: Dict[str, Any]) -> None:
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
#             target_state = rec.get("target_game_state", "focus_rush")
#             target_fmt = rec.get("target_format", self.selected_format)
#             pace = rec.get("pace_modifier", "normal")

#             if target_state == "dual_task":
#                 dt_screen = self.app.screens.get("dual_task")
#                 if dt_screen and hasattr(dt_screen, "configure_launch"):
#                     dt_screen.configure_launch(mission_key="focus_count", auto_start=True)
#                     self.app.change_screen("dual_task")
#                     return

#             if target_state == "focus_rush" and target_fmt in FORMAT_META:
#                 self.selected_format = target_fmt
#                 self.pace_modifier = pace
#                 self.app.toast.show(
#                     f"Switched format to {FORMAT_META[target_fmt]['title']}.",
#                     kind="success",
#                 )
#                 self._begin_wave()
#                 return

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
#         self._begin_wave()

#     def _finish_session(self, completed_all: bool = True) -> None:
#         summary = compute_session_summary(
#             self.attempts, completed=completed_all, target_time=4.0
#         )
#         summary["correct_hits"] = self.correct_hits
#         summary["wrong_clicks"] = self.wrong_clicks
#         summary["missed_targets"] = self.missed_targets
#         self.score = summary["final_score"]
#         self.app.sound.play("complete")

#         # Tag game_mode if launched from today's Daily Challenge
#         dc = getattr(self.app, "active_daily_challenge", None)
#         mode_label = f"{FORMAT_META[self.selected_format]['title']} [{self.play_mode.title()}]"
#         if dc is not None and dc.get("format_key") == self.selected_format:
#             mode_label = f"{mode_label} [DAILY:{dc['id']}]"

#         prev_session = None
#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             prev_session = self.app.db.get_previous_session(pid, "Focus Rush")
#             session_id = self.app.db.save_session(
#                 player_id=pid,
#                 game_type="Focus Rush",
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
#                 game_type="Focus Rush",
#                 format_key=self.selected_format,
#                 best_streak=max(self.best_streak, summary.get("best_streak", 0)),
#             )

#         self.app.last_results = {
#             "game_type": "Focus Rush",
#             "game_state": "focus_rush",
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
#             message="Your current Focus Rush progress will not be saved if you exit now.",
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
#         if self.phase in ("playing", "wave_feedback"):
#             self.previous_phase = self.phase
#             self.phase = "paused"
#             self.rebuild_layout()
#         elif self.phase == "paused":
#             self.phase = self.previous_phase
#             self.rebuild_layout()

#     def _select_format(self, fmt_key: str) -> None:
#         self.selected_format = fmt_key
#         self.rebuild_layout()

#     def _open_tutorial_preview(self) -> None:
#         self.wave_index = 0
#         self.score = 0
#         self.streak = 0
#         self.best_streak = 0
#         self.attempts = []
#         self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
#         self.phase = "tutorial"
#         self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         pid = (
#             int(self.app.current_player["player_id"])
#             if self.app.current_player
#             else -1
#         )
#         best_score = self.app.db.get_best_score(pid, "Focus Rush") if pid > 0 else 0

#         self.sel_title = Label(
#             pygame.Rect(64, 36, 720, 44),
#             f"Focus Rush — {self.play_mode.title()} Mode",
#             role="title",
#             bold=True,
#         )
#         self.sel_sub = Label(
#             pygame.Rect(64, 86, 820, 26),
#             f"Best Score: {best_score:,} pts  •  Select starting format below",
#             role="sm",
#             color_key="blue",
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
#             [FORMAT_TARGET, FORMAT_DISTRACTOR, FORMAT_RULE_SWITCH]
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

#         self.hud_bar = Card(pygame.Rect(36, 14, WINDOW_WIDTH - 72, 70), accent_key="blue")
#         self.hud_pause_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 284, 26, 110, 44),
#             "Pause",
#             on_click=self._toggle_pause,
#             variant="secondary",
#             sound=self.app.sound,
#             icon_shape="square",
#             role="sm",
#         )
#         self.hud_exit_btn = Button(
#             pygame.Rect(WINDOW_WIDTH - 162, 26, 110, 44),
#             "Exit",
#             on_click=self._request_exit,
#             variant="danger",
#             sound=self.app.sound,
#             icon_shape="triangle",
#             role="sm",
#         )
#         self.timer_bar = ProgressBar(
#             pygame.Rect(72, 144, WINDOW_WIDTH - 144, 12),
#             value=1.0,
#             color_key="cyan",
#         )

#         self.tut_start_btn = Button(
#             pygame.Rect((WINDOW_WIDTH - 240) // 2, 504, 240, 48),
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
#             self.phase == "playing"
#             and event.type == pygame.MOUSEBUTTONDOWN
#             and event.button == 1
#         ):
#             self._handle_arena_click(event.pos)

#     def update(self, dt: float) -> None:
#         if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
#             self.adaptive_card.update(dt)
#             return

#         if self.phase == "playing":
#             self.wave_elapsed += dt
#             rem_ratio = max(
#                 0.0, 1.0 - (self.wave_elapsed / max(1.0, self.wave_duration))
#             )
#             self.timer_bar.set_value(rem_ratio)

#             if self.selected_format == FORMAT_RULE_SWITCH and not self.rule_switched:
#                 switch_at = self.wave_duration * 0.48
#                 if switch_at - 1.5 <= self.wave_elapsed < switch_at:
#                     self.switch_warning_active = True
#                 elif self.wave_elapsed >= switch_at and self.pending_rule is not None:
#                     self.rule_switched = True
#                     self.switch_warning_active = False
#                     self.active_rule = self.pending_rule
#                     self.app.sound.play("toggle")
#                     for obj in self.objects:
#                         if obj["active"] and self._is_target(obj):
#                             obj["spawn_time"] = self.wave_elapsed

#             for obj in self.objects:
#                 if not obj["active"]:
#                     continue
#                 r = obj["radius"]
#                 obj["x"] += obj["vx"] * dt
#                 obj["y"] += obj["vy"] * dt
#                 if obj["x"] - r < self.arena_rect.left + 8:
#                     obj["x"] = self.arena_rect.left + 8 + r
#                     obj["vx"] = abs(obj["vx"])
#                 elif obj["x"] + r > self.arena_rect.right - 8:
#                     obj["x"] = self.arena_rect.right - 8 - r
#                     obj["vx"] = -abs(obj["vx"])
#                 if obj["y"] - r < self.arena_rect.top + 8:
#                     obj["y"] = self.arena_rect.top + 8 + r
#                     obj["vy"] = abs(obj["vy"])
#                 elif obj["y"] + r > self.arena_rect.bottom - 8:
#                     obj["y"] = self.arena_rect.bottom - 8 - r
#                     obj["vy"] = -abs(obj["vy"])

#             if self.wave_elapsed >= self.wave_duration:
#                 self._complete_wave()

#         elif self.phase == "wave_feedback":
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
#                 [FORMAT_TARGET, FORMAT_DISTRACTOR, FORMAT_RULE_SWITCH][idx]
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

#         box = pygame.Rect((WINDOW_WIDTH - 680) // 2, 130, 680, 440)
#         card = Card(box, accent_key="blue", elevated=True)
#         card.draw(surface, assets, settings)

#         title = Label(
#             pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 36),
#             f"Quick Guide: {FORMAT_META[self.selected_format]['title']}",
#             role="xl",
#             bold=True,
#             color_key="blue",
#         )
#         body = Label(
#             pygame.Rect(box.left + 32, box.top + 84, box.width - 64, 180),
#             "1. Read the active target rule banner above the arena (both Shape and Color must match).\n"
#             "2. Click every matching target quickly while avoiding distractors.\n"
#             "3. In Changing Rule mode, watch for the amber warning banner before the target rule switches mid-wave.",
#             role="md",
#             color_key="text",
#             wrap=True,
#         )
#         title.draw(surface, assets, settings)
#         body.draw(surface, assets, settings)
#         self.tut_start_btn.draw(surface, assets, settings)

#     def _draw_gameplay(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme
#         meta = FORMAT_META[self.selected_format]

#         self.hud_bar.draw(surface, assets, settings)
#         mode_tag = self.play_mode.upper()
#         fmt_lbl = Label(
#             pygame.Rect(56, 22, 300, 24),
#             f"FOCUS RUSH • {meta['short'].upper()} [{mode_tag}]",
#             role="xs",
#             bold=True,
#             color_key=meta["accent"],
#         )
#         wave_lbl = Label(
#             pygame.Rect(56, 48, 260, 26),
#             f"Wave {min(self.wave_index + 1, self.TOTAL_WAVES)} / {self.TOTAL_WAVES}",
#             role="md",
#             bold=True,
#         )
#         score_lbl = Label(
#             pygame.Rect(340, 32, 210, 32),
#             f"Score: {self.score:,}",
#             role="lg",
#             bold=True,
#             mono=True,
#             color_key="cyan",
#         )
#         extra_str = (
#             f"Lives: {self.lives_remaining}/3  •  Hits: {self.correct_hits}"
#             if self.play_mode == PLAY_MODE_CHALLENGE
#             else f"Hits: {self.correct_hits}  •  Wrong: {self.wrong_clicks}  •  Missed: {self.missed_targets}"
#         )
#         counts_lbl = Label(
#             pygame.Rect(556, 34, 410, 28),
#             extra_str,
#             role="sm",
#             mono=True,
#             color_key="warning" if self.play_mode == PLAY_MODE_CHALLENGE else "text_sec",
#         )
#         fmt_lbl.draw(surface, assets, settings)
#         wave_lbl.draw(surface, assets, settings)
#         score_lbl.draw(surface, assets, settings)
#         counts_lbl.draw(surface, assets, settings)

#         self.hud_pause_btn.draw(surface, assets, settings)
#         self.hud_exit_btn.draw(surface, assets, settings)

#         rule_name, r_shape, r_color = self.active_rule
#         banner_rect = pygame.Rect(72, 94, WINDOW_WIDTH - 144, 42)
#         if self.phase == "wave_feedback":
#             banner_accent = self.wave_summary_color
#             banner_text = self.wave_summary_text
#         elif self.switch_warning_active and self.pending_rule is not None:
#             banner_accent = "warning"
#             banner_text = (
#                 f"RULE SHIFT INCOMING! Prepare to switch to: {self.pending_rule[0].upper()}"
#             )
#         else:
#             banner_accent = r_color
#             banner_text = f"ACTIVE TARGET RULE: CLICK ALL {rule_name.upper()} ({self._remaining_targets()} left)"

#         b_panel = assets.get_rounded_panel(
#             banner_rect.width,
#             banner_rect.height,
#             theme["card_hover"],
#             theme[banner_accent],
#             border_width=2,
#             radius=8,
#         )
#         surface.blit(b_panel, banner_rect.topleft)
#         draw_shape_badge(
#             surface,
#             r_shape,
#             (banner_rect.left + 26, banner_rect.centery),
#             theme[r_color],
#             radius=10,
#         )
#         b_lbl = Label(
#             pygame.Rect(banner_rect.left + 48, banner_rect.top + 4, banner_rect.width - 64, 34),
#             banner_text,
#             role="md",
#             bold=True,
#             color_key=banner_accent,
#         )
#         b_lbl.draw(surface, assets, settings)
#         self.timer_bar.draw(surface, assets, settings)

#         arena_panel = assets.get_rounded_panel(
#             self.arena_rect.width,
#             self.arena_rect.height,
#             theme["secondary"],
#             theme["border"],
#             border_width=2 if settings.get("high_contrast") else 1,
#             radius=12,
#         )
#         surface.blit(arena_panel, self.arena_rect.topleft)

#         for obj in self.objects:
#             if not obj["active"]:
#                 continue
#             cx, cy = int(obj["x"]), int(obj["y"])
#             r = int(obj["radius"])
#             col = theme[obj["color_key"]]
#             pygame.draw.circle(surface, theme["card"], (cx, cy), r)
#             pygame.draw.circle(surface, col, (cx, cy), r, width=2)
#             draw_shape_badge(surface, obj["shape"], (cx, cy), col, radius=max(10, r // 2))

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
"""Focus Rush module supporting Training, Adaptive (between-wave recommendations), and Challenge modes."""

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


FORMAT_TARGET = "target_selection"
FORMAT_DISTRACTOR = "distractor_filtering"
FORMAT_RULE_SWITCH = "changing_rule"

FORMAT_META: Dict[str, Dict[str, str]] = {
    FORMAT_TARGET: {
        "title": "Target Selection",
        "short": "Target Scan",
        "accent": "blue",
        "shape": "triangle",
        "desc": "Scan the arena and click every target matching the active shape and color rule.",
    },
    FORMAT_DISTRACTOR: {
        "title": "Distractor Filtering",
        "short": "Filter",
        "accent": "cyan",
        "shape": "diamond",
        "desc": "Select true targets while ignoring near-match distractors (same shape or color).",
    },
    FORMAT_RULE_SWITCH: {
        "title": "Changing Rule",
        "short": "Rule Shift",
        "accent": "warning",
        "shape": "circle",
        "desc": "Adapt quickly when a warning banner shifts the active target rule mid-wave.",
    },
}

RULE_SPECS = [
    ("Cyan Diamonds", "diamond", "cyan"),
    ("Purple Circles", "circle", "purple"),
    ("Amber Triangles", "triangle", "warning"),
    ("Green Squares", "square", "success"),
]

MAX_ARENA_OBJECTS = 25


class FocusRushScreen(BaseScreen):
    """Playable Focus Rush screen with Adaptive Mode, Training Mode, and Challenge Mode."""

    TOTAL_WAVES = 4

    def __init__(self, app) -> None:
        super().__init__(app)
        self.selected_format: str = FORMAT_TARGET
        self.play_mode: str = PLAY_MODE_TRAINING
        self.pace_modifier: str = "normal"
        self.phase: str = "select"  # select | tutorial | playing | wave_feedback | adaptive_prompt | paused
        self.previous_phase: str = "playing"

        self.wave_index: int = 0
        self.score: int = 0
        self.streak: int = 0
        self.best_streak: int = 0
        self.correct_hits: int = 0
        self.wrong_clicks: int = 0
        self.missed_targets: int = 0
        self.lives_remaining: int = 3
        self.attempts: List[Dict[str, Any]] = []
        self.session_started_at: str = ""

        self.arena_rect = pygame.Rect(72, 168, WINDOW_WIDTH - 144, 512)
        self.objects: List[Dict[str, Any]] = []
        self.active_rule: Tuple[str, str, str] = RULE_SPECS[0]
        self.pending_rule: Optional[Tuple[str, str, str]] = None
        self.wave_duration: float = 13.0
        self.wave_elapsed: float = 0.0
        self.rule_switched: bool = False
        self.switch_warning_active: bool = False
        self.feedback_timer: float = 0.0
        self.wave_summary_text: str = ""
        self.wave_summary_color: str = "success"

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
        self.wave_index = 0
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.correct_hits = 0
        self.wrong_clicks = 0
        self.missed_targets = 0
        self.lives_remaining = 3
        self.attempts = []
        self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        self.app.adaptive_tracker.reset()

        if not self.app.settings.get("tutorial_seen_focus_rush", False):
            self.phase = "tutorial"
            self.rebuild_layout()
        else:
            self._begin_wave()

    def _dismiss_tutorial(self, save_flag: bool = True) -> None:
        if save_flag:
            self.app.settings.set("tutorial_seen_focus_rush", True)
        self._begin_wave()

    def _begin_wave(self) -> None:
        self.wave_elapsed = 0.0
        base_dur = max(10.0, 13.5 - self.wave_index * 0.8)
        pace_mult = 1.3 if self.pace_modifier == "relaxed" else (
            0.82 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
        )
        self.wave_duration = round(base_dur * pace_mult, 1)
        self.rule_switched = False
        self.switch_warning_active = False

        rule_idx = self.wave_index % len(RULE_SPECS)
        self.active_rule = RULE_SPECS[rule_idx]
        self.pending_rule = RULE_SPECS[(rule_idx + 1) % len(RULE_SPECS)]

        self._spawn_arena_objects()
        self.phase = "playing"
        self.rebuild_layout()

    def _spawn_arena_objects(self) -> None:
        self.objects.clear()
        tier_boost = 2 if self.play_mode == PLAY_MODE_CHALLENGE else 0
        total_count = min(MAX_ARENA_OBJECTS, 14 + (self.wave_index + tier_boost) * 3)
        target_count = max(5, total_count // 3)

        _, t_shape, t_color = self.active_rule
        _, next_shape, next_color = self.pending_rule or RULE_SPECS[1]

        specs: List[Tuple[str, str]] = [(t_shape, t_color) for _ in range(target_count)]

        if self.selected_format == FORMAT_RULE_SWITCH:
            for _ in range(target_count):
                specs.append((next_shape, next_color))

        while len(specs) < total_count:
            if self.selected_format == FORMAT_DISTRACTOR:
                if random.random() < 0.5:
                    other_colors = [c for (_, _, c) in RULE_SPECS if c != t_color]
                    specs.append((t_shape, random.choice(other_colors)))
                else:
                    other_shapes = [s for (_, s, _) in RULE_SPECS if s != t_shape]
                    specs.append((random.choice(other_shapes), t_color))
            else:
                other_rules = [
                    (s, c)
                    for (_, s, c) in RULE_SPECS
                    if (s, c) != (t_shape, t_color)
                    and (
                        self.selected_format != FORMAT_RULE_SWITCH
                        or (s, c) != (next_shape, next_color)
                    )
                ]
                specs.append(random.choice(other_rules))

        random.shuffle(specs)
        radius = 24
        margin = radius + 12
        speed_mult = 0.6 if self.pace_modifier == "relaxed" else (
            1.35 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
        )
        speed_base = (
            (24.0 + self.wave_index * 8.0) * speed_mult
            if self.app.settings.get("animations", True)
            else 0.0
        )

        for shape, color_key in specs[:MAX_ARENA_OBJECTS]:
            placed = False
            for _ in range(40):
                px = random.uniform(
                    self.arena_rect.left + margin, self.arena_rect.right - margin
                )
                py = random.uniform(
                    self.arena_rect.top + margin, self.arena_rect.bottom - margin
                )
                if all(
                    (px - o["x"]) ** 2 + (py - o["y"]) ** 2 >= (radius * 2.3) ** 2
                    for o in self.objects
                ):
                    placed = True
                    break
            if not placed:
                px = random.uniform(
                    self.arena_rect.left + margin, self.arena_rect.right - margin
                )
                py = random.uniform(
                    self.arena_rect.top + margin, self.arena_rect.bottom - margin
                )

            vx = random.choice([-1, 1]) * random.uniform(0.6, 1.0) * speed_base
            vy = random.choice([-1, 1]) * random.uniform(0.6, 1.0) * speed_base
            self.objects.append(
                {
                    "x": px,
                    "y": py,
                    "vx": vx,
                    "vy": vy,
                    "radius": radius,
                    "shape": shape,
                    "color_key": color_key,
                    "spawn_time": self.wave_elapsed,
                    "active": True,
                }
            )

    def _is_target(self, obj: Dict[str, Any]) -> bool:
        _, t_shape, t_color = self.active_rule
        return obj["shape"] == t_shape and obj["color_key"] == t_color

    def _remaining_targets(self) -> int:
        return sum(1 for o in self.objects if o["active"] and self._is_target(o))

    def _handle_arena_click(self, pos: Tuple[int, int]) -> None:
        if self.phase != "playing":
            return

        clicked_obj = None
        for obj in reversed(self.objects):
            if not obj["active"]:
                continue
            dx = pos[0] - obj["x"]
            dy = pos[1] - obj["y"]
            if dx * dx + dy * dy <= (obj["radius"] + 5) ** 2:
                clicked_obj = obj
                break

        if clicked_obj is None:
            return

        rt = round(max(0.12, self.wave_elapsed - clicked_obj["spawn_time"]), 2)
        if self._is_target(clicked_obj):
            clicked_obj["active"] = False
            self.correct_hits += 1
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            pts = compute_trial_points(True, min(rt, 3.5), self.streak, target_time=4.0)
            self.score += pts["total"]
            self.attempts.append(
                {
                    "challenge_type": self.selected_format,
                    "interaction_type": self.selected_format,
                    "correct": 1,
                    "response_time": rt,
                    "error_category": "none",
                }
            )
            self.app.adaptive_tracker.record_attempt(
                "focus_rush", self.selected_format, True, rt, "none"
            )
            self.app.sound.play("correct")

            if self._remaining_targets() == 0 and (
                self.selected_format != FORMAT_RULE_SWITCH or self.rule_switched
            ):
                self._complete_wave()
        else:
            self.wrong_clicks += 1
            self.streak = 0
            if self.play_mode == PLAY_MODE_CHALLENGE:
                self.lives_remaining = max(0, self.lives_remaining - 1)
            err_cat = (
                "rule_switch_error"
                if (self.selected_format == FORMAT_RULE_SWITCH and self.rule_switched)
                else "distractor_click"
            )
            self.attempts.append(
                {
                    "challenge_type": self.selected_format,
                    "interaction_type": self.selected_format,
                    "correct": 0,
                    "response_time": rt,
                    "error_category": err_cat,
                }
            )
            self.app.adaptive_tracker.record_attempt(
                "focus_rush", self.selected_format, False, rt, err_cat
            )
            self.app.sound.play("wrong")

            if self.play_mode == PLAY_MODE_CHALLENGE and self.lives_remaining <= 0:
                self._finish_session(completed_all=False)

    def _complete_wave(self) -> None:
        missed_now = 0
        for obj in self.objects:
            if obj["active"] and self._is_target(obj):
                obj["active"] = False
                missed_now += 1
                self.missed_targets += 1
                self.attempts.append(
                    {
                        "challenge_type": self.selected_format,
                        "interaction_type": self.selected_format,
                        "correct": 0,
                        "response_time": round(self.wave_duration, 2),
                        "error_category": "missed_target",
                    }
                )
                self.app.adaptive_tracker.record_attempt(
                    "focus_rush",
                    self.selected_format,
                    False,
                    round(self.wave_duration, 2),
                    "missed_target",
                )

        self.app.adaptive_tracker.mark_round_completed()

        if missed_now == 0:
            self.wave_summary_text = f"Wave {self.wave_index + 1} Cleared! 0 Targets Missed."
            self.wave_summary_color = "success"
        else:
            self.wave_summary_text = (
                f"Wave {self.wave_index + 1} Complete — {missed_now} Target(s) Missed."
            )
            self.wave_summary_color = "warning"

        self.phase = "wave_feedback"
        self.feedback_timer = 1.15 if self.app.settings.get("animations", True) else 0.5

    def _advance_after_feedback(self) -> None:
        self.wave_index += 1
        if self.wave_index >= self.TOTAL_WAVES:
            self._finish_session(completed_all=True)
            return
        if self.play_mode == PLAY_MODE_ADAPTIVE and self._try_trigger_adaptive_prompt():
            return
        self._begin_wave()

    def _try_trigger_adaptive_prompt(self) -> bool:
        past_adaps = []
        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            past_adaps = self.app.db.get_adaptation_history(pid, limit=6)

        candidates = self.app.adaptive_engine.evaluate(
            game_type="Focus Rush",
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

    def _handle_adaptive_decision(self, decision: str, rec: Dict[str, Any]) -> None:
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
            target_state = rec.get("target_game_state", "focus_rush")
            target_fmt = rec.get("target_format", self.selected_format)
            pace = rec.get("pace_modifier", "normal")

            if target_state == "dual_task":
                dt_screen = self.app.screens.get("dual_task")
                if dt_screen and hasattr(dt_screen, "configure_launch"):
                    dt_screen.configure_launch(mission_key="focus_count", auto_start=True)
                    self.app.change_screen("dual_task")
                    return

            if target_state == "focus_rush" and target_fmt in FORMAT_META:
                self.selected_format = target_fmt
                self.pace_modifier = pace
                self.app.toast.show(
                    f"Switched format to {FORMAT_META[target_fmt]['title']}.",
                    kind="success",
                )
                self._begin_wave()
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
        self._begin_wave()

    def _finish_session(self, completed_all: bool = True) -> None:
        summary = compute_session_summary(
            self.attempts, completed=completed_all, target_time=4.0
        )
        summary["correct_hits"] = self.correct_hits
        summary["wrong_clicks"] = self.wrong_clicks
        summary["missed_targets"] = self.missed_targets
        self.score = summary["final_score"]
        self.app.sound.play("complete")

        dc = getattr(self.app, "active_daily_challenge", None)
        mode_label = f"{FORMAT_META[self.selected_format]['title']} [{self.play_mode.title()}]"
        if dc is not None and dc.get("format_key") == self.selected_format:
            mode_label = f"{mode_label} [DAILY:{dc['id']}]"

        prev_session = None
        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            prev_session = self.app.db.get_previous_session(pid, "Focus Rush")
            session_id = self.app.db.save_session(
                player_id=pid,
                game_type="Focus Rush",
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
                game_type="Focus Rush",
                format_key=self.selected_format,
                best_streak=max(self.best_streak, summary.get("best_streak", 0)),
            )

        self.app.last_results = {
            "game_type": "Focus Rush",
            "game_state": "focus_rush",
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
            message="Your current Focus Rush progress will not be saved if you exit now.",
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
        if self.phase in ("playing", "wave_feedback"):
            self.previous_phase = self.phase
            self.phase = "paused"
            self.rebuild_layout()
        elif self.phase == "paused":
            self.phase = self.previous_phase
            self.rebuild_layout()

    def _select_format(self, fmt_key: str) -> None:
        self.selected_format = fmt_key
        self.rebuild_layout()

    def _open_tutorial_preview(self) -> None:
        self.wave_index = 0
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.attempts = []
        self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        self.phase = "tutorial"
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        pid = (
            int(self.app.current_player["player_id"])
            if self.app.current_player
            else -1
        )
        best_score = self.app.db.get_best_score(pid, "Focus Rush") if pid > 0 else 0

        self.sel_title = Label(
            pygame.Rect(64, 30, 560, 40),
            "Focus Rush",
            role="xl",
            bold=True,
        )
        self.sel_sub = Label(
            pygame.Rect(64, 72, 680, 24),
            f"{self.play_mode.title()} Mode   •   Best Score: {best_score:,} pts",
            role="sm",
            color_key="blue",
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
            [FORMAT_TARGET, FORMAT_DISTRACTOR, FORMAT_RULE_SWITCH]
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

        self.hud_bar = Card(pygame.Rect(36, 14, WINDOW_WIDTH - 72, 70), accent_key="blue")
        self.hud_pause_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 284, 26, 110, 44),
            "Pause",
            on_click=self._toggle_pause,
            variant="secondary",
            sound=self.app.sound,
            icon_shape="square",
            role="sm",
        )
        self.hud_exit_btn = Button(
            pygame.Rect(WINDOW_WIDTH - 162, 26, 110, 44),
            "Exit",
            on_click=self._request_exit,
            variant="danger",
            sound=self.app.sound,
            icon_shape="triangle",
            role="sm",
        )
        self.timer_bar = ProgressBar(
            pygame.Rect(72, 144, WINDOW_WIDTH - 144, 12),
            value=1.0,
            color_key="cyan",
        )

        self.tut_start_btn = Button(
            pygame.Rect((WINDOW_WIDTH - 240) // 2, 488, 240, 46),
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
            self.phase == "playing"
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            self._handle_arena_click(event.pos)

    def update(self, dt: float) -> None:
        if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
            self.adaptive_card.update(dt)
            return

        if self.phase == "playing":
            self.wave_elapsed += dt
            rem_ratio = max(
                0.0, 1.0 - (self.wave_elapsed / max(1.0, self.wave_duration))
            )
            self.timer_bar.set_value(rem_ratio)

            if self.selected_format == FORMAT_RULE_SWITCH and not self.rule_switched:
                switch_at = self.wave_duration * 0.48
                if switch_at - 1.5 <= self.wave_elapsed < switch_at:
                    self.switch_warning_active = True
                elif self.wave_elapsed >= switch_at and self.pending_rule is not None:
                    self.rule_switched = True
                    self.switch_warning_active = False
                    self.active_rule = self.pending_rule
                    self.app.sound.play("toggle")
                    for obj in self.objects:
                        if obj["active"] and self._is_target(obj):
                            obj["spawn_time"] = self.wave_elapsed

            for obj in self.objects:
                if not obj["active"]:
                    continue
                r = obj["radius"]
                obj["x"] += obj["vx"] * dt
                obj["y"] += obj["vy"] * dt
                if obj["x"] - r < self.arena_rect.left + 8:
                    obj["x"] = self.arena_rect.left + 8 + r
                    obj["vx"] = abs(obj["vx"])
                elif obj["x"] + r > self.arena_rect.right - 8:
                    obj["x"] = self.arena_rect.right - 8 - r
                    obj["vx"] = -abs(obj["vx"])
                if obj["y"] - r < self.arena_rect.top + 8:
                    obj["y"] = self.arena_rect.top + 8 + r
                    obj["vy"] = abs(obj["vy"])
                elif obj["y"] + r > self.arena_rect.bottom - 8:
                    obj["y"] = self.arena_rect.bottom - 8 - r
                    obj["vy"] = -abs(obj["vy"])

            if self.wave_elapsed >= self.wave_duration:
                self._complete_wave()

        elif self.phase == "wave_feedback":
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
                [FORMAT_TARGET, FORMAT_DISTRACTOR, FORMAT_RULE_SWITCH][idx]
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

        box = pygame.Rect((WINDOW_WIDTH - 680) // 2, 148, 680, 412)
        card = Card(box, accent_key="blue", elevated=True)
        card.draw(surface, assets, settings)

        title = Label(
            pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 34),
            f"Quick Guide: {FORMAT_META[self.selected_format]['title']}",
            role="lg",
            bold=True,
            color_key="blue",
        )
        steps = [
            "1. Check the active target banner above the arena (shape and color must match).",
            "2. Click every matching target quickly while avoiding distractors.",
            "3. In Changing Rule mode, watch for the amber warning before the rule shifts.",
        ]
        title.draw(surface, assets, settings)
        for i, line in enumerate(steps):
            step_lbl = Label(
                pygame.Rect(box.left + 32, box.top + 84 + i * 56, box.width - 64, 48),
                line,
                role="sm",
                color_key="text",
                wrap=True,
            )
            step_lbl.draw(surface, assets, settings)
        self.tut_start_btn.draw(surface, assets, settings)

    def _draw_gameplay(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme
        meta = FORMAT_META[self.selected_format]

        self.hud_bar.draw(surface, assets, settings)
        mode_tag = self.play_mode.upper()
        fmt_lbl = Label(
            pygame.Rect(56, 22, 300, 24),
            f"FOCUS RUSH • {meta['short'].upper()} [{mode_tag}]",
            role="xs",
            bold=True,
            color_key=meta["accent"],
        )
        wave_lbl = Label(
            pygame.Rect(56, 48, 260, 26),
            f"Wave {min(self.wave_index + 1, self.TOTAL_WAVES)} / {self.TOTAL_WAVES}",
            role="md",
            bold=True,
        )
        score_lbl = Label(
            pygame.Rect(340, 32, 210, 32),
            f"Score: {self.score:,}",
            role="lg",
            bold=True,
            mono=True,
            color_key="cyan",
        )
        extra_str = (
            f"Lives: {self.lives_remaining}/3  •  Hits: {self.correct_hits}"
            if self.play_mode == PLAY_MODE_CHALLENGE
            else f"Hits: {self.correct_hits}  •  Wrong: {self.wrong_clicks}  •  Missed: {self.missed_targets}"
        )
        counts_lbl = Label(
            pygame.Rect(556, 34, 410, 28),
            extra_str,
            role="sm",
            mono=True,
            color_key="warning" if self.play_mode == PLAY_MODE_CHALLENGE else "text_sec",
        )
        fmt_lbl.draw(surface, assets, settings)
        wave_lbl.draw(surface, assets, settings)
        score_lbl.draw(surface, assets, settings)
        counts_lbl.draw(surface, assets, settings)

        self.hud_pause_btn.draw(surface, assets, settings)
        self.hud_exit_btn.draw(surface, assets, settings)

        rule_name, r_shape, r_color = self.active_rule
        banner_rect = pygame.Rect(72, 94, WINDOW_WIDTH - 144, 42)
        if self.phase == "wave_feedback":
            banner_accent = self.wave_summary_color
            banner_text = self.wave_summary_text
        elif self.switch_warning_active and self.pending_rule is not None:
            banner_accent = "warning"
            banner_text = (
                f"RULE SHIFT INCOMING! Prepare to switch to: {self.pending_rule[0].upper()}"
            )
        else:
            banner_accent = r_color
            banner_text = f"ACTIVE TARGET RULE: CLICK ALL {rule_name.upper()} ({self._remaining_targets()} left)"

        b_panel = assets.get_rounded_panel(
            banner_rect.width,
            banner_rect.height,
            theme["card_hover"],
            theme[banner_accent],
            border_width=2,
            radius=8,
        )
        surface.blit(b_panel, banner_rect.topleft)
        draw_shape_badge(
            surface,
            r_shape,
            (banner_rect.left + 26, banner_rect.centery),
            theme[r_color],
            radius=10,
        )
        b_lbl = Label(
            pygame.Rect(banner_rect.left + 48, banner_rect.top + 4, banner_rect.width - 64, 34),
            banner_text,
            role="md",
            bold=True,
            color_key=banner_accent,
        )
        b_lbl.draw(surface, assets, settings)
        self.timer_bar.draw(surface, assets, settings)

        arena_panel = assets.get_rounded_panel(
            self.arena_rect.width,
            self.arena_rect.height,
            theme["secondary"],
            theme["border"],
            border_width=2 if settings.get("high_contrast") else 1,
            radius=12,
        )
        surface.blit(arena_panel, self.arena_rect.topleft)

        for obj in self.objects:
            if not obj["active"]:
                continue
            cx, cy = int(obj["x"]), int(obj["y"])
            r = int(obj["radius"])
            col = theme[obj["color_key"]]
            pygame.draw.circle(surface, theme["card"], (cx, cy), r)
            pygame.draw.circle(surface, col, (cx, cy), r, width=2)
            draw_shape_badge(surface, obj["shape"], (cx, cy), col, radius=max(10, r // 2))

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