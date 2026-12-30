"""Core keyboard event monitoring engine, timer, settings, and file storage.

Privacy notice:
Taptory captures keyboard events EXCLUSIVELY from Tkinter event bindings
attached to its dedicated testing input widget. It uses NO global hooks,
NO background capture, NO clipboard access, NO screenshots, and NO network I/O.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import tkinter as tk
from typing import Callable

from theme import APP_NAME, APP_TAGLINE, APP_VERSION, LOG_FILENAME, SETTINGS_FILENAME

# Clean human-readable labels for special keys
SPECIAL_KEY_MAP: dict[str, str] = {
    "Return": "Enter",
    "KP_Enter": "Enter",
    "space": "Space",
    "BackSpace": "Backspace",
    "Tab": "Tab",
    "ISO_Left_Tab": "Tab",
    "Escape": "Escape",
    "Delete": "Delete",
    "Insert": "Insert",
    "Home": "Home",
    "End": "End",
    "Prior": "PageUp",
    "Next": "PageDown",
    "Up": "ArrowUp",
    "Down": "ArrowDown",
    "Left": "ArrowLeft",
    "Right": "ArrowRight",
    "Caps_Lock": "CapsLock",
    "Num_Lock": "NumLock",
    "Scroll_Lock": "ScrollLock",
    "Print": "PrintScreen",
    "Pause": "Pause",
}

# Pure modifier presses are ignored so typing uppercase letters (e.g. Shift+H)
# records a clean "H" event instead of noisy modifier chatter.
IGNORED_MODIFIERS: set[str] = {
    "Shift_L",
    "Shift_R",
    "Control_L",
    "Control_R",
    "Alt_L",
    "Alt_R",
    "Super_L",
    "Super_R",
    "Meta_L",
    "Meta_R",
    "Win_L",
    "Win_R",
    "Mode_switch",
}

# Tk event.state bit flags
STATE_CTRL = 0x0004
STATE_ALT = 0x0008 | 0x20000  # Mod1 / Alt on Windows Tk varies


def get_app_dir() -> Path:
    """Return the directory where Taptory stores keylog.txt and settings.json."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def format_duration(seconds: float) -> str:
    """Format elapsed seconds as HH:MM:SS."""
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_key_event(keysym: str, char: str = "", state: int = 0) -> str | None:
    """Convert a Tk key event into a readable label, or None if ignored."""
    if not keysym or keysym in IGNORED_MODIFIERS:
        return None

    # Special named keys first
    if keysym in SPECIAL_KEY_MAP:
        label = SPECIAL_KEY_MAP[keysym]
        if (state & STATE_CTRL) and label not in ("CapsLock", "NumLock", "ScrollLock"):
            return f"Ctrl+{label}"
        return label

    # Function keys (F1..F24)
    if keysym.startswith("F") and keysym[1:].isdigit():
        return keysym

    # Ctrl combinations with letters/symbols (e.g. Ctrl+C produces \x03 char)
    if state & STATE_CTRL:
        if len(keysym) == 1:
            return f"Ctrl+{keysym.upper()}"
        return f"Ctrl+{keysym}"

    # Printable single character (respects Shift / CapsLock / keyboard layout)
    if char and len(char) == 1 and char.isprintable():
        if char == " ":
            return "Space"
        return char

    # Fallback to keysym if printable single character
    if len(keysym) == 1 and keysym.isprintable():
        return keysym

    # Common punctuation keysyms when char is empty
    punctuation_map = {
        "comma": ",",
        "period": ".",
        "slash": "/",
        "backslash": "\\",
        "semicolon": ";",
        "colon": ":",
        "apostrophe": "'",
        "quotedbl": '"',
        "minus": "-",
        "underscore": "_",
        "plus": "+",
        "equal": "=",
        "bracketleft": "[",
        "bracketright": "]",
        "braceleft": "{",
        "braceright": "}",
        "grave": "`",
        "asciitilde": "~",
        "exclam": "!",
        "at": "@",
        "numbersign": "#",
        "dollar": "$",
        "percent": "%",
        "asciicircum": "^",
        "ampersand": "&",
        "asterisk": "*",
        "parenleft": "(",
        "parenright": ")",
        "less": "<",
        "greater": ">",
        "question": "?",
        "bar": "|",
    }
    if keysym in punctuation_map:
        return punctuation_map[keysym]

    return keysym


@dataclass(frozen=True)
class KeyEventRecord:
    """Single captured keystroke event from the dedicated testing input area."""

    time_short: str   # HH:MM:SS
    time_full: str    # YYYY-MM-DD HH:MM:SS
    key_label: str    # Human-readable label (e.g. H, Space, Enter)
    keysym: str = ""

    def format_display(self, show_timestamp: bool = True, arrow: str = "→") -> str:
        """Format event line for GUI display."""
        if show_timestamp:
            return f"[{self.time_short}] {arrow} {self.key_label}"
        return f"{arrow} {self.key_label}"

    def format_file_line(self) -> str:
        """Format event line for persistent .txt storage and export."""
        return f"[{self.time_full}] -> {self.key_label}"


class SettingsManager:
    """Load and persist user preferences in settings.json."""

    DEFAULTS: dict[str, bool] = {
        "auto_save": True,
        "show_timestamps": True,
        "confirm_clear": True,
    }

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (get_app_dir() / SETTINGS_FILENAME)
        self.values: dict[str, bool] = dict(self.DEFAULTS)
        self.load()

    def load(self) -> None:
        """Load settings from disk if available; fall back safely to defaults."""
        self.values = dict(self.DEFAULTS)
        if not self.path.exists():
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for key, default in self.DEFAULTS.items():
                    if isinstance(raw.get(key), bool):
                        self.values[key] = raw[key]
        except (OSError, json.JSONDecodeError, ValueError):
            # Corrupt settings file should never break application startup.
            self.values = dict(self.DEFAULTS)

    def save(self) -> tuple[bool, str]:
        """Persist current settings to disk."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.values, indent=2), encoding="utf-8")
            return True, "Settings saved."
        except OSError as exc:
            return False, f"Could not save settings: {exc}"

    def get(self, key: str) -> bool:
        return bool(self.values.get(key, self.DEFAULTS.get(key, False)))

    def set(self, key: str, value: bool) -> tuple[bool, str]:
        if key not in self.DEFAULTS:
            return False, f"Unknown setting: {key}"
        self.values[key] = bool(value)
        return self.save()


def open_file_in_os(path: Path) -> tuple[bool, str]:
    """Open a file with the operating system's default text viewer."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text("", encoding="utf-8")
        if sys.platform == "win32":
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
        return True, f"Opened {path.name}"
    except Exception as exc:  # pragma: no cover - OS viewer dependent
        return False, f"Could not open file:\n{exc}"


class LoggerEngine:
    """State controller for Taptory keystroke monitoring, timing, and log files."""

    STATUS_READY = "Ready"
    STATUS_RECORDING = "Recording"
    STATUS_STOPPED = "Stopped"

    def __init__(
        self,
        log_path: Path | None = None,
        settings: SettingsManager | None = None,
        on_error: Callable[[str], None] | None = None,
    ) -> None:
        self.log_path: Path = log_path or (get_app_dir() / LOG_FILENAME)
        self.settings = settings or SettingsManager()
        self.on_error = on_error

        self.status: str = self.STATUS_READY
        self.records: list[KeyEventRecord] = []

        self._accumulated_seconds: float = 0.0
        self._active_started_at: float | None = None
        self._session_marker_written: bool = False

    @property
    def is_recording(self) -> bool:
        return self.status == self.STATUS_RECORDING

    @property
    def key_count(self) -> int:
        return len(self.records)

    def elapsed_seconds(self) -> float:
        """Return total elapsed recording time for the current session."""
        total = self._accumulated_seconds
        if self._active_started_at is not None:
            total += max(0.0, time.monotonic() - self._active_started_at)
        return total

    def elapsed_formatted(self) -> str:
        return format_duration(self.elapsed_seconds())

    def start(self) -> None:
        """Begin or resume recording keyboard events."""
        if self.status == self.STATUS_RECORDING:
            return
        self.status = self.STATUS_RECORDING
        self._active_started_at = time.monotonic()
        if self.settings.get("auto_save") and not self._session_marker_written:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ok, msg = self._append_raw(f"\n--- {APP_NAME} Session Started: {now} ---\n")
            if ok:
                self._session_marker_written = True
            elif self.on_error:
                self.on_error(msg)

    def stop(self) -> None:
        """Immediately stop recording while preserving recorded events and time."""
        if self.status != self.STATUS_RECORDING:
            return
        if self._active_started_at is not None:
            self._accumulated_seconds += max(0.0, time.monotonic() - self._active_started_at)
            self._active_started_at = None
        self.status = self.STATUS_STOPPED
        if self.settings.get("auto_save") and self._session_marker_written:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._append_raw(f"--- {APP_NAME} Session Stopped: {now} (Keys: {self.key_count}) ---\n")
            self._session_marker_written = False

    def clear_session(self) -> None:
        """Clear in-memory session records and reset session duration."""
        self.records.clear()
        self._accumulated_seconds = 0.0
        if self.status == self.STATUS_RECORDING:
            self._active_started_at = time.monotonic()
        else:
            self._active_started_at = None
            if self.status == self.STATUS_STOPPED:
                self.status = self.STATUS_READY

    def clear_saved_file(self) -> tuple[bool, str]:
        """Truncate keylog.txt while preserving the file itself."""
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            self.log_path.write_text("", encoding="utf-8")
            self._session_marker_written = False
            return True, "Saved log file cleared."
        except OSError as exc:
            return False, f"Could not clear log file:\n{exc}"

    def record_tk_event(self, event: tk.Event) -> KeyEventRecord | None:
        """Record a Tk KeyPress event if actively recording."""
        if not self.is_recording:
            return None
        state_val = int(getattr(event, "state", 0) or 0)
        return self.record_key(
            keysym=getattr(event, "keysym", ""),
            char=getattr(event, "char", ""),
            state=state_val,
        )

    def record_key(self, keysym: str, char: str = "", state: int = 0) -> KeyEventRecord | None:
        """Format and record a key event, auto-saving to keylog.txt when enabled."""
        if not self.is_recording:
            return None
        label = format_key_event(keysym, char=char, state=state)
        if label is None:
            return None

        now = datetime.now()
        record = KeyEventRecord(
            time_short=now.strftime("%H:%M:%S"),
            time_full=now.strftime("%Y-%m-%d %H:%M:%S"),
            key_label=label,
            keysym=keysym,
        )
        self.records.append(record)

        if self.settings.get("auto_save"):
            prefix = ""
            if not self._session_marker_written:
                prefix = f"\n--- {APP_NAME} Session Started: {record.time_full} ---\n"
                self._session_marker_written = True
            ok, msg = self._append_raw(prefix + record.format_file_line() + "\n")
            if not ok and self.on_error:
                self.on_error(msg)
        return record

    def _append_raw(self, text: str) -> tuple[bool, str]:
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(text)
            return True, ""
        except OSError as exc:
            return False, f"Failed to write to {self.log_path.name}:\n{exc}"

    def ensure_log_file_exists(self) -> tuple[bool, str]:
        """Make sure keylog.txt exists on disk so Open File works immediately."""
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            if not self.log_path.exists():
                self.log_path.write_text("", encoding="utf-8")
            return True, str(self.log_path)
        except OSError as exc:
            return False, f"Could not create {self.log_path.name}:\n{exc}"

    def read_saved_log(self) -> tuple[bool, str]:
        """Read contents of keylog.txt safely."""
        if not self.log_path.exists():
            return True, ""
        try:
            return True, self.log_path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            return False, f"Could not read {self.log_path.name}:\n{exc}"

    def saved_file_stats(self) -> tuple[int, int]:
        """Return (size_bytes, event_line_count) for keylog.txt."""
        if not self.log_path.exists():
            return 0, 0
        try:
            size = self.log_path.stat().st_size
            content = self.log_path.read_text(encoding="utf-8", errors="replace")
            count = sum(
                1 for line in content.splitlines()
                if line.startswith("[") and ("->" in line or "→" in line)
            )
            return size, count
        except OSError:
            return 0, 0

    def export_logs(self, destination: Path, source: str = "session") -> tuple[bool, str]:
        """Export session or saved logs to a human-readable .txt file."""
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            exported_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            lines = [
                "=" * 58,
                f"  {APP_NAME} v{APP_VERSION} - Keyboard Event Log Export",
                f"  {APP_TAGLINE}",
                "=" * 58,
                f"Exported : {exported_at}",
                f"Source   : {'Current Session' if source == 'session' else str(self.log_path)}",
            ]

            if source == "saved":
                ok, content = self.read_saved_log()
                if not ok:
                    return False, content
                event_lines = [
                    ln for ln in content.splitlines()
                    if ln.startswith("[") and ("->" in ln or "→" in ln)
                ]
                lines.append(f"Events   : {len(event_lines)}")
                lines.append("-" * 58)
                if content.strip():
                    lines.append(content.strip())
                else:
                    lines.append("(No saved log entries found.)")
            else:
                lines.append(f"Events   : {len(self.records)}")
                lines.append(f"Duration : {self.elapsed_formatted()}")
                lines.append("-" * 58)
                if self.records:
                    for rec in self.records:
                        lines.append(rec.format_file_line())
                else:
                    lines.append("(No keystroke events recorded in this session.)")

            lines.append("")
            lines.append("Note: Captured strictly inside Taptory's dedicated testing")
            lines.append("input area for educational and privacy-aware demonstration.")
            destination.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return True, f"Logs exported successfully to:\n{destination}"
        except OSError as exc:
            return False, f"Failed to export logs:\n{exc}"
