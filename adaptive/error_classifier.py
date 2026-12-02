"""Maps raw trial error categories into human-readable gameplay observation labels."""

from typing import Dict


ERROR_LABELS: Dict[str, str] = {
    "order_error": "Sequence Order Slips",
    "position_error": "Spatial Position Misses",
    "distractor_error": "Distractor Interference",
    "distractor_click": "Near-Match Distractor Clicks",
    "rule_switch_error": "Post-Switch Rule Carryover",
    "missed_target": "Target Omissions Under Time",
    "sequence_rule_error": "Numerical Rule Mismatch",
    "pattern_error": "Symbolic Cycle Mismatch",
    "timeout": "Time-Pressure Timeouts",
    "none": "No Dominant Error Pattern",
}

ERROR_EXPLANATIONS: Dict[str, str] = {
    "order_error": "You recalled the target locations accurately, but clicked them in a different order than shown.",
    "position_error": "Several target grid positions were missed during spatial reconstruction.",
    "distractor_error": "Distractor symbols drew clicks away from the primary target pattern.",
    "distractor_click": "Lure tokens sharing a single shape or color triggered impulsive clicks.",
    "rule_switch_error": "Clicks continued following the previous rule shortly after the mid-wave rule change.",
    "missed_target": "Some matching targets remained unclicked before the wave timer expired.",
    "sequence_rule_error": "Selected options did not match the active numerical step or grid progression.",
    "pattern_error": "Selected tokens broke the repeating shape-and-color cycle.",
    "timeout": "Responses exceeded the round timer before submission.",
    "none": "Your recent trials show consistent accuracy and steady pacing.",
}


def classify_error_pattern(
    error_counts: Dict[str, int],
    accuracy: float,
    avg_rt: float,
    slow_threshold: float = 5.5,
) -> Dict[str, str]:
    """Return a structured pattern code, short title, and plain-language observation."""
    non_zero = {k: v for k, v in error_counts.items() if k != "none" and v > 0}
    if non_zero:
        dominant_code = max(non_zero.items(), key=lambda kv: kv[1])[0]
        if non_zero[dominant_code] >= 2:
            return {
                "code": dominant_code,
                "label": ERROR_LABELS.get(dominant_code, "Repeated Mistake Pattern"),
                "description": ERROR_EXPLANATIONS.get(
                    dominant_code, "Repeated errors were observed in recent rounds."
                ),
            }

    if accuracy >= 85.0 and avg_rt <= slow_threshold * 0.65:
        return {
            "code": "strong_mastery",
            "label": "High Accuracy & Fast Pacing",
            "description": f"You achieved {accuracy:.0f}% accuracy with brisk {avg_rt:.2f}s average responses.",
        }

    if accuracy >= 80.0 and avg_rt > slow_threshold:
        return {
            "code": "slow_accurate",
            "label": "Careful & Accurate (Deliberate Pace)",
            "description": f"Accuracy is strong ({accuracy:.0f}%), while average response time ({avg_rt:.2f}s) suggests deliberate pacing.",
        }

    return {
        "code": "balanced",
        "label": "Steady Baseline Performance",
        "description": f"Recent window shows {accuracy:.0f}% accuracy at {avg_rt:.2f}s average response time.",
    }