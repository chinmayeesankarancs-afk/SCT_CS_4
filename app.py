"""Main window shell and controller for the Taptory desktop application."""

from __future__ import annotations

import ctypes
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog

from icons import IconSet, draw_circuit_flourish, draw_keycap_logo
from logger_engine import LoggerEngine, SettingsManager, open_file_in_os
from pages.about import AboutPage
from pages.dashboard import DashboardPage
from pages.logs_page import LogsPage
from pages.settings_page import SettingsPage
from theme import (
    APP_NAME,
    APP_SUBTITLE,
    APP_TAGLINE,
    APP_TITLE,
    COLORS,
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
    HEADER_HEIGHT,
    MIN_HEIGHT,
    MIN_WIDTH,
    SIDEBAR_WIDTH,
    ThemeFonts,
    draw_rounded_rect,
    draw_scanlines,
)
from widgets import NavButton, show_retro_confirm, show_retro_message


def _get_work_area() -> tuple[int, int, int, int]:
    """Return (left, top, right, bottom) of the primary usable screen area."""
    if sys.platform == "win32":
        try:
            from ctypes import wintypes

            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", wintypes.LONG),
                    ("top", wintypes.LONG),
                    ("right", wintypes.LONG),
                    ("bottom", wintypes.LONG),
                ]

            rect = RECT()
            if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0):
                return rect.left, rect.top, rect.right, rect.bottom
        except Exception:
            pass
    return 0, 0, 1280, 760


class HeaderControlButton(tk.Canvas):
    """Minimal retro pixel window control button (_, □, ×)."""

    def __init__(
        self,
        parent: tk.Misc,
        icon_name: str,
        icons: IconSet,
        command,
        is_close: bool = False,
    ) -> None:
        super().__init__(
            parent,
            width=36,
            height=HEADER_HEIGHT - 2,
            bg=COLORS["bg_deep"],
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._icon_name = icon_name
        self._icons = icons
        self._command = command
        self._is_close = is_close
        self._hover = False
        self._icon_ref: tk.PhotoImage | None = None

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<ButtonRelease-1>", lambda _e: self._command())

    def set_icon(self, icon_name: str) -> None:
        self._icon_name = icon_name
        self._redraw()

    def _set_hover(self, hovering: bool) -> None:
        self._hover = hovering
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        w = self.winfo_width() or 36
        h = self.winfo_height() or (HEADER_HEIGHT - 2)
        bg = COLORS["bg_nav_active"] if self._hover else COLORS["bg_deep"]
        if self._hover and self._is_close:
            bg = "#1e592d"
        self.configure(bg=bg)
        color = COLORS["text_bright"] if self._hover else COLORS["bright"]
        self._icon_ref = self._icons.get(self._icon_name, color=color, scale=2)
        self.create_image(w / 2.0, h / 2.0, image=self._icon_ref)


class TaptoryApp:
    """Top-level desktop application controller."""

    def __init__(
        self,
        root: tk.Tk | None = None,
        log_path: Path | None = None,
        settings_path: Path | None = None,
    ) -> None:
        self.root = root or tk.Tk()
        self.root.title(f"{APP_TITLE} — {APP_SUBTITLE}")
        self.root.configure(bg=COLORS["bg_main"])
        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)

        # Frameless custom retro terminal frame with taskbar support & edge resizing
        self._is_maximized = False
        self._normal_geometry = ""
        self._drag_origin: tuple[int, int] | None = None
        self._resize_origin: tuple[int, int, int, int, str] | None = None
        self._minimizing = False
        self._tick_after_id: str | None = None

        self.root.overrideredirect(True)
        self._center_initial_window()
        self._enable_windows_taskbar()

        self.fonts = ThemeFonts(self.root)
        self.icons = IconSet(self.root)

        self.settings = SettingsManager(path=settings_path)
        self.engine = LoggerEngine(
            log_path=log_path,
            settings=self.settings,
            on_error=self._show_error,
        )
        # Ensure keylog.txt exists so Open File & Logs page work right away
        self.engine.ensure_log_file_exists()

        self._build_shell()
        self._build_pages()
        self.show_page("dashboard")

        # Handle taskbar restore safely on Windows when overrideredirect is used
        self.root.bind("<Map>", self._on_map)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._schedule_tick()

    def _center_initial_window(self) -> None:
        wl, wt, wr, wb = _get_work_area()
        avail_w = wr - wl
        avail_h = wb - wt
        w = min(DEFAULT_WIDTH, max(MIN_WIDTH, avail_w - 48))
        h = min(DEFAULT_HEIGHT, max(MIN_HEIGHT, avail_h - 48))
        x = wl + (avail_w - w) // 2
        y = wt + (avail_h - h) // 2
        self._normal_geometry = f"{w}x{h}+{x}+{y}"
        self.root.geometry(self._normal_geometry)

    def _enable_windows_taskbar(self) -> None:
        """Keep a frameless window visible in the Windows taskbar and Alt+Tab."""
        if sys.platform != "win32":
            return
        try:
            self.root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            if not hwnd:
                hwnd = self.root.winfo_id()
            gwl_exstyle = -20
            ws_ex_appwindow = 0x00040000
            ws_ex_toolwindow = 0x00000080
            style = ctypes.windll.user32.GetWindowLongW(hwnd, gwl_exstyle)
            style = (style & ~ws_ex_toolwindow) | ws_ex_appwindow
            ctypes.windll.user32.SetWindowLongW(hwnd, gwl_exstyle, style)
            # Refresh window style frame
            self.root.withdraw()
            self.root.after(10, self.root.deiconify)
        except Exception:
            pass

    def _build_shell(self) -> None:
        # Outer thin phosphor green border frame
        self.outer_frame = tk.Frame(
            self.root,
            bg=COLORS["bg_main"],
            highlightbackground=COLORS["bright"],
            highlightcolor=COLORS["neon"],
            highlightthickness=2,
            bd=0,
        )
        self.outer_frame.pack(fill="both", expand=True)

        # ---- Top Header Bar ----
        self.header = tk.Frame(
            self.outer_frame,
            bg=COLORS["bg_deep"],
            height=HEADER_HEIGHT,
            bd=0,
            highlightthickness=0,
        )
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        hdr_left = tk.Frame(self.header, bg=COLORS["bg_deep"])
        hdr_left.pack(side="left", fill="y", padx=(12, 0))

        self._hdr_kb_icon = self.icons.get("keyboard", color=COLORS["neon"], scale=2)
        kb_lbl = tk.Label(hdr_left, image=self._hdr_kb_icon, bg=COLORS["bg_deep"])
        kb_lbl.pack(side="left", padx=(0, 10))

        title_lbl = tk.Label(
            hdr_left,
            text=APP_TITLE,
            font=self.fonts.header_title,
            fg=COLORS["neon"],
            bg=COLORS["bg_deep"],
        )
        title_lbl.pack(side="left")

        sep_lbl = tk.Label(
            hdr_left,
            text="|",
            font=self.fonts.header_sub,
            fg=COLORS["mid"],
            bg=COLORS["bg_deep"],
        )
        sep_lbl.pack(side="left", padx=10)

        sub_lbl = tk.Label(
            hdr_left,
            text=APP_SUBTITLE,
            font=self.fonts.header_sub,
            fg=COLORS["soft"],
            bg=COLORS["bg_deep"],
        )
        sub_lbl.pack(side="left")

        # Window control buttons (right side)
        hdr_right = tk.Frame(self.header, bg=COLORS["bg_deep"])
        hdr_right.pack(side="right", fill="y", padx=(0, 4))

        self.btn_win_min = HeaderControlButton(hdr_right, "win_min", self.icons, self.minimize)
        self.btn_win_min.pack(side="left")
        self.btn_win_max = HeaderControlButton(hdr_right, "win_max", self.icons, self.toggle_maximize)
        self.btn_win_max.pack(side="left")
        self.btn_win_close = HeaderControlButton(
            hdr_right, "win_close", self.icons, self.close, is_close=True
        )
        self.btn_win_close.pack(side="left")

        # Drag & double-click maximize bindings on header
        for widget in (self.header, hdr_left, kb_lbl, title_lbl, sep_lbl, sub_lbl):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._do_drag)
            widget.bind("<ButtonRelease-1>", self._stop_drag)
            widget.bind("<Double-Button-1>", lambda _e: self.toggle_maximize())

        # Header bottom phosphor divider line
        tk.Frame(self.outer_frame, height=2, bg=COLORS["bright"]).pack(fill="x")
        tk.Frame(self.outer_frame, height=1, bg=COLORS["glow_outer"]).pack(fill="x")

        # ---- Main Workspace (Sidebar + Content) ----
        self.workspace = tk.Frame(self.outer_frame, bg=COLORS["bg_main"])
        self.workspace.pack(fill="both", expand=True)

        # Left Sidebar
        self.sidebar = tk.Frame(
            self.workspace,
            bg=COLORS["bg_main"],
            width=SIDEBAR_WIDTH,
            bd=0,
            highlightthickness=0,
        )
        self.sidebar.pack(side="left", fill="y", padx=(10, 6), pady=(8, 8))
        self.sidebar.pack_propagate(False)

        self._build_sidebar()

        # Right Page Container
        self.content_area = tk.Frame(self.workspace, bg=COLORS["bg_main"], bd=0, highlightthickness=0)
        self.content_area.pack(side="left", fill="both", expand=True, padx=(8, 12), pady=(10, 10))

        # Subtle bottom-right resize grip & edge hit zones for frameless window
        self._build_resize_grips()

    def _build_sidebar(self) -> None:
        # Top Branding Canvas (keycap logo + sparkles + TAPTORY + tagline)
        self.brand_canvas = tk.Canvas(
            self.sidebar,
            width=SIDEBAR_WIDTH,
            height=198,
            bg=COLORS["bg_main"],
            highlightthickness=0,
            bd=0,
        )
        self.brand_canvas.pack(fill="x", pady=(2, 4))
        self.brand_canvas.bind("<Configure>", lambda _e: self._draw_brand_area())

        # Navigation buttons
        self.nav_frame = tk.Frame(self.sidebar, bg=COLORS["bg_main"])
        self.nav_frame.pack(fill="x", padx=2, pady=(2, 8))

        self.nav_buttons: dict[str, NavButton] = {}
        nav_items = [
            ("dashboard", "Dashboard", "play"),
            ("about", "About", "info"),
            ("settings", "Settings", "gear"),
            ("logs", "Logs", "doc"),
        ]
        for key, label, icon_name in nav_items:
            btn = NavButton(
                self.nav_frame,
                text=label,
                icon_name=icon_name,
                icons=self.icons,
                fonts=self.fonts,
                command=lambda k=key: self.show_page(k),
                height=38,
            )
            btn.pack(fill="x", pady=3)
            self.nav_buttons[key] = btn

        # Flexible spacer keeps security box anchored near bottom
        tk.Frame(self.sidebar, bg=COLORS["bg_main"]).pack(fill="both", expand=True)

        # Bottom Security Banner ("Stay Aware. Stay Secure.") + pixel circuit flourish
        self.security_canvas = tk.Canvas(
            self.sidebar,
            width=SIDEBAR_WIDTH,
            height=82,
            bg=COLORS["bg_main"],
            highlightthickness=0,
            bd=0,
        )
        self.security_canvas.pack(fill="x", pady=(4, 0))
        self.security_canvas.bind("<Configure>", lambda _e: self._draw_security_card())

    def _draw_brand_area(self) -> None:
        c = self.brand_canvas
        c.delete("all")
        w = c.winfo_width() or SIDEBAR_WIDTH
        h = c.winfo_height() or 198
        cx = w / 2.0

        draw_scanlines(c, w, h, tag="brand_scan", step=4, color="#030b06")

        # Floating retro 4-point pixel sparkles around keycap (matching reference screenshot)
        self._sp_lg = self.icons.get("sparkle_lg", color=COLORS["primary"], scale=1)
        self._sp_sm = self.icons.get("sparkle_sm", color=COLORS["bright"], scale=2)
        c.create_image(26, 22, image=self._sp_lg)
        c.create_image(w - 28, 18, image=self._sp_lg)
        c.create_image(22, 102, image=self._sp_sm)
        c.create_image(w - 24, 100, image=self._sp_sm)

        # 2D pixel-inspired keyboard keycap with </>
        draw_keycap_logo(c, cx, 66, width=124, height=82, font=self.fonts.keycap_code)

        # Application Name: TAPTORY with subtle phosphor shadow glow
        c.create_text(
            cx + 1.5, 141.5, text=APP_NAME, font=self.fonts.brand, fill=COLORS["glow_mid"]
        )
        c.create_text(cx, 140, text=APP_NAME, font=self.fonts.brand, fill=COLORS["neon"])

        # Tagline: Monitor • Record • Analyze
        c.create_text(cx, 172, text=APP_TAGLINE, font=self.fonts.tagline, fill=COLORS["bright"])

    def _draw_security_card(self) -> None:
        c = self.security_canvas
        c.delete("all")
        w = c.winfo_width() or SIDEBAR_WIDTH
        h = c.winfo_height() or 82

        draw_scanlines(c, w, h, tag="sec_scan", step=4, color="#030b06")

        # Subtle notched retro border matching bottom-left card in screenshot
        draw_rounded_rect(
            c, 4, 4, w - 4, h - 18,
            radius=9, fill=COLORS["bg_panel"], outline=COLORS["border"], width=1.5,
        )
        # Inner corner accent ticks
        c.create_line(14, 7, 30, 7, fill=COLORS["glow_mid"], width=1)
        c.create_line(w - 30, h - 21, w - 14, h - 21, fill=COLORS["glow_mid"], width=1)

        self._shield_icon = self.icons.get("shield_lock", color=COLORS["neon"], scale=2)
        c.create_image(44, (h - 14) / 2.0, image=self._shield_icon)

        c.create_text(
            78, (h - 14) / 2.0 - 9,
            text="Stay Aware.",
            font=self.fonts.security,
            fill=COLORS["soft"],
            anchor="w",
        )
        c.create_text(
            78, (h - 14) / 2.0 + 9,
            text="Stay Secure.",
            font=self.fonts.security,
            fill=COLORS["soft"],
            anchor="w",
        )

        # Minimal retro pixel circuit trace along bottom edge
        draw_circuit_flourish(c, 8, h - 9, width=min(108, w - 20))

    def _build_resize_grips(self) -> None:
        # Corner resize grip (bottom-right) with subtle diagonal green lines
        self.grip_se = tk.Canvas(
            self.outer_frame,
            width=14,
            height=14,
            bg=COLORS["bg_main"],
            highlightthickness=0,
            bd=0,
            cursor="size_nw_se",
        )
        self.grip_se.create_line(4, 12, 12, 4, fill=COLORS["border_dim"], width=1)
        self.grip_se.create_line(8, 12, 12, 8, fill=COLORS["primary"], width=1)
        self.grip_se.place(relx=1.0, rely=1.0, anchor="se", x=-1, y=-1)

        self.grip_se.bind("<ButtonPress-1>", lambda e: self._start_resize(e, "se"))
        self.grip_se.bind("<B1-Motion>", self._do_resize)
        self.grip_se.bind("<ButtonRelease-1>", self._stop_resize)

        # Thin invisible right/bottom resize edge handles
        edge_e = tk.Frame(self.outer_frame, bg=COLORS["bg_main"], width=4, cursor="size_we")
        edge_e.place(relx=1.0, rely=0.0, relheight=1.0, anchor="ne", y=HEADER_HEIGHT)
        edge_e.bind("<ButtonPress-1>", lambda e: self._start_resize(e, "e"))
        edge_e.bind("<B1-Motion>", self._do_resize)
        edge_e.bind("<ButtonRelease-1>", self._stop_resize)

        edge_s = tk.Frame(self.outer_frame, bg=COLORS["bg_main"], height=4, cursor="size_ns")
        edge_s.place(relx=0.0, rely=1.0, relwidth=1.0, anchor="sw")
        edge_s.bind("<ButtonPress-1>", lambda e: self._start_resize(e, "s"))
        edge_s.bind("<B1-Motion>", self._do_resize)
        edge_s.bind("<ButtonRelease-1>", self._stop_resize)

        tk.Misc.lift(self.grip_se)

    def _build_pages(self) -> None:
        self.dashboard_page = DashboardPage(
            self.content_area,
            engine=self.engine,
            icons=self.icons,
            fonts=self.fonts,
            on_start=self.start_logging,
            on_stop=self.stop_logging,
            on_clear=self.clear_logs,
            on_export=lambda: self.export_logs("session"),
            on_open_file=self.open_log_file,
            on_key_event=self.handle_key_event,
        )
        self.about_page = AboutPage(self.content_area, self.icons, self.fonts)
        self.settings_page = SettingsPage(
            self.content_area,
            engine=self.engine,
            icons=self.icons,
            fonts=self.fonts,
            on_setting_changed=self.handle_setting_changed,
        )
        self.logs_page = LogsPage(
            self.content_area,
            engine=self.engine,
            icons=self.icons,
            fonts=self.fonts,
            on_open_file=self.open_log_file,
            on_export_source=self.export_logs,
            on_clear_saved_file=self.clear_saved_file,
        )

        self.pages: dict[str, tk.Frame] = {
            "dashboard": self.dashboard_page,
            "about": self.about_page,
            "settings": self.settings_page,
            "logs": self.logs_page,
        }

    def show_page(self, page_key: str) -> None:
        for key, frame in self.pages.items():
            if key == page_key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()
        for key, btn in self.nav_buttons.items():
            btn.set_active(key == page_key)

        if page_key == "settings":
            self.settings_page.refresh()
        elif page_key == "logs":
            self.logs_page.refresh()
        elif page_key == "dashboard":
            self.dashboard_page.refresh_state()

    # ---- Core Monitoring Actions ----

    def start_logging(self) -> None:
        self.engine.start()
        self.dashboard_page.refresh_state()
        self.dashboard_page.focus_input()

    def stop_logging(self) -> None:
        self.engine.stop()
        self.dashboard_page.refresh_state()
        if self.logs_page.winfo_ismapped():
            self.logs_page.refresh()

    def clear_logs(self) -> None:
        if self.engine.key_count == 0:
            return
        if self.settings.get("confirm_clear"):
            confirmed = show_retro_confirm(
                self.root,
                "Clear Session Logs",
                (
                    f"Clear all {self.engine.key_count} recorded key events from the current "
                    "session display?\n\nSaved records in keylog.txt will remain preserved."
                ),
                self.fonts,
                confirm_text="Clear Logs",
                cancel_text="Cancel",
            )
            if not confirmed:
                return
        self.engine.clear_session()
        self.dashboard_page.clear_input_box()
        self.dashboard_page.refresh_events()
        self.dashboard_page.refresh_state()

    def clear_saved_file(self) -> None:
        if self.settings.get("confirm_clear"):
            confirmed = show_retro_confirm(
                self.root,
                "Clear Saved Log File",
                (
                    "Erase all previously saved entries inside keylog.txt?\n\n"
                    "This action cannot be undone."
                ),
                self.fonts,
                confirm_text="Clear File",
                cancel_text="Cancel",
            )
            if not confirmed:
                return
        ok, msg = self.engine.clear_saved_file()
        if not ok:
            self._show_error(msg)
        self.logs_page.refresh()
        self.settings_page.refresh()
        self.dashboard_page.refresh_state()

    def export_logs(self, source: str = "session") -> None:
        default_name = "taptory_session_export.txt" if source == "session" else "taptory_saved_export.txt"
        dest_str = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Taptory Logs",
            defaultextension=".txt",
            initialfile=default_name,
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not dest_str:
            return
        ok, msg = self.engine.export_logs(Path(dest_str), source=source)
        show_retro_message(
            self.root,
            "Export Successful" if ok else "Export Error",
            msg,
            self.fonts,
            is_error=not ok,
        )

    def open_log_file(self) -> None:
        ok, msg = open_file_in_os(self.engine.log_path)
        if not ok:
            self._show_error(msg)

    def handle_key_event(self, event: tk.Event) -> None:
        record = self.engine.record_tk_event(event)
        if record is not None:
            self.dashboard_page.append_event(record)

    def handle_setting_changed(self, key: str, value: bool) -> None:
        ok, msg = self.settings.set(key, value)
        if not ok:
            self._show_error(msg)
        self.dashboard_page.refresh_state()
        if key == "show_timestamps":
            self.dashboard_page.refresh_events()
            self.logs_page.refresh()

    def _show_error(self, message: str) -> None:
        show_retro_message(self.root, "Taptory Error", message, self.fonts, is_error=True)

    # ---- Timer Loop ----

    def _schedule_tick(self) -> None:
        self._tick_after_id = self.root.after(500, self._tick)

    def _tick(self) -> None:
        self.dashboard_page.update_timer()
        self._schedule_tick()

    # ---- Window Drag, Resize, Minimize, Maximize, Close ----

    def _start_drag(self, event: tk.Event) -> None:
        if self._is_maximized:
            return
        self._drag_origin = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def _do_drag(self, event: tk.Event) -> None:
        if self._drag_origin is None or self._is_maximized:
            return
        dx, dy = self._drag_origin
        self.root.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _stop_drag(self, _e: tk.Event) -> None:
        self._drag_origin = None

    def _start_resize(self, event: tk.Event, mode: str) -> None:
        if self._is_maximized:
            return
        self._resize_origin = (
            event.x_root,
            event.y_root,
            self.root.winfo_width(),
            self.root.winfo_height(),
            mode,
        )

    def _do_resize(self, event: tk.Event) -> None:
        if self._resize_origin is None or self._is_maximized:
            return
        sx, sy, sw, sh, mode = self._resize_origin
        nw = sw
        nh = sh
        if "e" in mode:
            nw = max(MIN_WIDTH, sw + (event.x_root - sx))
        if "s" in mode:
            nh = max(MIN_HEIGHT, sh + (event.y_root - sy))
        self.root.geometry(f"{nw}x{nh}")

    def _stop_resize(self, _e: tk.Event) -> None:
        self._resize_origin = None

    def minimize(self) -> None:
        self._minimizing = True
        self.root.overrideredirect(False)
        self.root.iconify()

    def _on_map(self, _e: tk.Event) -> None:
        if self._minimizing and self.root.state() == "normal":
            self._minimizing = False
            self.root.overrideredirect(True)
            self._enable_windows_taskbar()

    def toggle_maximize(self) -> None:
        if not self._is_maximized:
            self._normal_geometry = self.root.geometry()
            wl, wt, wr, wb = _get_work_area()
            self.root.geometry(f"{wr - wl}x{wb - wt}+{wl}+{wt}")
            self._is_maximized = True
            self.btn_win_max.set_icon("win_restore")
        else:
            self.root.geometry(self._normal_geometry)
            self._is_maximized = False
            self.btn_win_max.set_icon("win_max")

    def close(self) -> None:
        if self._tick_after_id is not None:
            try:
                self.root.after_cancel(self._tick_after_id)
            except tk.TclError:
                pass
            self._tick_after_id = None
        if self.engine.is_recording:
            self.engine.stop()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()
