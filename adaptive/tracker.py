"""In-memory attempt tracker collecting trial telemetry per session and across rounds."""

from typing import Any, Dict, List


class SessionTracker:
    """Records normalized trial attempts and tracks round progression for adaptive evaluation."""

    def __init__(self) -> None:
        self.attempts: List[Dict[str, Any]] = []
        self.rounds_completed: int = 0
        self.last_prompt_round: int = -99

    def reset(self) -> None:
        self.attempts.clear()
        self.rounds_completed = 0
        self.last_prompt_round = -99

    def record_attempt(
        self,
        challenge_type: str,
        interaction_type: str,
        correct: bool,
        response_time: float,
        error_category: str = "none",
    ) -> None:
        self.attempts.append(
            {
                "challenge_type": str(challenge_type),
                "interaction_type": str(interaction_type),
                "correct": 1 if correct else 0,
                "response_time": round(max(0.05, float(response_time)), 3),
                "error_category": str(error_category or "none"),
            }
        )

    def mark_round_completed(self) -> None:
        self.rounds_completed += 1

    def mark_recommendation_shown(self) -> None:
        self.last_prompt_round = self.rounds_completed

    def rounds_since_last_prompt(self) -> int:
        return self.rounds_completed - self.last_prompt_round

    def get_recent(self, window: int = 6, challenge_type: str = "") -> List[Dict[str, Any]]:
        filtered = (
            [a for a in self.attempts if a["challenge_type"] == challenge_type]
            if challenge_type
            else list(self.attempts)
        )
        return filtered[-max(1, int(window)) :]