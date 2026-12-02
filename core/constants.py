# """Application-wide constants, palette definitions, screen states, and achievements catalog."""

# from typing import Dict, List, Tuple

# APP_TITLE = "MindShift AI"
# APP_SUBTITLE = "Adaptive Cognitive Skill Training & Personalized Challenge Engine"
# APP_VERSION = "2.0.0"

# WINDOW_WIDTH = 1280
# WINDOW_HEIGHT = 720
# FPS = 60
# SIDEBAR_WIDTH = 248

# # Screen States
# STATE_SPLASH = "splash"
# STATE_PROFILE = "profile"
# STATE_DASHBOARD = "dashboard"
# STATE_SETTINGS = "settings"
# STATE_INSTRUCTIONS = "instructions"
# STATE_MEMORY_MATRIX = "memory_matrix"
# STATE_LOGIC_LAB = "logic_lab"
# STATE_FOCUS_RUSH = "focus_rush"
# STATE_DUAL_TASK = "dual_task"
# STATE_RESULTS = "results"
# STATE_ADAPTATION_HISTORY = "adaptation_history"
# STATE_ANALYTICS = "analytics"
# STATE_ACHIEVEMENTS = "achievements"

# # Play Modes
# PLAY_MODE_ADAPTIVE = "adaptive"
# PLAY_MODE_TRAINING = "training"
# PLAY_MODE_CHALLENGE = "challenge"

# # Animation & Transition Timings
# TRANSITION_DURATION = 0.24
# TOAST_DURATION = 2.8

# # Dark Theme Palette
# THEME_DARK: Dict[str, Tuple[int, int, int]] = {
#     "bg": (11, 18, 32),           # #0B1220
#     "secondary": (19, 28, 49),    # #131C31
#     "card": (25, 37, 64),         # #192540
#     "card_hover": (33, 48, 82),   # #213052
#     "border": (46, 65, 108),      # #2E416C
#     "blue": (59, 130, 246),       # #3B82F6
#     "cyan": (6, 182, 212),        # #06B6D4
#     "purple": (139, 92, 246),     # #8B5CF6
#     "success": (16, 185, 129),    # #10B981
#     "warning": (245, 158, 11),    # #F59E0B
#     "error": (239, 68, 68),       # #EF4444
#     "text": (248, 250, 252),      # #F8FAFC
#     "text_sec": (148, 163, 184),  # #94A3B8
#     "text_muted": (100, 116, 139),
# }

# # High-Contrast Accessible Theme Palette
# THEME_HIGH_CONTRAST: Dict[str, Tuple[int, int, int]] = {
#     "bg": (6, 9, 16),
#     "secondary": (14, 20, 34),
#     "card": (20, 28, 48),
#     "card_hover": (32, 44, 72),
#     "border": (110, 145, 210),
#     "blue": (96, 165, 250),
#     "cyan": (34, 211, 238),
#     "purple": (167, 139, 250),
#     "success": (52, 211, 153),
#     "warning": (251, 191, 36),
#     "error": (248, 113, 113),
#     "text": (255, 255, 255),
#     "text_sec": (215, 224, 238),
#     "text_muted": (165, 180, 202),
# }

# # 12 Persistent Achievements Catalog
# ACHIEVEMENTS_CATALOG: List[Dict[str, str]] = [
#     {
#         "title": "First Step",
#         "desc": "Complete your very first training or challenge session.",
#         "accent": "cyan",
#         "shape": "diamond",
#     },
#     {
#         "title": "Adaptive Mindset",
#         "desc": "Accept your first Adaptive Challenge Engine recommendation.",
#         "accent": "purple",
#         "shape": "diamond",
#     },
#     {
#         "title": "5x Hot Streak",
#         "desc": "Reach a 5-response correct streak inside any cognitive module.",
#         "accent": "warning",
#         "shape": "triangle",
#     },
#     {
#         "title": "Flawless Precision",
#         "desc": "Finish any full session with 100% accuracy.",
#         "accent": "success",
#         "shape": "circle",
#     },
#     {
#         "title": "Format Explorer",
#         "desc": "Try all 9 core formats across Memory Matrix, Logic Lab, and Focus Rush.",
#         "accent": "blue",
#         "shape": "square",
#     },
#     {
#         "title": "Divided Attention Specialist",
#         "desc": "Complete a Dual-Task mission pairing primary and secondary tasks.",
#         "accent": "warning",
#         "shape": "diamond",
#     },
#     {
#         "title": "Daily Challenger",
#         "desc": "Complete today's deterministic Daily Challenge for bonus XP.",
#         "accent": "success",
#         "shape": "triangle",
#     },
#     {
#         "title": "Memory Architect",
#         "desc": "Score 1,200+ points in a single Memory Matrix session.",
#         "accent": "cyan",
#         "shape": "square",
#     },
#     {
#         "title": "Logic Virtuoso",
#         "desc": "Score 1,200+ points in a single Logic Lab session.",
#         "accent": "purple",
#         "shape": "diamond",
#     },
#     {
#         "title": "Reflex Vanguard",
#         "desc": "Score 1,200+ points in a single Focus Rush session.",
#         "accent": "blue",
#         "shape": "triangle",
#     },
#     {
#         "title": "Dedicated Learner",
#         "desc": "Complete 10 total sessions across any cognitive module.",
#         "accent": "cyan",
#         "shape": "circle",
#     },
#     {
#         "title": "Level 5 Strategist",
#         "desc": "Reach Player Level 5 through accumulated XP and daily challenges.",
#         "accent": "success",
#         "shape": "diamond",
#     },
# ]
# # Typography
# FONT_FAMILIES: List[str] = ["Segoe UI", "Inter", "Arial", "Helvetica", "DejaVu Sans"]
# MONO_FAMILIES: List[str] = ["Consolas", "Cascadia Mono", "Courier New", "DejaVu Sans Mono"]

# FONT_SIZES: Dict[str, int] = {
#     "xs": 14,
#     "sm": 16,
#     "md": 19,
#     "lg": 23,
#     "xl": 28,
#     "title": 34,
# }
# TEXT_SCALES: Dict[str, float] = {
#     "compact": 0.9,
#     "normal": 1.0,
#     "large": 1.15,
#     "xlarge": 1.28,
# }
# # Persistence & Default Settings
# DATA_DIR = "data"
# DB_FILE = "data/mindshift.db"
# SETTINGS_FILE = "data/settings.json"

# DEFAULT_SETTINGS: Dict[str, object] = {
#     "sound_enabled": True,
#     "animations": True,
#     "high_contrast": False,
#     "adaptive_suggestions": True,
#     "text_scale": "normal",
#     "tutorial_seen_memory_matrix": False,
#     "tutorial_seen_logic_lab": False,
#     "tutorial_seen_focus_rush": False,
# }

"""Application-wide constants, palette definitions, screen states, and achievements catalog."""

from typing import Any, Dict, List, Tuple

APP_TITLE = "MindShift AI"
APP_SUBTITLE = "Adaptive Cognitive Skill Training & Personalized Challenge Engine"
APP_VERSION = "2.0.0"

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60
SIDEBAR_WIDTH = 248
BORDER_RADIUS = 10

# Paths & Persistence
DATA_DIR = "Analytics"
DB_FILE = "Analytics/mindshift.db"
DB_PATH = DB_FILE
SETTINGS_FILE = "Analytics/settings.json"
SETTINGS_PATH = SETTINGS_FILE

# Screen States
STATE_SPLASH = "splash"
STATE_PROFILE = "profile"
STATE_DASHBOARD = "dashboard"
STATE_GAME_SELECT = "game_select"
STATE_SETTINGS = "settings"
STATE_INSTRUCTIONS = "instructions"
STATE_MEMORY_MATRIX = "memory_matrix"
STATE_LOGIC_LAB = "logic_lab"
STATE_FOCUS_RUSH = "focus_rush"
STATE_DUAL_TASK = "dual_task"
STATE_RESULTS = "results"
STATE_ADAPTATION_HISTORY = "adaptation_history"
STATE_ANALYTICS = "analytics"
STATE_ACHIEVEMENTS = "achievements"

# Play Modes (with backward-compatible aliases)
PLAY_MODE_ADAPTIVE = "adaptive"
PLAY_MODE_TRAINING = "training"
PLAY_MODE_CHALLENGE = "challenge"
MODE_ADAPTIVE = PLAY_MODE_ADAPTIVE
MODE_TRAINING = PLAY_MODE_TRAINING
MODE_CHALLENGE = PLAY_MODE_CHALLENGE

# Animation & Transition Timings
TRANSITION_DURATION = 0.24
TOAST_DURATION = 2.8

# Typography & Text Scaling
FONT_FAMILIES: List[str] = ["Segoe UI", "Inter", "Arial", "Helvetica", "DejaVu Sans"]
MONO_FAMILIES: List[str] = ["Consolas", "Cascadia Mono", "Courier New", "DejaVu Sans Mono"]

FONT_SIZES: Dict[str, int] = {
    "xs": 14,
    "sm": 16,
    "md": 19,
    "lg": 23,
    "xl": 28,
    "title": 34,
}

TEXT_SCALES: Dict[str, Dict[str, int]] = {
    "compact": {
        "xs": 12,
        "sm": 14,
        "md": 17,
        "lg": 21,
        "xl": 25,
        "title": 30,
    },
    "small": {
        "xs": 12,
        "sm": 14,
        "md": 17,
        "lg": 21,
        "xl": 25,
        "title": 30,
    },
    "normal": {
        "xs": 14,
        "sm": 16,
        "md": 19,
        "lg": 23,
        "xl": 28,
        "title": 34,
    },
    "medium": {
        "xs": 14,
        "sm": 16,
        "md": 19,
        "lg": 23,
        "xl": 28,
        "title": 34,
    },
    "large": {
        "xs": 16,
        "sm": 19,
        "md": 22,
        "lg": 27,
        "xl": 32,
        "title": 40,
    },
    "xlarge": {
        "xs": 18,
        "sm": 21,
        "md": 25,
        "lg": 30,
        "xl": 36,
        "title": 44,
    },
}


# Theme Identifiers & Default Palette
THEME_LIGHT_ID = "light"
THEME_HIGH_CONTRAST_ID = "high_contrast"

# Dark Theme Palette
THEME_DARK: Dict[str, Tuple[int, int, int]] = {
    "bg": (11, 18, 32),           # #0B1220
    "secondary": (19, 28, 49),    # #131C31
    "secondary_hover": (27, 40, 68),
    "card": (25, 37, 64),         # #192540
    "card_hover": (33, 48, 82),   # #213052
    "border": (46, 65, 108),      # #2E416C
    "blue": (59, 130, 246),       # #3B82F6
    "blue_hover": (37, 99, 235),
    "cyan": (6, 182, 212),        # #06B6D4
    "cyan_hover": (8, 145, 178),
    "purple": (139, 92, 246),     # #8B5CF6
    "purple_hover": (124, 58, 237),
    "success": (16, 185, 129),    # #10B981
    "success_hover": (5, 150, 105),
    "warning": (245, 158, 11),    # #F59E0B
    "warning_hover": (217, 119, 6),
    "error": (239, 68, 68),       # #EF4444
    "error_hover": (220, 38, 38),
    "text": (248, 250, 252),      # #F8FAFC
    "text_sec": (148, 163, 184),  # #94A3B8
    "text_muted": (100, 116, 139),
    "disabled": (51, 65, 85),
    "disabled_bg": (30, 41, 59),
    "disabled_fg": (100, 116, 139),
    "focus_ring": (56, 189, 248),
}

# Light Theme Palette
THEME_LIGHT: Dict[str, Tuple[int, int, int]] = {
    "bg": (241, 245, 249),
    "secondary": (226, 232, 240),
    "secondary_hover": (203, 213, 225),
    "card": (255, 255, 255),
    "card_hover": (241, 245, 249),
    "border": (203, 213, 225),
    "blue": (37, 99, 235),
    "blue_hover": (29, 78, 216),
    "cyan": (2, 132, 199),
    "cyan_hover": (3, 105, 161),
    "purple": (126, 34, 206),
    "purple_hover": (107, 33, 168),
    "success": (22, 163, 74),
    "success_hover": (21, 128, 61),
    "warning": (217, 119, 6),
    "warning_hover": (180, 83, 9),
    "error": (220, 38, 38),
    "error_hover": (185, 28, 28),
    "text": (15, 23, 42),
    "text_sec": (71, 85, 105),
    "text_muted": (100, 116, 139),
    "disabled": (148, 163, 184),
    "disabled_bg": (226, 232, 240),
    "disabled_fg": (148, 163, 184),
    "focus_ring": (2, 132, 199),
}

# High-Contrast Accessible Theme Palette
THEME_HIGH_CONTRAST: Dict[str, Tuple[int, int, int]] = {
    "bg": (6, 9, 16),
    "secondary": (14, 20, 34),
    "secondary_hover": (26, 36, 58),
    "card": (20, 28, 48),
    "card_hover": (32, 44, 72),
    "border": (110, 145, 210),
    "blue": (96, 165, 250),
    "blue_hover": (59, 130, 246),
    "cyan": (34, 211, 238),
    "cyan_hover": (6, 182, 212),
    "purple": (167, 139, 250),
    "purple_hover": (139, 92, 246),
    "success": (52, 211, 153),
    "success_hover": (16, 185, 129),
    "warning": (251, 191, 36),
    "warning_hover": (245, 158, 11),
    "error": (248, 113, 113),
    "error_hover": (239, 68, 68),
    "text": (255, 255, 255),
    "text_sec": (215, 224, 238),
    "text_muted": (165, 180, 202),
    "disabled": (75, 85, 99),
    "disabled_bg": (30, 41, 59),
    "disabled_fg": (148, 163, 184),
    "focus_ring": (255, 255, 0),
}

THEME_DEFAULT = THEME_DARK

THEMES: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "dark": THEME_DARK,
    "light": THEME_LIGHT,
    "high_contrast": THEME_HIGH_CONTRAST,
}

# Default Settings
DEFAULT_SETTINGS: Dict[str, Any] = {
    "theme": THEME_DEFAULT,
    "sound_enabled": True,
    "sound_volume": 0.7,
    "animations": True,
    "high_contrast": False,
    "adaptive_suggestions": True,
    "text_scale": "medium",
    "tutorial_seen_memory_matrix": False,
    "tutorial_seen_logic_lab": False,
    "tutorial_seen_focus_rush": False,
    "tutorial_seen_dual_task": False,
}

# 12 Persistent Achievements Catalog
ACHIEVEMENTS_CATALOG: List[Dict[str, str]] = [
    {
        "title": "First Step",
        "desc": "Complete your very first training or challenge session.",
        "accent": "cyan",
        "shape": "diamond",
    },
    {
        "title": "Adaptive Mindset",
        "desc": "Accept your first Adaptive Challenge Engine recommendation.",
        "accent": "purple",
        "shape": "diamond",
    },
    {
        "title": "5x Hot Streak",
        "desc": "Reach a 5-response correct streak inside any cognitive module.",
        "accent": "warning",
        "shape": "triangle",
    },
    {
        "title": "Flawless Precision",
        "desc": "Finish any full session with 100% accuracy.",
        "accent": "success",
        "shape": "circle",
    },
    {
        "title": "Format Explorer",
        "desc": "Try all 9 core formats across Memory Matrix, Logic Lab, and Focus Rush.",
        "accent": "blue",
        "shape": "square",
    },
    {
        "title": "Divided Attention Specialist",
        "desc": "Complete a Dual-Task mission pairing primary and secondary tasks.",
        "accent": "warning",
        "shape": "diamond",
    },
    {
        "title": "Daily Challenger",
        "desc": "Complete today's deterministic Daily Challenge for bonus XP.",
        "accent": "success",
        "shape": "triangle",
    },
    {
        "title": "Memory Architect",
        "desc": "Score 1,200+ points in a single Memory Matrix session.",
        "accent": "cyan",
        "shape": "square",
    },
    {
        "title": "Logic Virtuoso",
        "desc": "Score 1,200+ points in a single Logic Lab session.",
        "accent": "purple",
        "shape": "diamond",
    },
    {
        "title": "Reflex Vanguard",
        "desc": "Score 1,200+ points in a single Focus Rush session.",
        "accent": "blue",
        "shape": "triangle",
    },
    {
        "title": "Dedicated Learner",
        "desc": "Complete 10 total sessions across any cognitive module.",
        "accent": "cyan",
        "shape": "circle",
    },
    {
        "title": "Level 5 Strategist",
        "desc": "Reach Player Level 5 through accumulated XP and daily challenges.",
        "accent": "success",
        "shape": "diamond",
    },
]