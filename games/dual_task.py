# """Optional Dual-Task missions pairing Memory Matrix, Focus Rush, and Logic Lab with a lightweight secondary task."""

# from datetime import datetime, timezone
# import random
# from typing import Any, Dict, List, Optional, Tuple
# import pygame

# from core.constants import (
#     STATE_DASHBOARD,
#     STATE_RESULTS,
#     WINDOW_WIDTH,
# )
# from ui.components import (
#     Button,
#     Card,
#     ConfirmDialog,
#     Label,
#     ProgressBar,
#     draw_shape_badge,
# )
# from ui.screens import BaseScreen
# from utils.scoring import compute_session_summary, compute_trial_points


# MISSION_MEMORY_SYMBOL = "memory_symbol"
# MISSION_FOCUS_COUNT = "focus_count"
# MISSION_SEQUENCE_SIGNAL = "sequence_signal"

# MISSION_META: Dict[str, Dict[str, str]] = {
#     MISSION_MEMORY_SYMBOL: {
#         "title": "Memory + Symbol",
#         "short": "Mem + Symbol",
#         "primary_name": "Memory Grid",
#         "secondary_name": "Symbol Monitor",
#         "accent": "cyan",
#         "shape": "diamond",
#         "desc": "Memorize and recall grid tiles while pressing SPACE whenever a Cyan Diamond appears in the side panel.",
#         "guide": (
#             "1. Primary Task (Left): Memorize the highlighted Cyan Diamond tiles on the grid and click them once hidden.\n"
#             "2. Secondary Task (Right Panel): Watch the flashing side-panel token. Press SPACE only when a CYAN DIAMOND appears.\n"
#             "3. Both tasks are scored separately and combined into your final Dual-Task summary."
#         ),
#     },
#     MISSION_FOCUS_COUNT: {
#         "title": "Focus + Count",
#         "short": "Focus + Count",
#         "primary_name": "Target Scan",
#         "secondary_name": "Symbol Counter",
#         "accent": "blue",
#         "shape": "triangle",
#         "desc": "Click matching targets in the arena while counting how many Amber Triangles flash in the side panel.",
#         "guide": (
#             "1. Primary Task (Left): Click all tokens matching the active shape + color rule banner.\n"
#             "2. Secondary Task (Right Panel): Silently count every AMBER TRIANGLE that flashes in the side panel.\n"
#             "3. At the end of each wave, report your count (keys 1–4 or click) to score the secondary task."
#         ),
#     },
#     MISSION_SEQUENCE_SIGNAL: {
#         "title": "Sequence + Signal",
#         "short": "Seq + Signal",
#         "primary_name": "Number Sequence",
#         "secondary_name": "Signal Catch",
#         "accent": "purple",
#         "shape": "circle",
#         "desc": "Solve Logic Lab sequences while pressing SPACE whenever the Purple Circle signal icon flashes.",
#         "guide": (
#             "1. Primary Task (Left): Deduce the next number in the sequence and select A–D (or keys 1–4).\n"
#             "2. Secondary Task (Right Panel): Watch the side-panel beacon and press SPACE whenever a PURPLE CIRCLE appears.\n"
#             "3. Pace yourself across both tasks — impulsive SPACE presses count as secondary false alarms."
#         ),
#     },
# }

# SECONDARY_STREAM_POOL: List[Tuple[str, str, str]] = [
#     ("Cyan Diamond", "diamond", "cyan"),
#     ("Amber Triangle", "triangle", "warning"),
#     ("Purple Circle", "circle", "purple"),
#     ("Green Square", "square", "success"),
# ]


# class DualTaskScreen(BaseScreen):
#     """Dual-Task mission coordinator reusing existing Memory, Focus, and Logic mechanics."""

#     TOTAL_ROUNDS = 4

#     def __init__(self, app) -> None:
#         super().__init__(app)
#         self.selected_mission: str = MISSION_MEMORY_SYMBOL
#         self.phase: str = "select"  # select | instruction | active | count_query | feedback | paused
#         self.previous_phase: str = "active"

#         # Session & per-task telemetry
#         self.round_index: int = 0
#         self.score_a: int = 0
#         self.score_b: int = 0
#         self.streak_a: int = 0
#         self.streak_b: int = 0
#         self.best_streak: int = 0
#         self.attempts_a: List[Dict[str, Any]] = []
#         self.attempts_b: List[Dict[str, Any]] = []
#         self.session_started_at: str = ""

#         # Primary Task A state
#         self.round_elapsed: float = 0.0
#         self.round_duration: float = 12.0
#         self.sub_stage: str = "memorize"  # memorize | recall (for Memory+Symbol)
#         self.memorize_duration: float = 2.6

#         # Task A: Memory Grid
#         self.grid_size: int = 3
#         self.target_cells: List[Tuple[int, int]] = []
#         self.selected_cells: List[Tuple[int, int]] = []
#         self.tile_rects: Dict[Tuple[int, int], pygame.Rect] = {}

#         # Task A: Focus Arena (<= 16 objects for calm progressive difficulty)
#         self.arena_rect = pygame.Rect(56, 176, 820, 488)
#         self.arena_objects: List[Dict[str, Any]] = []
#         self.focus_rule: Tuple[str, str, str] = ("Cyan Diamonds", "diamond", "cyan")

#         # Task A: Logic Sequence
#         self.seq_items: List[str] = []
#         self.seq_options: List[str] = []
#         self.seq_correct_idx: int = 0
#         self.seq_explanation: str = ""
#         self.option_buttons: List[Button] = []

#         # Task B: Lightweight Side-Panel Stream
#         self.panel_rect = pygame.Rect(904, 176, 320, 488)
#         self.target_signal: Tuple[str, str, str] = SECONDARY_STREAM_POOL[0]
#         self.current_token: Optional[Tuple[str, str, str]] = None
#         self.token_timer: float = 0.0
#         self.token_interval: float = 1.65
#         self.token_is_target: bool = False
#         self.token_responded: bool = False
#         self.token_spawned_at: float = 0.0
#         self.target_flash_count: int = 0
#         self.last_b_status: str = "Watch panel..."
#         self.last_b_color: str = "text_sec"

#         # Focus + Count end-of-wave count buttons
#         self.count_choices: List[int] = []
#         self.count_buttons: List[Button] = []

#         # Feedback & Modals
#         self.feedback_timer: float = 0.0
#         self.feedback_line: str = ""
#         self.feedback_color: str = "success"
#         self.exit_dialog: Optional[ConfirmDialog] = None
#         self.mission_buttons: List[Button] = []
#         self.rebuild_layout()

#     def set_initial_mission(self, mission_key: str) -> None:
#         if mission_key in MISSION_META:
#             self.selected_mission = mission_key

#     def on_enter(self) -> None:
#         self.exit_dialog = None
#         if getattr(self, "_auto_start_pending", False):
#             self._auto_start_pending = False
#             self._open_instruction_screen()
#             return
#         self.phase = "select"
#         self.rebuild_layout()

#     def configure_launch(
#         self,
#         mission_key: Optional[str] = None,
#         auto_start: bool = False,
#     ) -> None:
#         if mission_key and mission_key in MISSION_META:
#             self.selected_mission = mission_key
#         self._auto_start_pending = auto_start

#     def _open_instruction_screen(self) -> None:
#         self.phase = "instruction"
#         self.rebuild_layout()

#     def _start_session(self) -> None:
#         self.round_index = 0
#         self.score_a = 0
#         self.score_b = 0
#         self.streak_a = 0
#         self.streak_b = 0
#         self.best_streak = 0
#         self.attempts_a = []
#         self.attempts_b = []
#         self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
#         self._begin_round()

#     def _begin_round(self) -> None:
#         self.round_elapsed = 0.0
#         self.target_flash_count = 0
#         self.current_token = None
#         self.token_timer = 0.45
#         self.token_is_target = False
#         self.token_responded = False
#         self.last_b_status = "Watch side panel..."
#         self.last_b_color = "text_sec"

#         # Gentle progressive scaling (starts easy)
#         self.token_interval = max(1.25, 1.75 - self.round_index * 0.12)

#         if self.selected_mission == MISSION_MEMORY_SYMBOL:
#             self.target_signal = ("Cyan Diamond", "diamond", "cyan")
#             self.grid_size = 3 if self.round_index < 2 else 4
#             num_targets = 3 if self.round_index < 2 else 4
#             self.memorize_duration = 2.6
#             self.round_duration = 13.0
#             self.sub_stage = "memorize"
#             all_cells = [
#                 (r, c) for r in range(self.grid_size) for c in range(self.grid_size)
#             ]
#             random.shuffle(all_cells)
#             self.target_cells = all_cells[:num_targets]
#             self.selected_cells = []
#             self._compute_memory_rects()

#         elif self.selected_mission == MISSION_FOCUS_COUNT:
#             self.target_signal = ("Amber Triangle", "triangle", "warning")
#             self.focus_rule = ("Cyan Diamonds", "diamond", "cyan")
#             self.round_duration = 11.5
#             self._spawn_focus_arena()

#         else:  # MISSION_SEQUENCE_SIGNAL
#             self.target_signal = ("Purple Circle", "circle", "purple")
#             self.round_duration = 16.0
#             self._build_easy_sequence()

#         self.phase = "active"
#         self.rebuild_layout()

#     def _compute_memory_rects(self) -> None:
#         self.tile_rects.clear()
#         area = 380
#         gap = 10
#         tile_sz = (area - gap * (self.grid_size - 1)) // self.grid_size
#         total_w = tile_sz * self.grid_size + gap * (self.grid_size - 1)
#         sx = self.arena_rect.centerx - total_w // 2
#         sy = self.arena_rect.centery - total_w // 2 + 10
#         for r in range(self.grid_size):
#             for c in range(self.grid_size):
#                 self.tile_rects[(r, c)] = pygame.Rect(
#                     sx + c * (tile_sz + gap), sy + r * (tile_sz + gap), tile_sz, tile_sz
#                 )

#     def _spawn_focus_arena(self) -> None:
#         self.arena_objects.clear()
#         total = min(16, 10 + self.round_index * 2)
#         targets = 4 + (self.round_index // 2)
#         specs: List[Tuple[str, str]] = [("diamond", "cyan") for _ in range(targets)]
#         distractors = [("circle", "purple"), ("square", "success"), ("triangle", "warning")]
#         while len(specs) < total:
#             specs.append(random.choice(distractors))
#         random.shuffle(specs)

#         radius = 24
#         margin = radius + 14
#         speed = 22.0 if self.app.settings.get("animations", True) else 0.0
#         for shape, color_key in specs:
#             px = random.uniform(self.arena_rect.left + margin, self.arena_rect.right - margin)
#             py = random.uniform(self.arena_rect.top + 48, self.arena_rect.bottom - margin)
#             for _ in range(30):
#                 cx = random.uniform(self.arena_rect.left + margin, self.arena_rect.right - margin)
#                 cy = random.uniform(self.arena_rect.top + 48, self.arena_rect.bottom - margin)
#                 if all(
#                     (cx - o["x"]) ** 2 + (cy - o["y"]) ** 2 >= (radius * 2.3) ** 2
#                     for o in self.arena_objects
#                 ):
#                     px, py = cx, cy
#                     break
#             self.arena_objects.append(
#                 {
#                     "x": px,
#                     "y": py,
#                     "vx": random.choice([-1, 1]) * speed,
#                     "vy": random.choice([-1, 1]) * speed,
#                     "radius": radius,
#                     "shape": shape,
#                     "color_key": color_key,
#                     "spawn_time": 0.0,
#                     "active": True,
#                 }
#             )

#     def _build_easy_sequence(self) -> None:
#         start = random.randint(2, 16)
#         step = random.randint(2, 6) + self.round_index
#         seq = [start + i * step for i in range(5)]
#         ans = seq[-1]
#         self.seq_items = [str(x) for x in seq[:-1]] + ["?"]
#         distractors = {ans + step, ans - step, ans + 2, ans - 1}
#         distractors.discard(ans)
#         vals = [ans] + list(distractors)[:3]
#         random.shuffle(vals)
#         self.seq_options = [str(v) for v in vals]
#         self.seq_correct_idx = vals.index(ans)
#         self.seq_explanation = f"Step rule: +{step} each term ({seq[-2]} + {step} = {ans})."

#     # ------------------------------------------------------------------
#     # Secondary Task B Stream & Input
#     # ------------------------------------------------------------------

#     def _advance_secondary_stream(self, dt: float) -> None:
#         self.token_timer -= dt
#         if self.token_timer <= 0.0:
#             # Close out previous unresponded target token as a miss for SPACE-catch missions
#             if (
#                 self.current_token is not None
#                 and self.token_is_target
#                 and not self.token_responded
#                 and self.selected_mission in (MISSION_MEMORY_SYMBOL, MISSION_SEQUENCE_SIGNAL)
#             ):
#                 self.streak_b = 0
#                 self.attempts_b.append(
#                     {
#                         "challenge_type": f"dual_task:{self.selected_mission}:secondary",
#                         "interaction_type": "signal_miss",
#                         "correct": 0,
#                         "response_time": round(self.token_interval, 2),
#                         "error_category": "secondary_miss",
#                     }
#                 )
#                 self.last_b_status = "Missed signal!"
#                 self.last_b_color = "warning"

#             # Spawn next token (~42% target signal, 58% non-target)
#             if random.random() < 0.42:
#                 tok = self.target_signal
#             else:
#                 others = [t for t in SECONDARY_STREAM_POOL if t != self.target_signal]
#                 tok = random.choice(others)

#             self.current_token = tok
#             self.token_is_target = tok == self.target_signal
#             self.token_responded = False
#             self.token_spawned_at = self.round_elapsed
#             self.token_timer = self.token_interval
#             if self.token_is_target:
#                 self.target_flash_count += 1

#     def _handle_space_signal(self) -> None:
#         if self.phase != "active":
#             return
#         if self.selected_mission not in (MISSION_MEMORY_SYMBOL, MISSION_SEQUENCE_SIGNAL):
#             return
#         if self.current_token is None or self.token_responded:
#             return

#         self.token_responded = True
#         rt = round(max(0.12, self.round_elapsed - self.token_spawned_at), 2)
#         if self.token_is_target:
#             self.streak_b += 1
#             self.best_streak = max(self.best_streak, self.streak_a, self.streak_b)
#             pts = compute_trial_points(True, rt, self.streak_b, target_time=1.8)
#             self.score_b += pts["total"]
#             self.attempts_b.append(
#                 {
#                     "challenge_type": f"dual_task:{self.selected_mission}:secondary",
#                     "interaction_type": "signal_catch",
#                     "correct": 1,
#                     "response_time": rt,
#                     "error_category": "none",
#                 }
#             )
#             self.last_b_status = f"Signal Caught! +{pts['total']}"
#             self.last_b_color = "success"
#             self.app.sound.play("correct")
#         else:
#             self.streak_b = 0
#             self.attempts_b.append(
#                 {
#                     "challenge_type": f"dual_task:{self.selected_mission}:secondary",
#                     "interaction_type": "signal_false_alarm",
#                     "correct": 0,
#                     "response_time": rt,
#                     "error_category": "false_alarm",
#                 }
#             )
#             self.last_b_status = "Wrong symbol! (False alarm)"
#             self.last_b_color = "error"
#             self.app.sound.play("wrong")

#     # ------------------------------------------------------------------
#     # Primary Task A Evaluation
#     # ------------------------------------------------------------------

#     def _record_primary_attempt(
#         self, correct: bool, rt: float, error_category: str = "none"
#     ) -> None:
#         self.attempts_a.append(
#             {
#                 "challenge_type": f"dual_task:{self.selected_mission}:primary",
#                 "interaction_type": self.selected_mission,
#                 "correct": 1 if correct else 0,
#                 "response_time": round(max(0.15, rt), 2),
#                 "error_category": error_category,
#             }
#         )
#         if correct:
#             self.streak_a += 1
#             self.best_streak = max(self.best_streak, self.streak_a, self.streak_b)
#             pts = compute_trial_points(True, rt, self.streak_a, target_time=6.5)
#             self.score_a += pts["total"]
#         else:
#             self.streak_a = 0

#     def _handle_memory_click(self, cell: Tuple[int, int]) -> None:
#         if self.sub_stage != "recall" or cell in self.selected_cells:
#             return
#         self.selected_cells.append(cell)
#         rt = max(0.2, self.round_elapsed - self.memorize_duration)
#         if cell not in self.target_cells:
#             self._record_primary_attempt(False, rt, "position_error")
#             self.app.sound.play("wrong")
#             self._conclude_round(False, "Grid tile missed — watch target positions carefully.")
#             return
#         self.app.sound.play("click")
#         if len(self.selected_cells) == len(self.target_cells):
#             self._record_primary_attempt(True, rt, "none")
#             self.app.sound.play("correct")
#             self._conclude_round(True, "Grid Pattern Recalled!")

#     def _handle_focus_click(self, pos: Tuple[int, int]) -> None:
#         clicked = None
#         for obj in reversed(self.arena_objects):
#             if not obj["active"]:
#                 continue
#             dx = pos[0] - obj["x"]
#             dy = pos[1] - obj["y"]
#             if dx * dx + dy * dy <= (obj["radius"] + 5) ** 2:
#                 clicked = obj
#                 break
#         if clicked is None:
#             return

#         rt = max(0.15, self.round_elapsed)
#         if clicked["shape"] == "diamond" and clicked["color_key"] == "cyan":
#             clicked["active"] = False
#             self._record_primary_attempt(True, min(rt, 3.5), "none")
#             self.app.sound.play("correct")
#             rem = sum(
#                 1
#                 for o in self.arena_objects
#                 if o["active"] and o["shape"] == "diamond" and o["color_key"] == "cyan"
#             )
#             if rem == 0:
#                 self._enter_count_query_or_conclude()
#         else:
#             self._record_primary_attempt(False, rt, "distractor_click")
#             self.app.sound.play("wrong")

#     def _handle_sequence_option(self, idx: int) -> None:
#         if self.phase != "active":
#             return
#         ok = idx == self.seq_correct_idx
#         self._record_primary_attempt(
#             ok, self.round_elapsed, "none" if ok else "sequence_rule_error"
#         )
#         if ok:
#             self.app.sound.play("correct")
#             self._conclude_round(True, f"Sequence Solved! {self.seq_explanation}")
#         else:
#             self.app.sound.play("wrong")
#             self._conclude_round(False, f"Incorrect sequence choice. {self.seq_explanation}")

#     def _enter_count_query_or_conclude(self) -> None:
#         if self.selected_mission == MISSION_FOCUS_COUNT:
#             actual = self.target_flash_count
#             cands = {actual, max(0, actual - 1), actual + 1, actual + 2}
#             while len(cands) < 4:
#                 cands.add(len(cands) + actual)
#             self.count_choices = sorted(list(cands))[:4]
#             self.phase = "count_query"
#             self.rebuild_layout()
#         else:
#             self._conclude_round(True, "Wave Complete!")

#     def _submit_count_choice(self, chosen: int) -> None:
#         actual = self.target_flash_count
#         ok = chosen == actual
#         self.attempts_b.append(
#             {
#                 "challenge_type": f"dual_task:{self.selected_mission}:secondary",
#                 "interaction_type": "running_count",
#                 "correct": 1 if ok else 0,
#                 "response_time": 1.5,
#                 "error_category": "none" if ok else "count_error",
#             }
#         )
#         if ok:
#             self.streak_b += 1
#             self.best_streak = max(self.best_streak, self.streak_a, self.streak_b)
#             pts = compute_trial_points(True, 1.5, self.streak_b, target_time=3.0)
#             self.score_b += pts["total"]
#             self.app.sound.play("correct")
#             self._conclude_round(True, f"Exact Count ({actual} Amber Triangles)! +{pts['total']} pts")
#         else:
#             self.streak_b = 0
#             self.app.sound.play("wrong")
#             self._conclude_round(
#                 False, f"Counted {chosen}, actual flashes: {actual} Amber Triangles."
#             )

#     def _conclude_round(self, success: bool, message: str) -> None:
#         self.feedback_line = message
#         self.feedback_color = "success" if success else "warning"
#         self.phase = "feedback"
#         self.feedback_timer = 1.45 if self.app.settings.get("animations", True) else 0.7
#         self.rebuild_layout()

#     def _finish_session(self) -> None:
#         combined_attempts = self.attempts_a + self.attempts_b
#         sum_a = compute_session_summary(self.attempts_a, completed=True, target_time=6.0)
#         sum_b = compute_session_summary(self.attempts_b, completed=True, target_time=2.5)
#         total_sum = compute_session_summary(combined_attempts, completed=True, target_time=4.5)

#         total_score = self.score_a + self.score_b
#         total_sum["final_score"] = total_score
#         total_sum["dual_task_breakdown"] = {
#             "task_a_name": MISSION_META[self.selected_mission]["primary_name"],
#             "task_a_score": self.score_a,
#             "task_a_accuracy": sum_a["accuracy"],
#             "task_a_rt": sum_a["average_response_time"],
#             "task_b_name": MISSION_META[self.selected_mission]["secondary_name"],
#             "task_b_score": self.score_b,
#             "task_b_accuracy": sum_b["accuracy"],
#             "task_b_rt": sum_b["average_response_time"],
#         }

#         self.app.sound.play("complete")

#         # Tag game_mode if launched from today's Daily Challenge
#         dc = getattr(self.app, "active_daily_challenge", None)
#         mode_label = MISSION_META[self.selected_mission]["title"]
#         if dc is not None and dc.get("format_key") == self.selected_mission:
#             mode_label = f"{mode_label} [DAILY:{dc['id']}]"

#         mission_title = f"Dual-Task: {mode_label}"
#         prev_session = None

#         if self.app.current_player is not None:
#             pid = int(self.app.current_player["player_id"])
#             prev_session = self.app.db.get_previous_session(pid, "Dual-Task")
#             session_id = self.app.db.save_session(
#                 player_id=pid,
#                 game_type="Dual-Task",
#                 game_mode=mode_label,
#                 score=total_score,
#                 accuracy=total_sum["accuracy"],
#                 average_response_time=total_sum["average_response_time"],
#                 started_at=self.session_started_at,
#             )
#             if session_id is not None:
#                 self.app.db.save_attempts_batch(session_id, combined_attempts)
#             updated_player = self.app.db.add_player_xp(pid, total_sum["xp_earned"] + 60)
#             if updated_player:
#                 self.app.current_player = updated_player

#             # Award Daily Challenge bonus XP & unlock any new DB achievements with toasts
#             self.app.process_post_session_progression(
#                 player_id=pid,
#                 game_type="Dual-Task",
#                 format_key=self.selected_mission,
#                 best_streak=max(self.best_streak, total_sum.get("best_streak", 0)),
#             )

#         self.app.last_results = {
#             "game_type": "Dual-Task",
#             "game_state": "dual_task",
#             "format_key": self.selected_mission,
#             "format_title": mission_title,
#             "summary": total_sum,
#             "previous_session": prev_session,
#             "attempts": combined_attempts,
#         }
#         self.app.change_screen(STATE_RESULTS)

#     # ------------------------------------------------------------------
#     # Navigation, Layout, Events & Rendering
#     # ------------------------------------------------------------------

#     def _request_exit(self) -> None:
#         if self.phase == "select":
#             self.app.change_screen(STATE_DASHBOARD)
#             return
#         self.exit_dialog = ConfirmDialog(
#             title="Exit Dual-Task Mission?",
#             message="Your current mission progress will not be saved if you exit now.",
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
#         if self.phase in ("active", "count_query", "feedback"):
#             self.previous_phase = self.phase
#             self.phase = "paused"
#             self.rebuild_layout()
#         elif self.phase == "paused":
#             self.phase = self.previous_phase
#             self.rebuild_layout()

#     def _select_mission(self, key: str) -> None:
#         self.selected_mission = key
#         self.rebuild_layout()

#     def rebuild_layout(self) -> None:
#         pid = (
#             int(self.app.current_player["player_id"])
#             if self.app.current_player
#             else -1
#         )
#         best_score = self.app.db.get_best_score(pid, "Dual-Task") if pid > 0 else 0

#         # Select Screen
#         self.sel_title = Label(
#             pygame.Rect(64, 36, 720, 44),
#             "Dual-Task Missions — Divided Attention",
#             role="title",
#             bold=True,
#         )
#         self.sel_sub = Label(
#             pygame.Rect(64, 86, 860, 26),
#             f"Best Dual-Task Score: {best_score:,} pts  •  Pair a primary cognitive game with a live side-panel monitor",
#             role="sm",
#             color_key="warning",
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
#         self.mission_cards: List[Card] = []
#         self.mission_labels: List[Label] = []
#         self.mission_buttons = []

#         for idx, m_key in enumerate(
#             [MISSION_MEMORY_SYMBOL, MISSION_FOCUS_COUNT, MISSION_SEQUENCE_SIGNAL]
#         ):
#             meta = MISSION_META[m_key]
#             fx = 64 + idx * (col_w + 16)
#             is_sel = self.selected_mission == m_key
#             self.mission_cards.append(
#                 Card(
#                     pygame.Rect(fx, 144, col_w, 380),
#                     accent_key=meta["accent"],
#                     elevated=is_sel,
#                 )
#             )
#             self.mission_labels.append(
#                 Label(
#                     pygame.Rect(fx + 22, 168, col_w - 44, 32),
#                     meta["title"],
#                     role="lg",
#                     bold=True,
#                     color_key=meta["accent"],
#                 )
#             )
#             self.mission_labels.append(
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
#                 "Selected Mission" if is_sel else "Choose Mission",
#                 on_click=lambda k=m_key: self._select_mission(k),
#                 variant="primary" if is_sel else "secondary",
#                 sound=self.app.sound,
#                 icon_shape=meta["shape"],
#                 role="sm",
#             )
#             self.mission_buttons.append(btn)

#         self.continue_btn = Button(
#             pygame.Rect((WINDOW_WIDTH - 300) // 2, 566, 300, 52),
#             "Review Mission Briefing",
#             on_click=self._open_instruction_screen,
#             variant="success",
#             sound=self.app.sound,
#             icon_shape="diamond",
#         )

#         # Instruction Screen Button
#         self.inst_start_btn = Button(
#             pygame.Rect((WINDOW_WIDTH - 260) // 2, 514, 260, 50),
#             "Launch Dual-Task",
#             on_click=self._start_session,
#             variant="success",
#             sound=self.app.sound,
#             icon_shape="diamond",
#         )

#         # HUD
#         self.hud_bar = Card(pygame.Rect(36, 16, WINDOW_WIDTH - 72, 74), accent_key="warning")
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
#             pygame.Rect(56, 148, WINDOW_WIDTH - 112, 14),
#             value=1.0,
#             color_key="warning",
#         )

#         # Sequence A-D buttons (for Sequence + Signal)
#         self.option_buttons = []
#         opts = self.seq_options or ["1", "2", "3", "4"]
#         shapes = ["diamond", "circle", "square", "triangle"]
#         opt_w = 360
#         opt_h = 54
#         sx = self.arena_rect.centerx - (opt_w * 2 + 18) // 2
#         sy = self.arena_rect.bottom - 144
#         for i in range(4):
#             bx = sx + (i % 2) * (opt_w + 18)
#             by = sy + (i // 2) * (opt_h + 12)
#             btn = Button(
#                 pygame.Rect(bx, by, opt_w, opt_h),
#                 f"{chr(65 + i)}.  {opts[i] if i < len(opts) else ''}",
#                 on_click=lambda idx=i: self._handle_sequence_option(idx),
#                 variant="secondary",
#                 disabled=(self.phase != "active"),
#                 sound=self.app.sound,
#                 icon_shape=shapes[i],
#                 role="md",
#                 align="left",
#             )
#             self.option_buttons.append(btn)

#         # Count query buttons (for Focus + Count)
#         self.count_buttons = []
#         for idx, val in enumerate(self.count_choices or [0, 1, 2, 3]):
#             bx = self.arena_rect.centerx - 220 + idx * 114
#             by = self.arena_rect.centery + 20
#             btn = Button(
#                 pygame.Rect(bx, by, 100, 56),
#                 str(val),
#                 on_click=lambda v=val: self._submit_count_choice(v),
#                 variant="primary",
#                 sound=self.app.sound,
#                 icon_shape="triangle",
#             )
#             self.count_buttons.append(btn)

#         # Pause Buttons
#         px = (WINDOW_WIDTH - 280) // 2
#         self.pause_resume_btn = Button(
#             pygame.Rect(px, 286, 280, 48),
#             "Resume Mission",
#             on_click=self._toggle_pause,
#             variant="primary",
#             sound=self.app.sound,
#             icon_shape="diamond",
#         )
#         self.pause_restart_btn = Button(
#             pygame.Rect(px, 348, 280, 48),
#             "Restart Mission",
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
#             self.set_focus_list([*self.mission_buttons, self.continue_btn, self.sel_back_btn])
#         elif self.phase == "instruction":
#             self.set_focus_list([self.inst_start_btn])
#         elif self.phase == "paused":
#             self.set_focus_list(
#                 [self.pause_resume_btn, self.pause_restart_btn, self.pause_quit_btn]
#             )
#         elif self.phase == "count_query":
#             self.set_focus_list([*self.count_buttons, self.hud_pause_btn, self.hud_exit_btn])
#         else:
#             focus_items = [self.hud_pause_btn, self.hud_exit_btn]
#             if self.selected_mission == MISSION_SEQUENCE_SIGNAL:
#                 focus_items = [*self.option_buttons, *focus_items]
#             self.set_focus_list(focus_items)

#     def handle_event(self, event: pygame.event.Event) -> None:
#         if self.exit_dialog is not None:
#             self.exit_dialog.handle_event(event)
#             return

#         if self.handle_focus_keys(event):
#             return

#         if event.type == pygame.KEYDOWN:
#             if event.key == pygame.K_ESCAPE:
#                 if self.phase == "select":
#                     self.app.change_screen(STATE_DASHBOARD)
#                 elif self.phase == "instruction":
#                     self.phase = "select"
#                     self.rebuild_layout()
#                 else:
#                     self._toggle_pause()
#                 return

#             if self.phase == "active" and event.key == pygame.K_SPACE:
#                 self._handle_space_signal()
#                 return

#             if self.phase == "active" and self.selected_mission == MISSION_SEQUENCE_SIGNAL:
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
#                     self._handle_sequence_option(key_map[event.key])
#                     return

#         if self.phase == "select":
#             for btn in self.mission_buttons:
#                 if btn.handle_event(event):
#                     return
#             self.continue_btn.handle_event(event)
#             self.sel_back_btn.handle_event(event)
#             return

#         if self.phase == "instruction":
#             self.inst_start_btn.handle_event(event)
#             return

#         if self.phase == "paused":
#             self.pause_resume_btn.handle_event(event)
#             self.pause_restart_btn.handle_event(event)
#             self.pause_quit_btn.handle_event(event)
#             return

#         self.hud_pause_btn.handle_event(event)
#         self.hud_exit_btn.handle_event(event)

#         if self.phase == "count_query":
#             for btn in self.count_buttons:
#                 if btn.handle_event(event):
#                     return
#             return

#         if self.phase == "active":
#             if self.selected_mission == MISSION_SEQUENCE_SIGNAL:
#                 for btn in self.option_buttons:
#                     if btn.handle_event(event):
#                         return
#             elif (
#                 event.type == pygame.MOUSEBUTTONDOWN
#                 and event.button == 1
#             ):
#                 if self.selected_mission == MISSION_MEMORY_SYMBOL:
#                     for cell, rect in self.tile_rects.items():
#                         if rect.collidepoint(event.pos):
#                             self._handle_memory_click(cell)
#                             return
#                 elif self.selected_mission == MISSION_FOCUS_COUNT:
#                     self._handle_focus_click(event.pos)

#     def update(self, dt: float) -> None:
#         if self.phase == "active":
#             self.round_elapsed += dt
#             rem = max(0.0, 1.0 - (self.round_elapsed / max(1.0, self.round_duration)))
#             self.timer_bar.set_value(rem)

#             # Secondary stream updates across all 3 missions
#             self._advance_secondary_stream(dt)

#             if self.selected_mission == MISSION_MEMORY_SYMBOL:
#                 if self.sub_stage == "memorize" and self.round_elapsed >= self.memorize_duration:
#                     self.sub_stage = "recall"

#             elif self.selected_mission == MISSION_FOCUS_COUNT:
#                 for obj in self.arena_objects:
#                     if not obj["active"]:
#                         continue
#                     r = obj["radius"]
#                     obj["x"] += obj["vx"] * dt
#                     obj["y"] += obj["vy"] * dt
#                     if obj["x"] - r < self.arena_rect.left + 10:
#                         obj["x"] = self.arena_rect.left + 10 + r
#                         obj["vx"] = abs(obj["vx"])
#                     elif obj["x"] + r > self.arena_rect.right - 10:
#                         obj["x"] = self.arena_rect.right - 10 - r
#                         obj["vx"] = -abs(obj["vx"])
#                     if obj["y"] - r < self.arena_rect.top + 48:
#                         obj["y"] = self.arena_rect.top + 48 + r
#                         obj["vy"] = abs(obj["vy"])
#                     elif obj["y"] + r > self.arena_rect.bottom - 10:
#                         obj["y"] = self.arena_rect.bottom - 10 - r
#                         obj["vy"] = -abs(obj["vy"])

#             if self.round_elapsed >= self.round_duration:
#                 if self.selected_mission == MISSION_FOCUS_COUNT:
#                     self._enter_count_query_or_conclude()
#                 else:
#                     self._record_primary_attempt(False, self.round_duration, "timeout")
#                     self._conclude_round(False, "Round timer expired.")

#         elif self.phase == "feedback":
#             self.feedback_timer -= dt
#             if self.feedback_timer <= 0.0:
#                 self.round_index += 1
#                 if self.round_index >= self.TOTAL_ROUNDS:
#                     self._finish_session()
#                 else:
#                     self._begin_round()

#     def draw(self, surface: pygame.Surface) -> None:
#         if self.phase == "select":
#             self._draw_select(surface)
#         elif self.phase == "instruction":
#             self._draw_instruction(surface)
#         else:
#             self._draw_gameplay(surface)
#             if self.phase == "paused":
#                 self._draw_pause_overlay(surface)

#         if self.exit_dialog is not None:
#             self.exit_dialog.draw(surface, self.app.assets, self.app.settings)

#     def _draw_select(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         self.sel_title.draw(surface, assets, settings)
#         self.sel_sub.draw(surface, assets, settings)
#         self.sel_back_btn.draw(surface, assets, settings)

#         for idx, card in enumerate(self.mission_cards):
#             card.draw(surface, assets, settings)
#             meta = MISSION_META[
#                 [MISSION_MEMORY_SYMBOL, MISSION_FOCUS_COUNT, MISSION_SEQUENCE_SIGNAL][idx]
#             ]
#             draw_shape_badge(
#                 surface,
#                 meta["shape"],
#                 (card.rect.centerx, card.rect.top + 246),
#                 theme[meta["accent"]],
#                 radius=16,
#             )

#         for lbl in self.mission_labels:
#             lbl.draw(surface, assets, settings)
#         for btn in self.mission_buttons:
#             btn.draw(surface, assets, settings)
#         self.continue_btn.draw(surface, assets, settings)

#     def _draw_instruction(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme
#         meta = MISSION_META[self.selected_mission]

#         box = pygame.Rect((WINDOW_WIDTH - 760) // 2, 110, 760, 480)
#         card = Card(box, accent_key=meta["accent"], elevated=True)
#         card.draw(surface, assets, settings)

#         title = Label(
#             pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 36),
#             f"Mission Briefing: {meta['title']}",
#             role="xl",
#             bold=True,
#             color_key=meta["accent"],
#         )
#         body = Label(
#             pygame.Rect(box.left + 32, box.top + 84, box.width - 64, 210),
#             meta["guide"],
#             role="md",
#             color_key="text",
#             wrap=True,
#         )
#         title.draw(surface, assets, settings)
#         body.draw(surface, assets, settings)

#         # Visual badge showing the exact Secondary Target Symbol
#         sig_name, sig_shape, sig_col = (
#             ("Cyan Diamond", "diamond", "cyan")
#             if self.selected_mission == MISSION_MEMORY_SYMBOL
#             else (
#                 ("Amber Triangle", "triangle", "warning")
#                 if self.selected_mission == MISSION_FOCUS_COUNT
#                 else ("Purple Circle", "circle", "purple")
#             )
#         )
#         badge_box = pygame.Rect(box.left + 32, box.top + 318, box.width - 64, 54)
#         panel = assets.get_rounded_panel(
#             badge_box.width, badge_box.height, theme["secondary"], theme[sig_col], border_width=2, radius=10
#         )
#         surface.blit(panel, badge_box.topleft)
#         draw_shape_badge(
#             surface, sig_shape, (badge_box.left + 30, badge_box.centery), theme[sig_col], radius=12
#         )
#         sig_lbl = Label(
#             pygame.Rect(badge_box.left + 54, badge_box.top + 10, badge_box.width - 70, 34),
#             f"Secondary Monitor Target: {sig_name}",
#             role="md",
#             bold=True,
#             color_key=sig_col,
#         )
#         sig_lbl.draw(surface, assets, settings)
#         self.inst_start_btn.draw(surface, assets, settings)

#     def _draw_gameplay(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         meta = MISSION_META[self.selected_mission]

#         # HUD
#         self.hud_bar.draw(surface, assets, settings)
#         m_lbl = Label(
#             pygame.Rect(56, 24, 300, 24),
#             f"DUAL-TASK • {meta['short'].upper()}",
#             role="xs",
#             bold=True,
#             color_key="warning",
#         )
#         rnd_lbl = Label(
#             pygame.Rect(56, 50, 260, 28),
#             f"Round {min(self.round_index + 1, self.TOTAL_ROUNDS)} / {self.TOTAL_ROUNDS}",
#             role="md",
#             bold=True,
#         )
#         sa_lbl = Label(
#             pygame.Rect(330, 34, 280, 32),
#             f"Task A: {self.score_a:,} pts",
#             role="md",
#             bold=True,
#             mono=True,
#             color_key="cyan",
#         )
#         sb_lbl = Label(
#             pygame.Rect(620, 34, 280, 32),
#             f"Task B: {self.score_b:,} pts",
#             role="md",
#             bold=True,
#             mono=True,
#             color_key="purple",
#         )
#         m_lbl.draw(surface, assets, settings)
#         rnd_lbl.draw(surface, assets, settings)
#         sa_lbl.draw(surface, assets, settings)
#         sb_lbl.draw(surface, assets, settings)

#         self.hud_pause_btn.draw(surface, assets, settings)
#         self.hud_exit_btn.draw(surface, assets, settings)
#         self.timer_bar.draw(surface, assets, settings)

#         # Left Primary Task Container
#         p_card = Card(self.arena_rect, accent_key=meta["accent"])
#         p_card.draw(surface, assets, settings)

#         if self.phase == "count_query":
#             q_lbl = Label(
#                 pygame.Rect(self.arena_rect.left + 24, self.arena_rect.top + 80, self.arena_rect.width - 48, 36),
#                 f"How many {self.target_signal[0]}s flashed in the side panel?",
#                 role="lg",
#                 bold=True,
#                 color_key="warning",
#                 align="center",
#             )
#             q_lbl.draw(surface, assets, settings)
#             for btn in self.count_buttons:
#                 btn.draw(surface, assets, settings)
#         elif self.selected_mission == MISSION_MEMORY_SYMBOL:
#             self._draw_primary_memory(surface)
#         elif self.selected_mission == MISSION_FOCUS_COUNT:
#             self._draw_primary_focus(surface)
#         else:
#             self._draw_primary_sequence(surface)

#         # Right Secondary Task Panel
#         self._draw_secondary_panel(surface)

#         if self.phase == "feedback":
#             fb_rect = pygame.Rect(180, 594, WINDOW_WIDTH - 360, 64)
#             fb_card = Card(fb_rect, accent_key=self.feedback_color, elevated=True)
#             fb_card.draw(surface, assets, settings)
#             fb_lbl = Label(
#                 pygame.Rect(fb_rect.left + 20, fb_rect.top + 14, fb_rect.width - 40, 36),
#                 self.feedback_line,
#                 role="md",
#                 bold=True,
#                 color_key=self.feedback_color,
#                 align="center",
#             )
#             fb_lbl.draw(surface, assets, settings)

#     def _draw_primary_memory(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         hdr = (
#             "MEMORIZE CYAN DIAMONDS..."
#             if self.sub_stage == "memorize"
#             else "SELECT ALL TARGET TILES"
#         )
#         lbl = Label(
#             pygame.Rect(self.arena_rect.left + 20, self.arena_rect.top + 16, self.arena_rect.width - 40, 28),
#             hdr,
#             role="md",
#             bold=True,
#             color_key="cyan",
#             align="center",
#         )
#         lbl.draw(surface, assets, settings)

#         for cell, rect in self.tile_rects.items():
#             fill = theme["card_hover"]
#             border = theme["border"]
#             shape = None
#             if self.sub_stage == "memorize" and cell in self.target_cells:
#                 fill = theme["blue"]
#                 border = theme["cyan"]
#                 shape = "diamond"
#             elif self.sub_stage == "recall" and cell in self.selected_cells:
#                 fill = theme["success"]
#                 border = theme["text"]
#                 shape = "diamond"
#             panel = assets.get_rounded_panel(
#                 rect.width, rect.height, fill, border, border_width=2, radius=10
#             )
#             surface.blit(panel, rect.topleft)
#             if shape:
#                 draw_shape_badge(surface, shape, rect.center, theme["text"], radius=14)

#     def _draw_primary_focus(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         lbl = Label(
#             pygame.Rect(self.arena_rect.left + 20, self.arena_rect.top + 14, self.arena_rect.width - 40, 28),
#             "CLICK ALL CYAN DIAMONDS IN ARENA",
#             role="md",
#             bold=True,
#             color_key="cyan",
#             align="center",
#         )
#         lbl.draw(surface, assets, settings)

#         for obj in self.arena_objects:
#             if not obj["active"]:
#                 continue
#             cx, cy, r = int(obj["x"]), int(obj["y"]), int(obj["radius"])
#             col = theme[obj["color_key"]]
#             pygame.draw.circle(surface, theme["secondary"], (cx, cy), r)
#             pygame.draw.circle(surface, col, (cx, cy), r, width=2)
#             draw_shape_badge(surface, obj["shape"], (cx, cy), col, radius=11)

#     def _draw_primary_sequence(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme

#         lbl = Label(
#             pygame.Rect(self.arena_rect.left + 20, self.arena_rect.top + 20, self.arena_rect.width - 40, 28),
#             "COMPLETE THE NUMBER SEQUENCE:",
#             role="md",
#             bold=True,
#             color_key="purple",
#             align="center",
#         )
#         lbl.draw(surface, assets, settings)

#         box_w, box_h, gap = 104, 78, 16
#         total_w = len(self.seq_items) * box_w + (len(self.seq_items) - 1) * gap
#         sx = self.arena_rect.centerx - total_w // 2
#         sy = self.arena_rect.top + 88
#         font = assets.get_font("xl", bold=True, mono=True)
#         for idx, val in enumerate(self.seq_items):
#             bx = sx + idx * (box_w + gap)
#             is_q = val == "?"
#             panel = assets.get_rounded_panel(
#                 box_w,
#                 box_h,
#                 theme["card_hover"] if is_q else theme["secondary"],
#                 theme["cyan"] if is_q else theme["border"],
#                 border_width=2,
#                 radius=10,
#             )
#             surface.blit(panel, (bx, sy))
#             txt = font.render(val, True, theme["cyan"] if is_q else theme["text"])
#             surface.blit(txt, txt.get_rect(center=(bx + box_w // 2, sy + box_h // 2)))

#         for btn in self.option_buttons:
#             btn.draw(surface, assets, settings)

#     def _draw_secondary_panel(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         theme = settings.theme
#         sig_name, sig_shape, sig_col = self.target_signal

#         s_card = Card(self.panel_rect, accent_key=sig_col, elevated=True)
#         s_card.draw(surface, assets, settings)

#         hdr = Label(
#             pygame.Rect(self.panel_rect.left + 16, self.panel_rect.top + 18, self.panel_rect.width - 32, 26),
#             "SECONDARY MONITOR",
#             role="xs",
#             bold=True,
#             color_key=sig_col,
#             align="center",
#         )
#         rule_txt = (
#             f"Count: {sig_name}s"
#             if self.selected_mission == MISSION_FOCUS_COUNT
#             else f"Press SPACE on:\n{sig_name}"
#         )
#         rule_lbl = Label(
#             pygame.Rect(self.panel_rect.left + 16, self.panel_rect.top + 52, self.panel_rect.width - 32, 54),
#             rule_txt,
#             role="sm",
#             bold=True,
#             color_key="text",
#             align="center",
#             wrap=True,
#         )
#         hdr.draw(surface, assets, settings)
#         rule_lbl.draw(surface, assets, settings)

#         # Live Display Box
#         disp_rect = pygame.Rect(
#             self.panel_rect.centerx - 86, self.panel_rect.centery - 54, 172, 172
#         )
#         d_panel = assets.get_rounded_panel(
#             disp_rect.width, disp_rect.height, theme["secondary"], theme["border"], border_width=2, radius=14
#         )
#         surface.blit(d_panel, disp_rect.topleft)

#         if self.current_token is not None:
#             t_name, t_shape, t_col = self.current_token
#             draw_shape_badge(
#                 surface, t_shape, (disp_rect.centerx, disp_rect.centery - 12), theme[t_col], radius=34
#             )
#             sub = Label(
#                 pygame.Rect(disp_rect.left + 8, disp_rect.bottom - 34, disp_rect.width - 16, 24),
#                 t_name,
#                 role="xs",
#                 bold=True,
#                 color_key=t_col,
#                 align="center",
#             )
#             sub.draw(surface, assets, settings)

#         status_text = (
#             "Keep silent count..."
#             if self.selected_mission == MISSION_FOCUS_COUNT
#             else self.last_b_status
#         )
#         st_lbl = Label(
#             pygame.Rect(self.panel_rect.left + 16, self.panel_rect.bottom - 62, self.panel_rect.width - 32, 32),
#             status_text,
#             role="sm",
#             bold=True,
#             color_key=self.last_b_color,
#             align="center",
#         )
#         st_lbl.draw(surface, assets, settings)

#     def _draw_pause_overlay(self, surface: pygame.Surface) -> None:
#         assets = self.app.assets
#         settings = self.app.settings
#         box = pygame.Rect((WINDOW_WIDTH - 420) // 2, 200, 420, 300)
#         card = Card(box, accent_key="warning", elevated=True)
#         card.draw(surface, assets, settings)

#         title = Label(
#             pygame.Rect(box.left + 24, box.top + 24, box.width - 48, 36),
#             "Mission Paused",
#             role="xl",
#             bold=True,
#             color_key="warning",
#             align="center",
#         )
#         title.draw(surface, assets, settings)
#         self.pause_resume_btn.draw(surface, assets, settings)
#         self.pause_restart_btn.draw(surface, assets, settings)
#         self.pause_quit_btn.draw(surface, assets, settings)
"""Optional Dual-Task missions pairing Memory Matrix, Focus Rush, and Logic Lab with a lightweight secondary task."""

from datetime import datetime, timezone
import random
from typing import Any, Dict, List, Optional, Tuple
import pygame

from core.constants import (
    STATE_DASHBOARD,
    STATE_RESULTS,
    WINDOW_WIDTH,
)
from ui.components import (
    Button,
    Card,
    ConfirmDialog,
    Label,
    ProgressBar,
    draw_shape_badge,
)
from ui.screens import BaseScreen
from utils.scoring import compute_session_summary, compute_trial_points


MISSION_MEMORY_SYMBOL = "memory_symbol"
MISSION_FOCUS_COUNT = "focus_count"
MISSION_SEQUENCE_SIGNAL = "sequence_signal"

MISSION_META: Dict[str, Dict[str, Any]] = {
    MISSION_MEMORY_SYMBOL: {
        "title": "Memory + Symbol",
        "short": "Mem + Symbol",
        "primary_name": "Memory Grid",
        "secondary_name": "Symbol Monitor",
        "accent": "cyan",
        "shape": "diamond",
        "desc": "Recall grid tiles while pressing SPACE when a Cyan Diamond appears in the side panel.",
        "guide": [
            "1. Primary (Left): Memorize highlighted Cyan Diamonds and click them once hidden.",
            "2. Secondary (Right): Watch the flashing token and press SPACE on a Cyan Diamond.",
            "3. Both tasks are scored separately and combined in your final summary.",
        ],
    },
    MISSION_FOCUS_COUNT: {
        "title": "Focus + Count",
        "short": "Focus + Count",
        "primary_name": "Target Scan",
        "secondary_name": "Symbol Counter",
        "accent": "blue",
        "shape": "triangle",
        "desc": "Click matching targets in the arena while counting Amber Triangles in the side panel.",
        "guide": [
            "1. Primary (Left): Click every target matching the active rule banner.",
            "2. Secondary (Right): Silently count every Amber Triangle flashing in the side panel.",
            "3. At wave end, pick your count (click or keys 1–4) to score the secondary task.",
        ],
    },
    MISSION_SEQUENCE_SIGNAL: {
        "title": "Sequence + Signal",
        "short": "Seq + Signal",
        "primary_name": "Number Sequence",
        "secondary_name": "Signal Catch",
        "accent": "purple",
        "shape": "circle",
        "desc": "Solve sequences while pressing SPACE whenever the Purple Circle signal flashes.",
        "guide": [
            "1. Primary (Left): Deduce the next sequence number and choose A–D (or keys 1–4).",
            "2. Secondary (Right): Watch the side beacon and press SPACE on a Purple Circle.",
            "3. Stay paced — extra SPACE presses on other symbols count as false alarms.",
        ],
    },
}

SECONDARY_STREAM_POOL: List[Tuple[str, str, str]] = [
    ("Cyan Diamond", "diamond", "cyan"),
    ("Amber Triangle", "triangle", "warning"),
    ("Purple Circle", "circle", "purple"),
    ("Green Square", "square", "success"),
]


class DualTaskScreen(BaseScreen):
    """Dual-Task mission coordinator reusing existing Memory, Focus, and Logic mechanics."""

    TOTAL_ROUNDS = 4

    def __init__(self, app) -> None:
        super().__init__(app)
        self.selected_mission: str = MISSION_MEMORY_SYMBOL
        self.phase: str = "select"  # select | instruction | active | count_query | feedback | paused
        self.previous_phase: str = "active"

        self.round_index: int = 0
        self.score_a: int = 0
        self.score_b: int = 0
        self.streak_a: int = 0
        self.streak_b: int = 0
        self.best_streak: int = 0
        self.attempts_a: List[Dict[str, Any]] = []
        self.attempts_b: List[Dict[str, Any]] = []
        self.session_started_at: str = ""

        self.round_elapsed: float = 0.0
        self.round_duration: float = 12.0
        self.sub_stage: str = "memorize"
        self.memorize_duration: float = 2.6

        self.grid_size: int = 3
        self.target_cells: List[Tuple[int, int]] = []
        self.selected_cells: List[Tuple[int, int]] = []
        self.tile_rects: Dict[Tuple[int, int], pygame.Rect] = {}

        self.arena_rect = pygame.Rect(56, 176, 820, 488)
        self.arena_objects: List[Dict[str, Any]] = []
        self.focus_rule: Tuple[str, str, str] = ("Cyan Diamonds", "diamond", "cyan")

        self.seq_items: List[str] = []
        self.seq_options: List[str] = []
        self.seq_correct_idx: int = 0
        self.seq_explanation: str = ""
        self.option_buttons: List[Button] = []

        self.panel_rect = pygame.Rect(904, 176, 320, 488)
        self.target_signal: Tuple[str, str, str] = SECONDARY_STREAM_POOL[0]
        self.current_token: Optional[Tuple[str, str, str]] = None
        self.token_timer: float = 0.0
        self.token_interval: float = 1.65
        self.token_is_target: bool = False
        self.token_responded: bool = False
        self.token_spawned_at: float = 0.0
        self.target_flash_count: int = 0
        self.last_b_status: str = "Watch panel..."
        self.last_b_color: str = "text_sec"

        self.count_choices: List[int] = []
        self.count_buttons: List[Button] = []

        self.feedback_timer: float = 0.0
        self.feedback_line: str = ""
        self.feedback_color: str = "success"
        self.exit_dialog: Optional[ConfirmDialog] = None
        self.mission_buttons: List[Button] = []
        self.rebuild_layout()

    def set_initial_mission(self, mission_key: str) -> None:
        if mission_key in MISSION_META:
            self.selected_mission = mission_key

    def on_enter(self) -> None:
        self.exit_dialog = None
        if getattr(self, "_auto_start_pending", False):
            self._auto_start_pending = False
            self._open_instruction_screen()
            return
        self.phase = "select"
        self.rebuild_layout()

    def configure_launch(
        self,
        mission_key: Optional[str] = None,
        auto_start: bool = False,
    ) -> None:
        if mission_key and mission_key in MISSION_META:
            self.selected_mission = mission_key
        self._auto_start_pending = auto_start

    def _open_instruction_screen(self) -> None:
        self.phase = "instruction"
        self.rebuild_layout()

    def _start_session(self) -> None:
        self.round_index = 0
        self.score_a = 0
        self.score_b = 0
        self.streak_a = 0
        self.streak_b = 0
        self.best_streak = 0
        self.attempts_a = []
        self.attempts_b = []
        self.session_started_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        self._begin_round()

    def _begin_round(self) -> None:
        self.round_elapsed = 0.0
        self.target_flash_count = 0
        self.current_token = None
        self.token_timer = 0.45
        self.token_is_target = False
        self.token_responded = False
        self.last_b_status = "Watch side panel..."
        self.last_b_color = "text_sec"

        self.token_interval = max(1.25, 1.75 - self.round_index * 0.12)

        if self.selected_mission == MISSION_MEMORY_SYMBOL:
            self.target_signal = ("Cyan Diamond", "diamond", "cyan")
            self.grid_size = 3 if self.round_index < 2 else 4
            num_targets = 3 if self.round_index < 2 else 4
            self.memorize_duration = 2.6
            self.round_duration = 13.0
            self.sub_stage = "memorize"
            all_cells = [
                (r, c) for r in range(self.grid_size) for c in range(self.grid_size)
            ]
            random.shuffle(all_cells)
            self.target_cells = all_cells[:num_targets]
            self.selected_cells = []
            self._compute_memory_rects()

        elif self.selected_mission == MISSION_FOCUS_COUNT:
            self.target_signal = ("Amber Triangle", "triangle", "warning")
            self.focus_rule = ("Cyan Diamonds", "diamond", "cyan")
            self.round_duration = 11.5
            self._spawn_focus_arena()

        else:
            self.target_signal = ("Purple Circle", "circle", "purple")
            self.round_duration = 16.0
            self._build_easy_sequence()

        self.phase = "active"
        self.rebuild_layout()

    def _compute_memory_rects(self) -> None:
        self.tile_rects.clear()
        area = 380
        gap = 10
        tile_sz = (area - gap * (self.grid_size - 1)) // self.grid_size
        total_w = tile_sz * self.grid_size + gap * (self.grid_size - 1)
        sx = self.arena_rect.centerx - total_w // 2
        sy = self.arena_rect.centery - total_w // 2 + 10
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                self.tile_rects[(r, c)] = pygame.Rect(
                    sx + c * (tile_sz + gap), sy + r * (tile_sz + gap), tile_sz, tile_sz
                )

    def _spawn_focus_arena(self) -> None:
        self.arena_objects.clear()
        total = min(16, 10 + self.round_index * 2)
        targets = 4 + (self.round_index // 2)
        specs: List[Tuple[str, str]] = [("diamond", "cyan") for _ in range(targets)]
        distractors = [("circle", "purple"), ("square", "success"), ("triangle", "warning")]
        while len(specs) < total:
            specs.append(random.choice(distractors))
        random.shuffle(specs)

        radius = 24
        margin = radius + 14
        speed = 22.0 if self.app.settings.get("animations", True) else 0.0
        for shape, color_key in specs:
            px = random.uniform(self.arena_rect.left + margin, self.arena_rect.right - margin)
            py = random.uniform(self.arena_rect.top + 48, self.arena_rect.bottom - margin)
            for _ in range(30):
                cx = random.uniform(self.arena_rect.left + margin, self.arena_rect.right - margin)
                cy = random.uniform(self.arena_rect.top + 48, self.arena_rect.bottom - margin)
                if all(
                    (cx - o["x"]) ** 2 + (cy - o["y"]) ** 2 >= (radius * 2.3) ** 2
                    for o in self.arena_objects
                ):
                    px, py = cx, cy
                    break
            self.arena_objects.append(
                {
                    "x": px,
                    "y": py,
                    "vx": random.choice([-1, 1]) * speed,
                    "vy": random.choice([-1, 1]) * speed,
                    "radius": radius,
                    "shape": shape,
                    "color_key": color_key,
                    "spawn_time": 0.0,
                    "active": True,
                }
            )

    def _build_easy_sequence(self) -> None:
        start = random.randint(2, 16)
        step = random.randint(2, 6) + self.round_index
        seq = [start + i * step for i in range(5)]
        ans = seq[-1]
        self.seq_items = [str(x) for x in seq[:-1]] + ["?"]
        distractors = {ans + step, ans - step, ans + 2, ans - 1}
        distractors.discard(ans)
        vals = [ans] + list(distractors)[:3]
        random.shuffle(vals)
        self.seq_options = [str(v) for v in vals]
        self.seq_correct_idx = vals.index(ans)
        self.seq_explanation = f"Step rule: +{step} each term ({seq[-2]} + {step} = {ans})."

    # ------------------------------------------------------------------
    # Secondary Task B Stream & Input
    # ------------------------------------------------------------------

    def _advance_secondary_stream(self, dt: float) -> None:
        self.token_timer -= dt
        if self.token_timer <= 0.0:
            if (
                self.current_token is not None
                and self.token_is_target
                and not self.token_responded
                and self.selected_mission in (MISSION_MEMORY_SYMBOL, MISSION_SEQUENCE_SIGNAL)
            ):
                self.streak_b = 0
                self.attempts_b.append(
                    {
                        "challenge_type": f"dual_task:{self.selected_mission}:secondary",
                        "interaction_type": "signal_miss",
                        "correct": 0,
                        "response_time": round(self.token_interval, 2),
                        "error_category": "secondary_miss",
                    }
                )
                self.last_b_status = "Missed signal!"
                self.last_b_color = "warning"

            if random.random() < 0.42:
                tok = self.target_signal
            else:
                others = [t for t in SECONDARY_STREAM_POOL if t != self.target_signal]
                tok = random.choice(others)

            self.current_token = tok
            self.token_is_target = tok == self.target_signal
            self.token_responded = False
            self.token_spawned_at = self.round_elapsed
            self.token_timer = self.token_interval
            if self.token_is_target:
                self.target_flash_count += 1

    def _handle_space_signal(self) -> None:
        if self.phase != "active":
            return
        if self.selected_mission not in (MISSION_MEMORY_SYMBOL, MISSION_SEQUENCE_SIGNAL):
            return
        if self.current_token is None or self.token_responded:
            return

        self.token_responded = True
        rt = round(max(0.12, self.round_elapsed - self.token_spawned_at), 2)
        if self.token_is_target:
            self.streak_b += 1
            self.best_streak = max(self.best_streak, self.streak_a, self.streak_b)
            pts = compute_trial_points(True, rt, self.streak_b, target_time=1.8)
            self.score_b += pts["total"]
            self.attempts_b.append(
                {
                    "challenge_type": f"dual_task:{self.selected_mission}:secondary",
                    "interaction_type": "signal_catch",
                    "correct": 1,
                    "response_time": rt,
                    "error_category": "none",
                }
            )
            self.last_b_status = f"Signal Caught! +{pts['total']}"
            self.last_b_color = "success"
            self.app.sound.play("correct")
        else:
            self.streak_b = 0
            self.attempts_b.append(
                {
                    "challenge_type": f"dual_task:{self.selected_mission}:secondary",
                    "interaction_type": "signal_false_alarm",
                    "correct": 0,
                    "response_time": rt,
                    "error_category": "false_alarm",
                }
            )
            self.last_b_status = "Wrong symbol! (False alarm)"
            self.last_b_color = "error"
            self.app.sound.play("wrong")

    # ------------------------------------------------------------------
    # Primary Task A Evaluation
    # ------------------------------------------------------------------

    def _record_primary_attempt(
        self, correct: bool, rt: float, error_category: str = "none"
    ) -> None:
        self.attempts_a.append(
            {
                "challenge_type": f"dual_task:{self.selected_mission}:primary",
                "interaction_type": self.selected_mission,
                "correct": 1 if correct else 0,
                "response_time": round(max(0.15, rt), 2),
                "error_category": error_category,
            }
        )
        if correct:
            self.streak_a += 1
            self.best_streak = max(self.best_streak, self.streak_a, self.streak_b)
            pts = compute_trial_points(True, rt, self.streak_a, target_time=6.5)
            self.score_a += pts["total"]
        else:
            self.streak_a = 0

    def _handle_memory_click(self, cell: Tuple[int, int]) -> None:
        if self.sub_stage != "recall" or cell in self.selected_cells:
            return
        self.selected_cells.append(cell)
        rt = max(0.2, self.round_elapsed - self.memorize_duration)
        if cell not in self.target_cells:
            self._record_primary_attempt(False, rt, "position_error")
            self.app.sound.play("wrong")
            self._conclude_round(False, "Grid tile missed — watch target positions carefully.")
            return
        self.app.sound.play("click")
        if len(self.selected_cells) == len(self.target_cells):
            self._record_primary_attempt(True, rt, "none")
            self.app.sound.play("correct")
            self._conclude_round(True, "Grid Pattern Recalled!")

    def _handle_focus_click(self, pos: Tuple[int, int]) -> None:
        clicked = None
        for obj in reversed(self.arena_objects):
            if not obj["active"]:
                continue
            dx = pos[0] - obj["x"]
            dy = pos[1] - obj["y"]
            if dx * dx + dy * dy <= (obj["radius"] + 5) ** 2:
                clicked = obj
                break
        if clicked is None:
            return

        rt = max(0.15, self.round_elapsed)
        if clicked["shape"] == "diamond" and clicked["color_key"] == "cyan":
            clicked["active"] = False
            self._record_primary_attempt(True, min(rt, 3.5), "none")
            self.app.sound.play("correct")
            rem = sum(
                1
                for o in self.arena_objects
                if o["active"] and o["shape"] == "diamond" and o["color_key"] == "cyan"
            )
            if rem == 0:
                self._enter_count_query_or_conclude()
        else:
            self._record_primary_attempt(False, rt, "distractor_click")
            self.app.sound.play("wrong")

    def _handle_sequence_option(self, idx: int) -> None:
        if self.phase != "active":
            return
        ok = idx == self.seq_correct_idx
        self._record_primary_attempt(
            ok, self.round_elapsed, "none" if ok else "sequence_rule_error"
        )
        if ok:
            self.app.sound.play("correct")
            self._conclude_round(True, f"Sequence Solved! {self.seq_explanation}")
        else:
            self.app.sound.play("wrong")
            self._conclude_round(False, f"Incorrect sequence choice. {self.seq_explanation}")

    def _enter_count_query_or_conclude(self) -> None:
        if self.selected_mission == MISSION_FOCUS_COUNT:
            actual = self.target_flash_count
            cands = {actual, max(0, actual - 1), actual + 1, actual + 2}
            while len(cands) < 4:
                cands.add(len(cands) + actual)
            self.count_choices = sorted(list(cands))[:4]
            self.phase = "count_query"
            self.rebuild_layout()
        else:
            self._conclude_round(True, "Wave Complete!")

    def _submit_count_choice(self, chosen: int) -> None:
        actual = self.target_flash_count
        ok = chosen == actual
        self.attempts_b.append(
            {
                "challenge_type": f"dual_task:{self.selected_mission}:secondary",
                "interaction_type": "running_count",
                "correct": 1 if ok else 0,
                "response_time": 1.5,
                "error_category": "none" if ok else "count_error",
            }
        )
        if ok:
            self.streak_b += 1
            self.best_streak = max(self.best_streak, self.streak_a, self.streak_b)
            pts = compute_trial_points(True, 1.5, self.streak_b, target_time=3.0)
            self.score_b += pts["total"]
            self.app.sound.play("correct")
            self._conclude_round(True, f"Exact Count ({actual} Amber Triangles)! +{pts['total']} pts")
        else:
            self.streak_b = 0
            self.app.sound.play("wrong")
            self._conclude_round(
                False, f"Counted {chosen}, actual flashes: {actual} Amber Triangles."
            )

    def _conclude_round(self, success: bool, message: str) -> None:
        self.feedback_line = message
        self.feedback_color = "success" if success else "warning"
        self.phase = "feedback"
        self.feedback_timer = 1.45 if self.app.settings.get("animations", True) else 0.7
        self.rebuild_layout()

    def _finish_session(self) -> None:
        combined_attempts = self.attempts_a + self.attempts_b
        sum_a = compute_session_summary(self.attempts_a, completed=True, target_time=6.0)
        sum_b = compute_session_summary(self.attempts_b, completed=True, target_time=2.5)
        total_sum = compute_session_summary(combined_attempts, completed=True, target_time=4.5)

        total_score = self.score_a + self.score_b
        total_sum["final_score"] = total_score
        total_sum["dual_task_breakdown"] = {
            "task_a_name": MISSION_META[self.selected_mission]["primary_name"],
            "task_a_score": self.score_a,
            "task_a_accuracy": sum_a["accuracy"],
            "task_a_rt": sum_a["average_response_time"],
            "task_b_name": MISSION_META[self.selected_mission]["secondary_name"],
            "task_b_score": self.score_b,
            "task_b_accuracy": sum_b["accuracy"],
            "task_b_rt": sum_b["average_response_time"],
        }

        self.app.sound.play("complete")

        dc = getattr(self.app, "active_daily_challenge", None)
        mode_label = MISSION_META[self.selected_mission]["title"]
        if dc is not None and dc.get("format_key") == self.selected_mission:
            mode_label = f"{mode_label} [DAILY:{dc['id']}]"

        mission_title = f"Dual-Task: {mode_label}"
        prev_session = None

        if self.app.current_player is not None:
            pid = int(self.app.current_player["player_id"])
            prev_session = self.app.db.get_previous_session(pid, "Dual-Task")
            session_id = self.app.db.save_session(
                player_id=pid,
                game_type="Dual-Task",
                game_mode=mode_label,
                score=total_score,
                accuracy=total_sum["accuracy"],
                average_response_time=total_sum["average_response_time"],
                started_at=self.session_started_at,
            )
            if session_id is not None:
                self.app.db.save_attempts_batch(session_id, combined_attempts)
            updated_player = self.app.db.add_player_xp(pid, total_sum["xp_earned"] + 60)
            if updated_player:
                self.app.current_player = updated_player

            self.app.process_post_session_progression(
                player_id=pid,
                game_type="Dual-Task",
                format_key=self.selected_mission,
                best_streak=max(self.best_streak, total_sum.get("best_streak", 0)),
            )

        self.app.last_results = {
            "game_type": "Dual-Task",
            "game_state": "dual_task",
            "format_key": self.selected_mission,
            "format_title": mission_title,
            "summary": total_sum,
            "previous_session": prev_session,
            "attempts": combined_attempts,
        }
        self.app.change_screen(STATE_RESULTS)

    # ------------------------------------------------------------------
    # Navigation, Layout, Events & Rendering
    # ------------------------------------------------------------------

    def _request_exit(self) -> None:
        if self.phase == "select":
            self.app.change_screen(STATE_DASHBOARD)
            return
        self.exit_dialog = ConfirmDialog(
            title="Exit Dual-Task Mission?",
            message="Your current mission progress will not be saved if you exit now.",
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
        if self.phase in ("active", "count_query", "feedback"):
            self.previous_phase = self.phase
            self.phase = "paused"
            self.rebuild_layout()
        elif self.phase == "paused":
            self.phase = self.previous_phase
            self.rebuild_layout()

    def _select_mission(self, key: str) -> None:
        self.selected_mission = key
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        pid = (
            int(self.app.current_player["player_id"])
            if self.app.current_player
            else -1
        )
        best_score = self.app.db.get_best_score(pid, "Dual-Task") if pid > 0 else 0

        self.sel_title = Label(
            pygame.Rect(64, 30, 560, 40),
            "Dual-Task Missions",
            role="xl",
            bold=True,
        )
        self.sel_sub = Label(
            pygame.Rect(64, 72, 780, 24),
            f"Best Score: {best_score:,} pts   •   Divided attention with live side-panel monitor",
            role="sm",
            color_key="warning",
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
        self.mission_cards: List[Card] = []
        self.mission_labels: List[Label] = []
        self.mission_buttons = []

        for idx, m_key in enumerate(
            [MISSION_MEMORY_SYMBOL, MISSION_FOCUS_COUNT, MISSION_SEQUENCE_SIGNAL]
        ):
            meta = MISSION_META[m_key]
            fx = 64 + idx * (col_w + 16)
            is_sel = self.selected_mission == m_key
            self.mission_cards.append(
                Card(
                    pygame.Rect(fx, card_y, col_w, card_h),
                    accent_key=meta["accent"],
                    elevated=is_sel,
                )
            )
            self.mission_labels.append(
                Label(
                    pygame.Rect(fx + 22, card_y + 22, col_w - 44, 30),
                    meta["title"],
                    role="lg",
                    bold=True,
                    color_key=meta["accent"],
                )
            )
            self.mission_labels.append(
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
                "Selected" if is_sel else "Select Mission",
                on_click=lambda k=m_key: self._select_mission(k),
                variant="primary" if is_sel else "secondary",
                sound=self.app.sound,
                icon_shape=meta["shape"],
                role="sm",
            )
            self.mission_buttons.append(btn)

        self.continue_btn = Button(
            pygame.Rect((WINDOW_WIDTH - 260) // 2, 502, 260, 48),
            "Start Mission",
            on_click=self._open_instruction_screen,
            variant="success",
            sound=self.app.sound,
            icon_shape="diamond",
            role="md",
        )

        self.inst_start_btn = Button(
            pygame.Rect((WINDOW_WIDTH - 240) // 2, 504, 240, 48),
            "Launch Dual-Task",
            on_click=self._start_session,
            variant="success",
            sound=self.app.sound,
            icon_shape="diamond",
        )

        self.hud_bar = Card(pygame.Rect(36, 16, WINDOW_WIDTH - 72, 74), accent_key="warning")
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
            pygame.Rect(56, 148, WINDOW_WIDTH - 112, 14),
            value=1.0,
            color_key="warning",
        )

        self.option_buttons = []
        opts = self.seq_options or ["1", "2", "3", "4"]
        shapes = ["diamond", "circle", "square", "triangle"]
        opt_w = 360
        opt_h = 54
        sx = self.arena_rect.centerx - (opt_w * 2 + 18) // 2
        sy = self.arena_rect.bottom - 144
        for i in range(4):
            bx = sx + (i % 2) * (opt_w + 18)
            by = sy + (i // 2) * (opt_h + 12)
            btn = Button(
                pygame.Rect(bx, by, opt_w, opt_h),
                f"{chr(65 + i)}.  {opts[i] if i < len(opts) else ''}",
                on_click=lambda idx=i: self._handle_sequence_option(idx),
                variant="secondary",
                disabled=(self.phase != "active"),
                sound=self.app.sound,
                icon_shape=shapes[i],
                role="md",
                align="left",
            )
            self.option_buttons.append(btn)

        self.count_buttons = []
        for idx, val in enumerate(self.count_choices or [0, 1, 2, 3]):
            bx = self.arena_rect.centerx - 220 + idx * 114
            by = self.arena_rect.centery + 20
            btn = Button(
                pygame.Rect(bx, by, 100, 56),
                str(val),
                on_click=lambda v=val: self._submit_count_choice(v),
                variant="primary",
                sound=self.app.sound,
                icon_shape="triangle",
            )
            self.count_buttons.append(btn)

        px = (WINDOW_WIDTH - 280) // 2
        self.pause_resume_btn = Button(
            pygame.Rect(px, 286, 280, 48),
            "Resume Mission",
            on_click=self._toggle_pause,
            variant="primary",
            sound=self.app.sound,
            icon_shape="diamond",
        )
        self.pause_restart_btn = Button(
            pygame.Rect(px, 348, 280, 48),
            "Restart Mission",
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
            self.set_focus_list([*self.mission_buttons, self.continue_btn, self.sel_back_btn])
        elif self.phase == "instruction":
            self.set_focus_list([self.inst_start_btn])
        elif self.phase == "paused":
            self.set_focus_list(
                [self.pause_resume_btn, self.pause_restart_btn, self.pause_quit_btn]
            )
        elif self.phase == "count_query":
            self.set_focus_list([*self.count_buttons, self.hud_pause_btn, self.hud_exit_btn])
        else:
            focus_items = [self.hud_pause_btn, self.hud_exit_btn]
            if self.selected_mission == MISSION_SEQUENCE_SIGNAL:
                focus_items = [*self.option_buttons, *focus_items]
            self.set_focus_list(focus_items)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.exit_dialog is not None:
            self.exit_dialog.handle_event(event)
            return

        if self.handle_focus_keys(event):
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.phase == "select":
                    self.app.change_screen(STATE_DASHBOARD)
                elif self.phase == "instruction":
                    self.phase = "select"
                    self.rebuild_layout()
                else:
                    self._toggle_pause()
                return

            if self.phase == "active" and event.key == pygame.K_SPACE:
                self._handle_space_signal()
                return

            if self.phase == "active" and self.selected_mission == MISSION_SEQUENCE_SIGNAL:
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
                    self._handle_sequence_option(key_map[event.key])
                    return

        if self.phase == "select":
            for btn in self.mission_buttons:
                if btn.handle_event(event):
                    return
            self.continue_btn.handle_event(event)
            self.sel_back_btn.handle_event(event)
            return

        if self.phase == "instruction":
            self.inst_start_btn.handle_event(event)
            return

        if self.phase == "paused":
            self.pause_resume_btn.handle_event(event)
            self.pause_restart_btn.handle_event(event)
            self.pause_quit_btn.handle_event(event)
            return

        self.hud_pause_btn.handle_event(event)
        self.hud_exit_btn.handle_event(event)

        if self.phase == "count_query":
            for btn in self.count_buttons:
                if btn.handle_event(event):
                    return
            return

        if self.phase == "active":
            if self.selected_mission == MISSION_SEQUENCE_SIGNAL:
                for btn in self.option_buttons:
                    if btn.handle_event(event):
                        return
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):
                if self.selected_mission == MISSION_MEMORY_SYMBOL:
                    for cell, rect in self.tile_rects.items():
                        if rect.collidepoint(event.pos):
                            self._handle_memory_click(cell)
                            return
                elif self.selected_mission == MISSION_FOCUS_COUNT:
                    self._handle_focus_click(event.pos)

    def update(self, dt: float) -> None:
        if self.phase == "active":
            self.round_elapsed += dt
            rem = max(0.0, 1.0 - (self.round_elapsed / max(1.0, self.round_duration)))
            self.timer_bar.set_value(rem)

            self._advance_secondary_stream(dt)

            if self.selected_mission == MISSION_MEMORY_SYMBOL:
                if self.sub_stage == "memorize" and self.round_elapsed >= self.memorize_duration:
                    self.sub_stage = "recall"

            elif self.selected_mission == MISSION_FOCUS_COUNT:
                for obj in self.arena_objects:
                    if not obj["active"]:
                        continue
                    r = obj["radius"]
                    obj["x"] += obj["vx"] * dt
                    obj["y"] += obj["vy"] * dt
                    if obj["x"] - r < self.arena_rect.left + 10:
                        obj["x"] = self.arena_rect.left + 10 + r
                        obj["vx"] = abs(obj["vx"])
                    elif obj["x"] + r > self.arena_rect.right - 10:
                        obj["x"] = self.arena_rect.right - 10 - r
                        obj["vx"] = -abs(obj["vx"])
                    if obj["y"] - r < self.arena_rect.top + 48:
                        obj["y"] = self.arena_rect.top + 48 + r
                        obj["vy"] = abs(obj["vy"])
                    elif obj["y"] + r > self.arena_rect.bottom - 10:
                        obj["y"] = self.arena_rect.bottom - 10 - r
                        obj["vy"] = -abs(obj["vy"])

            if self.round_elapsed >= self.round_duration:
                if self.selected_mission == MISSION_FOCUS_COUNT:
                    self._enter_count_query_or_conclude()
                else:
                    self._record_primary_attempt(False, self.round_duration, "timeout")
                    self._conclude_round(False, "Round timer expired.")

        elif self.phase == "feedback":
            self.feedback_timer -= dt
            if self.feedback_timer <= 0.0:
                self.round_index += 1
                if self.round_index >= self.TOTAL_ROUNDS:
                    self._finish_session()
                else:
                    self._begin_round()

    def draw(self, surface: pygame.Surface) -> None:
        if self.phase == "select":
            self._draw_select(surface)
        elif self.phase == "instruction":
            self._draw_instruction(surface)
        else:
            self._draw_gameplay(surface)
            if self.phase == "paused":
                self._draw_pause_overlay(surface)

        if self.exit_dialog is not None:
            self.exit_dialog.draw(surface, self.app.assets, self.app.settings)

    def _draw_select(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        self.sel_title.draw(surface, assets, settings)
        self.sel_sub.draw(surface, assets, settings)
        self.sel_back_btn.draw(surface, assets, settings)

        for idx, card in enumerate(self.mission_cards):
            card.draw(surface, assets, settings)
            meta = MISSION_META[
                [MISSION_MEMORY_SYMBOL, MISSION_FOCUS_COUNT, MISSION_SEQUENCE_SIGNAL][idx]
            ]
            draw_shape_badge(
                surface,
                meta["shape"],
                (card.rect.centerx, card.rect.top + 206),
                theme[meta["accent"]],
                radius=16,
            )

        for lbl in self.mission_labels:
            lbl.draw(surface, assets, settings)
        for btn in self.mission_buttons:
            btn.draw(surface, assets, settings)
        self.continue_btn.draw(surface, assets, settings)

    def _draw_instruction(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme
        meta = MISSION_META[self.selected_mission]

        box = pygame.Rect((WINDOW_WIDTH - 760) // 2, 120, 760, 460)
        card = Card(box, accent_key=meta["accent"], elevated=True)
        card.draw(surface, assets, settings)

        title = Label(
            pygame.Rect(box.left + 32, box.top + 28, box.width - 64, 34),
            f"Mission Briefing: {meta['title']}",
            role="lg",
            bold=True,
            color_key=meta["accent"],
        )
        title.draw(surface, assets, settings)

        for i, line in enumerate(meta["guide"]):
            step_lbl = Label(
                pygame.Rect(box.left + 32, box.top + 80 + i * 54, box.width - 64, 46),
                line,
                role="sm",
                color_key="text",
                wrap=True,
            )
            step_lbl.draw(surface, assets, settings)

        sig_name, sig_shape, sig_col = self.target_signal
        badge_box = pygame.Rect(box.left + 32, box.top + 298, box.width - 64, 52)
        panel = assets.get_rounded_panel(
            badge_box.width, badge_box.height, theme["secondary"], theme[sig_col], border_width=2, radius=10
        )
        surface.blit(panel, badge_box.topleft)
        draw_shape_badge(
            surface, sig_shape, (badge_box.left + 30, badge_box.centery), theme[sig_col], radius=11
        )
        sig_lbl = Label(
            pygame.Rect(badge_box.left + 54, badge_box.top + 10, badge_box.width - 70, 32),
            f"Secondary Monitor Target: {sig_name}",
            role="md",
            bold=True,
            color_key=sig_col,
        )
        sig_lbl.draw(surface, assets, settings)
        self.inst_start_btn.draw(surface, assets, settings)

    def _draw_gameplay(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        meta = MISSION_META[self.selected_mission]

        self.hud_bar.draw(surface, assets, settings)
        m_lbl = Label(
            pygame.Rect(56, 24, 300, 24),
            f"DUAL-TASK • {meta['short'].upper()}",
            role="xs",
            bold=True,
            color_key="warning",
        )
        rnd_lbl = Label(
            pygame.Rect(56, 50, 260, 28),
            f"Round {min(self.round_index + 1, self.TOTAL_ROUNDS)} / {self.TOTAL_ROUNDS}",
            role="md",
            bold=True,
        )
        sa_lbl = Label(
            pygame.Rect(330, 34, 280, 32),
            f"Task A: {self.score_a:,} pts",
            role="md",
            bold=True,
            mono=True,
            color_key="cyan",
        )
        sb_lbl = Label(
            pygame.Rect(620, 34, 280, 32),
            f"Task B: {self.score_b:,} pts",
            role="md",
            bold=True,
            mono=True,
            color_key="purple",
        )
        m_lbl.draw(surface, assets, settings)
        rnd_lbl.draw(surface, assets, settings)
        sa_lbl.draw(surface, assets, settings)
        sb_lbl.draw(surface, assets, settings)

        self.hud_pause_btn.draw(surface, assets, settings)
        self.hud_exit_btn.draw(surface, assets, settings)
        self.timer_bar.draw(surface, assets, settings)

        p_card = Card(self.arena_rect, accent_key=meta["accent"])
        p_card.draw(surface, assets, settings)

        if self.phase == "count_query":
            q_lbl = Label(
                pygame.Rect(self.arena_rect.left + 24, self.arena_rect.top + 80, self.arena_rect.width - 48, 36),
                f"How many {self.target_signal[0]}s flashed in the side panel?",
                role="lg",
                bold=True,
                color_key="warning",
                align="center",
            )
            q_lbl.draw(surface, assets, settings)
            for btn in self.count_buttons:
                btn.draw(surface, assets, settings)
        elif self.selected_mission == MISSION_MEMORY_SYMBOL:
            self._draw_primary_memory(surface)
        elif self.selected_mission == MISSION_FOCUS_COUNT:
            self._draw_primary_focus(surface)
        else:
            self._draw_primary_sequence(surface)

        self._draw_secondary_panel(surface)

        if self.phase == "feedback":
            fb_rect = pygame.Rect(180, 594, WINDOW_WIDTH - 360, 64)
            fb_card = Card(fb_rect, accent_key=self.feedback_color, elevated=True)
            fb_card.draw(surface, assets, settings)
            fb_lbl = Label(
                pygame.Rect(fb_rect.left + 20, fb_rect.top + 14, fb_rect.width - 40, 36),
                self.feedback_line,
                role="md",
                bold=True,
                color_key=self.feedback_color,
                align="center",
            )
            fb_lbl.draw(surface, assets, settings)

    def _draw_primary_memory(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        hdr = (
            "MEMORIZE CYAN DIAMONDS..."
            if self.sub_stage == "memorize"
            else "SELECT ALL TARGET TILES"
        )
        lbl = Label(
            pygame.Rect(self.arena_rect.left + 20, self.arena_rect.top + 16, self.arena_rect.width - 40, 28),
            hdr,
            role="md",
            bold=True,
            color_key="cyan",
            align="center",
        )
        lbl.draw(surface, assets, settings)

        for cell, rect in self.tile_rects.items():
            fill = theme["card_hover"]
            border = theme["border"]
            shape = None
            if self.sub_stage == "memorize" and cell in self.target_cells:
                fill = theme["blue"]
                border = theme["cyan"]
                shape = "diamond"
            elif self.sub_stage == "recall" and cell in self.selected_cells:
                fill = theme["success"]
                border = theme["text"]
                shape = "diamond"
            panel = assets.get_rounded_panel(
                rect.width, rect.height, fill, border, border_width=2, radius=10
            )
            surface.blit(panel, rect.topleft)
            if shape:
                draw_shape_badge(surface, shape, rect.center, theme["text"], radius=14)

    def _draw_primary_focus(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        lbl = Label(
            pygame.Rect(self.arena_rect.left + 20, self.arena_rect.top + 14, self.arena_rect.width - 40, 28),
            "CLICK ALL CYAN DIAMONDS IN ARENA",
            role="md",
            bold=True,
            color_key="cyan",
            align="center",
        )
        lbl.draw(surface, assets, settings)

        for obj in self.arena_objects:
            if not obj["active"]:
                continue
            cx, cy, r = int(obj["x"]), int(obj["y"]), int(obj["radius"])
            col = theme[obj["color_key"]]
            pygame.draw.circle(surface, theme["secondary"], (cx, cy), r)
            pygame.draw.circle(surface, col, (cx, cy), r, width=2)
            draw_shape_badge(surface, obj["shape"], (cx, cy), col, radius=11)

    def _draw_primary_sequence(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme

        lbl = Label(
            pygame.Rect(self.arena_rect.left + 20, self.arena_rect.top + 20, self.arena_rect.width - 40, 28),
            "COMPLETE THE NUMBER SEQUENCE:",
            role="md",
            bold=True,
            color_key="purple",
            align="center",
        )
        lbl.draw(surface, assets, settings)

        box_w, box_h, gap = 104, 78, 16
        total_w = len(self.seq_items) * box_w + (len(self.seq_items) - 1) * gap
        sx = self.arena_rect.centerx - total_w // 2
        sy = self.arena_rect.top + 88
        font = assets.get_font("xl", bold=True, mono=True)
        for idx, val in enumerate(self.seq_items):
            bx = sx + idx * (box_w + gap)
            is_q = val == "?"
            panel = assets.get_rounded_panel(
                box_w,
                box_h,
                theme["card_hover"] if is_q else theme["secondary"],
                theme["cyan"] if is_q else theme["border"],
                border_width=2,
                radius=10,
            )
            surface.blit(panel, (bx, sy))
            txt = font.render(val, True, theme["cyan"] if is_q else theme["text"])
            surface.blit(txt, txt.get_rect(center=(bx + box_w // 2, sy + box_h // 2)))

        for btn in self.option_buttons:
            btn.draw(surface, assets, settings)

    def _draw_secondary_panel(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        theme = settings.theme
        sig_name, _, sig_col = self.target_signal

        s_card = Card(self.panel_rect, accent_key=sig_col, elevated=True)
        s_card.draw(surface, assets, settings)

        hdr = Label(
            pygame.Rect(self.panel_rect.left + 16, self.panel_rect.top + 18, self.panel_rect.width - 32, 26),
            "SECONDARY MONITOR",
            role="xs",
            bold=True,
            color_key=sig_col,
            align="center",
        )
        hdr.draw(surface, assets, settings)

        if self.selected_mission == MISSION_FOCUS_COUNT:
            r1 = Label(
                pygame.Rect(self.panel_rect.left + 16, self.panel_rect.top + 48, self.panel_rect.width - 32, 24),
                f"Count: {sig_name}s",
                role="sm",
                bold=True,
                color_key="text",
                align="center",
            )
            r1.draw(surface, assets, settings)
        else:
            r1 = Label(
                pygame.Rect(self.panel_rect.left + 16, self.panel_rect.top + 46, self.panel_rect.width - 32, 22),
                "Press SPACE on:",
                role="xs",
                color_key="text_sec",
                align="center",
            )
            r2 = Label(
                pygame.Rect(self.panel_rect.left + 16, self.panel_rect.top + 70, self.panel_rect.width - 32, 26),
                sig_name,
                role="sm",
                bold=True,
                color_key=sig_col,
                align="center",
            )
            r1.draw(surface, assets, settings)
            r2.draw(surface, assets, settings)

        disp_rect = pygame.Rect(
            self.panel_rect.centerx - 86, self.panel_rect.centery - 54, 172, 172
        )
        d_panel = assets.get_rounded_panel(
            disp_rect.width, disp_rect.height, theme["secondary"], theme["border"], border_width=2, radius=14
        )
        surface.blit(d_panel, disp_rect.topleft)

        if self.current_token is not None:
            t_name, t_shape, t_col = self.current_token
            draw_shape_badge(
                surface, t_shape, (disp_rect.centerx, disp_rect.centery - 12), theme[t_col], radius=34
            )
            sub = Label(
                pygame.Rect(disp_rect.left + 8, disp_rect.bottom - 34, disp_rect.width - 16, 24),
                t_name,
                role="xs",
                bold=True,
                color_key=t_col,
                align="center",
            )
            sub.draw(surface, assets, settings)

        status_text = (
            "Keep silent count..."
            if self.selected_mission == MISSION_FOCUS_COUNT
            else self.last_b_status
        )
        st_lbl = Label(
            pygame.Rect(self.panel_rect.left + 16, self.panel_rect.bottom - 62, self.panel_rect.width - 32, 32),
            status_text,
            role="sm",
            bold=True,
            color_key=self.last_b_color,
            align="center",
        )
        st_lbl.draw(surface, assets, settings)

    def _draw_pause_overlay(self, surface: pygame.Surface) -> None:
        assets = self.app.assets
        settings = self.app.settings
        box = pygame.Rect((WINDOW_WIDTH - 420) // 2, 200, 420, 300)
        card = Card(box, accent_key="warning", elevated=True)
        card.draw(surface, assets, settings)

        title = Label(
            pygame.Rect(box.left + 24, box.top + 24, box.width - 48, 36),
            "Mission Paused",
            role="xl",
            bold=True,
            color_key="warning",
            align="center",
        )
        title.draw(surface, assets, settings)
        self.pause_resume_btn.draw(surface, assets, settings)
        self.pause_restart_btn.draw(surface, assets, settings)
        self.pause_quit_btn.draw(surface, assets, settings)