# """Logic Lab module supporting Training, Adaptive (between-round recommendations), and Challenge modes."""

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


# FORMAT_SEQUENCE = "number_sequence"
# FORMAT_MISSING_NUM = "missing_number"
# FORMAT_SYMBOLIC = "symbolic_pattern"

# FORMAT_META: Dict[str, Dict[str, str]] = {
#     FORMAT_SEQUENCE: {
#         "title": "Number Sequence",
#         "short": "Sequence",
#         "accent": "purple",
#         "shape": "diamond",
#         "desc": "Deduce the next number in arithmetic, geometric, alternating, or power progressions.",
#     },
#     FORMAT_MISSING_NUM: {
#         "title": "Missing Number",
#         "short": "Missing #",
#         "accent": "cyan",
#         "shape": "square",
#         "desc": "Solve the missing entry inside structured numerical sequences and 3x3 relational grids.",
#     },
#     FORMAT_SYMBOLIC: {
#         "title": "Symbolic Pattern",
#         "short": "Symbolic",
#         "accent": "blue",
#         "shape": "circle",
#         "desc": "Identify the missing shape-and-color token completing a periodic or cyclic rule.",
#     },
# }

# SHAPES_POOL = ["circle", "square", "diamond", "triangle"]
# COLOR_POOL = [
#     ("Cyan", "cyan"),
#     ("Purple", "purple"),
#     ("Amber", "warning"),
#     ("Green", "success"),
# ]


# class LogicLabScreen(BaseScreen):
#     """Playable Logic Lab screen with Adaptive Mode, Training Mode, and Challenge Mode."""

#     TOTAL_ROUNDS = 6

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.selected_format: str = FORMAT_SEQUENCE
#         self.play_mode: str = PLAY_MODE_TRAINING
#         self.pace_modifier: str = "normal"
#         self.phase: str = "select"  # select | tutorial | question | feedback | adaptive_prompt | paused
#         self.previous_phase: str = "question"

#         self.round_index: int = 0
#         self.score: int = 0
#         self.streak: int = 0
#         self.best_streak: int = 0
#         self.lives_remaining: int = 2
#         self.attempts: List[Dict[str, Any]] = []
#         self.session_started_at: str = ""

#         self.puzzle: Dict[str, Any] = {}
#         self.option_buttons: List[Button] = []
#         self.time_limit: float = 18.0
#         self.elapsed: float = 0.0
#         self.feedback_timer: float = 0.0
#         self.last_correct: bool = False
#         self.last_explanation: str = ""
#         self.last_points_line: str = ""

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

#         if not self.app.settings.get("tutorial_seen_logic_lab", False):
#             self.phase = "tutorial"
#             self.rebuild_layout()
#         else:
#             self._begin_round()

#     def _dismiss_tutorial(self, save_flag: bool = True) -> None:
#         if save_flag:
#             self.app.settings.set("tutorial_seen_logic_lab", True)
#         self._begin_round()

#     def _begin_round(self) -> None:
#         tier_offset = 1 if self.play_mode == PLAY_MODE_CHALLENGE else 0
#         difficulty = min(5, self.round_index + tier_offset)
#         base_limit = max(14.0, 22.0 - difficulty * 1.2)
#         pace_mult = 1.35 if self.pace_modifier == "relaxed" else (
#             0.78 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
#         )
#         self.time_limit = round(base_limit * pace_mult, 1)
#         self.elapsed = 0.0
#         self.puzzle = self._generate_validated_puzzle(self.selected_format, difficulty)
#         self.phase = "question"
#         self.rebuild_layout()

#     def _generate_validated_puzzle(
#         self, fmt: str, difficulty: int
#     ) -> Dict[str, Any]:
#         for _ in range(25):
#             if fmt == FORMAT_SEQUENCE:
#                 p = self._gen_number_sequence(difficulty)
#             elif fmt == FORMAT_MISSING_NUM:
#                 p = self._gen_missing_number(difficulty)
#             else:
#                 p = self._gen_symbolic_pattern(difficulty)

#             options = p["options"]
#             correct_idx = p["correct_index"]
#             if (
#                 len(options) == 4
#                 and len(set(options)) == 4
#                 and 0 <= correct_idx < 4
#             ):
#                 return p
#         return self._gen_number_sequence(0)

#     def _build_numeric_options(self, answer: int, step_hint: int = 3) -> Tuple[List[str], int]:
#         distractors = set()
#         deltas = [
#             -abs(step_hint),
#             abs(step_hint),
#             -1,
#             1,
#             2,
#             -2,
#             abs(step_hint) + 2,
#             -(abs(step_hint) + 1),
#         ]
#         random.shuffle(deltas)
#         for d in deltas:
#             cand = answer + d
#             if cand != answer and cand not in distractors:
#                 distractors.add(cand)
#             if len(distractors) == 3:
#                 break
#         while len(distractors) < 3:
#             cand = answer + random.randint(3, 15)
#             if cand != answer:
#                 distractors.add(cand)

#         vals = [answer] + list(distractors)
#         random.shuffle(vals)
#         return [str(v) for v in vals], vals.index(answer)

#     def _gen_number_sequence(self, difficulty: int) -> Dict[str, Any]:
#         kind = difficulty % 4
#         if kind == 0:
#             start = random.randint(3, 22)
#             step = random.randint(3, 9) * random.choice([1, -1])
#             seq = [start + i * step for i in range(5)]
#             ans = seq[-1]
#             display = [str(x) for x in seq[:-1]] + ["?"]
#             sign = f"+{step}" if step > 0 else f"{step}"
#             explanation = f"Arithmetic rule: each term changes by {sign} ({seq[-2]} {sign} = {ans})."
#             options, idx = self._build_numeric_options(ans, step_hint=abs(step))
#         elif kind == 1:
#             start = random.randint(2, 5)
#             ratio = random.choice([2, 3])
#             seq = [start * (ratio ** i) for i in range(5)]
#             ans = seq[-1]
#             display = [str(x) for x in seq[:-1]] + ["?"]
#             explanation = f"Geometric rule: multiply each term by {ratio} ({seq[-2]} × {ratio} = {ans})."
#             options, idx = self._build_numeric_options(ans, step_hint=start * ratio)
#         elif kind == 2:
#             offset = random.randint(0, 4)
#             use_cube = difficulty >= 4
#             if use_cube:
#                 seq = [(i + 1) ** 3 + offset for i in range(5)]
#                 ans = seq[-1]
#                 explanation = (
#                     f"Cube rule: n³ + {offset} for n = 1..5 (5³ + {offset} = {ans})."
#                 )
#             else:
#                 seq = [(i + 2) ** 2 + offset for i in range(5)]
#                 ans = seq[-1]
#                 explanation = (
#                     f"Square rule: n² + {offset} for n = 2..6 (6² + {offset} = {ans})."
#                 )
#             display = [str(x) for x in seq[:-1]] + ["?"]
#             options, idx = self._build_numeric_options(ans, step_hint=5)
#         else:
#             start = random.randint(10, 25)
#             a = random.randint(5, 9)
#             b = random.randint(2, 4)
#             seq = [start, start + a, start + a - b, start + 2 * a - b, start + 2 * a - 2 * b]
#             ans = seq[-1]
#             display = [str(x) for x in seq[:-1]] + ["?"]
#             explanation = (
#                 f"Alternating rule: +{a}, then -{b} repeatedly ({seq[-2]} - {b} = {ans})."
#             )
#             options, idx = self._build_numeric_options(ans, step_hint=a)

#         return {
#             "kind": "sequence",
#             "prompt": "Find the next number in the sequence:",
#             "items": display,
#             "options": options,
#             "correct_index": idx,
#             "explanation": explanation,
#         }

#     def _gen_missing_number(self, difficulty: int) -> Dict[str, Any]:
#         if difficulty % 2 == 0:
#             rows: List[List[int]] = []
#             step = random.randint(2, 6)
#             for r in range(3):
#                 base = random.randint(2, 10) + r * 2
#                 rows.append([base, base + step, base + 2 * step])
#             miss_r, miss_c = random.randint(0, 2), random.randint(0, 2)
#             ans = rows[miss_r][miss_c]
#             grid_display: List[List[str]] = []
#             for r in range(3):
#                 row_s = []
#                 for c in range(3):
#                     row_s.append("?" if (r == miss_r and c == miss_c) else str(rows[r][c]))
#                 grid_display.append(row_s)

#             options, idx = self._build_numeric_options(ans, step_hint=step)
#             return {
#                 "kind": "grid",
#                 "prompt": "Find the missing number in the 3x3 matrix:",
#                 "grid": grid_display,
#                 "options": options,
#                 "correct_index": idx,
#                 "explanation": f"Row rule: each row increases by +{step} from left to right (missing = {ans}).",
#             }
#         else:
#             start = random.randint(4, 15)
#             diff = random.randint(4, 11)
#             seq = [start + i * diff for i in range(5)]
#             miss_pos = random.choice([1, 2, 3])
#             ans = seq[miss_pos]
#             display = ["?" if i == miss_pos else str(v) for i, v in enumerate(seq)]
#             options, idx = self._build_numeric_options(ans, step_hint=diff)
#             return {
#                 "kind": "sequence",
#                 "prompt": "Identify the missing value in the sequence:",
#                 "items": display,
#                 "options": options,
#                 "correct_index": idx,
#                 "explanation": f"Constant step of +{diff} between adjacent terms (missing = {ans}).",
#             }

#     def _gen_symbolic_pattern(self, difficulty: int) -> Dict[str, Any]:
#         cycle_len = 3 if difficulty < 3 else 4
#         all_tokens: List[Tuple[str, str, str]] = [
#             (s, cname, ckey)
#             for s in SHAPES_POOL
#             for (cname, ckey) in COLOR_POOL
#         ]
#         random.shuffle(all_tokens)
#         cycle = all_tokens[:cycle_len]

#         total_len = 6 if cycle_len == 3 else 7
#         full_seq = [cycle[i % cycle_len] for i in range(total_len)]
#         miss_idx = total_len - 1 if difficulty < 2 else random.randint(2, total_len - 1)
#         ans_token = full_seq[miss_idx]

#         distractor_tokens = [t for t in all_tokens if t != ans_token][:3]
#         choice_tokens = [ans_token] + distractor_tokens
#         random.shuffle(choice_tokens)
#         correct_idx = choice_tokens.index(ans_token)

#         options = [f"{t[1]} {t[0].title()}" for t in choice_tokens]
#         ans_label = f"{ans_token[1]} {ans_token[0].title()}"
#         cycle_desc = " -> ".join(f"{t[1]} {t[0].title()}" for t in cycle)

#         return {
#             "kind": "symbolic",
#             "prompt": "Select the missing shape-and-color token in the cycle:",
#             "tokens": full_seq,
#             "missing_index": miss_idx,
#             "choice_tokens": choice_tokens,
#             "options": options,
#             "correct_index": correct_idx,
#             "explanation": f"Repeating {cycle_len}-step cycle [{cycle_desc}] places {ans_label} at the missing slot.",
#         }

#     def _select_option(self, chosen_idx: int) -> None:
#         if self.phase != "question":
#             return
#         rt = round(max(0.15, self.elapsed), 2)
#         is_correct = chosen_idx == int(self.puzzle.get("correct_index", -1))

#         err_cat = "none"
#         if not is_correct:
#             err_cat = (
#                 "pattern_error"
#                 if self.selected_format == FORMAT_SYMBOLIC
#                 else "sequence_rule_error"
#             )

#         self.attempts.append(
#             {
#                 "challenge_type": self.selected_format,
#                 "interaction_type": self.selected_format,
#                 "correct": 1 if is_correct else 0,
#                 "response_time": rt,
#                 "error_category": err_cat,
#             }
#         )
#         self.app.adaptive_tracker.record_attempt(
#             "logic_lab", self.selected_format, is_correct, rt, err_cat
#         )
#         self.app.adaptive_tracker.mark_round_completed()

#         self.last_correct = is_correct
#         self.last_explanation = self.puzzle.get("explanation", "")

#         if is_correct:
#             self.streak += 1
#             self.best_streak = max(self.best_streak, self.streak)
#             pts = compute_trial_points(True, rt, self.streak, target_time=8.0)
#             self.score += pts["total"]
#             self.last_points_line = (
#                 f"Correct! +{pts['total']} pts (Speed +{pts['speed']}, Streak +{pts['streak']})"
#             )
#             self.app.sound.play("correct")
#         else:
#             self.streak = 0
#             if self.play_mode == PLAY_MODE_CHALLENGE:
#                 self.lives_remaining = max(0, self.lives_remaining - 1)
#             correct_opt = self.puzzle["options"][self.puzzle["correct_index"]]
#             self.last_points_line = f"Incorrect — Correct Answer: {correct_opt}"
#             self.app.sound.play("wrong")

#         self.phase = "feedback"
#         self.feedback_timer = 1.9 if self.app.settings.get("animations", True) else 1.0
#         self.rebuild_layout()

#     def _handle_timeout(self) -> None:
#         rt = round(self.time_limit, 2)
#         self.attempts.append(
#             {
#                 "challenge_type": self.selected_format,
#                 "interaction_type": self.selected_format,
#                 "correct": 0,
#                 "response_time": rt,
#                 "error_category": "timeout",
#             }
#         )
#         self.app.adaptive_tracker.record_attempt(
#             "logic_lab", self.selected_format, False, rt, "timeout"
#         )
#         self.app.adaptive_tracker.mark_round_completed()

#         self.streak = 0
#         if self.play_mode == PLAY_MODE_CHALLENGE:
#             self.lives_remaining = max(0, self.lives_remaining - 1)
#         self.last_correct = False
#         correct_opt = self.puzzle["options"][self.puzzle["correct_index"]]
#         self.last_points_line = f"Time Expired — Correct Answer: {correct_opt}"
#         self.last_explanation = self.puzzle.get("explanation", "")
#         self.app.sound.play("wrong")
#         self.phase = "feedback"
#         self.feedback_timer = 1.9 if self.app.settings.get("animations", True) else 1.0
#         self.rebuild_layout()

#     def _advance_after_feedback(self) -> None:
#         self.round_index += 1
#         if self.play_mode == PLAY_MODE_CHALLENGE and self.lives_remaining <= 0:
#             self._finish_session(completed_all=False)
#             return
#         if self.round_index >= self.TOTAL_ROUNDS:
#             self._finish_session(completed_all=True)
#             return
#         if self.play_mode == PLAY_MODE_ADAPTIVE and self._try_trigger_adaptive_prompt():
#             return
#         self._begin_round()

#     def _try_trigger_adaptive_prompt(self) -> bool:
#         past_adaps = []
#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             past_adaps = self.app.db.get_adaptation_history(pid, limit=6)

#         candidates = self.app.adaptive_engine.evaluate(
#             game_type="Logic Lab",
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
#             target_state = rec.get("target_game_state", "logic_lab")
#             target_fmt = rec.get("target_format", self.selected_format)
#             pace = rec.get("pace_modifier", "normal")

#             if target_state == "dual_task":
#                 dt_screen = self.app.screens.get("dual_task")
#                 if dt_screen and hasattr(dt_screen, "configure_launch"):
#                     dt_screen.configure_launch(mission_key="sequence_signal", auto_start=True)
#                     self.app.change_screen("dual_task")
#                     return

#             if target_state == "logic_lab" and target_fmt in FORMAT_META:
#                 self.selected_format = target_fmt
#                 self.pace_modifier = pace
#                 self.app.toast.show(
#                     f"Switched format to {FORMAT_META[target_fmt]['title']}.",
#                     kind="success",
#                 )
#                 self._begin_round()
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
#         self._begin_round()

#     def _finish_session(self, completed_all: bool = True) -> None:
#         summary = compute_session_summary(
#             self.attempts, completed=completed_all, target_time=8.0
#         )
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
#             prev_session = self.app.db.get_previous_session(pid, "Logic Lab")
#             session_id = self.app.db.save_session(
#                 player_id=pid,
#                 game_type="Logic Lab",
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
#                 game_type="Logic Lab",
#                 format_key=self.selected_format,
#                 best_streak=max(self.best_streak, summary.get("best_streak", 0)),
#             )

#         self.app.last_results = {
#             "game_type": "Logic Lab",
#             "game_state": "logic_lab",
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
#             message="Your current Logic Lab progress will not be saved if you exit now.",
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
#         if self.phase in ("question", "feedback"):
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
#         self.round_index = 0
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
#         best_score = self.app.db.get_best_score(pid, "Logic Lab") if pid > 0 else 0

#         self.sel_title = Label(
#             pygame.Rect(64, 36, 720, 44),
#             f"Logic Lab — {self.play_mode.title()} Mode",
#             role="title",
#             bold=True,
#         )
#         self.sel_sub = Label(
#             pygame.Rect(64, 86, 820, 26),
#             f"Best Score: {best_score:,} pts  •  Select starting format below",
#             role="sm",
#             color_key="purple",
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
#             [FORMAT_SEQUENCE, FORMAT_MISSING_NUM, FORMAT_SYMBOLIC]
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

#         self.hud_bar = Card(pygame.Rect(36, 16, WINDOW_WIDTH - 72, 74), accent_key="purple")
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
#             pygame.Rect(160, 110, WINDOW_WIDTH - 320, 14),
#             value=1.0,
#             color_key="purple",
#         )

#         self.option_buttons = []
#         opts = self.puzzle.get("options", ["Option A", "Option B", "Option C", "Option D"])
#         shapes = ["diamond", "circle", "square", "triangle"]
#         opt_w = 430
#         opt_h = 58
#         start_ox = (WINDOW_WIDTH - (opt_w * 2 + 24)) // 2
#         start_oy = 446

#         for i in range(4):
#             col = i % 2
#             row = i // 2
#             bx = start_ox + col * (opt_w + 24)
#             by = start_oy + row * (opt_h + 16)
#             label = f"{chr(65 + i)}.   {opts[i] if i < len(opts) else ''}"
#             is_disabled = self.phase != "question"
#             variant = "secondary"
#             if self.phase == "feedback" and i == self.puzzle.get("correct_index"):
#                 variant = "success"
#             btn = Button(
#                 pygame.Rect(bx, by, opt_w, opt_h),
#                 label,
#                 on_click=lambda idx=i: self._select_option(idx),
#                 variant=variant,
#                 disabled=is_disabled,
#                 sound=self.app.sound,
#                 icon_shape=shapes[i],
#                 role="md",
#                 align="left",
#             )
#             self.option_buttons.append(btn)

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
#             self.set_focus_list(
#                 [*self.option_buttons, self.hud_pause_btn, self.hud_exit_btn]
#             )

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.exit_dialog is not None:
#             self.exit_dialog.handle_event(event)
#             return

#         if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
#             self.adaptive_card.handle_event(event)
#             return

#         if self.handle_focus_keys(event):
#             return

#         if event.type == pygame.KEYDOWN:
#             if event.key == pygame.K_ESCAPE:
#                 if self.phase == "select":
#                     self.app.change_screen(STATE_DASHBOARD)
#                 elif self.phase == "tutorial":
#                     self._dismiss_tutorial(True)
#                 else:
#                     self._toggle_pause()
#                 return

#             if self.phase == "question":
#                 key_map = {
#                     pygame.K_1: 0,
#                     pygame.K_a: 0,
#                     pygame.K_2: 1,
#                     pygame.K_b: 1,
#                     pygame.K_3: 2,
#                     pygame.K_c: 2,
#                     pygame.K_4: 3,
#                     pygame.K_d: 3,
#                 }
#                 if event.key in key_map:
#                     self._select_option(key_map[event.key])
#                     return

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
#         for btn in self.option_buttons:
#             if btn.handle_event(event):
#                 return

#     def update(self, dt: float) -> None:
#         if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
#             self.adaptive_card.update(dt)
#             return

#         if self.phase == "question":
#             self.elapsed += dt
#             ratio = max(0.0, 1.0 - (self.elapsed / max(1.0, self.time_limit)))
#             self.timer_bar.set_value(ratio)
#             if self.elapsed >= self.time_limit:
#                 self._handle_timeout()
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
#                 [FORMAT_SEQUENCE, FORMAT_MISSING_NUM, FORMAT_SYMBOLIC][idx]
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
#         card = Card(box, accent_key="purple", elevated=True)
#         card.draw(surface, assets, settings)

#         title = Label(
#             pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 36),
#             f"Quick Guide: {FORMAT_META[self.selected_format]['title']}",
#             role="xl",
#             bold=True,
#             color_key="purple",
#         )
#         body = Label(
#             pygame.Rect(box.left + 32, box.top + 84, box.width - 64, 180),
#             "1. Examine the sequence, 3x3 matrix, or symbolic cycle in the center card.\n"
#             "2. Choose the single valid completion from options A–D (click or press keys 1–4).\n"
#             "3. After every response, Logic Lab explains the underlying rule so you can spot patterns faster.",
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
#             pygame.Rect(56, 26, 320, 26),
#             f"LOGIC LAB • {meta['short'].upper()} [{mode_tag}]",
#             role="xs",
#             bold=True,
#             color_key=meta["accent"],
#         )
#         rnd_lbl = Label(
#             pygame.Rect(56, 52, 320, 28),
#             f"Puzzle {min(self.round_index + 1, self.TOTAL_ROUNDS)} / {self.TOTAL_ROUNDS}",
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
#         self.timer_bar.draw(surface, assets, settings)

#         p_card_rect = pygame.Rect(160, 140, WINDOW_WIDTH - 320, 282)
#         p_card = Card(p_card_rect, accent_key=meta["accent"])
#         p_card.draw(surface, assets, settings)

#         prompt_lbl = Label(
#             pygame.Rect(p_card_rect.left + 24, p_card_rect.top + 18, p_card_rect.width - 48, 30),
#             self.puzzle.get("prompt", ""),
#             role="md",
#             bold=True,
#             color_key="text",
#             align="center",
#         )
#         prompt_lbl.draw(surface, assets, settings)

#         kind = self.puzzle.get("kind", "sequence")
#         if kind == "sequence":
#             self._draw_sequence_items(surface, p_card_rect)
#         elif kind == "grid":
#             self._draw_grid_items(surface, p_card_rect)
#         else:
#             self._draw_symbolic_items(surface, p_card_rect)

#         if self.phase == "feedback":
#             banner_col = "success" if self.last_correct else "error"
#             fb_rect = pygame.Rect(160, 588, WINDOW_WIDTH - 320, 96)
#             fb_card = Card(fb_rect, accent_key=banner_col, elevated=True)
#             fb_card.draw(surface, assets, settings)

#             res_lbl = Label(
#                 pygame.Rect(fb_rect.left + 20, fb_rect.top + 12, fb_rect.width - 40, 26),
#                 self.last_points_line,
#                 role="md",
#                 bold=True,
#                 color_key=banner_col,
#             )
#             exp_lbl = Label(
#                 pygame.Rect(fb_rect.left + 20, fb_rect.top + 44, fb_rect.width - 40, 42),
#                 self.last_explanation,
#                 role="sm",
#                 color_key="text",
#                 wrap=True,
#             )
#             res_lbl.draw(surface, assets, settings)
#             exp_lbl.draw(surface, assets, settings)

#         for idx, btn in enumerate(self.option_buttons):
#             btn.draw(surface, assets, settings)
#             if kind == "symbolic" and idx < len(self.puzzle.get("choice_tokens", [])):
#                 tok = self.puzzle["choice_tokens"][idx]
#                 draw_shape_badge(
#                     surface,
#                     tok[0],
#                     (btn.rect.right - 28, btn.rect.centery),
#                     theme[tok[2]],
#                     radius=9,
#                 )

#     def _draw_sequence_items(
#         self, surface: pygame.Surface, container: pygame.Rect
#     ) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme
#         items: List[str] = self.puzzle.get("items", [])
#         if not items:
#             return
#         box_w, box_h, gap = 112, 84, 18
#         total_w = len(items) * box_w + (len(items) - 1) * gap
#         sx = container.centerx - total_w // 2
#         sy = container.centery - 18

#         font = assets.get_font("xl", bold=True, mono=True)
#         for idx, val in enumerate(items):
#             bx = sx + idx * (box_w + gap)
#             is_q = val == "?"
#             fill = theme["card_hover"] if is_q else theme["secondary"]
#             border = theme["cyan"] if is_q else theme["border"]
#             panel = assets.get_rounded_panel(box_w, box_h, fill, border, border_width=2, radius=10)
#             surface.blit(panel, (bx, sy))
#             txt = font.render(val, True, theme["cyan"] if is_q else theme["text"])
#             surface.blit(txt, txt.get_rect(center=(bx + box_w // 2, sy + box_h // 2)))

#     def _draw_grid_items(
#         self, surface: pygame.Surface, container: pygame.Rect
#     ) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme
#         grid: List[List[str]] = self.puzzle.get("grid", [])
#         if not grid:
#             return
#         cell_w, cell_h, gap = 96, 54, 10
#         total_w = 3 * cell_w + 2 * gap
#         sx = container.centerx - total_w // 2
#         sy = container.top + 66
#         font = assets.get_font("lg", bold=True, mono=True)

#         for r in range(3):
#             for c in range(3):
#                 val = grid[r][c]
#                 bx = sx + c * (cell_w + gap)
#                 by = sy + r * (cell_h + gap)
#                 is_q = val == "?"
#                 fill = theme["card_hover"] if is_q else theme["secondary"]
#                 border = theme["cyan"] if is_q else theme["border"]
#                 panel = assets.get_rounded_panel(
#                     cell_w, cell_h, fill, border, border_width=2, radius=8
#                 )
#                 surface.blit(panel, (bx, by))
#                 txt = font.render(val, True, theme["cyan"] if is_q else theme["text"])
#                 surface.blit(
#                     txt, txt.get_rect(center=(bx + cell_w // 2, by + cell_h // 2))
#                 )

#     def _draw_symbolic_items(
#         self, surface: pygame.Surface, container: pygame.Rect
#     ) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme
#         tokens = self.puzzle.get("tokens", [])
#         miss_idx = self.puzzle.get("missing_index", -1)
#         if not tokens:
#             return
#         box_w, box_h, gap = 96, 96, 14
#         total_w = len(tokens) * box_w + (len(tokens) - 1) * gap
#         sx = container.centerx - total_w // 2
#         sy = container.centery - 22
#         q_font = assets.get_font("xl", bold=True, mono=True)
#         sub_font = assets.get_font("xs", bold=False)

#         for idx, tok in enumerate(tokens):
#             bx = sx + idx * (box_w + gap)
#             is_q = idx == miss_idx
#             fill = theme["card_hover"] if is_q else theme["secondary"]
#             border = theme["cyan"] if is_q else theme["border"]
#             panel = assets.get_rounded_panel(
#                 box_w, box_h, fill, border, border_width=2, radius=10
#             )
#             surface.blit(panel, (bx, sy))
#             if is_q:
#                 q_surf = q_font.render("?", True, theme["cyan"])
#                 surface.blit(
#                     q_surf, q_surf.get_rect(center=(bx + box_w // 2, sy + box_h // 2))
#                 )
#             else:
#                 draw_shape_badge(
#                     surface,
#                     tok[0],
#                     (bx + box_w // 2, sy + 38),
#                     theme[tok[2]],
#                     radius=15,
#                 )
#                 lbl = sub_font.render(tok[1], True, theme["text_sec"])
#                 surface.blit(
#                     lbl, lbl.get_rect(center=(bx + box_w // 2, sy + box_h - 16))
#                 )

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
"""Logic Lab module supporting Training, Adaptive (between-round recommendations), and Challenge modes."""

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


FORMAT_SEQUENCE = "number_sequence"
FORMAT_MISSING_NUM = "missing_number"
FORMAT_SYMBOLIC = "symbolic_pattern"

FORMAT_META: Dict[str, Dict[str, str]] = {
    FORMAT_SEQUENCE: {
        "title": "Number Sequence",
        "short": "Sequence",
        "accent": "purple",
        "shape": "diamond",
        "desc": "Deduce the next number in arithmetic, geometric, alternating, or power progressions.",
    },
    FORMAT_MISSING_NUM: {
        "title": "Missing Number",
        "short": "Missing #",
        "accent": "cyan",
        "shape": "square",
        "desc": "Solve the missing entry inside structured numerical sequences and 3x3 relational grids.",
    },
    FORMAT_SYMBOLIC: {
        "title": "Symbolic Pattern",
        "short": "Symbolic",
        "accent": "blue",
        "shape": "circle",
        "desc": "Identify the missing shape-and-color token completing a periodic or cyclic rule.",
    },
}

SHAPES_POOL = ["circle", "square", "diamond", "triangle"]
COLOR_POOL = [
    ("Cyan", "cyan"),
    ("Purple", "purple"),
    ("Amber", "warning"),
    ("Green", "success"),
]


class LogicLabScreen(BaseScreen):
    """Playable Logic Lab screen with Adaptive Mode, Training Mode, and Challenge Mode."""

    TOTAL_ROUNDS = 6

    def __init__(self, app) -> None:
        super().__init__(app)
        self.selected_format: str = FORMAT_SEQUENCE
        self.play_mode: str = PLAY_MODE_TRAINING
        self.pace_modifier: str = "normal"
        self.phase: str = "select"  # select | tutorial | question | feedback | adaptive_prompt | paused
        self.previous_phase: str = "question"

        self.round_index: int = 0
        self.score: int = 0
        self.streak: int = 0
        self.best_streak: int = 0
        self.lives_remaining: int = 2
        self.attempts: List[Dict[str, Any]] = []
        self.session_started_at: str = ""

        self.puzzle: Dict[str, Any] = {}
        self.option_buttons: List[Button] = []
        self.time_limit: float = 18.0
        self.elapsed: float = 0.0
        self.feedback_timer: float = 0.0
        self.last_correct: bool = False
        self.last_explanation: str = ""
        self.last_points_line: str = ""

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

        if not self.app.settings.get("tutorial_seen_logic_lab", False):
            self.phase = "tutorial"
            self.rebuild_layout()
        else:
            self._begin_round()

    def _dismiss_tutorial(self, save_flag: bool = True) -> None:
        if save_flag:
            self.app.settings.set("tutorial_seen_logic_lab", True)
        self._begin_round()

    def _begin_round(self) -> None:
        tier_offset = 1 if self.play_mode == PLAY_MODE_CHALLENGE else 0
        difficulty = min(5, self.round_index + tier_offset)
        base_limit = max(14.0, 22.0 - difficulty * 1.2)
        pace_mult = 1.35 if self.pace_modifier == "relaxed" else (
            0.78 if self.play_mode == PLAY_MODE_CHALLENGE else 1.0
        )
        self.time_limit = round(base_limit * pace_mult, 1)
        self.elapsed = 0.0
        self.puzzle = self._generate_validated_puzzle(self.selected_format, difficulty)
        self.phase = "question"
        self.rebuild_layout()

    def _generate_validated_puzzle(
        self, fmt: str, difficulty: int
    ) -> Dict[str, Any]:
        for _ in range(25):
            if fmt == FORMAT_SEQUENCE:
                p = self._gen_number_sequence(difficulty)
            elif fmt == FORMAT_MISSING_NUM:
                p = self._gen_missing_number(difficulty)
            else:
                p = self._gen_symbolic_pattern(difficulty)

            options = p["options"]
            correct_idx = p["correct_index"]
            if (
                len(options) == 4
                and len(set(options)) == 4
                and 0 <= correct_idx < 4
            ):
                return p
        return self._gen_number_sequence(0)

    def _build_numeric_options(self, answer: int, step_hint: int = 3) -> Tuple[List[str], int]:
        distractors = set()
        deltas = [
            -abs(step_hint),
            abs(step_hint),
            -1,
            1,
            2,
            -2,
            abs(step_hint) + 2,
            -(abs(step_hint) + 1),
        ]
        random.shuffle(deltas)
        for d in deltas:
            cand = answer + d
            if cand != answer and cand not in distractors:
                distractors.add(cand)
            if len(distractors) == 3:
                break
        while len(distractors) < 3:
            cand = answer + random.randint(3, 15)
            if cand != answer:
                distractors.add(cand)

        vals = [answer] + list(distractors)
        random.shuffle(vals)
        return [str(v) for v in vals], vals.index(answer)

    def _gen_number_sequence(self, difficulty: int) -> Dict[str, Any]:
        kind = difficulty % 4
        if kind == 0:
            start = random.randint(3, 22)
            step = random.randint(3, 9) * random.choice([1, -1])
            seq = [start + i * step for i in range(5)]
            ans = seq[-1]
            display = [str(x) for x in seq[:-1]] + ["?"]
            sign = f"+{step}" if step > 0 else f"{step}"
            explanation = f"Arithmetic rule: each term changes by {sign} ({seq[-2]} {sign} = {ans})."
            options, idx = self._build_numeric_options(ans, step_hint=abs(step))
        elif kind == 1:
            start = random.randint(2, 5)
            ratio = random.choice([2, 3])
            seq = [start * (ratio ** i) for i in range(5)]
            ans = seq[-1]
            display = [str(x) for x in seq[:-1]] + ["?"]
            explanation = f"Geometric rule: multiply each term by {ratio} ({seq[-2]} × {ratio} = {ans})."
            options, idx = self._build_numeric_options(ans, step_hint=start * ratio)
        elif kind == 2:
            offset = random.randint(0, 4)
            use_cube = difficulty >= 4
            if use_cube:
                seq = [(i + 1) ** 3 + offset for i in range(5)]
                ans = seq[-1]
                explanation = (
                    f"Cube rule: n³ + {offset} for n = 1..5 (5³ + {offset} = {ans})."
                )
            else:
                seq = [(i + 2) ** 2 + offset for i in range(5)]
                ans = seq[-1]
                explanation = (
                    f"Square rule: n² + {offset} for n = 2..6 (6² + {offset} = {ans})."
                )
            display = [str(x) for x in seq[:-1]] + ["?"]
            options, idx = self._build_numeric_options(ans, step_hint=5)
        else:
            start = random.randint(10, 25)
            a = random.randint(5, 9)
            b = random.randint(2, 4)
            seq = [start, start + a, start + a - b, start + 2 * a - b, start + 2 * a - 2 * b]
            ans = seq[-1]
            display = [str(x) for x in seq[:-1]] + ["?"]
            explanation = (
                f"Alternating rule: +{a}, then -{b} repeatedly ({seq[-2]} - {b} = {ans})."
            )
            options, idx = self._build_numeric_options(ans, step_hint=a)

        return {
            "kind": "sequence",
            "prompt": "Find the next number in the sequence:",
            "items": display,
            "options": options,
            "correct_index": idx,
            "explanation": explanation,
        }

    def _gen_missing_number(self, difficulty: int) -> Dict[str, Any]:
        if difficulty % 2 == 0:
            rows: List[List[int]] = []
            step = random.randint(2, 6)
            for r in range(3):
                base = random.randint(2, 10) + r * 2
                rows.append([base, base + step, base + 2 * step])
            miss_r, miss_c = random.randint(0, 2), random.randint(0, 2)
            ans = rows[miss_r][miss_c]
            grid_display: List[List[str]] = []
            for r in range(3):
                row_s = []
                for c in range(3):
                    row_s.append("?" if (r == miss_r and c == miss_c) else str(rows[r][c]))
                grid_display.append(row_s)

            options, idx = self._build_numeric_options(ans, step_hint=step)
            return {
                "kind": "grid",
                "prompt": "Find the missing number in the 3x3 matrix:",
                "grid": grid_display,
                "options": options,
                "correct_index": idx,
                "explanation": f"Row rule: each row increases by +{step} from left to right (missing = {ans}).",
            }
        else:
            start = random.randint(4, 15)
            diff = random.randint(4, 11)
            seq = [start + i * diff for i in range(5)]
            miss_pos = random.choice([1, 2, 3])
            ans = seq[miss_pos]
            display = ["?" if i == miss_pos else str(v) for i, v in enumerate(seq)]
            options, idx = self._build_numeric_options(ans, step_hint=diff)
            return {
                "kind": "sequence",
                "prompt": "Identify the missing value in the sequence:",
                "items": display,
                "options": options,
                "correct_index": idx,
                "explanation": f"Constant step of +{diff} between adjacent terms (missing = {ans}).",
            }

    def _gen_symbolic_pattern(self, difficulty: int) -> Dict[str, Any]:
        cycle_len = 3 if difficulty < 3 else 4
        all_tokens: List[Tuple[str, str, str]] = [
            (s, cname, ckey)
            for s in SHAPES_POOL
            for (cname, ckey) in COLOR_POOL
        ]
        random.shuffle(all_tokens)
        cycle = all_tokens[:cycle_len]

        total_len = 6 if cycle_len == 3 else 7
        full_seq = [cycle[i % cycle_len] for i in range(total_len)]
        miss_idx = total_len - 1 if difficulty < 2 else random.randint(2, total_len - 1)
        ans_token = full_seq[miss_idx]

        distractor_tokens = [t for t in all_tokens if t != ans_token][:3]
        choice_tokens = [ans_token] + distractor_tokens
        random.shuffle(choice_tokens)
        correct_idx = choice_tokens.index(ans_token)

        options = [f"{t[1]} {t[0].title()}" for t in choice_tokens]
        ans_label = f"{ans_token[1]} {ans_token[0].title()}"
        cycle_desc = " -> ".join(f"{t[1]} {t[0].title()}" for t in cycle)

        return {
            "kind": "symbolic",
            "prompt": "Select the missing shape-and-color token in the cycle:",
            "tokens": full_seq,
            "missing_index": miss_idx,
            "choice_tokens": choice_tokens,
            "options": options,
            "correct_index": correct_idx,
            "explanation": f"Repeating {cycle_len}-step cycle [{cycle_desc}] places {ans_label} at the missing slot.",
        }

    def _select_option(self, chosen_idx: int) -> None:
        if self.phase != "question":
            return
        rt = round(max(0.15, self.elapsed), 2)
        is_correct = chosen_idx == int(self.puzzle.get("correct_index", -1))

        err_cat = "none"
        if not is_correct:
            err_cat = (
                "pattern_error"
                if self.selected_format == FORMAT_SYMBOLIC
                else "sequence_rule_error"
            )

        self.attempts.append(
            {
                "challenge_type": self.selected_format,
                "interaction_type": self.selected_format,
                "correct": 1 if is_correct else 0,
                "response_time": rt,
                "error_category": err_cat,
            }
        )
        self.app.adaptive_tracker.record_attempt(
            "logic_lab", self.selected_format, is_correct, rt, err_cat
        )
        self.app.adaptive_tracker.mark_round_completed()

        self.last_correct = is_correct
        self.last_explanation = self.puzzle.get("explanation", "")

        if is_correct:
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            pts = compute_trial_points(True, rt, self.streak, target_time=8.0)
            self.score += pts["total"]
            self.last_points_line = (
                f"Correct! +{pts['total']} pts (Speed +{pts['speed']}, Streak +{pts['streak']})"
            )
            self.app.sound.play("correct")
        else:
            self.streak = 0
            if self.play_mode == PLAY_MODE_CHALLENGE:
                self.lives_remaining = max(0, self.lives_remaining - 1)
            correct_opt = self.puzzle["options"][self.puzzle["correct_index"]]
            self.last_points_line = f"Incorrect — Correct Answer: {correct_opt}"
            self.app.sound.play("wrong")

        self.phase = "feedback"
        self.feedback_timer = 1.9 if self.app.settings.get("animations", True) else 1.0
        self.rebuild_layout()

    def _handle_timeout(self) -> None:
        rt = round(self.time_limit, 2)
        self.attempts.append(
            {
                "challenge_type": self.selected_format,
                "interaction_type": self.selected_format,
                "correct": 0,
                "response_time": rt,
                "error_category": "timeout",
            }
        )
        self.app.adaptive_tracker.record_attempt(
            "logic_lab", self.selected_format, False, rt, "timeout"
        )
        self.app.adaptive_tracker.mark_round_completed()

        self.streak = 0
        if self.play_mode == PLAY_MODE_CHALLENGE:
            self.lives_remaining = max(0, self.lives_remaining - 1)
        self.last_correct = False
        correct_opt = self.puzzle["options"][self.puzzle["correct_index"]]
        self.last_points_line = f"Time Expired — Correct Answer: {correct_opt}"
        self.last_explanation = self.puzzle.get("explanation", "")
        self.app.sound.play("wrong")
        self.phase = "feedback"
        self.feedback_timer = 1.9 if self.app.settings.get("animations", True) else 1.0
        self.rebuild_layout()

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
            game_type="Logic Lab",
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
            target_state = rec.get("target_game_state", "logic_lab")
            target_fmt = rec.get("target_format", self.selected_format)
            pace = rec.get("pace_modifier", "normal")

            if target_state == "dual_task":
                dt_screen = self.app.screens.get("dual_task")
                if dt_screen and hasattr(dt_screen, "configure_launch"):
                    dt_screen.configure_launch(mission_key="sequence_signal", auto_start=True)
                    self.app.change_screen("dual_task")
                    return

            if target_state == "logic_lab" and target_fmt in FORMAT_META:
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
            self.attempts, completed=completed_all, target_time=8.0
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
            prev_session = self.app.db.get_previous_session(pid, "Logic Lab")
            session_id = self.app.db.save_session(
                player_id=pid,
                game_type="Logic Lab",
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
                game_type="Logic Lab",
                format_key=self.selected_format,
                best_streak=max(self.best_streak, summary.get("best_streak", 0)),
            )

        self.app.last_results = {
            "game_type": "Logic Lab",
            "game_state": "logic_lab",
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
            message="Your current Logic Lab progress will not be saved if you exit now.",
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
        if self.phase in ("question", "feedback"):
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
        self.round_index = 0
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
        best_score = self.app.db.get_best_score(pid, "Logic Lab") if pid > 0 else 0

        self.sel_title = Label(
            pygame.Rect(64, 30, 560, 40),
            "Logic Lab",
            role="xl",
            bold=True,
        )
        self.sel_sub = Label(
            pygame.Rect(64, 72, 680, 24),
            f"{self.play_mode.title()} Mode   •   Best Score: {best_score:,} pts",
            role="sm",
            color_key="purple",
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
            [FORMAT_SEQUENCE, FORMAT_MISSING_NUM, FORMAT_SYMBOLIC]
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

        self.hud_bar = Card(pygame.Rect(36, 16, WINDOW_WIDTH - 72, 74), accent_key="purple")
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
            pygame.Rect(160, 110, WINDOW_WIDTH - 320, 14),
            value=1.0,
            color_key="purple",
        )

        self.option_buttons = []
        opts = self.puzzle.get("options", ["Option A", "Option B", "Option C", "Option D"])
        shapes = ["diamond", "circle", "square", "triangle"]
        opt_w = 430
        opt_h = 58
        start_ox = (WINDOW_WIDTH - (opt_w * 2 + 24)) // 2
        start_oy = 446

        for i in range(4):
            col = i % 2
            row = i // 2
            bx = start_ox + col * (opt_w + 24)
            by = start_oy + row * (opt_h + 16)
            label = f"{chr(65 + i)}.   {opts[i] if i < len(opts) else ''}"
            is_disabled = self.phase != "question"
            variant = "secondary"
            if self.phase == "feedback" and i == self.puzzle.get("correct_index"):
                variant = "success"
            btn = Button(
                pygame.Rect(bx, by, opt_w, opt_h),
                label,
                on_click=lambda idx=i: self._select_option(idx),
                variant=variant,
                disabled=is_disabled,
                sound=self.app.sound,
                icon_shape=shapes[i],
                role="md",
                align="left",
            )
            self.option_buttons.append(btn)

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
            self.set_focus_list(
                [*self.option_buttons, self.hud_pause_btn, self.hud_exit_btn]
            )

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.exit_dialog is not None:
            self.exit_dialog.handle_event(event)
            return

        if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
            self.adaptive_card.handle_event(event)
            return

        if self.handle_focus_keys(event):
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.phase == "select":
                    self.app.change_screen(STATE_DASHBOARD)
                elif self.phase == "tutorial":
                    self._dismiss_tutorial(True)
                else:
                    self._toggle_pause()
                return

            if self.phase == "question":
                key_map = {
                    pygame.K_1: 0,
                    pygame.K_a: 0,
                    pygame.K_2: 1,
                    pygame.K_b: 1,
                    pygame.K_3: 2,
                    pygame.K_c: 2,
                    pygame.K_4: 3,
                    pygame.K_d: 3,
                }
                if event.key in key_map:
                    self._select_option(key_map[event.key])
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
        for btn in self.option_buttons:
            if btn.handle_event(event):
                return

    def update(self, dt: float) -> None:
        if self.phase == "adaptive_prompt" and self.adaptive_card is not None:
            self.adaptive_card.update(dt)
            return

        if self.phase == "question":
            self.elapsed += dt
            ratio = max(0.0, 1.0 - (self.elapsed / max(1.0, self.time_limit)))
            self.timer_bar.set_value(ratio)
            if self.elapsed >= self.time_limit:
                self._handle_timeout()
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
                [FORMAT_SEQUENCE, FORMAT_MISSING_NUM, FORMAT_SYMBOLIC][idx]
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
        card = Card(box, accent_key="purple", elevated=True)
        card.draw(surface, assets, settings)

        title = Label(
            pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 34),
            f"Quick Guide: {FORMAT_META[self.selected_format]['title']}",
            role="lg",
            bold=True,
            color_key="purple",
        )
        steps = [
            "1. Examine the sequence, 3x3 matrix, or symbolic cycle in the center card.",
            "2. Choose the valid completion from options A–D (click or press keys 1–4).",
            "3. Each answer reveals the underlying rule so you can spot patterns faster.",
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
            pygame.Rect(56, 26, 320, 26),
            f"LOGIC LAB • {meta['short'].upper()} [{mode_tag}]",
            role="xs",
            bold=True,
            color_key=meta["accent"],
        )
        rnd_lbl = Label(
            pygame.Rect(56, 52, 320, 28),
            f"Puzzle {min(self.round_index + 1, self.TOTAL_ROUNDS)} / {self.TOTAL_ROUNDS}",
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
        self.timer_bar.draw(surface, assets, settings)

        p_card_rect = pygame.Rect(160, 140, WINDOW_WIDTH - 320, 282)
        p_card = Card(p_card_rect, accent_key=meta["accent"])
        p_card.draw(surface, assets, settings)

        prompt_lbl = Label(
            pygame.Rect(p_card_rect.left + 24, p_card_rect.top + 18, p_card_rect.width - 48, 30),
            self.puzzle.get("prompt", ""),
            role="md",
            bold=True,
            color_key="text",
            align="center",
        )
        prompt_lbl.draw(surface, assets, settings)

        kind = self.puzzle.get("kind", "sequence")
        if kind == "sequence":
            self._draw_sequence_items(surface, p_card_rect)
        elif kind == "grid":
            self._draw_grid_items(surface, p_card_rect)
        else:
            self._draw_symbolic_items(surface, p_card_rect)

        if self.phase == "feedback":
            banner_col = "success" if self.last_correct else "error"
            fb_rect = pygame.Rect(160, 588, WINDOW_WIDTH - 320, 96)
            fb_card = Card(fb_rect, accent_key=banner_col, elevated=True)
            fb_card.draw(surface, assets, settings)

            res_lbl = Label(
                pygame.Rect(fb_rect.left + 20, fb_rect.top + 12, fb_rect.width - 40, 26),
                self.last_points_line,
                role="md",
                bold=True,
                color_key=banner_col,
            )
            exp_lbl = Label(
                pygame.Rect(fb_rect.left + 20, fb_rect.top + 44, fb_rect.width - 40, 42),
                self.last_explanation,
                role="sm",
                color_key="text",
                wrap=True,
            )
            res_lbl.draw(surface, assets, settings)
            exp_lbl.draw(surface, assets, settings)

        for idx, btn in enumerate(self.option_buttons):
            btn.draw(surface, assets, settings)
            if kind == "symbolic" and idx < len(self.puzzle.get("choice_tokens", [])):
                tok = self.puzzle["choice_tokens"][idx]
                draw_shape_badge(
                    surface,
                    tok[0],
                    (btn.rect.right - 28, btn.rect.centery),
                    theme[tok[2]],
                    radius=9,
                )

    def _draw_sequence_items(
        self, surface: pygame.Surface, container: pygame.Rect
    ) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme
        items: List[str] = self.puzzle.get("items", [])
        if not items:
            return
        box_w, box_h, gap = 112, 84, 18
        total_w = len(items) * box_w + (len(items) - 1) * gap
        sx = container.centerx - total_w // 2
        sy = container.centery - 18

        font = assets.get_font("xl", bold=True, mono=True)
        for idx, val in enumerate(items):
            bx = sx + idx * (box_w + gap)
            is_q = val == "?"
            fill = theme["card_hover"] if is_q else theme["secondary"]
            border = theme["cyan"] if is_q else theme["border"]
            panel = assets.get_rounded_panel(box_w, box_h, fill, border, border_width=2, radius=10)
            surface.blit(panel, (bx, sy))
            txt = font.render(val, True, theme["cyan"] if is_q else theme["text"])
            surface.blit(txt, txt.get_rect(center=(bx + box_w // 2, sy + box_h // 2)))

    def _draw_grid_items(
        self, surface: pygame.Surface, container: pygame.Rect
    ) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme
        grid: List[List[str]] = self.puzzle.get("grid", [])
        if not grid:
            return
        cell_w, cell_h, gap = 96, 54, 10
        total_w = 3 * cell_w + 2 * gap
        sx = container.centerx - total_w // 2
        sy = container.top + 66
        font = assets.get_font("lg", bold=True, mono=True)

        for r in range(3):
            for c in range(3):
                val = grid[r][c]
                bx = sx + c * (cell_w + gap)
                by = sy + r * (cell_h + gap)
                is_q = val == "?"
                fill = theme["card_hover"] if is_q else theme["secondary"]
                border = theme["cyan"] if is_q else theme["border"]
                panel = assets.get_rounded_panel(
                    cell_w, cell_h, fill, border, border_width=2, radius=8
                )
                surface.blit(panel, (bx, by))
                txt = font.render(val, True, theme["cyan"] if is_q else theme["text"])
                surface.blit(
                    txt, txt.get_rect(center=(bx + cell_w // 2, by + cell_h // 2))
                )

    def _draw_symbolic_items(
        self, surface: pygame.Surface, container: pygame.Rect
    ) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme
        tokens = self.puzzle.get("tokens", [])
        miss_idx = self.puzzle.get("missing_index", -1)
        if not tokens:
            return
        box_w, box_h, gap = 96, 96, 14
        total_w = len(tokens) * box_w + (len(tokens) - 1) * gap
        sx = container.centerx - total_w // 2
        sy = container.centery - 22
        q_font = assets.get_font("xl", bold=True, mono=True)
        sub_font = assets.get_font("xs", bold=False)

        for idx, tok in enumerate(tokens):
            bx = sx + idx * (box_w + gap)
            is_q = idx == miss_idx
            fill = theme["card_hover"] if is_q else theme["secondary"]
            border = theme["cyan"] if is_q else theme["border"]
            panel = assets.get_rounded_panel(
                box_w, box_h, fill, border, border_width=2, radius=10
            )
            surface.blit(panel, (bx, sy))
            if is_q:
                q_surf = q_font.render("?", True, theme["cyan"])
                surface.blit(
                    q_surf, q_surf.get_rect(center=(bx + box_w // 2, sy + box_h // 2))
                )
            else:
                draw_shape_badge(
                    surface,
                    tok[0],
                    (bx + box_w // 2, sy + 38),
                    theme[tok[2]],
                    radius=15,
                )
                lbl = sub_font.render(tok[1], True, theme["text_sec"])
                surface.blit(
                    lbl, lbl.get_rect(center=(bx + box_w // 2, sy + box_h - 16))
                )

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