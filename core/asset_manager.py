"""Cached font, logo, background, and rounded surface generator."""

from typing import Dict, Tuple
import pygame

from core.constants import (
    FONT_FAMILIES,
    MONO_FAMILIES,
    TEXT_SCALES,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from core.settings import SettingsManager


class AssetManager:
    """Loads and caches all fonts and pre-rendered surfaces once."""

    def __init__(self, settings: SettingsManager) -> None:
        self.settings = settings
        self._fonts: Dict[Tuple[str, str, bool, bool], pygame.font.Font] = {}
        self._surfaces: Dict[Tuple, pygame.Surface] = {}
        self._font_name = self._resolve_font(FONT_FAMILIES)
        self._mono_name = self._resolve_font(MONO_FAMILIES)
        self._prebuild_fonts()

    @staticmethod
    def _resolve_font(candidates) -> str:
        available = {f.lower(): f for f in pygame.font.get_fonts()}
        for cand in candidates:
            key = cand.lower().replace(" ", "")
            if key in available:
                return cand
        return pygame.font.get_default_font()

    def _prebuild_fonts(self) -> None:
        """Pre-cache all text size combinations so runtime never constructs fonts."""
        for size_tier, mapping in TEXT_SCALES.items():
            for role, px in mapping.items():
                for bold in (False, True):
                    for mono in (False, True):
                        self._load_font(size_tier, role, px, bold, mono)

    def _load_font(
        self, size_tier: str, role: str, px: int, bold: bool, mono: bool
    ) -> pygame.font.Font:
        key = (size_tier, role, bold, mono)
        if key not in self._fonts:
            family = self._mono_name if mono else self._font_name
            font = pygame.font.SysFont(family, px, bold=bold)
            self._fonts[key] = font
        return self._fonts[key]

    def get_font(
        self, role: str = "md", bold: bool = False, mono: bool = False
    ) -> pygame.font.Font:
        tier = self.settings.get("text_size", "medium")
        if tier not in TEXT_SCALES:
            tier = "medium"
        if role not in TEXT_SCALES[tier]:
            role = "md"
        key = (tier, role, bold, mono)
        if key not in self._fonts:
            px = TEXT_SCALES[tier][role]
            return self._load_font(tier, role, px, bold, mono)
        return self._fonts[key]

    def clear_surface_cache(self) -> None:
        """Clear cached surfaces when theme/high-contrast changes."""
        self._surfaces.clear()

    def get_background(self, high_contrast: bool) -> pygame.Surface:
        """Pre-rendered subtle futuristic grid background surface."""
        key = ("bg", high_contrast)
        if key in self._surfaces:
            return self._surfaces[key]

        theme = self.settings.theme
        surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
        surf.fill(theme["bg"])

        if not high_contrast:
            # Subtle geometric grid + top radial glow accent
            grid_color = (18, 28, 52)
            step = 48
            for x in range(0, WINDOW_WIDTH, step):
                pygame.draw.line(surf, grid_color, (x, 0), (x, WINDOW_HEIGHT), 1)
            for y in range(0, WINDOW_HEIGHT, step):
                pygame.draw.line(surf, grid_color, (0, y), (WINDOW_WIDTH, y), 1)

            # Soft header accent bar
            accent_bar = pygame.Surface((WINDOW_WIDTH, 3)).convert()
            accent_bar.fill(theme["blue"])
            surf.blit(accent_bar, (0, 0))
        else:
            pygame.draw.rect(
                surf, theme["border"], (0, 0, WINDOW_WIDTH, WINDOW_HEIGHT), 2
            )

        self._surfaces[key] = surf
        return surf

    def get_rounded_panel(
        self,
        width: int,
        height: int,
        fill_color: Tuple[int, int, int],
        border_color: Tuple[int, int, int],
        border_width: int = 1,
        radius: int = 12,
    ) -> pygame.Surface:
        """Pre-render and cache rounded card/panel surfaces with convert_alpha()."""
        width = max(4, int(width))
        height = max(4, int(height))
        key = ("panel", width, height, fill_color, border_color, border_width, radius)
        if key in self._surfaces:
            return self._surfaces[key]

        surf = pygame.Surface((width, height), pygame.SRCALPHA).convert_alpha()
        rect = pygame.Rect(0, 0, width, height)
        pygame.draw.rect(surf, fill_color, rect, border_radius=radius)
        if border_width > 0:
            pygame.draw.rect(
                surf, border_color, rect, width=border_width, border_radius=radius
            )

        self._surfaces[key] = surf
        return surf

    def get_logo(self, size: int = 84) -> pygame.Surface:
        """Pre-render the MindShift 2.0 geometric neural-shift emblem."""
        hc = bool(self.settings.get("high_contrast"))
        key = ("logo", size, hc)
        if key in self._surfaces:
            return self._surfaces[key]

        theme = self.settings.theme
        surf = pygame.Surface((size, size), pygame.SRCALPHA).convert_alpha()
        center = size // 2
        outer_r = size // 2 - 4

        # Outer hexagonal badge
        import math

        pts_outer = []
        pts_inner = []
        for i in range(6):
            angle = math.radians(60 * i - 30)
            pts_outer.append(
                (
                    center + int(outer_r * math.cos(angle)),
                    center + int(outer_r * math.sin(angle)),
                )
            )
            pts_inner.append(
                (
                    center + int((outer_r * 0.62) * math.cos(angle)),
                    center + int((outer_r * 0.62) * math.sin(angle)),
                )
            )

        pygame.draw.polygon(surf, theme["card"], pts_outer)
        pygame.draw.polygon(surf, theme["cyan"], pts_outer, width=3)
        pygame.draw.polygon(surf, theme["blue"], pts_inner, width=2)

        # Shift chevron arrows inside
        offset = max(6, size // 8)
        pygame.draw.line(
            surf,
            theme["text"],
            (center - offset, center - offset // 2),
            (center + offset // 2, center - offset // 2),
            3,
        )
        pygame.draw.line(
            surf,
            theme["cyan"],
            (center - offset // 2, center + offset // 2),
            (center + offset, center + offset // 2),
            3,
        )
        pygame.draw.circle(surf, theme["purple"], (center, center), max(4, size // 14))

        self._surfaces[key] = surf
        return surf