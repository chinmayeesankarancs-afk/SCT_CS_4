"""Retro CRT green terminal theme, fonts, and Tkinter Canvas drawing helpers."""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont

# Core color palette matched to the Taptory CRT green reference aesthetic
COLORS = {
    # Backgrounds
    "bg_deep": "#020804",
    "bg_main": "#040e07",
    "bg_scanline": "#020904",
    "bg_panel": "#06150b",
    "bg_panel_alt": "#07190d",
    "bg_input": "#041108",
    "bg_nav_hover": "#0a2513",
    "bg_nav_active": "#0d3e1e",
    "bg_btn": "#06170c",
    "bg_btn_hover": "#0c2d17",
    "bg_btn_active": "#114724",
    "bg_btn_primary": "#0e4321",
    "bg_btn_primary_hover": "#155c2e",
    "bg_btn_disabled": "#040e08",
    "bg_open_btn": "#114824",
    "bg_open_btn_hover": "#1a6635",
    "bg_badge": "#082111",
    "bg_badge_off": "#0d1610",
    "bg_scroll_track": "#05140a",
    "bg_dialog": "#051209",

    # Phosphor greens (bright -> dim)
    "neon": "#5cff92",
    "bright": "#48f281",
    "primary": "#38df70",
    "mid": "#27b556",
    "soft": "#7effa8",
    "text": "#85ffad",
    "text_bright": "#a8ffc4",
    "text_muted": "#4eb870",
    "text_dim": "#2a7343",
    "text_disabled": "#327a4b",

    # Borders & glow steps
    "border": "#2fd667",
    "border_bright": "#5cff92",
    "border_dim": "#1f6e38",
    "border_disabled": "#1f6636",
    "glow_mid": "#1b7a3b",
    "glow_outer": "#0b3319",
    "divider": "#1d6b37",
    "divider_bright": "#32e06b",

    # Subtle status accents (kept strictly inside retro green CRT palette)
    "status_ready": "#4dff88",
    "status_recording": "#7aff9f",
    "status_stopped": "#2e8a4e",
    "status_warn": "#9ef07a",
    "danger_border": "#68e882",
    "danger_bg": "#11361c",
    "danger_bg_hover": "#1b522b",

    # Scrollbar
    "scroll_thumb": "#3ce875",
    "scroll_thumb_hover": "#66ff99",
    "scroll_arrow": "#4dff88",
    "scroll_arrow_dim": "#1f6135",
}

APP_NAME = "TAPTORY"
APP_TITLE = "Taptory"
APP_SUBTITLE = "Keyboard Event Monitoring System"
APP_TAGLINE = "Monitor • Record • Analyze"
APP_VERSION = "1.0.0"
LOG_FILENAME = "keylog.txt"
SETTINGS_FILENAME = "settings.json"

DEFAULT_WIDTH = 1080
DEFAULT_HEIGHT = 620
MIN_WIDTH = 900
MIN_HEIGHT = 570
HEADER_HEIGHT = 40
SIDEBAR_WIDTH = 224


def pick_font_family(root: tk.Misc, candidates: tuple[str, ...], fallback: str = "Courier New") -> str:
    """Return the first available installed font family from candidates."""
    try:
        available = {name.lower(): name for name in tkfont.families(root)}
    except tk.TclError:
        return fallback
    for candidate in candidates:
        match = available.get(candidate.lower())
        if match:
            return match
    return fallback


class ThemeFonts:
    """Font collection initialized once a Tk root exists."""

    def __init__(self, root: tk.Misc) -> None:
        self.mono = pick_font_family(
            root,
            ("Consolas", "Cascadia Mono", "Lucida Console", "DejaVu Sans Mono", "Courier New"),
        )
        self.display = pick_font_family(
            root,
            ("Consolas", "Cascadia Mono", "Lucida Console", "Courier New"),
        )

        self.header_title = (self.mono, 11, "bold")
        self.header_sub = (self.mono, 10)
        self.brand = (self.display, 23, "bold")
        self.tagline = (self.mono, 9)
        self.nav = (self.mono, 11, "bold")
        self.nav_inactive = (self.mono, 11)
        self.security = (self.mono, 9, "bold")

        self.action_btn = (self.mono, 10, "bold")
        self.status = (self.mono, 10, "bold")
        self.panel_title = (self.mono, 11, "bold")
        self.log_text = (self.mono, 11)
        self.log_hint = (self.mono, 10)
        self.input_label = (self.mono, 9, "bold")
        self.input_box = (self.mono, 10)
        self.body = (self.mono, 10)
        self.body_bold = (self.mono, 10, "bold")
        self.small = (self.mono, 9)
        self.small_bold = (self.mono, 9, "bold")
        self.badge = (self.mono, 8, "bold")
        self.path = (self.mono, 9)
        self.page_title = (self.mono, 14, "bold")
        self.card_title = (self.mono, 11, "bold")
        self.keycap_code = (self.mono, 18, "bold")


def rounded_rect_points(x1: float, y1: float, x2: float, y2: float, r: float) -> list[float]:
    """Return polygon points approximating a clean rounded rectangle."""
    r = max(0.0, min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0))
    if r == 0:
        return [x1, y1, x2, y1, x2, y2, x1, y2]
    # Crisp 2-step chamfered-round corner for retro terminal aesthetic
    c = r * 0.42
    return [
        x1 + r, y1,
        x2 - r, y1,
        x2 - c, y1,
        x2, y1 + c,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2 - c,
        x2 - c, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1 + c, y2,
        x1, y2 - c,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1 + c,
        x1 + c, y1,
    ]


def draw_rounded_rect(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: float = 8,
    fill: str = "",
    outline: str = "",
    width: float = 1,
    tags: str | tuple[str, ...] = (),
) -> int:
    """Draw a smooth retro rounded rectangle polygon."""
    pts = rounded_rect_points(x1, y1, x2, y2, radius)
    return canvas.create_polygon(
        pts,
        smooth=True,
        splinesteps=12,
        fill=fill,
        outline=outline,
        width=width,
        tags=tags,
    )


def draw_glow_rect(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: float = 8,
    fill: str = COLORS["bg_panel"],
    border: str = COLORS["border"],
    glow_mid: str | None = COLORS["glow_mid"],
    glow_outer: str | None = COLORS["glow_outer"],
    border_width: float = 1.6,
    tags: str | tuple[str, ...] = (),
) -> None:
    """Draw a bordered retro panel with optional subtle multi-step phosphor glow."""
    if glow_outer:
        draw_rounded_rect(
            canvas, x1 - 2, y1 - 2, x2 + 2, y2 + 2, radius + 2,
            fill="", outline=glow_outer, width=2.2, tags=tags,
        )
    if glow_mid:
        draw_rounded_rect(
            canvas, x1 - 1, y1 - 1, x2 + 1, y2 + 1, radius + 1,
            fill="", outline=glow_mid, width=1.6, tags=tags,
        )
    draw_rounded_rect(
        canvas, x1, y1, x2, y2, radius,
        fill=fill, outline=border, width=border_width, tags=tags,
    )


def draw_scanlines(
    canvas: tk.Canvas,
    width: int,
    height: int,
    tag: str = "scanlines",
    step: int = 3,
    color: str = COLORS["bg_scanline"],
) -> None:
    """Draw subtle horizontal CRT scanlines across a Canvas background."""
    canvas.delete(tag)
    if width <= 0 or height <= 0:
        return
    for y in range(0, height, step):
        canvas.create_line(0, y, width, y, fill=color, width=1, tags=tag)
    canvas.tag_lower(tag)
