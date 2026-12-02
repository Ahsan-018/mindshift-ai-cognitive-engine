# """Offline Matplotlib (Agg backend) chart renderer with signature-based Surface caching."""

# from datetime import date
# import io
# from typing import Any, Dict, List, Optional, Tuple
# import pygame

# import matplotlib
# matplotlib.use("Agg")
# import matplotlib.pyplot as plt  # noqa: E402

# from core.constants import THEME_DARK, THEME_HIGH_CONTRAST


# def _hex(rgb: Tuple[int, int, int]) -> str:
#     return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


# class AnalyticsChartCache:
#     """Renders and caches pygame Surfaces for 6 cognitive telemetry charts per player signature."""

#     def __init__(self) -> None:
#         self._cache_key: Optional[Tuple[Any, ...]] = None
#         self._surfaces: Dict[str, pygame.Surface] = {}

#     def get_charts(
#         self,
#         player_id: int,
#         data_signature: Tuple[Any, ...],
#         analytics_data: Dict[str, Any],
#         high_contrast: bool = False,
#         size: Tuple[int, int] = (540, 232),
#     ) -> Dict[str, pygame.Surface]:
#         full_key = (player_id, data_signature, high_contrast, size)
#         if self._cache_key == full_key and self._surfaces:
#             return self._surfaces

#         palette = THEME_HIGH_CONTRAST if high_contrast else THEME_DARK
#         self._surfaces = {
#             "score_trend": self._render_score_trend(analytics_data.get("sessions", []), palette, size),
#             "accuracy_trend": self._render_accuracy_trend(analytics_data.get("sessions", []), palette, size),
#             "rt_trend": self._render_rt_trend(analytics_data.get("sessions", []), palette, size),
#             "game_comparison": self._render_game_comparison(analytics_data.get("by_game", []), palette, size),
#             "format_performance": self._render_format_performance(analytics_data.get("by_format", []), palette, size),
#             "adaptation_breakdown": self._render_adaptation_breakdown(analytics_data.get("adaptations", {}), palette, size),
#         }
#         self._cache_key = full_key
#         return self._surfaces

#     def _new_figure(
#         self, palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> Tuple[Any, Any]:
#         dpi = 100
#         fig, ax = plt.subplots(figsize=(size[0] / dpi, size[1] / dpi), dpi=dpi)
#         bg_hex = _hex(palette["card"])
#         text_hex = _hex(palette["text"])
#         sec_hex = _hex(palette["text_sec"])
#         border_hex = _hex(palette["border"])

#         fig.patch.set_facecolor(bg_hex)
#         ax.set_facecolor(bg_hex)
#         ax.tick_params(colors=sec_hex, labelsize=8)
#         ax.xaxis.label.set_color(sec_hex)
#         ax.yaxis.label.set_color(sec_hex)
#         ax.title.set_color(text_hex)
#         for spine in ax.spines.values():
#             spine.set_color(border_hex)
#             spine.set_linewidth(0.9)
#         ax.grid(True, linestyle="--", linewidth=0.5, color=border_hex, alpha=0.55)
#         return fig, ax

#     @staticmethod
#     def _fig_to_surface(fig: Any) -> pygame.Surface:
#         buf = io.BytesIO()
#         fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
#         plt.close(fig)
#         buf.seek(0)
#         surf = pygame.image.load(buf, "chart.png").convert()
#         buf.close()
#         return surf

#     def _empty_chart(
#         self, title: str, msg: str, palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         fig, ax = self._new_figure(palette, size)
#         ax.set_title(title, fontsize=10, fontweight="bold", loc="left", pad=8)
#         ax.set_xticks([])
#         ax.set_yticks([])
#         ax.grid(False)
#         ax.text(
#             0.5,
#             0.5,
#             msg,
#             ha="center",
#             va="center",
#             fontsize=9,
#             color=_hex(palette["text_sec"]),
#             transform=ax.transAxes,
#         )
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)

#     def _render_score_trend(
#         self, sessions: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         if not sessions:
#             return self._empty_chart(
#                 "Performance Score Over Time",
#                 "Play a session to chart score progression.",
#                 palette,
#                 size,
#             )
#         fig, ax = self._new_figure(palette, size)
#         xs = list(range(1, len(sessions) + 1))
#         ys = [int(s.get("score", 0)) for s in sessions]
#         c_cyan = _hex(palette["cyan"])
#         ax.plot(xs, ys, marker="o", markersize=4.5, linewidth=2.0, color=c_cyan)
#         ax.fill_between(xs, ys, color=c_cyan, alpha=0.14)
#         ax.set_title("Performance Score Over Time", fontsize=10, fontweight="bold", loc="left", pad=8)
#         ax.set_xlabel("Session #", fontsize=8)
#         ax.set_ylabel("Score", fontsize=8)
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)

#     def _render_accuracy_trend(
#         self, sessions: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         if not sessions:
#             return self._empty_chart(
#                 "Accuracy Trend (%)",
#                 "Complete rounds to track accuracy consistency.",
#                 palette,
#                 size,
#             )
#         fig, ax = self._new_figure(palette, size)
#         xs = list(range(1, len(sessions) + 1))
#         ys = [float(s.get("accuracy", 0.0)) for s in sessions]
#         c_ok = _hex(palette["success"])
#         ax.plot(xs, ys, marker="s", markersize=4.5, linewidth=2.0, color=c_ok)
#         ax.fill_between(xs, ys, color=c_ok, alpha=0.14)
#         ax.set_ylim(0, 105)
#         ax.set_title("Accuracy Trend (%)", fontsize=10, fontweight="bold", loc="left", pad=8)
#         ax.set_xlabel("Session #", fontsize=8)
#         ax.set_ylabel("Accuracy %", fontsize=8)
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)

#     def _render_rt_trend(
#         self, sessions: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         if not sessions:
#             return self._empty_chart(
#                 "Response-Time Trend (Seconds)",
#                 "Complete sessions to track reaction speed.",
#                 palette,
#                 size,
#             )
#         fig, ax = self._new_figure(palette, size)
#         xs = list(range(1, len(sessions) + 1))
#         ys = [float(s.get("average_response_time", 0.0)) for s in sessions]
#         c_warn = _hex(palette["warning"])
#         ax.plot(xs, ys, marker="^", markersize=5.0, linewidth=2.0, color=c_warn)
#         ax.fill_between(xs, ys, color=c_warn, alpha=0.14)
#         ax.set_title("Response-Time Trend (Lower = Faster)", fontsize=10, fontweight="bold", loc="left", pad=8)
#         ax.set_xlabel("Session #", fontsize=8)
#         ax.set_ylabel("Avg RT (s)", fontsize=8)
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)

#     def _render_game_comparison(
#         self, by_game: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         if not by_game:
#             return self._empty_chart(
#                 "Module Comparison (Avg Accuracy %)",
#                 "Try Memory, Logic, Focus, or Dual-Task to compare.",
#                 palette,
#                 size,
#             )
#         fig, ax = self._new_figure(palette, size)
#         labels = [str(g["game_type"]).replace(" ", "\n") for g in by_game]
#         accs = [float(g.get("avg_acc", 0.0)) for g in by_game]
#         colors = [
#             _hex(palette["cyan"]),
#             _hex(palette["purple"]),
#             _hex(palette["blue"]),
#             _hex(palette["warning"]),
#         ][: len(labels)]
#         bars = ax.bar(labels, accs, color=colors, width=0.48)
#         ax.set_ylim(0, 110)
#         ax.set_title("Module Comparison (Avg Accuracy %)", fontsize=10, fontweight="bold", loc="left", pad=8)
#         for bar, val in zip(bars, accs):
#             ax.text(
#                 bar.get_x() + bar.get_width() / 2,
#                 val + 2.5,
#                 f"{val:.0f}%",
#                 ha="center",
#                 va="bottom",
#                 fontsize=8,
#                 color=_hex(palette["text"]),
#             )
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)

#     def _render_format_performance(
#         self, by_format: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         if not by_format:
#             return self._empty_chart(
#                 "Accuracy by Challenge Format",
#                 "Play different formats to view per-format accuracy.",
#                 palette,
#                 size,
#             )
#         fig, ax = self._new_figure(palette, size)
#         top = by_format[:6]
#         labels = [str(item["label"])[:16] for item in top]
#         vals = [float(item.get("accuracy", 0.0)) for item in top]
#         y_pos = list(range(len(labels)))
#         bars = ax.barh(y_pos, vals, color=_hex(palette["blue"]), height=0.55)
#         ax.set_yticks(y_pos)
#         ax.set_yticklabels(labels, fontsize=8)
#         ax.invert_yaxis()
#         ax.set_xlim(0, 112)
#         ax.set_title("Accuracy by Challenge Format (%)", fontsize=10, fontweight="bold", loc="left", pad=8)
#         for bar, val in zip(bars, vals):
#             ax.text(
#                 val + 2.0,
#                 bar.get_y() + bar.get_height() / 2,
#                 f"{val:.0f}%",
#                 ha="left",
#                 va="center",
#                 fontsize=8,
#                 color=_hex(palette["text"]),
#             )
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)

#     def _render_adaptation_breakdown(
#         self, adaptations: Dict[str, int], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
#     ) -> pygame.Surface:
#         accepted = int(adaptations.get("accepted", 0))
#         rejected = int(adaptations.get("rejected", 0))
#         changed = int(adaptations.get("changed", 0))
#         if accepted + rejected + changed == 0:
#             return self._empty_chart(
#                 "Adaptation Decisions",
#                 "No adaptive recommendations logged yet.",
#                 palette,
#                 size,
#             )
#         fig, ax = self._new_figure(palette, size)
#         cats = ["Accepted", "Kept Current", "Chose Alt"]
#         counts = [accepted, rejected, changed]
#         cols = [_hex(palette["success"]), _hex(palette["warning"]), _hex(palette["purple"])]
#         bars = ax.bar(cats, counts, color=cols, width=0.45)
#         ax.set_ylim(0, max(counts) + 1.5)
#         ax.set_title("Adaptive Engine Decisions", fontsize=10, fontweight="bold", loc="left", pad=8)
#         for bar, val in zip(bars, counts):
#             ax.text(
#                 bar.get_x() + bar.get_width() / 2,
#                 val + 0.15,
#                 str(val),
#                 ha="center",
#                 va="bottom",
#                 fontsize=9,
#                 fontweight="bold",
#                 color=_hex(palette["text"]),
#             )
#         fig.tight_layout(pad=1.0)
#         return self._fig_to_surface(fig)


# def get_daily_challenge_for_date(today: Optional[date] = None) -> Dict[str, Any]:
#     """Deterministically selects one daily cognitive challenge based on YYYY-MM-DD."""
#     d = today or date.today()
#     pool: List[Dict[str, Any]] = [
#         {
#             "id": "daily_mm_seq",
#             "title": "Sequential Recall Sprint",
#             "game_type": "Memory Matrix",
#             "game_state": "memory_matrix",
#             "format_key": "sequential_recall",
#             "bonus_xp": 120,
#             "desc": "Complete a Sequential Recall session in Memory Matrix (+120 Bonus XP).",
#         },
#         {
#             "id": "daily_ll_sym",
#             "title": "Symbolic Pattern Decipher",
#             "game_type": "Logic Lab",
#             "game_state": "logic_lab",
#             "format_key": "symbolic_pattern",
#             "bonus_xp": 120,
#             "desc": "Solve dual shape+color cycles in Logic Lab Symbolic Pattern (+120 Bonus XP).",
#         },
#         {
#             "id": "daily_fr_rule",
#             "title": "Mid-Wave Rule Shift",
#             "game_type": "Focus Rush",
#             "game_state": "focus_rush",
#             "format_key": "changing_rule",
#             "bonus_xp": 120,
#             "desc": "Adapt cleanly to a mid-wave target rule switch in Focus Rush (+120 Bonus XP).",
#         },
#         {
#             "id": "daily_dt_mem",
#             "title": "Dual-Task: Memory + Symbol",
#             "game_type": "Dual-Task",
#             "game_state": "dual_task",
#             "format_key": "memory_symbol",
#             "bonus_xp": 150,
#             "desc": "Complete a Dual-Task Memory + Symbol mission (+150 Bonus XP).",
#         },
#         {
#             "id": "daily_mm_dist",
#             "title": "Distractor Grid Filter",
#             "game_type": "Memory Matrix",
#             "game_state": "memory_matrix",
#             "format_key": "distractor_memory",
#             "bonus_xp": 120,
#             "desc": "Recall Cyan Diamonds while ignoring Amber Triangle lures (+120 Bonus XP).",
#         },
#         {
#             "id": "daily_ll_grid",
#             "title": "3x3 Matrix Deduction",
#             "game_type": "Logic Lab",
#             "game_state": "logic_lab",
#             "format_key": "missing_number",
#             "bonus_xp": 120,
#             "desc": "Complete a Missing Number 3x3 matrix run in Logic Lab (+120 Bonus XP).",
#         },
#     ]
#     idx = (d.year * 372 + d.month * 31 + d.day) % len(pool)
#     selected = dict(pool[idx])
#     selected["date_str"] = d.isoformat()
#     return selected
"""Offline Matplotlib (Agg backend) chart renderer with signature-based Surface caching."""

from datetime import date
import io
from typing import Any, Dict, List, Optional, Tuple
import pygame

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

from core.constants import THEME_DARK, THEME_HIGH_CONTRAST


def _hex(rgb: Tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _pretty_label(raw: str) -> str:
    return str(raw).replace("_", " ").title()


class AnalyticsChartCache:
    """Renders and caches pygame Surfaces for 6 cognitive telemetry charts per player signature."""

    def __init__(self) -> None:
        self._cache_key: Optional[Tuple[Any, ...]] = None
        self._surfaces: Dict[str, pygame.Surface] = {}

    def get_charts(
        self,
        player_id: int,
        data_signature: Tuple[Any, ...],
        analytics_data: Dict[str, Any],
        high_contrast: bool = False,
        size: Tuple[int, int] = (540, 232),
    ) -> Dict[str, pygame.Surface]:
        full_key = (player_id, data_signature, high_contrast, size)
        if self._cache_key == full_key and self._surfaces:
            return self._surfaces

        palette = THEME_HIGH_CONTRAST if high_contrast else THEME_DARK
        self._surfaces = {
            "score_trend": self._render_score_trend(analytics_data.get("sessions", []), palette, size),
            "accuracy_trend": self._render_accuracy_trend(analytics_data.get("sessions", []), palette, size),
            "rt_trend": self._render_rt_trend(analytics_data.get("sessions", []), palette, size),
            "game_comparison": self._render_game_comparison(analytics_data.get("by_game", []), palette, size),
            "format_performance": self._render_format_performance(analytics_data.get("by_format", []), palette, size),
            "adaptation_breakdown": self._render_adaptation_breakdown(analytics_data.get("adaptations", {}), palette, size),
        }
        self._cache_key = full_key
        return self._surfaces

    def _new_figure(
        self, palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> Tuple[Any, Any]:
        dpi = 100
        fig, ax = plt.subplots(figsize=(size[0] / dpi, size[1] / dpi), dpi=dpi)
        bg_hex = _hex(palette["card"])
        text_hex = _hex(palette["text"])
        sec_hex = _hex(palette["text_sec"])
        border_hex = _hex(palette["border"])

        fig.patch.set_facecolor(bg_hex)
        ax.set_facecolor(bg_hex)
        ax.tick_params(colors=sec_hex, labelsize=8)
        ax.xaxis.label.set_color(sec_hex)
        ax.yaxis.label.set_color(sec_hex)
        ax.title.set_color(text_hex)
        for spine in ax.spines.values():
            spine.set_color(border_hex)
            spine.set_linewidth(0.9)
        ax.grid(True, linestyle="--", linewidth=0.5, color=border_hex, alpha=0.55)
        return fig, ax

    @staticmethod
    def _fig_to_surface(fig: Any) -> pygame.Surface:
        buf = io.BytesIO()
        fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
        plt.close(fig)
        buf.seek(0)
        surf = pygame.image.load(buf, "chart.png").convert()
        buf.close()
        return surf

    def _empty_chart(
        self, title: str, msg: str, palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        fig, ax = self._new_figure(palette, size)
        ax.set_title(title, fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        ax.text(
            0.5,
            0.5,
            msg,
            ha="center",
            va="center",
            fontsize=9,
            color=_hex(palette["text_sec"]),
            transform=ax.transAxes,
        )
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)

    def _render_score_trend(
        self, sessions: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        if not sessions:
            return self._empty_chart(
                "Score Progression",
                "Play a session to chart score progression.",
                palette,
                size,
            )
        fig, ax = self._new_figure(palette, size)
        xs = list(range(1, len(sessions) + 1))
        ys = [int(s.get("score", 0)) for s in sessions]
        c_cyan = _hex(palette["cyan"])
        ax.plot(xs, ys, marker="o", markersize=4.5, linewidth=2.0, color=c_cyan)
        ax.fill_between(xs, ys, color=c_cyan, alpha=0.14)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_title("Score Progression", fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        ax.set_xlabel("Session", fontsize=8)
        ax.set_ylabel("Score", fontsize=8)
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)

    def _render_accuracy_trend(
        self, sessions: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        if not sessions:
            return self._empty_chart(
                "Accuracy Trend (%)",
                "Complete rounds to track accuracy.",
                palette,
                size,
            )
        fig, ax = self._new_figure(palette, size)
        xs = list(range(1, len(sessions) + 1))
        ys = [float(s.get("accuracy", 0.0)) for s in sessions]
        c_ok = _hex(palette["success"])
        ax.plot(xs, ys, marker="s", markersize=4.5, linewidth=2.0, color=c_ok)
        ax.fill_between(xs, ys, color=c_ok, alpha=0.14)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylim(0, 105)
        ax.set_title("Accuracy Trend (%)", fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        ax.set_xlabel("Session", fontsize=8)
        ax.set_ylabel("Accuracy %", fontsize=8)
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)

    def _render_rt_trend(
        self, sessions: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        if not sessions:
            return self._empty_chart(
                "Response Time (s)",
                "Complete sessions to track speed.",
                palette,
                size,
            )
        fig, ax = self._new_figure(palette, size)
        xs = list(range(1, len(sessions) + 1))
        ys = [float(s.get("average_response_time", 0.0)) for s in sessions]
        c_warn = _hex(palette["warning"])
        ax.plot(xs, ys, marker="^", markersize=5.0, linewidth=2.0, color=c_warn)
        ax.fill_between(xs, ys, color=c_warn, alpha=0.14)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_title("Response Time (Lower = Faster)", fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        ax.set_xlabel("Session", fontsize=8)
        ax.set_ylabel("Avg RT (s)", fontsize=8)
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)

    def _render_game_comparison(
        self, by_game: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        if not by_game:
            return self._empty_chart(
                "Module Accuracy (%)",
                "Play modules to compare accuracy.",
                palette,
                size,
            )
        fig, ax = self._new_figure(palette, size)
        labels = [str(g["game_type"]).replace(" ", "\n") for g in by_game]
        accs = [float(g.get("avg_acc", 0.0)) for g in by_game]
        colors = [
            _hex(palette["cyan"]),
            _hex(palette["purple"]),
            _hex(palette["blue"]),
            _hex(palette["warning"]),
        ][: len(labels)]
        bars = ax.bar(labels, accs, color=colors, width=0.45)
        ax.set_ylim(0, 112)
        ax.set_title("Module Accuracy (%)", fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        for bar, val in zip(bars, accs):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 2.5,
                f"{val:.0f}%",
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color=_hex(palette["text"]),
            )
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)

    def _render_format_performance(
        self, by_format: List[Dict[str, Any]], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        if not by_format:
            return self._empty_chart(
                "Format Accuracy (%)",
                "Play formats to view mastery.",
                palette,
                size,
            )
        fig, ax = self._new_figure(palette, size)
        top = by_format[:6]
        labels = [_pretty_label(item["label"])[:18] for item in top]
        vals = [float(item.get("accuracy", 0.0)) for item in top]
        y_pos = list(range(len(labels)))
        bars = ax.barh(y_pos, vals, color=_hex(palette["blue"]), height=0.52)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8)
        ax.invert_yaxis()
        ax.set_xlim(0, 114)
        ax.set_title("Format Accuracy (%)", fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        for bar, val in zip(bars, vals):
            ax.text(
                val + 2.0,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.0f}%",
                ha="left",
                va="center",
                fontsize=8,
                fontweight="bold",
                color=_hex(palette["text"]),
            )
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)

    def _render_adaptation_breakdown(
        self, adaptations: Dict[str, int], palette: Dict[str, Tuple[int, int, int]], size: Tuple[int, int]
    ) -> pygame.Surface:
        accepted = int(adaptations.get("accepted", 0))
        rejected = int(adaptations.get("rejected", 0))
        changed = int(adaptations.get("changed", 0))
        if accepted + rejected + changed == 0:
            return self._empty_chart(
                "Adaptive Decisions",
                "No adaptive recommendations logged yet.",
                palette,
                size,
            )
        fig, ax = self._new_figure(palette, size)
        cats = ["Accepted", "Kept Current", "Chose Alt"]
        counts = [accepted, rejected, changed]
        cols = [_hex(palette["success"]), _hex(palette["warning"]), _hex(palette["purple"])]
        bars = ax.bar(cats, counts, color=cols, width=0.45)
        ax.set_ylim(0, max(counts) + 1.5)
        ax.set_title("Adaptive Decisions", fontsize=10, fontweight="bold", loc="left", pad=8, color=_hex(palette["text"]))
        for bar, val in zip(bars, counts):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 0.15,
                str(val),
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                color=_hex(palette["text"]),
            )
        fig.tight_layout(pad=1.0)
        return self._fig_to_surface(fig)


def get_daily_challenge_for_date(today: Optional[date] = None) -> Dict[str, Any]:
    """Deterministically selects one daily cognitive challenge based on YYYY-MM-DD."""
    d = today or date.today()
    pool: List[Dict[str, Any]] = [
        {
            "id": "daily_mm_seq",
            "title": "Sequential Recall Sprint",
            "game_type": "Memory Matrix",
            "game_state": "memory_matrix",
            "format_key": "sequential_recall",
            "bonus_xp": 120,
            "desc": "Complete a Sequential Recall session in Memory Matrix (+120 XP).",
        },
        {
            "id": "daily_ll_sym",
            "title": "Symbolic Pattern Decipher",
            "game_type": "Logic Lab",
            "game_state": "logic_lab",
            "format_key": "symbolic_pattern",
            "bonus_xp": 120,
            "desc": "Solve dual shape+color cycles in Logic Lab (+120 XP).",
        },
        {
            "id": "daily_fr_rule",
            "title": "Mid-Wave Rule Shift",
            "game_type": "Focus Rush",
            "game_state": "focus_rush",
            "format_key": "changing_rule",
            "bonus_xp": 120,
            "desc": "Adapt cleanly to a mid-wave target rule switch in Focus Rush (+120 XP).",
        },
        {
            "id": "daily_dt_mem",
            "title": "Dual-Task: Memory + Symbol",
            "game_type": "Dual-Task",
            "game_state": "dual_task",
            "format_key": "memory_symbol",
            "bonus_xp": 150,
            "desc": "Complete a Dual-Task Memory + Symbol mission (+150 XP).",
        },
        {
            "id": "daily_mm_dist",
            "title": "Distractor Grid Filter",
            "game_type": "Memory Matrix",
            "game_state": "memory_matrix",
            "format_key": "distractor_memory",
            "bonus_xp": 120,
            "desc": "Recall Cyan Diamonds while ignoring Amber lures (+120 XP).",
        },
        {
            "id": "daily_ll_grid",
            "title": "3x3 Matrix Deduction",
            "game_type": "Logic Lab",
            "game_state": "logic_lab",
            "format_key": "missing_number",
            "bonus_xp": 120,
            "desc": "Complete a Missing Number 3x3 matrix run in Logic Lab (+120 XP).",
        },
    ]
    idx = (d.year * 372 + d.month * 31 + d.day) % len(pool)
    selected = dict(pool[idx])
    selected["date_str"] = d.isoformat()
    return selected