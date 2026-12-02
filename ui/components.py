# """Reusable accessible UI components with keyboard focus, hover/press states, shapes, and Adaptive card."""

# from typing import Any, Callable, Dict, List, Optional, Tuple
# import pygame

# from core.asset_manager import AssetManager
# from core.constants import BORDER_RADIUS, WINDOW_HEIGHT, WINDOW_WIDTH
# from core.settings import SettingsManager
# from core.sound import SoundManager


# def draw_shape_badge(
#     surface: pygame.Surface,
#     shape: str,
#     center: Tuple[int, int],
#     color: Tuple[int, int, int],
#     radius: int = 6,
# ) -> None:
#     """Draws a geometric badge (circle, square, diamond, triangle) for non-color visual coding."""
#     cx, cy = int(center[0]), int(center[1])
#     r = max(3, int(radius))
#     if shape == "circle":
#         pygame.draw.circle(surface, color, (cx, cy), r)
#     elif shape == "square":
#         pygame.draw.rect(surface, color, (cx - r, cy - r, r * 2, r * 2))
#     elif shape == "diamond":
#         pts = [(cx, cy - r - 1), (cx + r + 1, cy), (cx, cy + r + 1), (cx - r - 1, cy)]
#         pygame.draw.polygon(surface, color, pts)
#     elif shape == "triangle":
#         pts = [(cx, cy - r - 1), (cx + r + 1, cy + r), (cx - r - 1, cy + r)]
#         pygame.draw.polygon(surface, color, pts)


# class UIWidget:
#     """Base widget providing focus state and bounding rect."""

#     def __init__(self, rect: pygame.Rect, focusable: bool = False) -> None:
#         self.rect = pygame.Rect(rect)
#         self.focusable = focusable
#         self.focused = False
#         self.visible = True

#     def handle_event(self, event: pygame.event.Event) -> bool:
#         return False

#     def update(self, dt: float) -> None:
#         pass

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         pass

#     def _draw_focus_ring(
#         self, surface: pygame.Surface, settings: SettingsManager, radius: int = BORDER_RADIUS
#     ) -> None:
#         if self.focused and self.focusable:
#             ring_rect = self.rect.inflate(6, 6)
#             pygame.draw.rect(
#                 surface,
#                 settings.theme["focus_ring"],
#                 ring_rect,
#                 width=2,
#                 border_radius=radius + 2,
#             )


# class Label(UIWidget):
#     """Single or multi-line wrapped text label."""

#     def __init__(
#         self,
#         rect: pygame.Rect,
#         text: str,
#         role: str = "md",
#         bold: bool = False,
#         mono: bool = False,
#         color_key: str = "text",
#         align: str = "left",
#         wrap: bool = False,
#     ) -> None:
#         super().__init__(rect, focusable=False)
#         self.text = text
#         self.role = role
#         self.bold = bold
#         self.mono = mono
#         self.color_key = color_key
#         self.align = align
#         self.wrap = wrap

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if not self.visible or not self.text:
#             return
#         font = assets.get_font(self.role, bold=self.bold, mono=self.mono)
#         color = settings.theme.get(self.color_key, settings.theme["text"])

#         if not self.wrap:
#             txt_surf = font.render(self.text, True, color)
#             txt_rect = txt_surf.get_rect()
#             if self.align == "center":
#                 txt_rect.center = self.rect.center
#             elif self.align == "right":
#                 txt_rect.midright = self.rect.midright
#             else:
#                 txt_rect.midleft = self.rect.midleft
#             surface.blit(txt_surf, txt_rect)
#             return

#         words = self.text.split(" ")
#         lines: List[str] = []
#         current = ""
#         for word in words:
#             test = f"{current} {word}".strip()
#             if font.size(test)[0] <= max(20, self.rect.width):
#                 current = test
#             else:
#                 if current:
#                     lines.append(current)
#                 current = word
#         if current:
#             lines.append(current)

#         line_h = font.get_linesize()
#         y = self.rect.top
#         for line in lines:
#             if y + line_h > self.rect.bottom + line_h:
#                 break
#             txt_surf = font.render(line, True, color)
#             txt_rect = txt_surf.get_rect()
#             if self.align == "center":
#                 txt_rect.centerx = self.rect.centerx
#                 txt_rect.top = y
#             elif self.align == "right":
#                 txt_rect.right = self.rect.right
#                 txt_rect.top = y
#             else:
#                 txt_rect.left = self.rect.left
#                 txt_rect.top = y
#             surface.blit(txt_surf, txt_rect)
#             y += line_h


# class Card(UIWidget):
#     """Pre-rendered rounded container card with optional accent stripe."""

#     def __init__(
#         self,
#         rect: pygame.Rect,
#         accent_key: Optional[str] = None,
#         elevated: bool = False,
#     ) -> None:
#         super().__init__(rect, focusable=False)
#         self.accent_key = accent_key
#         self.elevated = elevated

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if not self.visible:
#             return
#         theme = settings.theme
#         fill = theme["card_hover"] if self.elevated else theme["card"]
#         border = (
#             theme[self.accent_key]
#             if (self.accent_key and settings.get("high_contrast"))
#             else theme["border"]
#         )
#         bw = 2 if settings.get("high_contrast") else 1
#         panel = assets.get_rounded_panel(
#             self.rect.width, self.rect.height, fill, border, border_width=bw, radius=BORDER_RADIUS
#         )
#         surface.blit(panel, self.rect.topleft)

#         if self.accent_key and self.accent_key in theme:
#             stripe = pygame.Rect(self.rect.left + 12, self.rect.top + 1, self.rect.width - 24, 3)
#             pygame.draw.rect(surface, theme[self.accent_key], stripe, border_radius=2)


# class Button(UIWidget):
#     """Interactive accessible button with hover, pressed, disabled, icon shape, and focus states."""

#     def __init__(
#         self,
#         rect: pygame.Rect,
#         text: str,
#         on_click: Optional[Callable[[], None]] = None,
#         variant: str = "primary",  # primary | secondary | danger | success | ghost
#         disabled: bool = False,
#         sound: Optional[SoundManager] = None,
#         icon_shape: Optional[str] = None,  # circle | diamond | triangle | square
#         role: str = "md",
#         align: str = "center",
#     ) -> None:
#         super().__init__(rect, focusable=not disabled)
#         self.text = text
#         self.on_click = on_click
#         self.variant = variant
#         self.disabled = disabled
#         self.sound = sound
#         self.icon_shape = icon_shape
#         self.role = role
#         self.align = align
#         self.hovered = False
#         self.pressed = False

#     def set_disabled(self, value: bool) -> None:
#         self.disabled = value
#         self.focusable = not value
#         if value:
#             self.focused = False
#             self.hovered = False
#             self.pressed = False

#     def trigger(self) -> None:
#         if self.disabled:
#             return
#         if self.sound:
#             self.sound.play("click")
#         if self.on_click:
#             self.on_click()

#     def handle_event(self, event: pygame.event.Event) -> bool:
#         if not self.visible or self.disabled:
#             return False

#         if event.type == pygame.MOUSEMOTION:
#             was_hovered = self.hovered
#             self.hovered = self.rect.collidepoint(event.pos)
#             if self.hovered and not was_hovered and self.sound:
#                 self.sound.play("hover")
#             return False

#         if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
#             if self.rect.collidepoint(event.pos):
#                 self.pressed = True
#                 return True

#         if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
#             was_pressed = self.pressed
#             self.pressed = False
#             if was_pressed and self.rect.collidepoint(event.pos):
#                 self.trigger()
#                 return True

#         if event.type == pygame.KEYDOWN and self.focused:
#             if event.key in (pygame.K_RETURN, pygame.K_SPACE):
#                 self.trigger()
#                 return True

#         return False

#     def _resolve_colors(
#         self, settings: SettingsManager
#     ) -> Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]]:
#         theme = settings.theme
#         hc = bool(settings.get("high_contrast"))

#         if self.disabled:
#             return theme["disabled_bg"], theme["border"], theme["disabled_fg"]

#         if self.variant == "primary":
#             base = theme["blue_hover"] if (self.hovered or self.pressed) else theme["blue"]
#             border = theme["cyan"] if (hc or self.hovered) else theme["blue"]
#             fg = (0, 0, 0) if hc else theme["text"]
#         elif self.variant == "danger":
#             base = theme["error"]
#             border = theme["text"] if (hc or self.hovered) else theme["error"]
#             fg = (0, 0, 0) if hc else theme["text"]
#         elif self.variant == "success":
#             base = theme["success"]
#             border = theme["text"] if (hc or self.hovered) else theme["success"]
#             fg = (0, 0, 0) if hc else theme["text"]
#         elif self.variant == "ghost":
#             base = theme["card_hover"] if self.hovered else theme["secondary"]
#             border = theme["cyan"] if self.hovered else theme["secondary"]
#             fg = theme["text"]
#         else:  # secondary
#             base = theme["card_hover"] if (self.hovered or self.pressed) else theme["card"]
#             border = theme["cyan"] if (hc or self.hovered) else theme["border"]
#             fg = theme["text"]

#         return base, border, fg

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if not self.visible:
#             return

#         fill, border, fg = self._resolve_colors(settings)
#         bw = 2 if (settings.get("high_contrast") or self.hovered) else 1
#         draw_rect = self.rect.move(0, 1) if self.pressed else self.rect

#         panel = assets.get_rounded_panel(
#             draw_rect.width, draw_rect.height, fill, border, border_width=bw, radius=10
#         )
#         surface.blit(panel, draw_rect.topleft)

#         font = assets.get_font(self.role, bold=(self.variant == "primary"))
#         txt_surf = font.render(self.text, True, fg)
#         txt_rect = txt_surf.get_rect()

#         shape_offset = 18 if self.icon_shape else 0

#         if self.align == "left":
#             txt_rect.midleft = (draw_rect.left + 16 + shape_offset, draw_rect.centery)
#         else:
#             txt_rect.center = (draw_rect.centerx + shape_offset // 2, draw_rect.centery)

#         if self.icon_shape:
#             sx = txt_rect.left - 14
#             sy = draw_rect.centery
#             draw_shape_badge(surface, self.icon_shape, (sx, sy), fg, radius=5)

#         surface.blit(txt_surf, txt_rect)
#         self._draw_focus_ring(surface, settings, radius=10)


# class ProgressBar(UIWidget):
#     """Accessible progress bar with numeric/percentage readout option."""

#     def __init__(
#         self,
#         rect: pygame.Rect,
#         value: float = 0.0,
#         color_key: str = "cyan",
#         show_label: bool = False,
#     ) -> None:
#         super().__init__(rect, focusable=False)
#         self.value = max(0.0, min(1.0, float(value)))
#         self.color_key = color_key
#         self.show_label = show_label

#     def set_value(self, value: float) -> None:
#         self.value = max(0.0, min(1.0, float(value)))

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if not self.visible:
#             return
#         theme = settings.theme
#         radius = min(8, self.rect.height // 2)
#         bg_panel = assets.get_rounded_panel(
#             self.rect.width,
#             self.rect.height,
#             theme["secondary"],
#             theme["border"],
#             border_width=1,
#             radius=radius,
#         )
#         surface.blit(bg_panel, self.rect.topleft)

#         fill_w = int((self.rect.width - 4) * self.value)
#         if fill_w > 2:
#             fill_rect = pygame.Rect(
#                 self.rect.left + 2, self.rect.top + 2, fill_w, max(2, self.rect.height - 4)
#             )
#             fill_color = theme.get(self.color_key, theme["cyan"])
#             pygame.draw.rect(surface, fill_color, fill_rect, border_radius=max(2, radius - 2))

#         if self.show_label:
#             font = assets.get_font("xs", bold=True, mono=True)
#             pct = f"{int(round(self.value * 100))}%"
#             txt = font.render(pct, True, theme["text"])
#             surface.blit(txt, txt.get_rect(center=self.rect.center))


# class Toggle(UIWidget):
#     """Accessible switch with both shape indicator (circle/bar) and ON/OFF text."""

#     def __init__(
#         self,
#         rect: pygame.Rect,
#         value: bool = True,
#         on_change: Optional[Callable[[bool], None]] = None,
#         sound: Optional[SoundManager] = None,
#     ) -> None:
#         super().__init__(rect, focusable=True)
#         self.value = bool(value)
#         self.on_change = on_change
#         self.sound = sound

#     def toggle(self) -> None:
#         self.value = not self.value
#         if self.sound:
#             self.sound.play("toggle")
#         if self.on_change:
#             self.on_change(self.value)

#     def handle_event(self, event: pygame.event.Event) -> bool:
#         if not self.visible:
#             return False
#         if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
#             if self.rect.collidepoint(event.pos):
#                 self.toggle()
#                 return True
#         if event.type == pygame.KEYDOWN and self.focused:
#             if event.key in (pygame.K_RETURN, pygame.K_SPACE):
#                 self.toggle()
#                 return True
#         return False

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if not self.visible:
#             return
#         theme = settings.theme
#         track_color = theme["success"] if self.value else theme["secondary"]
#         border_color = theme["text"] if settings.get("high_contrast") else theme["border"]
#         radius = self.rect.height // 2

#         panel = assets.get_rounded_panel(
#             self.rect.width,
#             self.rect.height,
#             track_color,
#             border_color,
#             border_width=2 if settings.get("high_contrast") else 1,
#             radius=radius,
#         )
#         surface.blit(panel, self.rect.topleft)

#         knob_r = max(6, (self.rect.height - 8) // 2)
#         knob_x = (
#             self.rect.right - knob_r - 5 if self.value else self.rect.left + knob_r + 5
#         )
#         knob_y = self.rect.centery
#         knob_color = (0, 0, 0) if (self.value and settings.get("high_contrast")) else theme["text"]
#         pygame.draw.circle(surface, knob_color, (knob_x, knob_y), knob_r)

#         font = assets.get_font("xs", bold=True)
#         state_str = "ON" if self.value else "OFF"
#         lbl = font.render(state_str, True, theme["text"])
#         surface.blit(lbl, (self.rect.right + 10, self.rect.centery - lbl.get_height() // 2))

#         self._draw_focus_ring(surface, settings, radius=radius)


# class Slider(UIWidget):
#     """Horizontal numeric slider supporting mouse drag and Left/Right arrow keys."""

#     def __init__(
#         self,
#         rect: pygame.Rect,
#         value: float = 0.75,
#         on_change: Optional[Callable[[float], None]] = None,
#     ) -> None:
#         super().__init__(rect, focusable=True)
#         self.value = max(0.0, min(1.0, float(value)))
#         self.on_change = on_change
#         self.dragging = False

#     def _set_from_x(self, x: int) -> None:
#         ratio = (x - self.rect.left) / max(1, self.rect.width)
#         self.set_value(ratio)

#     def set_value(self, value: float) -> None:
#         clamped = round(max(0.0, min(1.0, float(value))), 2)
#         if clamped != self.value:
#             self.value = clamped
#             if self.on_change:
#                 self.on_change(self.value)

#     def handle_event(self, event: pygame.event.Event) -> bool:
#         if not self.visible:
#             return False
#         if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
#             if self.rect.inflate(10, 12).collidepoint(event.pos):
#                 self.dragging = True
#                 self._set_from_x(event.pos[0])
#                 return True
#         elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
#             if self.dragging:
#                 self.dragging = False
#                 return True
#         elif event.type == pygame.MOUSEMOTION and self.dragging:
#             self._set_from_x(event.pos[0])
#             return True
#         elif event.type == pygame.KEYDOWN and self.focused:
#             if event.key == pygame.K_LEFT:
#                 self.set_value(self.value - 0.05)
#                 return True
#             if event.key == pygame.K_RIGHT:
#                 self.set_value(self.value + 0.05)
#                 return True
#         return False

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if not self.visible:
#             return
#         theme = settings.theme
#         track_h = 8
#         track_rect = pygame.Rect(
#             self.rect.left, self.rect.centery - track_h // 2, self.rect.width, track_h
#         )
#         pygame.draw.rect(surface, theme["secondary"], track_rect, border_radius=4)
#         pygame.draw.rect(surface, theme["border"], track_rect, width=1, border_radius=4)

#         fill_w = int(self.rect.width * self.value)
#         if fill_w > 0:
#             fill_rect = pygame.Rect(track_rect.left, track_rect.top, fill_w, track_h)
#             pygame.draw.rect(surface, theme["cyan"], fill_rect, border_radius=4)

#         knob_x = self.rect.left + fill_w
#         knob_y = self.rect.centery
#         pygame.draw.circle(surface, theme["text"], (knob_x, knob_y), 10)
#         pygame.draw.circle(surface, theme["blue"], (knob_x, knob_y), 6)

#         font = assets.get_font("sm", bold=True, mono=True)
#         pct_surf = font.render(f"{int(round(self.value * 100))}%", True, theme["text"])
#         surface.blit(
#             pct_surf,
#             (self.rect.right + 14, self.rect.centery - pct_surf.get_height() // 2),
#         )
#         self._draw_focus_ring(surface, settings, radius=8)


# class ConfirmDialog:
#     """Modal confirmation dialog preventing accidental destructive actions."""

#     def __init__(
#         self,
#         title: str,
#         message: str,
#         confirm_label: str,
#         cancel_label: str,
#         on_confirm: Callable[[], None],
#         on_cancel: Callable[[], None],
#         sound: Optional[SoundManager] = None,
#     ) -> None:
#         self.title = title
#         self.message = message
#         self.on_confirm = on_confirm
#         self.on_cancel = on_cancel

#         w, h = 500, 240
#         self.box = pygame.Rect((WINDOW_WIDTH - w) // 2, (WINDOW_HEIGHT - h) // 2, w, h)
#         self.card = Card(self.box, accent_key="error", elevated=True)
#         self.title_lbl = Label(
#             pygame.Rect(self.box.left + 24, self.box.top + 22, w - 48, 32),
#             title,
#             role="lg",
#             bold=True,
#             color_key="error",
#         )
#         self.msg_lbl = Label(
#             pygame.Rect(self.box.left + 24, self.box.top + 66, w - 48, 90),
#             message,
#             role="sm",
#             color_key="text",
#             wrap=True,
#         )
#         self.cancel_btn = Button(
#             pygame.Rect(self.box.right - 290, self.box.bottom - 62, 125, 42),
#             cancel_label,
#             on_click=self._cancel,
#             variant="secondary",
#             sound=sound,
#             icon_shape="square",
#         )
#         self.confirm_btn = Button(
#             pygame.Rect(self.box.right - 150, self.box.bottom - 62, 126, 42),
#             confirm_label,
#             on_click=self._confirm,
#             variant="danger",
#             sound=sound,
#             icon_shape="triangle",
#         )
#         self.cancel_btn.focused = True

#     def _confirm(self) -> None:
#         self.on_confirm()

#     def _cancel(self) -> None:
#         self.on_cancel()

#     def handle_event(self, event: pygame.event.Event) -> bool:
#         if event.type == pygame.KEYDOWN:
#             if event.key == pygame.K_ESCAPE:
#                 self._cancel()
#                 return True
#             if event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
#                 self.cancel_btn.focused = not self.cancel_btn.focused
#                 self.confirm_btn.focused = not self.cancel_btn.focused
#                 return True
#         if self.cancel_btn.handle_event(event):
#             return True
#         if self.confirm_btn.handle_event(event):
#             return True
#         return True

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         shadow_rect = self.box.inflate(24, 24)
#         shadow = assets.get_rounded_panel(
#             shadow_rect.width,
#             shadow_rect.height,
#             (0, 0, 0),
#             settings.theme["error"],
#             border_width=2,
#             radius=16,
#         )
#         surface.blit(shadow, shadow_rect.topleft)
#         self.card.draw(surface, assets, settings)
#         self.title_lbl.draw(surface, assets, settings)
#         self.msg_lbl.draw(surface, assets, settings)
#         self.cancel_btn.draw(surface, assets, settings)
#         self.confirm_btn.draw(surface, assets, settings)


# class AdaptiveRecommendationCard:
#     """Player-controlled explainable Adaptive Challenge Engine card shown between rounds."""

#     def __init__(
#         self,
#         candidates: List[Dict[str, Any]],
#         on_decision: Callable[[str, Dict[str, Any]], None],
#         sound: Optional[SoundManager] = None,
#     ) -> None:
#         self.candidates = candidates
#         self.current_idx = 0
#         self.on_decision = on_decision
#         self.sound = sound
#         self.anim_timer = 0.0  # short 200ms slide-in

#         w, h = 740, 390
#         self.box = pygame.Rect((WINDOW_WIDTH - w) // 2, (WINDOW_HEIGHT - h) // 2, w, h)
#         self.card = Card(self.box, accent_key="cyan", elevated=True)

#         self.accept_btn = Button(
#             pygame.Rect(self.box.left + 28, self.box.bottom - 68, 210, 46),
#             "Accept Challenge",
#             on_click=self._accept,
#             variant="success",
#             sound=sound,
#             icon_shape="diamond",
#             role="sm",
#         )
#         self.keep_btn = Button(
#             pygame.Rect(self.box.left + 256, self.box.bottom - 68, 210, 46),
#             "Keep Current Mode",
#             on_click=self._keep,
#             variant="secondary",
#             sound=sound,
#             icon_shape="square",
#             role="sm",
#         )
#         self.another_btn = Button(
#             pygame.Rect(self.box.left + 484, self.box.bottom - 68, 228, 46),
#             "Try Another Challenge",
#             on_click=self._try_another,
#             variant="primary",
#             disabled=len(self.candidates) <= 1,
#             sound=sound,
#             icon_shape="circle",
#             role="sm",
#         )
#         self.buttons = [self.accept_btn, self.keep_btn, self.another_btn]
#         self.focus_idx = 0
#         self.accept_btn.focused = True

#     @property
#     def active_rec(self) -> Dict[str, Any]:
#         return self.candidates[self.current_idx % len(self.candidates)]

#     def _accept(self) -> None:
#         self.on_decision("accepted", self.active_rec)

#     def _keep(self) -> None:
#         self.on_decision("rejected", self.active_rec)

#     def _try_another(self) -> None:
#         if len(self.candidates) <= 1:
#             return
#         self.current_idx = (self.current_idx + 1) % len(self.candidates)

#     def update(self, dt: float) -> None:
#         if self.anim_timer < 0.20:
#             self.anim_timer = min(0.20, self.anim_timer + dt)

#     def handle_event(self, event: pygame.event.Event) -> bool:
#         if event.type == pygame.KEYDOWN:
#             if event.key == pygame.K_ESCAPE:
#                 self._keep()
#                 return True
#             if event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
#                 step = -1 if (event.key == pygame.K_LEFT or (event.mod & pygame.KMOD_SHIFT)) else 1
#                 self.buttons[self.focus_idx].focused = False
#                 self.focus_idx = (self.focus_idx + step) % len(self.buttons)
#                 self.buttons[self.focus_idx].focused = True
#                 return True

#         for btn in self.buttons:
#             if btn.handle_event(event):
#                 return True
#         return True

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         theme = settings.theme
#         rec = self.active_rec

#         offset_y = 0
#         if settings.get("animations", True) and self.anim_timer < 0.20:
#             offset_y = int((1.0 - (self.anim_timer / 0.20)) * 18)

#         draw_box = self.box.move(0, offset_y)
#         shadow_rect = draw_box.inflate(20, 20)
#         shadow = assets.get_rounded_panel(
#             shadow_rect.width,
#             shadow_rect.height,
#             (0, 0, 0),
#             theme["cyan"],
#             border_width=2,
#             radius=16,
#         )
#         surface.blit(shadow, shadow_rect.topleft)

#         self.card.rect = draw_box
#         self.card.draw(surface, assets, settings)

#         # Header
#         draw_shape_badge(
#             surface, "diamond", (draw_box.left + 38, draw_box.top + 38), theme["cyan"], radius=9
#         )
#         hdr = Label(
#             pygame.Rect(draw_box.left + 58, draw_box.top + 22, draw_box.width - 140, 32),
#             "Adaptive Challenge Recommendation",
#             role="lg",
#             bold=True,
#             color_key="cyan",
#         )
#         opt_counter = Label(
#             pygame.Rect(draw_box.right - 140, draw_box.top + 24, 112, 26),
#             f"Option {self.current_idx + 1}/{len(self.candidates)}",
#             role="xs",
#             mono=True,
#             color_key="text_sec",
#             align="right",
#         )
#         hdr.draw(surface, assets, settings)
#         opt_counter.draw(surface, assets, settings)

#         # Detected Pattern Pill
#         pat_lbl = Label(
#             pygame.Rect(draw_box.left + 28, draw_box.top + 68, draw_box.width - 56, 26),
#             f"Observed Pattern: {rec.get('detected_pattern', '')}",
#             role="sm",
#             bold=True,
#             color_key="warning",
#         )
#         pat_lbl.draw(surface, assets, settings)

#         # Suggested Format Box
#         fmt_box = pygame.Rect(draw_box.left + 28, draw_box.top + 104, draw_box.width - 56, 54)
#         fmt_panel = assets.get_rounded_panel(
#             fmt_box.width, fmt_box.height, theme["secondary"], theme["purple"], border_width=2, radius=10
#         )
#         surface.blit(fmt_panel, fmt_box.topleft)
#         fmt_lbl = Label(
#             pygame.Rect(fmt_box.left + 16, fmt_box.top + 10, fmt_box.width - 32, 34),
#             f"Suggested Format: {rec.get('target_title', '')}",
#             role="md",
#             bold=True,
#             color_key="text",
#         )
#         fmt_lbl.draw(surface, assets, settings)

#         # Plain-language Why Explanation
#         why_hdr = Label(
#             pygame.Rect(draw_box.left + 28, draw_box.top + 172, draw_box.width - 56, 24),
#             "Why this is recommended:",
#             role="xs",
#             bold=True,
#             color_key="text_sec",
#         )
#         why_body = Label(
#             pygame.Rect(draw_box.left + 28, draw_box.top + 200, draw_box.width - 56, 98),
#             rec.get("reason", ""),
#             role="sm",
#             color_key="text",
#             wrap=True,
#         )
#         why_hdr.draw(surface, assets, settings)
#         why_body.draw(surface, assets, settings)

#         # Reposition buttons for subtle slide animation
#         self.accept_btn.rect.topleft = (draw_box.left + 28, draw_box.bottom - 68)
#         self.keep_btn.rect.topleft = (draw_box.left + 256, draw_box.bottom - 68)
#         self.another_btn.rect.topleft = (draw_box.left + 484, draw_box.bottom - 68)
#         for btn in self.buttons:
#             btn.draw(surface, assets, settings)


# class ToastManager:
#     """Lightweight non-blocking feedback banner queue."""

#     def __init__(self) -> None:
#         self.message: str = ""
#         self.kind: str = "info"  # info | success | warning | error
#         self.timer: float = 0.0

#     def show(self, message: str, kind: str = "info", duration: float = 2.6) -> None:
#         self.message = message
#         self.kind = kind
#         self.timer = duration

#     def update(self, dt: float) -> None:
#         if self.timer > 0.0:
#             self.timer = max(0.0, self.timer - dt)

#     def draw(
#         self,
#         surface: pygame.Surface,
#         assets: AssetManager,
#         settings: SettingsManager,
#     ) -> None:
#         if self.timer <= 0.0 or not self.message:
#             return
#         theme = settings.theme
#         accent_map = {
#             "info": "cyan",
#             "success": "success",
#             "warning": "warning",
#             "error": "error",
#         }
#         accent_key = accent_map.get(self.kind, "cyan")
#         accent = theme[accent_key]

#         font = assets.get_font("sm", bold=True)
#         txt = font.render(self.message, True, theme["text"])
#         w = max(260, txt.get_width() + 56)
#         h = 44
#         rect = pygame.Rect((WINDOW_WIDTH - w) // 2, WINDOW_HEIGHT - 64, w, h)

#         panel = assets.get_rounded_panel(
#             w, h, theme["card_hover"], accent, border_width=2, radius=10
#         )
#         surface.blit(panel, rect.topleft)

#         cx, cy = rect.left + 20, rect.centery
#         if self.kind == "success":
#             draw_shape_badge(surface, "circle", (cx, cy), accent, radius=6)
#         elif self.kind == "error":
#             draw_shape_badge(surface, "triangle", (cx, cy), accent, radius=6)
#         else:
#             draw_shape_badge(surface, "square", (cx, cy), accent, radius=5)

#         surface.blit(txt, (rect.left + 36, rect.centery - txt.get_height() // 2))


"""Reusable accessible UI components with keyboard focus, hover/press states, shapes, and Adaptive card."""

from typing import Any, Callable, Dict, List, Optional, Tuple
import pygame

from core.asset_manager import AssetManager
from core.constants import BORDER_RADIUS, WINDOW_HEIGHT, WINDOW_WIDTH
from core.settings import SettingsManager
from core.sound import SoundManager


def draw_shape_badge(
    surface: pygame.Surface,
    shape: str,
    center: Tuple[int, int],
    color: Tuple[int, int, int],
    radius: int = 6,
) -> None:
    """Draws a geometric badge (circle, square, diamond, triangle) for non-color visual coding."""
    cx, cy = int(center[0]), int(center[1])
    r = max(3, int(radius))
    if shape == "circle":
        pygame.draw.circle(surface, color, (cx, cy), r)
    elif shape == "square":
        pygame.draw.rect(surface, color, (cx - r, cy - r, r * 2, r * 2))
    elif shape == "diamond":
        pts = [(cx, cy - r - 1), (cx + r + 1, cy), (cx, cy + r + 1), (cx - r - 1, cy)]
        pygame.draw.polygon(surface, color, pts)
    elif shape == "triangle":
        pts = [(cx, cy - r - 1), (cx + r + 1, cy + r), (cx - r - 1, cy + r)]
        pygame.draw.polygon(surface, color, pts)


class UIWidget:
    """Base widget providing focus state and bounding rect."""

    def __init__(self, rect: pygame.Rect, focusable: bool = False) -> None:
        self.rect = pygame.Rect(rect)
        self.focusable = focusable
        self.focused = False
        self.visible = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        return False

    def update(self, dt: float) -> None:
        pass

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        pass

    def _draw_focus_ring(
        self, surface: pygame.Surface, settings: SettingsManager, radius: int = BORDER_RADIUS
    ) -> None:
        if self.focused and self.focusable:
            ring_rect = self.rect.inflate(6, 6)
            pygame.draw.rect(
                surface,
                settings.theme["focus_ring"],
                ring_rect,
                width=2,
                border_radius=radius + 2,
            )


class Label(UIWidget):
    """Single or multi-line wrapped text label."""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        role: str = "md",
        bold: bool = False,
        mono: bool = False,
        color_key: str = "text",
        align: str = "left",
        wrap: bool = False,
    ) -> None:
        super().__init__(rect, focusable=False)
        self.text = text
        self.role = role
        self.bold = bold
        self.mono = mono
        self.color_key = color_key
        self.align = align
        self.wrap = wrap

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if not self.visible or not self.text:
            return
        font = assets.get_font(self.role, bold=self.bold, mono=self.mono)
        color = settings.theme.get(self.color_key, settings.theme["text"])

        if not self.wrap:
            txt_surf = font.render(self.text, True, color)
            txt_rect = txt_surf.get_rect()
            if self.align == "center":
                txt_rect.center = self.rect.center
            elif self.align == "right":
                txt_rect.midright = self.rect.midright
            else:
                txt_rect.midleft = self.rect.midleft
            surface.blit(txt_surf, txt_rect)
            return

        words = self.text.split(" ")
        lines: List[str] = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            if font.size(test)[0] <= max(20, self.rect.width):
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        line_h = font.get_linesize()
        y = self.rect.top
        for line in lines:
            if y + line_h > self.rect.bottom + line_h:
                break
            txt_surf = font.render(line, True, color)
            txt_rect = txt_surf.get_rect()
            if self.align == "center":
                txt_rect.centerx = self.rect.centerx
                txt_rect.top = y
            elif self.align == "right":
                txt_rect.right = self.rect.right
                txt_rect.top = y
            else:
                txt_rect.left = self.rect.left
                txt_rect.top = y
            surface.blit(txt_surf, txt_rect)
            y += line_h


class Card(UIWidget):
    """Pre-rendered rounded container card with optional accent stripe."""

    def __init__(
        self,
        rect: pygame.Rect,
        accent_key: Optional[str] = None,
        elevated: bool = False,
    ) -> None:
        super().__init__(rect, focusable=False)
        self.accent_key = accent_key
        self.elevated = elevated

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if not self.visible:
            return
        theme = settings.theme
        fill = theme["card_hover"] if self.elevated else theme["card"]
        border = (
            theme[self.accent_key]
            if (self.accent_key and settings.get("high_contrast"))
            else theme["border"]
        )
        bw = 2 if settings.get("high_contrast") else 1
        panel = assets.get_rounded_panel(
            self.rect.width, self.rect.height, fill, border, border_width=bw, radius=BORDER_RADIUS
        )
        surface.blit(panel, self.rect.topleft)

        if self.accent_key and self.accent_key in theme:
            stripe = pygame.Rect(self.rect.left + 12, self.rect.top + 1, self.rect.width - 24, 3)
            pygame.draw.rect(surface, theme[self.accent_key], stripe, border_radius=2)


class Button(UIWidget):
    """Interactive accessible button with hover, pressed, disabled, icon shape, and focus states."""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        on_click: Optional[Callable[[], None]] = None,
        variant: str = "primary",  # primary | secondary | danger | success | ghost
        disabled: bool = False,
        sound: Optional[SoundManager] = None,
        icon_shape: Optional[str] = None,  # circle | diamond | triangle | square
        role: str = "md",
        align: str = "center",
    ) -> None:
        super().__init__(rect, focusable=not disabled)
        self.text = text
        self.on_click = on_click
        self.variant = variant
        self.disabled = disabled
        self.sound = sound
        self.icon_shape = icon_shape
        self.role = role
        self.align = align
        self.hovered = False
        self.pressed = False

    def set_disabled(self, value: bool) -> None:
        self.disabled = value
        self.focusable = not value
        if value:
            self.focused = False
            self.hovered = False
            self.pressed = False

    def trigger(self) -> None:
        if self.disabled:
            return
        if self.sound:
            self.sound.play("click")
        if self.on_click:
            self.on_click()

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible or self.disabled:
            return False

        if event.type == pygame.MOUSEMOTION:
            was_hovered = self.hovered
            self.hovered = self.rect.collidepoint(event.pos)
            if self.hovered and not was_hovered and self.sound:
                self.sound.play("hover")
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
                return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_pressed = self.pressed
            self.pressed = False
            if was_pressed and self.rect.collidepoint(event.pos):
                self.trigger()
                return True

        if event.type == pygame.KEYDOWN and self.focused:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.trigger()
                return True

        return False

    def _resolve_colors(
        self, settings: SettingsManager
    ) -> Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]]:
        theme = settings.theme
        hc = bool(settings.get("high_contrast"))

        if self.disabled:
            return theme["disabled_bg"], theme["border"], theme["disabled_fg"]

        if self.variant == "primary":
            base = theme["blue_hover"] if (self.hovered or self.pressed) else theme["blue"]
            border = theme["cyan"] if (hc or self.hovered) else theme["blue"]
            fg = (0, 0, 0) if hc else theme["text"]
        elif self.variant == "danger":
            base = theme.get("error_hover", theme["error"]) if (self.hovered or self.pressed) else theme["error"]
            border = theme["text"] if (hc or self.hovered) else theme["error"]
            fg = (0, 0, 0) if hc else theme["text"]
        elif self.variant == "success":
            base = theme.get("success_hover", theme["success"]) if (self.hovered or self.pressed) else theme["success"]
            border = theme["text"] if (hc or self.hovered) else theme["success"]
            fg = (6, 24, 18)
        elif self.variant == "ghost":
            base = theme["card_hover"] if self.hovered else theme["secondary"]
            border = theme["cyan"] if self.hovered else theme["secondary"]
            fg = theme["text"]
        else:  # secondary
            base = theme["card_hover"] if (self.hovered or self.pressed) else theme["card"]
            border = theme["cyan"] if (hc or self.hovered) else theme["border"]
            fg = theme["text"]

        return base, border, fg

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if not self.visible:
            return

        fill, border, fg = self._resolve_colors(settings)
        bw = 2 if (settings.get("high_contrast") or self.hovered) else 1
        draw_rect = self.rect.move(0, 1) if self.pressed else self.rect

        panel = assets.get_rounded_panel(
            draw_rect.width, draw_rect.height, fill, border, border_width=bw, radius=10
        )
        surface.blit(panel, draw_rect.topleft)

        is_cta = self.variant in ("primary", "success", "danger")
        font = assets.get_font(self.role, bold=is_cta)
        txt_surf = font.render(self.text, True, fg)
        txt_rect = txt_surf.get_rect()

        shape_offset = 18 if self.icon_shape else 0

        if self.align == "left":
            txt_rect.midleft = (draw_rect.left + 16 + shape_offset, draw_rect.centery)
        else:
            txt_rect.center = (draw_rect.centerx + shape_offset // 2, draw_rect.centery)

        if self.icon_shape:
            sx = txt_rect.left - 14
            sy = draw_rect.centery
            draw_shape_badge(surface, self.icon_shape, (sx, sy), fg, radius=5)

        surface.blit(txt_surf, txt_rect)
        self._draw_focus_ring(surface, settings, radius=10)


class ProgressBar(UIWidget):
    """Accessible progress bar with numeric/percentage readout option."""

    def __init__(
        self,
        rect: pygame.Rect,
        value: float = 0.0,
        color_key: str = "cyan",
        show_label: bool = False,
    ) -> None:
        super().__init__(rect, focusable=False)
        self.value = max(0.0, min(1.0, float(value)))
        self.color_key = color_key
        self.show_label = show_label

    def set_value(self, value: float) -> None:
        self.value = max(0.0, min(1.0, float(value)))

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if not self.visible:
            return
        theme = settings.theme
        radius = min(8, self.rect.height // 2)
        bg_panel = assets.get_rounded_panel(
            self.rect.width,
            self.rect.height,
            theme["secondary"],
            theme["border"],
            border_width=1,
            radius=radius,
        )
        surface.blit(bg_panel, self.rect.topleft)

        fill_w = int((self.rect.width - 4) * self.value)
        if fill_w > 2:
            fill_rect = pygame.Rect(
                self.rect.left + 2, self.rect.top + 2, fill_w, max(2, self.rect.height - 4)
            )
            fill_color = theme.get(self.color_key, theme["cyan"])
            pygame.draw.rect(surface, fill_color, fill_rect, border_radius=max(2, radius - 2))

        if self.show_label:
            font = assets.get_font("xs", bold=True, mono=True)
            pct = f"{int(round(self.value * 100))}%"
            txt = font.render(pct, True, theme["text"])
            surface.blit(txt, txt.get_rect(center=self.rect.center))


class Toggle(UIWidget):
    """Accessible switch with both shape indicator (circle/bar) and ON/OFF text."""

    def __init__(
        self,
        rect: pygame.Rect,
        value: bool = True,
        on_change: Optional[Callable[[bool], None]] = None,
        sound: Optional[SoundManager] = None,
    ) -> None:
        super().__init__(rect, focusable=True)
        self.value = bool(value)
        self.on_change = on_change
        self.sound = sound

    def toggle(self) -> None:
        self.value = not self.value
        if self.sound:
            self.sound.play("toggle")
        if self.on_change:
            self.on_change(self.value)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.toggle()
                return True
        if event.type == pygame.KEYDOWN and self.focused:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.toggle()
                return True
        return False

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if not self.visible:
            return
        theme = settings.theme
        track_color = theme["success"] if self.value else theme["secondary"]
        border_color = theme["text"] if settings.get("high_contrast") else theme["border"]
        radius = self.rect.height // 2

        panel = assets.get_rounded_panel(
            self.rect.width,
            self.rect.height,
            track_color,
            border_color,
            border_width=2 if settings.get("high_contrast") else 1,
            radius=radius,
        )
        surface.blit(panel, self.rect.topleft)

        knob_r = max(6, (self.rect.height - 8) // 2)
        knob_x = (
            self.rect.right - knob_r - 5 if self.value else self.rect.left + knob_r + 5
        )
        knob_y = self.rect.centery
        knob_color = (0, 0, 0) if (self.value and settings.get("high_contrast")) else theme["text"]
        pygame.draw.circle(surface, knob_color, (knob_x, knob_y), knob_r)

        font = assets.get_font("xs", bold=True)
        state_str = "ON" if self.value else "OFF"
        lbl = font.render(state_str, True, theme["text"])
        surface.blit(lbl, (self.rect.right + 10, self.rect.centery - lbl.get_height() // 2))

        self._draw_focus_ring(surface, settings, radius=radius)


class Slider(UIWidget):
    """Horizontal numeric slider supporting mouse drag and Left/Right arrow keys."""

    def __init__(
        self,
        rect: pygame.Rect,
        value: float = 0.75,
        on_change: Optional[Callable[[float], None]] = None,
    ) -> None:
        super().__init__(rect, focusable=True)
        self.value = max(0.0, min(1.0, float(value)))
        self.on_change = on_change
        self.dragging = False

    def _set_from_x(self, x: int) -> None:
        ratio = (x - self.rect.left) / max(1, self.rect.width)
        self.set_value(ratio)

    def set_value(self, value: float) -> None:
        clamped = round(max(0.0, min(1.0, float(value))), 2)
        if clamped != self.value:
            self.value = clamped
            if self.on_change:
                self.on_change(self.value)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.inflate(10, 12).collidepoint(event.pos):
                self.dragging = True
                self._set_from_x(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self.dragging = False
                return True
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_x(event.pos[0])
            return True
        elif event.type == pygame.KEYDOWN and self.focused:
            if event.key == pygame.K_LEFT:
                self.set_value(self.value - 0.05)
                return True
            if event.key == pygame.K_RIGHT:
                self.set_value(self.value + 0.05)
                return True
        return False

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if not self.visible:
            return
        theme = settings.theme
        track_h = 8
        track_rect = pygame.Rect(
            self.rect.left, self.rect.centery - track_h // 2, self.rect.width, track_h
        )
        pygame.draw.rect(surface, theme["secondary"], track_rect, border_radius=4)
        pygame.draw.rect(surface, theme["border"], track_rect, width=1, border_radius=4)

        fill_w = int(self.rect.width * self.value)
        if fill_w > 0:
            fill_rect = pygame.Rect(track_rect.left, track_rect.top, fill_w, track_h)
            pygame.draw.rect(surface, theme["cyan"], fill_rect, border_radius=4)

        knob_x = self.rect.left + fill_w
        knob_y = self.rect.centery
        pygame.draw.circle(surface, theme["text"], (knob_x, knob_y), 10)
        pygame.draw.circle(surface, theme["blue"], (knob_x, knob_y), 6)

        font = assets.get_font("sm", bold=True, mono=True)
        pct_surf = font.render(f"{int(round(self.value * 100))}%", True, theme["text"])
        surface.blit(
            pct_surf,
            (self.rect.right + 14, self.rect.centery - pct_surf.get_height() // 2),
        )
        self._draw_focus_ring(surface, settings, radius=8)


class ConfirmDialog:
    """Modal confirmation dialog preventing accidental destructive actions."""

    def __init__(
        self,
        title: str,
        message: str,
        confirm_label: str,
        cancel_label: str,
        on_confirm: Callable[[], None],
        on_cancel: Callable[[], None],
        sound: Optional[SoundManager] = None,
    ) -> None:
        self.title = title
        self.message = message
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel

        w, h = 500, 240
        self.box = pygame.Rect((WINDOW_WIDTH - w) // 2, (WINDOW_HEIGHT - h) // 2, w, h)
        self.card = Card(self.box, accent_key="error", elevated=True)
        self.title_lbl = Label(
            pygame.Rect(self.box.left + 24, self.box.top + 22, w - 48, 32),
            title,
            role="lg",
            bold=True,
            color_key="error",
        )
        self.msg_lbl = Label(
            pygame.Rect(self.box.left + 24, self.box.top + 66, w - 48, 90),
            message,
            role="sm",
            color_key="text",
            wrap=True,
        )
        self.cancel_btn = Button(
            pygame.Rect(self.box.right - 290, self.box.bottom - 62, 125, 42),
            cancel_label,
            on_click=self._cancel,
            variant="secondary",
            sound=sound,
            icon_shape="square",
        )
        self.confirm_btn = Button(
            pygame.Rect(self.box.right - 150, self.box.bottom - 62, 126, 42),
            confirm_label,
            on_click=self._confirm,
            variant="danger",
            sound=sound,
            icon_shape="triangle",
        )
        self.cancel_btn.focused = True

    def _confirm(self) -> None:
        self.on_confirm()

    def _cancel(self) -> None:
        self.on_cancel()

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._cancel()
                return True
            if event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
                self.cancel_btn.focused = not self.cancel_btn.focused
                self.confirm_btn.focused = not self.cancel_btn.focused
                return True
        if self.cancel_btn.handle_event(event):
            return True
        if self.confirm_btn.handle_event(event):
            return True
        return True

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        shadow_rect = self.box.inflate(24, 24)
        shadow = assets.get_rounded_panel(
            shadow_rect.width,
            shadow_rect.height,
            (0, 0, 0),
            settings.theme["error"],
            border_width=2,
            radius=16,
        )
        surface.blit(shadow, shadow_rect.topleft)
        self.card.draw(surface, assets, settings)
        self.title_lbl.draw(surface, assets, settings)
        self.msg_lbl.draw(surface, assets, settings)
        self.cancel_btn.draw(surface, assets, settings)
        self.confirm_btn.draw(surface, assets, settings)


class AdaptiveRecommendationCard:
    """Player-controlled explainable Adaptive Challenge Engine card shown between rounds."""

    def __init__(
        self,
        candidates: List[Dict[str, Any]],
        on_decision: Callable[[str, Dict[str, Any]], None],
        sound: Optional[SoundManager] = None,
    ) -> None:
        self.candidates = candidates
        self.current_idx = 0
        self.on_decision = on_decision
        self.sound = sound
        self.anim_timer = 0.0  # short 200ms slide-in

        w, h = 740, 390
        self.box = pygame.Rect((WINDOW_WIDTH - w) // 2, (WINDOW_HEIGHT - h) // 2, w, h)
        self.card = Card(self.box, accent_key="cyan", elevated=True)

        self.accept_btn = Button(
            pygame.Rect(self.box.left + 28, self.box.bottom - 68, 210, 46),
            "Accept Challenge",
            on_click=self._accept,
            variant="success",
            sound=sound,
            icon_shape="diamond",
            role="sm",
        )
        self.keep_btn = Button(
            pygame.Rect(self.box.left + 256, self.box.bottom - 68, 210, 46),
            "Keep Current Mode",
            on_click=self._keep,
            variant="secondary",
            sound=sound,
            icon_shape="square",
            role="sm",
        )
        self.another_btn = Button(
            pygame.Rect(self.box.left + 484, self.box.bottom - 68, 228, 46),
            "Try Another Challenge",
            on_click=self._try_another,
            variant="primary",
            disabled=len(self.candidates) <= 1,
            sound=sound,
            icon_shape="circle",
            role="sm",
        )
        self.buttons = [self.accept_btn, self.keep_btn, self.another_btn]
        self.focus_idx = 0
        self.accept_btn.focused = True

    @property
    def active_rec(self) -> Dict[str, Any]:
        return self.candidates[self.current_idx % len(self.candidates)]

    def _accept(self) -> None:
        self.on_decision("accepted", self.active_rec)

    def _keep(self) -> None:
        self.on_decision("rejected", self.active_rec)

    def _try_another(self) -> None:
        if len(self.candidates) <= 1:
            return
        self.current_idx = (self.current_idx + 1) % len(self.candidates)

    def update(self, dt: float) -> None:
        if self.anim_timer < 0.20:
            self.anim_timer = min(0.20, self.anim_timer + dt)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._keep()
                return True
            if event.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
                step = -1 if (event.key == pygame.K_LEFT or (event.mod & pygame.KMOD_SHIFT)) else 1
                self.buttons[self.focus_idx].focused = False
                self.focus_idx = (self.focus_idx + step) % len(self.buttons)
                self.buttons[self.focus_idx].focused = True
                return True

        for btn in self.buttons:
            if btn.handle_event(event):
                return True
        return True

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        theme = settings.theme
        rec = self.active_rec

        offset_y = 0
        if settings.get("animations", True) and self.anim_timer < 0.20:
            offset_y = int((1.0 - (self.anim_timer / 0.20)) * 18)

        draw_box = self.box.move(0, offset_y)
        shadow_rect = draw_box.inflate(20, 20)
        shadow = assets.get_rounded_panel(
            shadow_rect.width,
            shadow_rect.height,
            (0, 0, 0),
            theme["cyan"],
            border_width=2,
            radius=16,
        )
        surface.blit(shadow, shadow_rect.topleft)

        self.card.rect = draw_box
        self.card.draw(surface, assets, settings)

        # Header
        draw_shape_badge(
            surface, "diamond", (draw_box.left + 38, draw_box.top + 38), theme["cyan"], radius=9
        )
        hdr = Label(
            pygame.Rect(draw_box.left + 58, draw_box.top + 22, draw_box.width - 140, 32),
            "Adaptive Challenge Recommendation",
            role="lg",
            bold=True,
            color_key="cyan",
        )
        opt_counter = Label(
            pygame.Rect(draw_box.right - 140, draw_box.top + 24, 112, 26),
            f"Option {self.current_idx + 1}/{len(self.candidates)}",
            role="xs",
            mono=True,
            color_key="text_sec",
            align="right",
        )
        hdr.draw(surface, assets, settings)
        opt_counter.draw(surface, assets, settings)

        # Detected Pattern Pill
        pat_lbl = Label(
            pygame.Rect(draw_box.left + 28, draw_box.top + 68, draw_box.width - 56, 26),
            f"Observed Pattern: {rec.get('detected_pattern', '')}",
            role="sm",
            bold=True,
            color_key="warning",
        )
        pat_lbl.draw(surface, assets, settings)

        # Suggested Format Box
        fmt_box = pygame.Rect(draw_box.left + 28, draw_box.top + 104, draw_box.width - 56, 54)
        fmt_panel = assets.get_rounded_panel(
            fmt_box.width, fmt_box.height, theme["secondary"], theme["purple"], border_width=2, radius=10
        )
        surface.blit(fmt_panel, fmt_box.topleft)
        fmt_lbl = Label(
            pygame.Rect(fmt_box.left + 16, fmt_box.top + 10, fmt_box.width - 32, 34),
            f"Suggested Format: {rec.get('target_title', '')}",
            role="md",
            bold=True,
            color_key="text",
        )
        fmt_lbl.draw(surface, assets, settings)

        # Plain-language Why Explanation
        why_hdr = Label(
            pygame.Rect(draw_box.left + 28, draw_box.top + 172, draw_box.width - 56, 24),
            "Why this is recommended:",
            role="xs",
            bold=True,
            color_key="text_sec",
        )
        why_body = Label(
            pygame.Rect(draw_box.left + 28, draw_box.top + 200, draw_box.width - 56, 98),
            rec.get("reason", ""),
            role="sm",
            color_key="text",
            wrap=True,
        )
        why_hdr.draw(surface, assets, settings)
        why_body.draw(surface, assets, settings)

        # Reposition buttons for subtle slide animation
        self.accept_btn.rect.topleft = (draw_box.left + 28, draw_box.bottom - 68)
        self.keep_btn.rect.topleft = (draw_box.left + 256, draw_box.bottom - 68)
        self.another_btn.rect.topleft = (draw_box.left + 484, draw_box.bottom - 68)
        for btn in self.buttons:
            btn.draw(surface, assets, settings)


class ToastManager:
    """Lightweight non-blocking feedback banner queue."""

    def __init__(self) -> None:
        self.message: str = ""
        self.kind: str = "info"  # info | success | warning | error
        self.timer: float = 0.0

    def show(self, message: str, kind: str = "info", duration: float = 2.6) -> None:
        self.message = message
        self.kind = kind
        self.timer = duration

    def update(self, dt: float) -> None:
        if self.timer > 0.0:
            self.timer = max(0.0, self.timer - dt)

    def draw(
        self,
        surface: pygame.Surface,
        assets: AssetManager,
        settings: SettingsManager,
    ) -> None:
        if self.timer <= 0.0 or not self.message:
            return
        theme = settings.theme
        accent_map = {
            "info": "cyan",
            "success": "success",
            "warning": "warning",
            "error": "error",
        }
        accent_key = accent_map.get(self.kind, "cyan")
        accent = theme[accent_key]

        font = assets.get_font("sm", bold=True)
        txt = font.render(self.message, True, theme["text"])
        w = max(260, txt.get_width() + 56)
        h = 44
        rect = pygame.Rect((WINDOW_WIDTH - w) // 2, WINDOW_HEIGHT - 64, w, h)

        panel = assets.get_rounded_panel(
            w, h, theme["card_hover"], accent, border_width=2, radius=10
        )
        surface.blit(panel, rect.topleft)

        cx, cy = rect.left + 20, rect.centery
        if self.kind == "success":
            draw_shape_badge(surface, "circle", (cx, cy), accent, radius=6)
        elif self.kind == "error":
            draw_shape_badge(surface, "triangle", (cx, cy), accent, radius=6)
        else:
            draw_shape_badge(surface, "square", (cx, cy), accent, radius=5)

        surface.blit(txt, (rect.left + 36, rect.centery - txt.get_height() // 2))