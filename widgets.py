"""Reusable retro CRT green Tkinter widgets for Taptory."""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from typing import Callable

from icons import IconSet
from theme import COLORS, ThemeFonts, draw_glow_rect, draw_rounded_rect, draw_scanlines


class RetroActionButton(tk.Canvas):
    """Prominent icon-over-label dashboard control button with hover/active/disabled states."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        icon_name: str,
        icons: IconSet,
        fonts: ThemeFonts,
        command: Callable[[], None] | None = None,
        height: int = 72,
        primary: bool = False,
        bg: str = COLORS["bg_main"],
    ) -> None:
        super().__init__(
            parent,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._text = text
        self._icon_name = icon_name
        self._icons = icons
        self._fonts = fonts
        self._command = command
        self._primary = primary
        self._enabled = True
        self._hover = False
        self._pressed = False
        self._icon_ref: tk.PhotoImage | None = None

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set_enabled(self, enabled: bool) -> None:
        if self._enabled != enabled:
            self._enabled = enabled
            self.configure(cursor="hand2" if enabled else "arrow")
            if not enabled:
                self._hover = False
                self._pressed = False
            self._redraw()

    def set_primary(self, primary: bool) -> None:
        if self._primary != primary:
            self._primary = primary
            self._redraw()

    def _on_enter(self, _e: tk.Event) -> None:
        if self._enabled:
            self._hover = True
            self._redraw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hover = False
        self._pressed = False
        self._redraw()

    def _on_press(self, _e: tk.Event) -> None:
        if self._enabled:
            self._pressed = True
            self._redraw()

    def _on_release(self, event: tk.Event) -> None:
        if not self._enabled:
            return
        was_pressed = self._pressed
        self._pressed = False
        self._redraw()
        if was_pressed and 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            if self._command:
                self._command()

    def _redraw(self) -> None:
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10 or h < 10:
            return

        pad = 4
        if not self._enabled:
            fill = COLORS["bg_btn_disabled"]
            border = COLORS["border_disabled"]
            fg = COLORS["text_disabled"]
            icon_color = COLORS["text_disabled"]
            glow_mid = None
            glow_outer = None
        elif self._pressed:
            fill = COLORS["bg_btn_active"]
            border = COLORS["neon"]
            fg = COLORS["text_bright"]
            icon_color = COLORS["neon"]
            glow_mid = COLORS["glow_mid"]
            glow_outer = COLORS["glow_outer"]
        elif self._primary:
            fill = COLORS["bg_btn_primary_hover"] if self._hover else COLORS["bg_btn_primary"]
            border = COLORS["neon"]
            fg = COLORS["text_bright"] if self._hover else COLORS["soft"]
            icon_color = COLORS["neon"]
            glow_mid = COLORS["primary"] if self._hover else COLORS["glow_mid"]
            glow_outer = COLORS["glow_outer"]
        else:
            fill = COLORS["bg_btn_hover"] if self._hover else COLORS["bg_btn"]
            border = COLORS["bright"] if self._hover else COLORS["border"]
            fg = COLORS["text_bright"] if self._hover else COLORS["text"]
            icon_color = COLORS["neon"] if self._hover else COLORS["bright"]
            glow_mid = COLORS["glow_mid"] if self._hover else None
            glow_outer = COLORS["glow_outer"] if self._hover else None

        draw_glow_rect(
            self,
            pad, pad, w - pad, h - pad,
            radius=8,
            fill=fill,
            border=border,
            glow_mid=glow_mid,
            glow_outer=glow_outer,
            border_width=2.0 if self._primary and self._enabled else 1.5,
        )

        # Subtle top inner sheen line matching CRT bezel feel
        if self._enabled:
            self.create_line(
                pad + 12, pad + 3, w - pad - 12, pad + 3,
                fill=COLORS["glow_mid"] if not self._primary else COLORS["mid"],
                width=1,
            )

        offset = 1 if self._pressed else 0
        cx = w / 2.0
        cy = h / 2.0

        self._icon_ref = self._icons.get(self._icon_name, color=icon_color, scale=2)
        self.create_image(cx, cy - 11 + offset, image=self._icon_ref)
        self.create_text(
            cx, cy + 16 + offset,
            text=self._text,
            font=self._fonts.action_btn,
            fill=fg,
        )


class RetroButton(tk.Canvas):
    """Compact horizontal retro button with optional icon (e.g. Open File, Export, OK)."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        fonts: ThemeFonts,
        command: Callable[[], None] | None = None,
        icons: IconSet | None = None,
        icon_name: str | None = None,
        width: int = 122,
        height: int = 34,
        variant: str = "primary",
        bg: str = COLORS["bg_panel"],
    ) -> None:
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._text = text
        self._fonts = fonts
        self._command = command
        self._icons = icons
        self._icon_name = icon_name
        self._variant = variant
        self._enabled = True
        self._hover = False
        self._pressed = False
        self._icon_ref: tk.PhotoImage | None = None

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set_enabled(self, enabled: bool) -> None:
        if self._enabled != enabled:
            self._enabled = enabled
            self.configure(cursor="hand2" if enabled else "arrow")
            self._redraw()

    def set_text(self, text: str) -> None:
        self._text = text
        self._redraw()

    def _on_enter(self, _e: tk.Event) -> None:
        if self._enabled:
            self._hover = True
            self._redraw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hover = False
        self._pressed = False
        self._redraw()

    def _on_press(self, _e: tk.Event) -> None:
        if self._enabled:
            self._pressed = True
            self._redraw()

    def _on_release(self, event: tk.Event) -> None:
        if not self._enabled:
            return
        was_pressed = self._pressed
        self._pressed = False
        self._redraw()
        if was_pressed and 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            if self._command:
                self._command()

    def _redraw(self) -> None:
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10 or h < 10:
            return

        if not self._enabled:
            fill = COLORS["bg_btn_disabled"]
            border = COLORS["border_disabled"]
            fg = COLORS["text_disabled"]
            glow_mid = None
        elif self._variant == "primary":
            fill = COLORS["bg_open_btn_hover"] if self._hover else COLORS["bg_open_btn"]
            if self._pressed:
                fill = COLORS["bg_btn_active"]
            border = COLORS["neon"] if self._hover else COLORS["bright"]
            fg = COLORS["text_bright"] if self._hover else COLORS["soft"]
            glow_mid = COLORS["glow_mid"]
        elif self._variant == "danger":
            fill = COLORS["danger_bg_hover"] if self._hover else COLORS["danger_bg"]
            border = COLORS["neon"] if self._hover else COLORS["danger_border"]
            fg = COLORS["text_bright"]
            glow_mid = COLORS["glow_mid"] if self._hover else None
        else:
            fill = COLORS["bg_btn_hover"] if self._hover else COLORS["bg_btn"]
            border = COLORS["bright"] if self._hover else COLORS["border"]
            fg = COLORS["text_bright"] if self._hover else COLORS["text"]
            glow_mid = COLORS["glow_mid"] if self._hover else None

        draw_glow_rect(
            self,
            3, 3, w - 3, h - 3,
            radius=6,
            fill=fill,
            border=border,
            glow_mid=glow_mid,
            glow_outer=None,
            border_width=1.5,
        )

        offset = 1 if self._pressed else 0
        cy = h / 2.0 + offset
        if self._icons and self._icon_name:
            icon_color = COLORS["text_disabled"] if not self._enabled else COLORS["neon"]
            self._icon_ref = self._icons.get(self._icon_name, color=icon_color, scale=2)
            iw = self._icon_ref.width()
            text_w = tkfont.Font(root=self, font=self._fonts.small_bold).measure(self._text)
            gap = 7
            total_w = iw + gap + text_w
            start_x = max(8, (w - total_w) / 2.0)
            self.create_image(start_x + iw / 2.0, cy, image=self._icon_ref)
            self.create_text(
                start_x + iw + gap, cy,
                text=self._text,
                font=self._fonts.small_bold,
                fill=fg,
                anchor="w",
            )
        else:
            self.create_text(
                w / 2.0, cy,
                text=self._text,
                font=self._fonts.small_bold,
                fill=fg,
            )


class NavButton(tk.Canvas):
    """Sidebar navigation item with glowing pill highlight when active."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        icon_name: str,
        icons: IconSet,
        fonts: ThemeFonts,
        command: Callable[[], None],
        bg: str = COLORS["bg_main"],
        height: int = 38,
    ) -> None:
        super().__init__(
            parent,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._text = text
        self._icon_name = icon_name
        self._icons = icons
        self._fonts = fonts
        self._command = command
        self._active = False
        self._hover = False
        self._icon_ref: tk.PhotoImage | None = None

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonRelease-1>", self._on_click)

    def set_active(self, active: bool) -> None:
        if self._active != active:
            self._active = active
            self._redraw()

    def _on_enter(self, _e: tk.Event) -> None:
        self._hover = True
        self._redraw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hover = False
        self._redraw()

    def _on_click(self, _e: tk.Event) -> None:
        self._command()

    def _redraw(self) -> None:
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10 or h < 10:
            return

        if self._active:
            draw_glow_rect(
                self,
                3, 3, w - 3, h - 3,
                radius=6,
                fill=COLORS["bg_nav_active"],
                border=COLORS["neon"],
                glow_mid=COLORS["glow_mid"],
                glow_outer=COLORS["glow_outer"],
                border_width=1.8,
            )
            icon_color = COLORS["neon"]
            fg = COLORS["text_bright"]
            font = self._fonts.nav
        elif self._hover:
            draw_rounded_rect(
                self,
                3, 3, w - 3, h - 3,
                radius=6,
                fill=COLORS["bg_nav_hover"],
                outline=COLORS["border_dim"],
                width=1.2,
            )
            icon_color = COLORS["bright"]
            fg = COLORS["soft"]
            font = self._fonts.nav_inactive
        else:
            icon_color = COLORS["primary"]
            fg = COLORS["text"]
            font = self._fonts.nav_inactive

        cy = h / 2.0
        self._icon_ref = self._icons.get(self._icon_name, color=icon_color, scale=2)
        self.create_image(26, cy, image=self._icon_ref)
        self.create_text(50, cy, text=self._text, font=font, fill=fg, anchor="w")


class StatusPill(tk.Canvas):
    """Compact status indicator badge with glowing dot (e.g. Auto-save enabled)."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        fonts: ThemeFonts,
        enabled: bool = True,
        bg: str = COLORS["bg_panel"],
    ) -> None:
        super().__init__(
            parent,
            width=158,
            height=24,
            bg=bg,
            highlightthickness=0,
            bd=0,
        )
        self._text = text
        self._fonts = fonts
        self._enabled = enabled
        self.bind("<Configure>", lambda _e: self._redraw())
        self._redraw()

    def set_state(self, text: str, enabled: bool) -> None:
        self._text = text
        self._enabled = enabled
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        w = max(120, self.winfo_width())
        h = max(22, self.winfo_height())
        if self._enabled:
            fill = COLORS["bg_badge"]
            border = COLORS["border"]
            dot = COLORS["neon"]
            fg = COLORS["soft"]
        else:
            fill = COLORS["bg_badge_off"]
            border = COLORS["border_dim"]
            dot = COLORS["text_dim"]
            fg = COLORS["text_muted"]

        draw_rounded_rect(self, 2, 2, w - 2, h - 2, radius=10, fill=fill, outline=border, width=1.2)
        cy = round(h / 2.0)
        self.create_oval(10, cy - 4, 18, cy + 4, fill=dot, outline="")
        self.create_text(25, cy, text=self._text, font=self._fonts.badge, fill=fg, anchor="w")


class ToggleSwitch(tk.Canvas):
    """Retro CRT ON/OFF toggle pill switch for Settings."""

    def __init__(
        self,
        parent: tk.Misc,
        initial: bool = True,
        on_toggle: Callable[[bool], None] | None = None,
        bg: str = COLORS["bg_panel"],
    ) -> None:
        super().__init__(
            parent,
            width=58,
            height=26,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._value = bool(initial)
        self._on_toggle = on_toggle
        self._hover = False
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<ButtonRelease-1>", self._toggle)
        self._redraw()

    def get(self) -> bool:
        return self._value

    def set(self, value: bool) -> None:
        self._value = bool(value)
        self._redraw()

    def _set_hover(self, hovering: bool) -> None:
        self._hover = hovering
        self._redraw()

    def _toggle(self, _e: tk.Event) -> None:
        self._value = not self._value
        self._redraw()
        if self._on_toggle:
            self._on_toggle(self._value)

    def _redraw(self) -> None:
        self.delete("all")
        w, h = 58, 26
        if self._value:
            fill = "#114d26"
            border = COLORS["neon"] if self._hover else COLORS["bright"]
            knob_fill = COLORS["neon"]
            kx1, kx2 = w - 22, w - 6
            lbl, lx, anchor = "ON", 11, "w"
            lbl_color = COLORS["soft"]
        else:
            fill = "#07140b"
            border = COLORS["mid"] if self._hover else COLORS["border_dim"]
            knob_fill = COLORS["text_dim"]
            kx1, kx2 = 6, 22
            lbl, lx, anchor = "OFF", w - 9, "e"
            lbl_color = COLORS["text_dim"]

        draw_rounded_rect(self, 2, 2, w - 2, h - 2, radius=11, fill=fill, outline=border, width=1.5)
        self.create_oval(kx1, 5, kx2, h - 5, fill=knob_fill, outline="")
        self.create_text(lx, h / 2.0, text=lbl, font=("Consolas", 7, "bold"), fill=lbl_color, anchor=anchor)


class RetroScrollbar(tk.Canvas):
    """Custom retro phosphor-green vertical scrollbar matching the reference screenshot."""

    ARROW_SIZE = 16

    def __init__(
        self,
        parent: tk.Misc,
        command: Callable[..., None],
        width: int = 18,
        bg: str = COLORS["bg_panel"],
    ) -> None:
        super().__init__(
            parent,
            width=width,
            bg=bg,
            highlightthickness=0,
            bd=0,
        )
        self._command = command
        self._first = 0.0
        self._last = 1.0
        self._dragging = False
        self._drag_offset = 0.0
        self._hover_thumb = False

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", lambda _e: self._set_hover(False))

    def set(self, first: str | float, last: str | float) -> None:
        """Standard Tk scrollbar callback."""
        self._first = max(0.0, min(1.0, float(first)))
        self._last = max(self._first, min(1.0, float(last)))
        self._redraw()

    def _track_bounds(self) -> tuple[float, float]:
        h = self.winfo_height()
        return self.ARROW_SIZE + 3, max(self.ARROW_SIZE + 10, h - self.ARROW_SIZE - 3)

    def _thumb_bounds(self) -> tuple[float, float]:
        top, bottom = self._track_bounds()
        span = max(1.0, bottom - top)
        frac = self._last - self._first
        if frac >= 0.999:
            return top + 2, bottom - 2
        thumb_h = max(24.0, span * frac)
        usable = max(0.0, span - thumb_h)
        y1 = top + usable * (self._first / max(0.0001, 1.0 - frac))
        return y1, y1 + thumb_h

    def _set_hover(self, state: bool) -> None:
        if self._hover_thumb != state:
            self._hover_thumb = state
            self._redraw()

    def _on_motion(self, event: tk.Event) -> None:
        y1, y2 = self._thumb_bounds()
        self._set_hover(y1 <= event.y <= y2)

    def _on_press(self, event: tk.Event) -> None:
        h = self.winfo_height()
        if event.y <= self.ARROW_SIZE:
            self._command("scroll", -2, "units")
            return
        if event.y >= h - self.ARROW_SIZE:
            self._command("scroll", 2, "units")
            return

        y1, y2 = self._thumb_bounds()
        if y1 <= event.y <= y2:
            self._dragging = True
            self._drag_offset = event.y - y1
        else:
            top, bottom = self._track_bounds()
            frac = (event.y - top) / max(1.0, bottom - top)
            self._command("moveto", max(0.0, min(1.0, frac)))

    def _on_drag(self, event: tk.Event) -> None:
        if not self._dragging:
            return
        top, bottom = self._track_bounds()
        span = max(1.0, bottom - top)
        frac_vis = self._last - self._first
        if frac_vis >= 0.999:
            return
        thumb_h = max(24.0, span * frac_vis)
        usable = max(1.0, span - thumb_h)
        target_y = event.y - self._drag_offset
        pos = max(0.0, min(1.0, (target_y - top) / usable))
        self._command("moveto", pos * (1.0 - frac_vis))

    def _on_release(self, _e: tk.Event) -> None:
        self._dragging = False

    def _redraw(self) -> None:
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 8 or h < 44:
            return

        cx = w / 2.0
        # Up arrow
        up_color = COLORS["scroll_arrow"] if self._first > 0.001 else COLORS["scroll_arrow_dim"]
        self.create_polygon(cx, 5, cx - 5, 13, cx + 5, 13, fill=up_color, outline="")

        # Down arrow
        dn_color = COLORS["scroll_arrow"] if self._last < 0.999 else COLORS["scroll_arrow_dim"]
        self.create_polygon(cx, h - 5, cx - 5, h - 13, cx + 5, h - 13, fill=dn_color, outline="")

        # Track border
        top, bottom = self._track_bounds()
        draw_rounded_rect(
            self,
            cx - 4, top, cx + 4, bottom,
            radius=4,
            fill=COLORS["bg_scroll_track"],
            outline=COLORS["border_dim"],
            width=1.2,
        )

        # Thumb pill
        y1, y2 = self._thumb_bounds()
        thumb_color = (
            COLORS["scroll_thumb_hover"]
            if (self._hover_thumb or self._dragging)
            else COLORS["scroll_thumb"]
        )
        draw_rounded_rect(
            self,
            cx - 3.5, y1, cx + 3.5, y2,
            radius=3.5,
            fill=thumb_color,
            outline=COLORS["neon"],
            width=1.0,
        )


class RetroPanel(tk.Canvas):
    """Resizable rounded-border CRT container hosting an interior tk.Frame."""

    def __init__(
        self,
        parent: tk.Misc,
        pad_x: int = 10,
        pad_y: int = 8,
        radius: float = 8,
        fill: str = COLORS["bg_panel"],
        border: str = COLORS["border"],
        glow: bool = True,
        outer_bg: str = COLORS["bg_main"],
        scanlines: bool = False,
        height: int | None = None,
    ) -> None:
        kwargs: dict = {
            "bg": outer_bg,
            "highlightthickness": 0,
            "bd": 0,
        }
        if height is not None:
            kwargs["height"] = height
        super().__init__(parent, **kwargs)
        self._pad_x = pad_x
        self._pad_y = pad_y
        self._radius = radius
        self._fill = fill
        self._border = border
        self._glow = glow
        self._scanlines = scanlines

        self.inner = tk.Frame(self, bg=fill, bd=0, highlightthickness=0)
        self._win_id = self.create_window(pad_x, pad_y, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._on_configure)

    def _on_configure(self, event: tk.Event) -> None:
        w, h = event.width, event.height
        self.delete("frame_bg")
        if w < 12 or h < 12:
            return
        draw_glow_rect(
            self,
            3, 3, w - 3, h - 3,
            radius=self._radius,
            fill=self._fill,
            border=self._border,
            glow_mid=COLORS["glow_mid"] if self._glow else None,
            glow_outer=COLORS["glow_outer"] if self._glow else None,
            border_width=1.5,
            tags="frame_bg",
        )
        if self._scanlines:
            draw_scanlines(self, w, h, tag="frame_bg", step=4, color=COLORS["bg_scanline"])
        self.tag_lower("frame_bg")

        inner_w = max(1, w - self._pad_x * 2)
        inner_h = max(1, h - self._pad_y * 2)
        self.coords(self._win_id, self._pad_x, self._pad_y)
        self.itemconfigure(self._win_id, width=inner_w, height=inner_h)


def _center_dialog(parent: tk.Misc, dialog: tk.Toplevel, width: int, height: int) -> None:
    parent.update_idletasks()
    px = parent.winfo_rootx()
    py = parent.winfo_rooty()
    pw = parent.winfo_width()
    ph = parent.winfo_height()
    x = px + max(0, (pw - width) // 2)
    y = py + max(0, (ph - height) // 2)
    dialog.geometry(f"{width}x{height}+{x}+{y}")


def show_retro_confirm(
    parent: tk.Misc,
    title: str,
    message: str,
    fonts: ThemeFonts,
    confirm_text: str = "Confirm",
    cancel_text: str = "Cancel",
) -> bool:
    """Display a modal retro-green confirmation dialog. Returns True if confirmed."""
    result = {"confirmed": False}
    dlg = tk.Toplevel(parent)
    dlg.title(title)
    dlg.configure(bg=COLORS["bg_main"])
    dlg.overrideredirect(True)
    dlg.transient(parent)
    dlg.grab_set()

    w, h = 420, 196
    _center_dialog(parent, dlg, w, h)

    outer = tk.Canvas(dlg, width=w, height=h, bg=COLORS["bg_main"], highlightthickness=0, bd=0)
    outer.pack(fill="both", expand=True)
    draw_glow_rect(
        outer, 4, 4, w - 4, h - 4, radius=8,
        fill=COLORS["bg_dialog"], border=COLORS["neon"],
        glow_mid=COLORS["glow_mid"], glow_outer=COLORS["glow_outer"], border_width=2,
    )
    draw_scanlines(outer, w, h, tag="dlg_scan", step=4, color=COLORS["bg_scanline"])
    outer.create_line(18, 42, w - 18, 42, fill=COLORS["divider_bright"], width=1.2)
    outer.create_text(22, 24, text=f"> {title}", font=fonts.panel_title, fill=COLORS["neon"], anchor="w")
    outer.create_text(
        24, 92,
        text=message,
        font=fonts.body,
        fill=COLORS["text"],
        anchor="w",
        width=w - 48,
    )

    def _close(val: bool) -> None:
        result["confirmed"] = val
        try:
            dlg.grab_release()
        except tk.TclError:
            pass
        dlg.destroy()

    btn_frame = tk.Frame(outer, bg=COLORS["bg_dialog"])
    outer.create_window(w - 22, h - 30, window=btn_frame, anchor="e")

    cancel_btn = RetroButton(
        btn_frame, cancel_text, fonts, command=lambda: _close(False),
        width=102, height=32, variant="secondary", bg=COLORS["bg_dialog"],
    )
    cancel_btn.pack(side="left", padx=(0, 10))

    ok_btn = RetroButton(
        btn_frame, confirm_text, fonts, command=lambda: _close(True),
        width=118, height=32, variant="danger", bg=COLORS["bg_dialog"],
    )
    ok_btn.pack(side="left")

    dlg.bind("<Escape>", lambda _e: _close(False))
    dlg.bind("<Return>", lambda _e: _close(True))
    dlg.focus_force()
    parent.wait_window(dlg)
    return result["confirmed"]


def show_retro_message(
    parent: tk.Misc,
    title: str,
    message: str,
    fonts: ThemeFonts,
    is_error: bool = False,
) -> None:
    """Display a modal retro-green notification or error dialog."""
    dlg = tk.Toplevel(parent)
    dlg.title(title)
    dlg.configure(bg=COLORS["bg_main"])
    dlg.overrideredirect(True)
    dlg.transient(parent)
    dlg.grab_set()

    w, h = 440, 200
    _center_dialog(parent, dlg, w, h)

    outer = tk.Canvas(dlg, width=w, height=h, bg=COLORS["bg_main"], highlightthickness=0, bd=0)
    outer.pack(fill="both", expand=True)
    border_col = COLORS["status_warn"] if is_error else COLORS["neon"]
    draw_glow_rect(
        outer, 4, 4, w - 4, h - 4, radius=8,
        fill=COLORS["bg_dialog"], border=border_col,
        glow_mid=COLORS["glow_mid"], glow_outer=COLORS["glow_outer"], border_width=2,
    )
    draw_scanlines(outer, w, h, tag="dlg_scan", step=4, color=COLORS["bg_scanline"])
    outer.create_line(18, 42, w - 18, 42, fill=border_col, width=1.2)
    outer.create_text(22, 24, text=f"> {title}", font=fonts.panel_title, fill=border_col, anchor="w")
    outer.create_text(
        24, 96,
        text=message,
        font=fonts.body,
        fill=COLORS["text"],
        anchor="w",
        width=w - 48,
    )

    def _close() -> None:
        try:
            dlg.grab_release()
        except tk.TclError:
            pass
        dlg.destroy()

    ok_btn = RetroButton(
        outer, "OK", fonts, command=_close,
        width=96, height=32, variant="primary", bg=COLORS["bg_dialog"],
    )
    outer.create_window(w - 22, h - 30, window=ok_btn, anchor="e")

    dlg.bind("<Escape>", lambda _e: _close())
    dlg.bind("<Return>", lambda _e: _close())
    dlg.focus_force()
    parent.wait_window(dlg)
