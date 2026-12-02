"""Transparent, configurable rule-based Adaptive Challenge Engine with Dual-Task mission offers."""

from typing import Any, Dict, List, Optional

from adaptive.analyzer import analyze_window
from adaptive.error_classifier import classify_error_pattern


ADAPTIVE_RULES: List[Dict[str, Any]] = [
    # --- Memory Matrix Rules ---
    {
        "id": "mm_order_errors",
        "game_type": "Memory Matrix",
        "condition": "repeated_error",
        "error_category": "order_error",
        "min_error_count": 2,
        "target_game_state": "memory_matrix",
        "target_format": "sequential_recall",
        "target_title": "Sequential Recall (Step-by-Step Order)",
        "pace_modifier": "normal",
        "reason_template": (
            "Detected {err_count} sequence order slips in recent rounds. Practicing "
            "Sequential Recall isolates one-by-one order tracking with step numbers."
        ),
    },
    {
        "id": "mm_position_errors",
        "game_type": "Memory Matrix",
        "condition": "repeated_error",
        "error_category": "position_error",
        "min_error_count": 2,
        "target_game_state": "memory_matrix",
        "target_format": "position_recall",
        "target_title": "Position Recall (Guided Spatial Pace)",
        "pace_modifier": "relaxed",
        "reason_template": (
            "Detected {err_count} spatial position misses. Switching to a guided "
            "Position Recall format gives extra preview time to anchor tile locations."
        ),
    },
    {
        "id": "mm_distractor_errors",
        "game_type": "Memory Matrix",
        "condition": "repeated_error",
        "error_category": "distractor_error",
        "min_error_count": 2,
        "target_game_state": "memory_matrix",
        "target_format": "position_recall",
        "target_title": "Position Recall (Clean Grid)",
        "pace_modifier": "normal",
        "reason_template": (
            "Detected {err_count} distractor clicks. Stepping back to clean Position Recall "
            "rebuilds pure spatial encoding before re-introducing distractor triangles."
        ),
    },
    {
        "id": "mm_slow_accurate",
        "game_type": "Memory Matrix",
        "condition": "slow_accurate",
        "min_accuracy": 80.0,
        "min_avg_rt": 4.2,
        "target_game_state": "memory_matrix",
        "target_format": "position_recall",
        "target_title": "Position Recall (Extended Timer)",
        "pace_modifier": "relaxed",
        "reason_template": (
            "Your accuracy is high ({accuracy:.0f}%), while responses average {avg_rt:.2f}s. "
            "An extended-timer variation removes clock pressure so you can lock in accuracy."
        ),
    },
    {
        "id": "mm_high_mastery_distractor",
        "game_type": "Memory Matrix",
        "condition": "high_accuracy",
        "min_accuracy": 85.0,
        "exclude_format": "distractor_memory",
        "target_game_state": "memory_matrix",
        "target_format": "distractor_memory",
        "target_title": "Distractor Memory (Selective Filtering)",
        "pace_modifier": "normal",
        "reason_template": (
            "Strong {accuracy:.0f}% accuracy over recent rounds. Adding Amber Triangle "
            "distractors challenges selective visual filtering alongside spatial memory."
        ),
    },
    # --- Logic Lab Rules ---
    {
        "id": "ll_sequence_errors",
        "game_type": "Logic Lab",
        "condition": "repeated_error",
        "error_category": "sequence_rule_error",
        "min_error_count": 2,
        "target_game_state": "logic_lab",
        "target_format": "missing_number",
        "target_title": "Missing Number (Structured 3x3 Grid)",
        "pace_modifier": "relaxed",
        "reason_template": (
            "Detected {err_count} numerical rule mismatches. Missing Number grids provide "
            "two surrounding context neighbors per row to make step rules easier to verify."
        ),
    },
    {
        "id": "ll_pattern_errors",
        "game_type": "Logic Lab",
        "condition": "repeated_error",
        "error_category": "pattern_error",
        "min_error_count": 2,
        "target_game_state": "logic_lab",
        "target_format": "number_sequence",
        "target_title": "Number Sequence (Arithmetic & Step Rules)",
        "pace_modifier": "normal",
        "reason_template": (
            "Detected {err_count} symbolic cycle mismatches. Switching to Number Sequence "
            "shifts focus from multi-attribute tokens to single-dimension numeric steps."
        ),
    },
    {
        "id": "ll_slow_accurate",
        "game_type": "Logic Lab",
        "condition": "slow_accurate",
        "min_accuracy": 80.0,
        "min_avg_rt": 6.5,
        "target_game_state": "logic_lab",
        "target_format": "missing_number",
        "target_title": "Missing Number (Extended Reasoning Pace)",
        "pace_modifier": "relaxed",
        "reason_template": (
            "You solved {accuracy:.0f}% accurately with deliberate {avg_rt:.2f}s reasoning. "
            "This format extends puzzle timers so multi-step checks never feel rushed."
        ),
    },
    {
        "id": "ll_high_mastery",
        "game_type": "Logic Lab",
        "condition": "high_accuracy",
        "min_accuracy": 85.0,
        "exclude_format": "symbolic_pattern",
        "target_game_state": "logic_lab",
        "target_format": "symbolic_pattern",
        "target_title": "Symbolic Pattern (Dual Shape+Color Cycles)",
        "pace_modifier": "normal",
        "reason_template": (
            "High {accuracy:.0f}% accuracy on numerical rules. Symbolic Pattern introduces "
            "paired shape-and-color cycles to test multi-feature rule induction."
        ),
    },
    # --- Focus Rush Rules ---
    {
        "id": "fr_rule_switch_errors",
        "game_type": "Focus Rush",
        "condition": "repeated_error",
        "error_category": "rule_switch_error",
        "min_error_count": 2,
        "target_game_state": "focus_rush",
        "target_format": "distractor_filtering",
        "target_title": "Distractor Filtering (Stable Target Rule)",
        "pace_modifier": "normal",
        "reason_template": (
            "Detected {err_count} post-switch carryover clicks. Distractor Filtering keeps "
            "one stable target rule active while training inhibition against near-match lures."
        ),
    },
    {
        "id": "fr_distractor_clicks",
        "game_type": "Focus Rush",
        "condition": "repeated_error",
        "error_category": "distractor_click",
        "min_error_count": 2,
        "target_game_state": "focus_rush",
        "target_format": "target_selection",
        "target_title": "Target Selection (Distinct Shapes & Colors)",
        "pace_modifier": "relaxed",
        "reason_template": (
            "Detected {err_count} distractor clicks. Target Selection uses distinct non-lure "
            "shapes to rebuild clean visual search before returning to high-similarity lures."
        ),
    },
    {
        "id": "fr_missed_targets",
        "game_type": "Focus Rush",
        "condition": "repeated_error",
        "error_category": "missed_target",
        "min_error_count": 2,
        "target_game_state": "focus_rush",
        "target_format": "target_selection",
        "target_title": "Target Selection (Calmer Drift Pace)",
        "pace_modifier": "relaxed",
        "reason_template": (
            "Detected {err_count} missed targets before wave expiry. A calmer drift speed "
            "gives more scan time across all arena quadrants."
        ),
    },
    {
        "id": "fr_high_mastery",
        "game_type": "Focus Rush",
        "condition": "high_accuracy",
        "min_accuracy": 85.0,
        "exclude_format": "changing_rule",
        "target_game_state": "focus_rush",
        "target_format": "changing_rule",
        "target_title": "Changing Rule (Mid-Wave Shift Challenge)",
        "pace_modifier": "normal",
        "reason_template": (
            "Consistent {accuracy:.0f}% hit accuracy. Changing Rule adds a mid-wave target "
            "switch with a warning banner to exercise cognitive flexibility."
        ),
    },
    # --- Cross-Game Strong Performance -> Live Dual-Task Mission Offer ---
    {
        "id": "global_strong_dual_task",
        "game_type": "*",
        "condition": "high_accuracy",
        "min_accuracy": 88.0,
        "target_game_state": "dual_task",
        "target_format": "memory_symbol",
        "target_title": "Dual-Task Mission: Memory + Symbol Monitor",
        "pace_modifier": "normal",
        "reason_template": (
            "Sustained {accuracy:.0f}% accuracy across recent rounds! You are ready for an "
            "optional Dual-Task Mission combining grid recall with a live side-panel monitor."
        ),
    },
]


class AdaptiveChallengeEngine:
    """Evaluates rolling gameplay telemetry against ADAPTIVE_RULES with cooldown & rejection memory."""

    MIN_ATTEMPTS_REQUIRED = 2
    COOLDOWN_ROUNDS = 2

    def __init__(self, rules: Optional[List[Dict[str, Any]]] = None) -> None:
        self.rules = rules if rules is not None else ADAPTIVE_RULES

    def evaluate(
        self,
        game_type: str,
        current_format: str,
        recent_attempts: List[Dict[str, Any]],
        rounds_since_last_prompt: int,
        past_adaptations: Optional[List[Dict[str, Any]]] = None,
        adaptive_enabled: bool = True,
    ) -> List[Dict[str, Any]]:
        if not adaptive_enabled:
            return []
        if rounds_since_last_prompt < self.COOLDOWN_ROUNDS:
            return []
        if len(recent_attempts) < self.MIN_ATTEMPTS_REQUIRED:
            return []

        metrics = analyze_window(recent_attempts[-8:])
        slow_thresh = 6.5 if game_type == "Logic Lab" else 4.2
        pattern = classify_error_pattern(
            metrics["error_counts"],
            metrics["accuracy"],
            metrics["avg_response_time"],
            slow_threshold=slow_thresh,
        )

        recently_rejected = set()
        if past_adaptations:
            for item in past_adaptations[:4]:
                if item.get("player_decision") == "rejected":
                    recently_rejected.add(str(item.get("recommended_challenge", "")))

        candidates: List[Dict[str, Any]] = []
        for rule in self.rules:
            r_game = rule["game_type"]
            if r_game != "*" and r_game != game_type:
                continue
            if rule.get("exclude_format") == current_format:
                continue
            if not self._matches_rule(rule, metrics, current_format):
                continue

            rec_signature = f"{rule['target_game_state']}:{rule['target_format']}"
            if rec_signature in recently_rejected:
                continue

            err_cat = rule.get("error_category", metrics["dominant_error"])
            err_count = metrics["error_counts"].get(err_cat, 0)
            reason = rule["reason_template"].format(
                err_count=err_count,
                accuracy=metrics["accuracy"],
                avg_rt=metrics["avg_response_time"],
            )

            candidates.append(
                {
                    "rule_id": rule["id"],
                    "previous_challenge": f"{game_type} ({current_format})",
                    "recommended_challenge": rec_signature,
                    "target_game_state": rule["target_game_state"],
                    "target_format": rule["target_format"],
                    "target_title": rule["target_title"],
                    "pace_modifier": rule.get("pace_modifier", "normal"),
                    "detected_pattern": pattern["label"],
                    "pattern_detail": pattern["description"],
                    "reason": reason,
                    "metrics": metrics,
                }
            )

        if candidates:
            existing_sigs = {c["recommended_challenge"] for c in candidates}
            for fallback in self._fallback_alternatives(
                game_type, current_format, metrics, pattern
            ):
                if fallback["recommended_challenge"] not in existing_sigs:
                    candidates.append(fallback)
                    existing_sigs.add(fallback["recommended_challenge"])

        return candidates

    @staticmethod
    def _matches_rule(
        rule: Dict[str, Any], metrics: Dict[str, Any], current_format: str
    ) -> bool:
        cond = rule["condition"]
        if cond == "repeated_error":
            cat = rule["error_category"]
            min_cnt = int(rule.get("min_error_count", 2))
            return metrics["error_counts"].get(cat, 0) >= min_cnt

        if cond == "slow_accurate":
            return (
                metrics["accuracy"] >= float(rule.get("min_accuracy", 80.0))
                and metrics["avg_response_time"] >= float(rule.get("min_avg_rt", 4.5))
            )

        if cond == "high_accuracy":
            return (
                metrics["count"] >= 3
                and metrics["accuracy"] >= float(rule.get("min_accuracy", 85.0))
            )

        return False

    @staticmethod
    def _fallback_alternatives(
        game_type: str,
        current_format: str,
        metrics: Dict[str, Any],
        pattern: Dict[str, str],
    ) -> List[Dict[str, Any]]:
        catalog = {
            "Memory Matrix": [
                ("memory_matrix", "position_recall", "Position Recall (Spatial Grid)"),
                ("memory_matrix", "sequential_recall", "Sequential Recall (Ordered Steps)"),
                ("memory_matrix", "distractor_memory", "Distractor Memory (Filtered Grid)"),
            ],
            "Logic Lab": [
                ("logic_lab", "number_sequence", "Number Sequence (Numeric Progression)"),
                ("logic_lab", "missing_number", "Missing Number (3x3 Matrix)"),
                ("logic_lab", "symbolic_pattern", "Symbolic Pattern (Shape+Color Cycle)"),
            ],
            "Focus Rush": [
                ("focus_rush", "target_selection", "Target Selection (Visual Scan)"),
                ("focus_rush", "distractor_filtering", "Distractor Filtering (Lure Inhibition)"),
                ("focus_rush", "changing_rule", "Changing Rule (Mid-Wave Switch)"),
            ],
        }
        alts: List[Dict[str, Any]] = []
        for g_state, fmt_key, title in catalog.get(game_type, []):
            if fmt_key == current_format:
                continue
            alts.append(
                {
                    "rule_id": f"alt_{fmt_key}",
                    "previous_challenge": f"{game_type} ({current_format})",
                    "recommended_challenge": f"{g_state}:{fmt_key}",
                    "target_game_state": g_state,
                    "target_format": fmt_key,
                    "target_title": title,
                    "pace_modifier": "normal",
                    "detected_pattern": pattern["label"],
                    "pattern_detail": pattern["description"],
                    "reason": (
                        f"Alternative interaction format within {game_type} to vary cognitive "
                        f"demands while keeping your current session streak active."
                    ),
                    "metrics": metrics,
                }
            )
        return alts