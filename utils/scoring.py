"""Transparent scoring, streak bonus, completion reward, and XP/level formulas.

Scoring Rules:
- Base points per correct trial: +100 pts
- Speed bonus per correct trial: up to +50 pts when answered faster than target_time
  formula: round(50 * clamp(1.0 - (response_time / target_time), 0.0, 1.0))
- Streak bonus per consecutive correct trial (streak >= 2):
  +15 * min(streak - 1, 5) pts (caps at +75 pts per trial)
- Round completion reward: +150 pts when all trials in a session are completed
- XP gained: max(25, round(final_score * 0.25))
- Player level formula: level = 1 + (total_xp // 500)  (500 XP per level)
"""

from typing import Any, Dict, List


BASE_CORRECT_POINTS = 100
MAX_SPEED_BONUS = 50
STREAK_STEP_POINTS = 15
MAX_STREAK_STEPS = 5
COMPLETION_REWARD = 150
XP_MULTIPLIER = 0.25
XP_PER_LEVEL = 500


def compute_trial_points(
    correct: bool,
    response_time: float,
    streak: int,
    target_time: float = 4.0,
) -> Dict[str, int]:
    """Calculate itemized points for a single completed trial."""
    if not correct:
        return {"base": 0, "speed": 0, "streak": 0, "total": 0}

    base = BASE_CORRECT_POINTS
    safe_target = max(0.5, float(target_time))
    speed_ratio = max(0.0, min(1.0, 1.0 - (max(0.0, float(response_time)) / safe_target)))
    speed = int(round(MAX_SPEED_BONUS * speed_ratio))

    streak_steps = max(0, min(MAX_STREAK_STEPS, int(streak) - 1))
    streak_bonus = streak_steps * STREAK_STEP_POINTS

    return {
        "base": base,
        "speed": speed,
        "streak": streak_bonus,
        "total": base + speed + streak_bonus,
    }


def compute_session_summary(
    attempts: List[Dict[str, Any]],
    completed: bool = True,
    target_time: float = 4.0,
) -> Dict[str, Any]:
    """Compute final score, accuracy, average response time, streak peak, and XP."""
    total_trials = len(attempts)
    correct_count = 0
    incorrect_count = 0
    running_streak = 0
    best_streak = 0
    raw_points = 0
    rt_sum = 0.0

    for att in attempts:
        is_correct = bool(att.get("correct", False))
        rt = max(0.0, float(att.get("response_time", 0.0)))
        rt_sum += rt

        if is_correct:
            correct_count += 1
            running_streak += 1
            best_streak = max(best_streak, running_streak)
            pts = compute_trial_points(True, rt, running_streak, target_time=target_time)
            raw_points += pts["total"]
        else:
            incorrect_count += 1
            running_streak = 0

    completion_bonus = COMPLETION_REWARD if (completed and total_trials > 0) else 0
    final_score = raw_points + completion_bonus
    accuracy = (correct_count / total_trials * 100.0) if total_trials > 0 else 0.0
    avg_rt = (rt_sum / total_trials) if total_trials > 0 else 0.0
    xp_earned = max(25, int(round(final_score * XP_MULTIPLIER))) if total_trials > 0 else 0

    return {
        "total_trials": total_trials,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "best_streak": best_streak,
        "completion_bonus": completion_bonus,
        "final_score": final_score,
        "accuracy": round(accuracy, 1),
        "average_response_time": round(avg_rt, 2),
        "xp_earned": xp_earned,
    }


def calculate_level(total_xp: int) -> int:
    """Return player level from cumulative XP (Level 1 starts at 0 XP)."""
    return 1 + (max(0, int(total_xp)) // XP_PER_LEVEL)


def level_progress(total_xp: int) -> Dict[str, int]:
    """Return current level, XP within current level, and XP needed for next level."""
    xp = max(0, int(total_xp))
    lvl = calculate_level(xp)
    in_level = xp % XP_PER_LEVEL
    return {
        "level": lvl,
        "current_xp": in_level,
        "needed_xp": XP_PER_LEVEL,
    }