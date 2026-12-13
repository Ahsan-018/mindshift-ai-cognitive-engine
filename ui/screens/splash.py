"""Smooth 3D-animated Splash Screen with supersampled anti-aliased geometry and depth lighting."""

import math
from typing import List, Tuple
import pygame

from core.constants import (
    APP_TITLE,
    APP_VERSION,
    STATE_DASHBOARD,
    STATE_PROFILE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from ui.components import Label, ProgressBar
from ui.screens import BaseScreen


class SplashScreen(BaseScreen):
    """Startup screen introducing MindShift 2.0 with smooth 3D visuals and clean interface."""

    def __init__(self, app) -> None:
        super().__init__(app)
        self.elapsed = 0.0
        self.duration = 1.65
        self.routed = False
        self._glow_cache_key: Tuple[int, int, int] = (-1, -1, -1)
        self._glow_surf: pygame.Surface | None = None
        self.rebuild_layout()

    def on_enter(self) -> None:
        self.elapsed = 0.0
        self.routed = False
        self.rebuild_layout()

    def rebuild_layout(self) -> None:
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        self.title_lbl = Label(
            pygame.Rect(cx - 280, cy + 24, 560, 48),
            APP_TITLE,
            role="title",
            bold=True,
            color_key="text",
            align="center",
        )
        self.sub_lbl = Label(
            pygame.Rect(cx - 340, cy + 74, 680, 28),
            "Adaptive Cognitive Interaction Training Engine",
            role="md",
            color_key="cyan",
            align="center",
        )
        self.status_lbl = Label(
            pygame.Rect(cx - 260, cy + 154, 520, 24),
            "Initializing local SQLite storage & audio synthesizer...",
            role="xs",
            color_key="text_sec",
            align="center",
        )
        self.ver_lbl = Label(
            pygame.Rect(WINDOW_WIDTH - 190, WINDOW_HEIGHT - 36, 170, 24),
            f"v{APP_VERSION} • Offline Ready",
            role="xs",
            mono=True,
            color_key="text_sec",
            align="right",
        )
        self.progress = ProgressBar(
            pygame.Rect(cx - 210, cy + 120, 420, 16), value=0.0, color_key="cyan"
        )

    def _finish(self) -> None:
        if self.routed:
            return
        self.routed = True
        last_id = self.app.settings.get("last_player_id")
        if last_id is not None:
            player = self.app.db.get_player(last_id)
            if player:
                self.app.current_player = player
                self.app.change_screen(STATE_DASHBOARD)
                return
        self.app.change_screen(STATE_PROFILE)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self._finish()

    def update(self, dt: float) -> None:
        if not self.app.settings.get("animations", True):
            self._finish()
            return
        self.elapsed += dt
        raw_ratio = min(1.0, self.elapsed / self.duration)
        # Smooth ease-out curve for natural progress feel
        eased = 1.0 - ((1.0 - raw_ratio) ** 2.2)
        self.progress.set_value(eased)
        if raw_ratio >= 1.0:
            self._finish()

    def _get_ambient_glow(self, color: Tuple[int, int, int], radius: int = 150) -> pygame.Surface:
        """Builds a cached soft radial glow surface for realistic depth behind the 3D emblem."""
        key = (color[0], color[1], color[2])
        if self._glow_surf is not None and self._glow_cache_key == key:
            return self._glow_surf

        size = radius * 2
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        r_rgb = (color[0], color[1], color[2])
        # Layered soft rings for smooth falloff without harsh banding
        steps = 24
        for i in range(steps, 0, -1):
            frac = i / steps
            rad = int(radius * frac)
            alpha = int(22 * (frac ** 2.1))
            if rad > 0 and alpha > 0:
                pygame.draw.circle(glow, (*r_rgb, alpha), (radius, radius), rad)

        self._glow_cache_key = key
        self._glow_surf = glow
        return glow

    def _draw_smooth_3d_icosa_frame(
        self, surface: pygame.Surface, center: Tuple[int, int]
    ) -> None:
        """Renders a 3D rotating geometric cage at 2x supersampling and smoothscales for clean edges."""
        if not self.app.settings.get("animations", True):
            return

        theme = self.app.settings.theme
        scale_factor = 2
        box_px = 220
        hi_sz = box_px * scale_factor
        hi_surf = pygame.Surface((hi_sz, hi_sz), pygame.SRCALPHA)
        hi_cx = hi_sz // 2
        hi_cy = hi_sz // 2

        ang_y = self.elapsed * 1.15
        ang_x = 0.42 + math.sin(self.elapsed * 0.9) * 0.25
        ang_z = self.elapsed * 0.35

        cy_m, sy_m = math.cos(ang_y), math.sin(ang_y)
        cx_m, sx_m = math.cos(ang_x), math.sin(ang_x)
        cz_m, sz_m = math.cos(ang_z), math.sin(ang_z)

        # Rounded 3D octahedron/cube hybrid cage for sleek modern look
        verts = [
            (-1.0, -1.0, -1.0),
            (1.0, -1.0, -1.0),
            (1.0, 1.0, -1.0),
            (-1.0, 1.0, -1.0),
            (-1.0, -1.0, 1.0),
            (1.0, -1.0, 1.0),
            (1.0, 1.0, 1.0),
            (-1.0, 1.0, 1.0),
        ]
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7),
        ]

        projected: List[Tuple[float, float, float]] = []
        radius_3d = 76.0 * scale_factor
        fov = 260.0 * scale_factor

        for x, y, z in verts:
            # Y rotation
            x1 = x * cy_m + z * sy_m
            z1 = -x * sy_m + z * cy_m
            # X rotation
            y2 = y * cx_m - z1 * sx_m
            z2 = y * sx_m + z1 * cx_m
            # Z rotation
            x3 = x1 * cz_m - y2 * sz_m
            y3 = x1 * sz_m + y2 * cz_m

            z_cam = z2 + 4.4
            persp = fov / max(1.6, z_cam)
            px = hi_cx + x3 * radius_3d * persp * 0.42
            py = hi_cy + y3 * radius_3d * persp * 0.42
            projected.append((px, py, z2))

        cyan_col = theme["cyan"]
        blue_col = theme["blue"]

        # Draw back-to-front edges with depth-based brightness
        ordered_edges = sorted(
            edges,
            key=lambda e: (projected[e[0]][2] + projected[e[1]][2]) * 0.5,
        )
        for i, j in ordered_edges:
            x_a, y_a, z_a = projected[i]
            x_b, y_b, z_b = projected[j]
            avg_z = (z_a + z_b) * 0.5
            depth_t = max(0.0, min(1.0, (avg_z + 1.2) / 2.4))
            alpha = int(75 + 150 * depth_t)
            width = max(2, int(round((2.0 + 1.8 * depth_t) * scale_factor)))
            base_c = cyan_col if depth_t > 0.45 else blue_col
            pygame.draw.line(
                hi_surf,
                (base_c[0], base_c[1], base_c[2], alpha),
                (x_a, y_a),
                (x_b, y_b),
                width,
            )

        # Subtle glowing vertex nodes
        for px, py, z_val in projected:
            depth_t = max(0.0, min(1.0, (z_val + 1.2) / 2.4))
            node_r = max(3, int(round((2.2 + 1.6 * depth_t) * scale_factor)))
            pygame.draw.circle(
                hi_surf,
                (cyan_col[0], cyan_col[1], cyan_col[2], int(110 + 135 * depth_t)),
                (int(px), int(py)),
                node_r,
            )

        smooth_surf = pygame.transform.smoothscale(hi_surf, (box_px, box_px))
        surface.blit(smooth_surf, smooth_surf.get_rect(center=center))

    def draw(self, surface: pygame.Surface) -> None:
        theme = self.app.settings.theme
        cx = WINDOW_WIDTH // 2
        base_cy = WINDOW_HEIGHT // 2 - 58

        float_offset = 0
        if self.app.settings.get("animations", True):
            float_offset = int(round(math.sin(self.elapsed * 2.4) * 5))

        emblem_center = (cx, base_cy + float_offset)

        # Soft ambient glow behind emblem for realistic depth
        glow = self._get_ambient_glow(theme["cyan"], radius=155)
        surface.blit(glow, glow.get_rect(center=emblem_center))

        # Smooth 2x-supersampled 3D wireframe cube
        self._draw_smooth_3d_icosa_frame(surface, emblem_center)

        # Main brand logo
        logo = self.app.assets.get_logo(112)
        surface.blit(logo, logo.get_rect(center=emblem_center))

        self.title_lbl.draw(surface, self.app.assets, self.app.settings)
        self.sub_lbl.draw(surface, self.app.assets, self.app.settings)
        self.progress.draw(surface, self.app.assets, self.app.settings)
        self.status_lbl.draw(surface, self.app.assets, self.app.settings)
        self.ver_lbl.draw(surface, self.app.assets, self.app.settings)