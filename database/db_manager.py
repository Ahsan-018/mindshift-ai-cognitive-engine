"""SQLite persistence manager with parameterized queries, analytics telemetry, and achievement tracking."""

from datetime import date, datetime, timedelta, timezone
import os
import sqlite3
from typing import Any, Dict, List, Optional, Tuple


class DatabaseManager:
    """Handles all SQLite persistence for players, sessions, attempts, adaptations, and achievements."""

    def __init__(self, db_path: str = "Analytics/mindshift.db") -> None:
        self.db_path = db_path
        db_dir = os.path.dirname(os.path.abspath(db_path))
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._init_schema()
        self._migrate_schema()

    def _init_schema(self) -> None:
        cursor = self.conn.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS players (
                player_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL,
                total_xp INTEGER DEFAULT 0,
                player_level INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                game_type TEXT NOT NULL,
                game_mode TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                accuracy REAL DEFAULT 0,
                average_response_time REAL DEFAULT 0,
                started_at TEXT NOT NULL,
                completed_at TEXT NOT NULL,
                FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS attempts (
                attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                challenge_type TEXT NOT NULL,
                interaction_type TEXT NOT NULL,
                correct INTEGER NOT NULL,
                response_time REAL NOT NULL,
                error_category TEXT DEFAULT 'none',
                FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS adaptations (
                adaptation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                previous_challenge TEXT NOT NULL,
                recommended_challenge TEXT NOT NULL,
                reason TEXT NOT NULL,
                player_decision TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS achievements (
                achievement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                unlocked_at TEXT NOT NULL,
                UNIQUE(player_id, title),
                FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE
            );
            """
        )
        self.conn.commit()

    def _migrate_schema(self) -> None:
        """Auto-adds any missing columns across all SQLite tables without losing data."""
        migrations = {
            "players": {
                "username": "TEXT DEFAULT 'Player'",
                "created_at": "TEXT DEFAULT ''",
                "total_xp": "INTEGER DEFAULT 0",
                "player_level": "INTEGER DEFAULT 1",
            },
            "sessions": {
                "game_type": "TEXT DEFAULT ''",
                "game_mode": "TEXT DEFAULT 'training'",
                "score": "INTEGER DEFAULT 0",
                "accuracy": "REAL DEFAULT 0",
                "average_response_time": "REAL DEFAULT 0",
                "started_at": "TEXT DEFAULT ''",
                "completed_at": "TEXT DEFAULT ''",
            },
            "attempts": {
                "challenge_type": "TEXT DEFAULT 'standard'",
                "interaction_type": "TEXT DEFAULT 'click'",
                "correct": "INTEGER DEFAULT 0",
                "response_time": "REAL DEFAULT 0",
                "error_category": "TEXT DEFAULT 'none'",
            },
            "adaptations": {
                "previous_challenge": "TEXT DEFAULT ''",
                "recommended_challenge": "TEXT DEFAULT ''",
                "reason": "TEXT DEFAULT ''",
                "player_decision": "TEXT DEFAULT ''",
                "timestamp": "TEXT DEFAULT ''",
            },
            "achievements": {
                "title": "TEXT DEFAULT ''",
                "unlocked_at": "TEXT DEFAULT ''",
            },
        }
        for table, expected_cols in migrations.items():
            existing = {
                row["name"]
                for row in self.conn.execute(f"PRAGMA table_info({table});").fetchall()
            }
            for col_name, col_def in expected_cols.items():
                if col_name not in existing:
                    self.conn.execute(
                        f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def};"
                    )
        self.conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_achievements_player_title ON achievements(player_id, title);"
        )
        self.conn.commit()

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    # ------------------------------------------------------------------
    # Player Profiles
    # ------------------------------------------------------------------

    def get_all_players(self) -> List[Dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM players ORDER BY player_id ASC;"
        ).fetchall()
        return [dict(r) for r in rows]

    def list_players(self) -> List[Dict[str, Any]]:
        """Return all saved player profiles (alias for get_all_players)."""
        return self.get_all_players()

    def get_player(self, player_id: int) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(
            "SELECT * FROM players WHERE player_id = ?;", (player_id,)
        ).fetchone()
        return dict(row) if row else None

    def create_player(self, username: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        clean = username.strip()
        if not clean:
            return False, "Profile name cannot be empty.", None
        if len(clean) > 20:
            return False, "Profile name must be 20 characters or fewer.", None
        try:
            now = self._now_iso()
            cur = self.conn.execute(
                "INSERT INTO players (username, created_at, total_xp, player_level) VALUES (?, ?, 0, 1);",
                (clean, now),
            )
            self.conn.commit()
            player = self.get_player(int(cur.lastrowid))
            return True, f"Profile '{clean}' created.", player
        except sqlite3.IntegrityError:
            return False, f"Profile '{clean}' already exists.", None

    def delete_player(self, player_id: int) -> None:
        self.conn.execute("DELETE FROM players WHERE player_id = ?;", (player_id,))
        self.conn.commit()

    def reset_player_progress(self, player_id: int) -> Optional[Dict[str, Any]]:
        """Clear all sessions, attempts, adaptations, and achievements for a player and reset XP/level."""
        self.conn.execute(
            "DELETE FROM attempts WHERE session_id IN (SELECT session_id FROM sessions WHERE player_id = ?);",
            (player_id,),
        )
        self.conn.execute("DELETE FROM sessions WHERE player_id = ?;", (player_id,))
        self.conn.execute("DELETE FROM adaptations WHERE player_id = ?;", (player_id,))
        self.conn.execute("DELETE FROM achievements WHERE player_id = ?;", (player_id,))
        self.conn.execute(
            "UPDATE players SET total_xp = 0, player_level = 1 WHERE player_id = ?;",
            (player_id,),
        )
        self.conn.commit()
        return self.get_player(player_id)

    def add_player_xp(self, player_id: int, xp_delta: int) -> Optional[Dict[str, Any]]:
        player = self.get_player(player_id)
        if not player:
            return None
        new_xp = max(0, int(player["total_xp"]) + int(xp_delta))
        new_level = max(1, (new_xp // 500) + 1)
        self.conn.execute(
            "UPDATE players SET total_xp = ?, player_level = ? WHERE player_id = ?;",
            (new_xp, new_level, player_id),
        )
        self.conn.commit()
        return self.get_player(player_id)

    # ------------------------------------------------------------------
    # Sessions, Attempts & Adaptations
    # ------------------------------------------------------------------

    def save_session(
        self,
        player_id: int,
        game_type: str,
        game_mode: str,
        score: int,
        accuracy: float,
        average_response_time: float,
        started_at: str,
    ) -> Optional[int]:
        cur = self.conn.execute(
            """
            INSERT INTO sessions (
                player_id, game_type, game_mode, score, accuracy,
                average_response_time, started_at, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                player_id,
                game_type,
                game_mode,
                int(score),
                round(float(accuracy), 2),
                round(float(average_response_time), 3),
                started_at,
                self._now_iso(),
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid) if cur.lastrowid is not None else None

    def save_attempts_batch(
        self, session_id: int, attempts: List[Dict[str, Any]]
    ) -> None:
        if not attempts:
            return
        rows = [
            (
                int(session_id),
                str(a.get("challenge_type", "standard")),
                str(a.get("interaction_type", "click")),
                1 if a.get("correct") else 0,
                round(float(a.get("response_time", 0.0)), 3),
                str(a.get("error_category", "none")),
            )
            for a in attempts
        ]
        self.conn.executemany(
            """
            INSERT INTO attempts (
                session_id, challenge_type, interaction_type,
                correct, response_time, error_category
            ) VALUES (?, ?, ?, ?, ?, ?);
            """,
            rows,
        )
        self.conn.commit()

    def save_adaptation(
        self,
        player_id: int,
        previous_challenge: str,
        recommended_challenge: str,
        reason: str,
        player_decision: str,
    ) -> None:
        now = self._now_iso()
        cols = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(adaptations);").fetchall()
        }
        if "created_at" in cols:
            self.conn.execute(
                """
                INSERT INTO adaptations (
                    player_id, previous_challenge, recommended_challenge,
                    reason, player_decision, timestamp, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    player_id,
                    previous_challenge,
                    recommended_challenge,
                    reason,
                    player_decision,
                    now,
                    now,
                ),
            )
        else:
            self.conn.execute(
                """
                INSERT INTO adaptations (
                    player_id, previous_challenge, recommended_challenge,
                    reason, player_decision, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?);
                """,
                (
                    player_id,
                    previous_challenge,
                    recommended_challenge,
                    reason,
                    player_decision,
                    now,
                ),
            )
        self.conn.commit()

    def get_adaptation_history(
        self, player_id: int, limit: int = 30
    ) -> List[Dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT * FROM adaptations
            WHERE player_id = ?
            ORDER BY adaptation_id DESC
            LIMIT ?;
            """,
            (player_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def get_adaptations(
        self, player_id: int, limit: int = 30
    ) -> List[Dict[str, Any]]:
        """Alias for get_adaptation_history."""
        return self.get_adaptation_history(player_id, limit=limit)

    def unlock_achievement(self, player_id: int, title: str) -> bool:
        try:
            now = self._now_iso()
            cols = {
                row["name"]
                for row in self.conn.execute("PRAGMA table_info(achievements);").fetchall()
            }
            if "achievement_name" in cols:
                self.conn.execute(
                    "INSERT INTO achievements (player_id, title, achievement_name, unlocked_at) VALUES (?, ?, ?, ?);",
                    (player_id, title, title, now),
                )
            else:
                self.conn.execute(
                    "INSERT INTO achievements (player_id, title, unlocked_at) VALUES (?, ?, ?);",
                    (player_id, title, now),
                )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_achievements(self, player_id: int) -> List[Dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM achievements WHERE player_id = ? ORDER BY achievement_id DESC;",
            (player_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Dashboard, Daily Challenge & Analytics Queries
    # ------------------------------------------------------------------

    def get_player_summary(self, player_id: int) -> Dict[str, Any]:
        row = self.conn.execute(
            """
            SELECT
                COUNT(*) AS total_sessions,
                COALESCE(SUM(score), 0) AS total_score,
                COALESCE(AVG(accuracy), 0.0) AS avg_accuracy,
                COALESCE(AVG(average_response_time), 0.0) AS avg_rt
            FROM sessions
            WHERE player_id = ?;
            """,
            (player_id,),
        ).fetchone()

        return {
            "total_sessions": int(row["total_sessions"]) if row else 0,
            "total_score": int(row["total_score"]) if row else 0,
            "avg_accuracy": round(float(row["avg_accuracy"]), 1) if row else 0.0,
            "avg_rt": round(float(row["avg_rt"]), 2) if row else 0.0,
            "streak_days": self._compute_daily_streak(player_id),
        }

    def get_best_score(self, player_id: int, game_type: str) -> int:
        row = self.conn.execute(
            "SELECT COALESCE(MAX(score), 0) AS best FROM sessions WHERE player_id = ? AND game_type = ?;",
            (player_id, game_type),
        ).fetchone()
        return int(row["best"]) if row else 0

    def get_previous_session(
        self, player_id: int, game_type: str
    ) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(
            """
            SELECT * FROM sessions
            WHERE player_id = ? AND game_type = ?
            ORDER BY session_id DESC
            LIMIT 1;
            """,
            (player_id, game_type),
        ).fetchone()
        return dict(row) if row else None

    def get_history(self, player_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT * FROM sessions
            WHERE player_id = ?
            ORDER BY session_id DESC
            LIMIT ?;
            """,
            (player_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def has_completed_daily_challenge(
        self, player_id: int, date_str: str, daily_id: str
    ) -> bool:
        row = self.conn.execute(
            """
            SELECT COUNT(*) AS cnt FROM sessions
            WHERE player_id = ?
              AND substr(completed_at, 1, 10) = ?
              AND game_mode LIKE ?;
            """,
            (player_id, date_str, f"%[DAILY:{daily_id}]%"),
        ).fetchone()
        return (int(row["cnt"]) > 0) if row else False

    def get_analytics_signature(self, player_id: int) -> Tuple[int, int, int]:
        s_row = self.conn.execute(
            "SELECT COUNT(*) AS cnt, COALESCE(MAX(session_id), 0) AS max_id FROM sessions WHERE player_id = ?;",
            (player_id,),
        ).fetchone()
        a_row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM adaptations WHERE player_id = ?;",
            (player_id,),
        ).fetchone()
        return (
            int(s_row["cnt"]) if s_row else 0,
            int(s_row["max_id"]) if s_row else 0,
            int(a_row["cnt"]) if a_row else 0,
        )

    def get_analytics_payload(self, player_id: int) -> Dict[str, Any]:
        sessions_rows = self.conn.execute(
            """
            SELECT session_id, game_type, game_mode, score, accuracy, average_response_time, completed_at
            FROM sessions
            WHERE player_id = ?
            ORDER BY session_id ASC
            LIMIT 30;
            """,
            (player_id,),
        ).fetchall()

        by_game_rows = self.conn.execute(
            """
            SELECT
                game_type,
                COUNT(*) AS plays,
                AVG(score) AS avg_score,
                AVG(accuracy) AS avg_acc,
                AVG(average_response_time) AS avg_rt
            FROM sessions
            WHERE player_id = ?
            GROUP BY game_type
            ORDER BY plays DESC;
            """,
            (player_id,),
        ).fetchall()

        by_fmt_rows = self.conn.execute(
            """
            SELECT
                a.challenge_type AS label,
                COUNT(*) AS total,
                SUM(a.correct) AS hits,
                AVG(a.response_time) AS avg_rt
            FROM attempts a
            JOIN sessions s ON s.session_id = a.session_id
            WHERE s.player_id = ?
            GROUP BY a.challenge_type
            ORDER BY total DESC;
            """,
            (player_id,),
        ).fetchall()

        adap_rows = self.conn.execute(
            """
            SELECT player_decision, COUNT(*) AS cnt
            FROM adaptations
            WHERE player_id = ?
            GROUP BY player_decision;
            """,
            (player_id,),
        ).fetchall()

        by_format: List[Dict[str, Any]] = []
        for r in by_fmt_rows:
            tot = max(1, int(r["total"]))
            hits = int(r["hits"] or 0)
            by_format.append(
                {
                    "label": str(r["label"]),
                    "total": tot,
                    "accuracy": round((hits / tot) * 100.0, 1),
                    "avg_rt": round(float(r["avg_rt"] or 0.0), 2),
                }
            )

        adap_counts = {"accepted": 0, "rejected": 0, "changed": 0}
        for r in adap_rows:
            dec = str(r["player_decision"])
            if dec in adap_counts:
                adap_counts[dec] = int(r["cnt"])

        return {
            "sessions": [dict(r) for r in sessions_rows],
            "by_game": [dict(r) for r in by_game_rows],
            "by_format": by_format,
            "adaptations": adap_counts,
        }

    def evaluate_and_unlock_achievements(self, player_id: int) -> List[str]:
        """Checks milestone conditions across DB tables and returns newly unlocked achievement titles."""
        newly_unlocked: List[str] = []

        def try_unlock(title: str) -> None:
            if self.unlock_achievement(player_id, title):
                newly_unlocked.append(title)

        player = self.get_player(player_id)
        if not player:
            return newly_unlocked

        s_row = self.conn.execute(
            """
            SELECT
                COUNT(*) AS total_sessions,
                COALESCE(MAX(accuracy), 0.0) AS max_acc
            FROM sessions
            WHERE player_id = ?;
            """,
            (player_id,),
        ).fetchone()
        total_sessions = int(s_row["total_sessions"]) if s_row else 0
        max_acc = float(s_row["max_acc"]) if s_row else 0.0

        if total_sessions >= 1:
            try_unlock("First Step")
        if total_sessions >= 10:
            try_unlock("Dedicated Learner")
        if max_acc >= 99.9 and total_sessions >= 1:
            try_unlock("Flawless Precision")
        if int(player.get("player_level", 1)) >= 5:
            try_unlock("Level 5 Strategist")

        # First accepted adaptation
        ad_row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM adaptations WHERE player_id = ? AND player_decision = 'accepted';",
            (player_id,),
        ).fetchone()
        if ad_row and int(ad_row["cnt"]) >= 1:
            try_unlock("Adaptive Mindset")

        # Game-specific score milestones & Dual-Task completion
        if self.get_best_score(player_id, "Memory Matrix") >= 1200:
            try_unlock("Memory Architect")
        if self.get_best_score(player_id, "Logic Lab") >= 1200:
            try_unlock("Logic Virtuoso")
        if self.get_best_score(player_id, "Focus Rush") >= 1200:
            try_unlock("Reflex Vanguard")

        dt_row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM sessions WHERE player_id = ? AND game_type = 'Dual-Task';",
            (player_id,),
        ).fetchone()
        if dt_row and int(dt_row["cnt"]) >= 1:
            try_unlock("Divided Attention Specialist")

        # Daily challenge completion
        dc_row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM sessions WHERE player_id = ? AND game_mode LIKE '%[DAILY:%';",
            (player_id,),
        ).fetchone()
        if dc_row and int(dc_row["cnt"]) >= 1:
            try_unlock("Daily Challenger")

        # Format Explorer: all 9 core formats tried
        fmt_rows = self.conn.execute(
            """
            SELECT DISTINCT a.challenge_type
            FROM attempts a
            JOIN sessions s ON s.session_id = a.session_id
            WHERE s.player_id = ?;
            """,
            (player_id,),
        ).fetchall()
        tried = {str(r["challenge_type"]) for r in fmt_rows}
        core_nine = {
            "position_recall",
            "sequential_recall",
            "distractor_memory",
            "number_sequence",
            "missing_number",
            "symbolic_pattern",
            "target_selection",
            "distractor_filtering",
            "changing_rule",
        }
        if core_nine.issubset(tried):
            try_unlock("Format Explorer")

        return newly_unlocked

    def _compute_daily_streak(self, player_id: int) -> int:
        rows = self.conn.execute(
            """
            SELECT DISTINCT substr(completed_at, 1, 10) AS day_str
            FROM sessions
            WHERE player_id = ?
            ORDER BY day_str DESC;
            """,
            (player_id,),
        ).fetchall()
        if not rows:
            return 0
        days: List[date] = []
        for r in rows:
            try:
                days.append(date.fromisoformat(str(r["day_str"])))
            except ValueError:
                continue
        if not days:
            return 0
        today = datetime.now(timezone.utc).date()
        if days[0] < today - timedelta(days=1):
            return 0
        streak = 1
        for idx in range(len(days) - 1):
            if days[idx] - days[idx + 1] == timedelta(days=1):
                streak += 1
            else:
                break
        return streak

    def close(self) -> None:
        if self.conn:
            self.conn.close()