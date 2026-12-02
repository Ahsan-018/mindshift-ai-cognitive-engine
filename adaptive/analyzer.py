"""Rolling window performance analyzer computing accuracy, latency, error distribution, and trend."""

from typing import Any, Dict, List


def analyze_window(attempts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze the last 5-8 attempts into summary telemetry for rule evaluation."""
    n = len(attempts)
    if n == 0:
        return {
            "count": 0,
            "accuracy": 0.0,
            "avg_response_time": 0.0,
            "error_counts": {},
            "dominant_error": "none",
            "dominant_error_count": 0,
            "trend": "insufficient",
        }

    correct_total = sum(1 for a in attempts if int(a.get("correct", 0)) == 1)
    accuracy = (correct_total / n) * 100.0
    avg_rt = sum(float(a.get("response_time", 0.0)) for a in attempts) / n

    error_counts: Dict[str, int] = {}
    for a in attempts:
        if int(a.get("correct", 0)) == 0:
            cat = str(a.get("error_category", "unknown"))
            error_counts[cat] = error_counts.get(cat, 0) + 1

    dominant_error = "none"
    dominant_count = 0
    for cat, cnt in error_counts.items():
        if cat != "none" and cnt > dominant_count:
            dominant_error = cat
            dominant_count = cnt

    # Trend compares second half vs first half of the rolling window
    trend = "stable"
    if n >= 4:
        mid = n // 2
        first_acc = sum(1 for a in attempts[:mid] if int(a.get("correct", 0)) == 1) / mid
        second_acc = sum(1 for a in attempts[mid:] if int(a.get("correct", 0)) == 1) / (
            n - mid
        )
        delta = second_acc - first_acc
        if delta >= 0.20:
            trend = "improving"
        elif delta <= -0.20:
            trend = "declining"

    return {
        "count": n,
        "accuracy": round(accuracy, 1),
        "avg_response_time": round(avg_rt, 2),
        "error_counts": error_counts,
        "dominant_error": dominant_error,
        "dominant_error_count": dominant_count,
        "trend": trend,
    }