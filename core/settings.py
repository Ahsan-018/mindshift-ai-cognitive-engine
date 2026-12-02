"""Persistent settings manager with validation and immediate theme resolution."""

import json
import os
from typing import Any, Dict

from core.constants import (
    SETTINGS_FILE,
    TEXT_SCALES,
    THEME_DEFAULT,
    THEME_HIGH_CONTRAST,
)


DEFAULT_SETTINGS: Dict[str, Any] = {
    "sound": True,
    "music": True,
    "volume": 0.75,
    "high_contrast": False,
    "text_size": "medium",  # "small" | "medium" | "large"
    "animations": True,
    "adaptive_suggestions": True,
    "last_player_id": None,
    "tutorial_seen_memory_matrix": False,
    "tutorial_seen_logic_lab": False,
    "tutorial_seen_focus_rush": False,
}


class SettingsManager:
    """Loads, validates, and persists user accessibility & audio preferences."""

    def __init__(self, filepath: str = SETTINGS_FILE) -> None:
        self.filepath = filepath
        self.data: Dict[str, Any] = dict(DEFAULT_SETTINGS)
        self.load()

    def load(self) -> None:
        """Load settings from JSON safely, falling back to defaults on error."""
        if not os.path.exists(self.filepath):
            self.save()
            return
        try:
            with open(self.filepath, "r", encoding="utf-8") as fh:
                loaded = json.load(fh)
            if isinstance(loaded, dict):
                for key, default_val in DEFAULT_SETTINGS.items():
                    if key in loaded:
                        self.data[key] = self._validate(key, loaded[key], default_val)
        except Exception:
            self.data = dict(DEFAULT_SETTINGS)
            self.save()

    def save(self) -> None:
        """Persist current settings to disk safely."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as fh:
                json.dump(self.data, fh, indent=2)
        except Exception:
            pass

    @staticmethod
    def _validate(key: str, value: Any, default_val: Any) -> Any:
        if key in (
            "sound",
            "music",
            "high_contrast",
            "animations",
            "adaptive_suggestions",
            "tutorial_seen_memory_matrix",
            "tutorial_seen_logic_lab",
            "tutorial_seen_focus_rush",
        ):
            return bool(value)
        if key == "volume":
            try:
                v = float(value)
                return max(0.0, min(1.0, v))
            except (TypeError, ValueError):
                return default_val
        if key == "text_size":
            return value if value in TEXT_SCALES else default_val
        if key == "last_player_id":
            return value if (value is None or isinstance(value, int)) else default_val
        return value

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any, auto_save: bool = True) -> None:
        if key in DEFAULT_SETTINGS:
            self.data[key] = self._validate(key, value, DEFAULT_SETTINGS[key])
            if auto_save:
                self.save()

    def reset_defaults(self) -> None:
        last_id = self.data.get("last_player_id")
        self.data = dict(DEFAULT_SETTINGS)
        self.data["last_player_id"] = last_id
        self.save()

    @property
    def theme(self) -> Dict[str, Any]:
        return THEME_HIGH_CONTRAST if self.data.get("high_contrast") else THEME_DEFAULT

    @property
    def font_scale(self) -> Dict[str, int]:
        size_key = self.data.get("text_size", "medium")
        return TEXT_SCALES.get(size_key, TEXT_SCALES["medium"])