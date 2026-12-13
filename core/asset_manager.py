"""Cached font, logo, background, and rounded surface generator."""

import math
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


def _shade(color: Tuple[int, int, int], factor: float) -> Tuple[int, int, int]:
    """Adjusts RGB channel values smoothly while clamping to [0, 255]."""
    return (
        max(0, min(255, int(round(color[0] * factor)))),
        max(0, min(255, int(round(color[1] * factor)))),
        max(0, min(255, int(round(color[2] * factor)))),
    )


def _blend(
    c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float
) -> Tuple[int, int, int]:
    """Linearly blends two RGB colors by ratio t in [0.0, 1.0]."""
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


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
            grid_color = (18, 28, 52)
            step = 48
            for x in range(0, WINDOW_WIDTH, step):
                pygame.draw.line(surf, grid_color, (x, 0), (x, WINDOW_HEIGHT), 1)
            for y in range(0, WINDOW_HEIGHT, step):
                pygame.draw.line(surf, grid_color, (0, y), (WINDOW_WIDTH, y), 1)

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
        """Pre-render a professional 3D isometric neural-cube & orbital emblem."""
        size = max(16, int(size))
        hc = bool(self.settings.get("high_contrast"))
        key = ("logo_3d_pro", size, hc)
        if key in self._surfaces:
            return self._surfaces[key]

        theme = self.settings.theme
        scale = 3
        hi_sz = size * scale
        hi = pygame.Surface((hi_sz, hi_sz), pygame.SRCALPHA)

        cx = hi_sz * 0.5
        cy = hi_sz * 0.5
        r_outer = hi_sz * 0.44

        cyan = theme["cyan"]
        purple = theme["purple"]
        blue = theme["blue"]
        bright_cyan = _blend(cyan, (255, 255, 255), 0.35)
        bright_purple = _blend(purple, (255, 255, 255), 0.30)

        # 1. Soft radial ambient aura behind emblem
        for ring in range(5, 0, -1):
            frac = ring / 5.0
            rad = int(r_outer * (0.65 + 0.35 * frac))
            alpha = int(18 * (1.0 - frac * 0.65))
            aura_col = _blend(blue, cyan, 1.0 - frac)
            pygame.draw.circle(hi, (*aura_col, alpha), (int(cx), int(cy)), rad)

        # 2. Tilted 3D orbital ring (back half first for real depth)
        orbit_w = r_outer * 1.04
        orbit_h = r_outer * 0.44
        tilt_rad = math.radians(-26.0)
        cos_t = math.cos(tilt_rad)
        sin_t = math.sin(tilt_rad)

        def rot_pt(px: float, py: float) -> Tuple[float, float]:
            dx = px - cx
            dy = py - cy
            return (cx + dx * cos_t - dy * sin_t, cy + dx * sin_t + dy * cos_t)

        back_pts = []
        front_pts = []
        steps = 48
        for i in range(steps + 1):
            ang = 2.0 * math.pi * (i / steps)
            lx = cx + orbit_w * math.cos(ang)
            ly = cy + orbit_h * math.sin(ang)
            rx, ry = rot_pt(lx, ly)
            if math.sin(ang) < 0:
                back_pts.append((rx, ry))
            else:
                front_pts.append((rx, ry))

        ring_thick = max(3, int(round(2.4 * scale)))
        if len(back_pts) > 1:
            pygame.draw.lines(hi, (*_shade(purple, 0.78), 165), False, back_pts, ring_thick)

        # 3. 3D Isometric Cube (Top, Left, Right faces + subtle drop shadow)
        cube_r = r_outer * 0.56
        top_pt = (cx, cy - cube_r * 0.96)
        upper_r = (cx + cube_r * 0.84, cy - cube_r * 0.44)
        lower_r = (cx + cube_r * 0.84, cy + cube_r * 0.54)
        bot_pt = (cx, cy + cube_r * 1.04)
        lower_l = (cx - cube_r * 0.84, cy + cube_r * 0.54)
        upper_l = (cx - cube_r * 0.84, cy - cube_r * 0.44)
        mid_pt = (cx, cy + cube_r * 0.04)

        # Grounded shadow beneath 3D cube
        sh_pts = [
            (lower_l[0], lower_l[1] + 4 * scale),
            (bot_pt[0], bot_pt[1] + 5 * scale),
            (lower_r[0], lower_r[1] + 4 * scale),
            (cx, cy + cube_r * 0.55 + 4 * scale),
        ]
        pygame.draw.polygon(hi, (0, 0, 0, 125), sh_pts)

        # Left face (cool sapphire-cyan depth)
        left_face = [upper_l, mid_pt, bot_pt, lower_l]
        pygame.draw.polygon(hi, (*_blend(_shade(blue, 0.72), cyan, 0.35), 255), left_face)

        # Right face (deeper violet-indigo shade for 3D contrast)
        right_face = [mid_pt, upper_r, lower_r, bot_pt]
        pygame.draw.polygon(hi, (*_blend(_shade(theme["card"], 0.65), purple, 0.42), 255), right_face)

        # Top face (brightest lit crown)
        top_face = [top_pt, upper_r, mid_pt, upper_l]
        pygame.draw.polygon(hi, (*_blend(_shade(theme["card"], 1.45), bright_cyan, 0.38), 255), top_face)

        # Crisp 3D facet edges & inner neural node
        edge_w = max(2, int(round(1.8 * scale)))
        pygame.draw.polygon(hi, (*bright_cyan, 225), top_face, width=edge_w)
        pygame.draw.line(hi, (*bright_cyan, 190), mid_pt, bot_pt, edge_w)
        pygame.draw.line(hi, (*bright_purple, 175), mid_pt, upper_r, edge_w)
        pygame.draw.line(hi, (*bright_cyan, 190), mid_pt, upper_l, edge_w)

        # Luminous core node at isometric center
        pygame.draw.circle(hi, (*bright_cyan, 85), (int(mid_pt[0]), int(mid_pt[1])), int(cube_r * 0.32))
        pygame.draw.circle(hi, (*_blend(cyan, (255, 255, 255), 0.55), 255), (int(mid_pt[0]), int(mid_pt[1])), int(cube_r * 0.16))

        # 4. Front half of orbital ring + glowing node bead
        if len(front_pts) > 1:
            pygame.draw.lines(hi, (*bright_cyan, 235), False, front_pts, ring_thick)

        bead_x, bead_y = rot_pt(cx + orbit_w * 0.78, cy + orbit_h * 0.62)
        pygame.draw.circle(hi, (*bright_cyan, 90), (int(bead_x), int(bead_y)), max(4, int(5.2 * scale)))
        pygame.draw.circle(hi, (245, 252, 255, 255), (int(bead_x), int(bead_y)), max(2, int(2.6 * scale)))

        smooth = pygame.transform.smoothscale(hi, (size, size)).convert_alpha()
        self._surfaces[key] = smooth
        return smooth