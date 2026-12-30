"""Pure-Tkinter pixel-art icon renderers and 2D keycap logo for Taptory.

Zero external dependencies: icons are generated from crisp pixel matrices into
tk.PhotoImage instances so they match the retro CRT terminal aesthetic sharply
at any DPI.
"""

from __future__ import annotations

import tkinter as tk

from theme import COLORS


def _render_matrix(
    master: tk.Misc,
    rows: list[str],
    palette: dict[str, str],
    scale: int = 2,
) -> tk.PhotoImage:
    """Build a crisp scaled tk.PhotoImage from an ASCII pixel matrix."""
    h = len(rows)
    w = len(rows[0]) if h else 0
    img = tk.PhotoImage(master=master, width=w * scale, height=h * scale)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            color = palette.get(ch)
            if not color:
                continue
            x0 = x * scale
            y0 = y * scale
            img.put(color, to=(x0, y0, x0 + scale, y0 + scale))
    return img


# 15x9 pixel keyboard outline with crisp key blocks
_KEYBOARD_MATRIX = [
    ".#############.",
    "#.............#",
    "#.##.##.##.##.#",
    "#.............#",
    "#.#.##.##.##..#",
    "#.............#",
    "#..#########..#",
    "#.............#",
    ".#############.",
]

# 9x10 play triangle
_PLAY_MATRIX = [
    "#........",
    "###......",
    "#####....",
    "#######..",
    "#########",
    "#######..",
    "#####....",
    "###......",
    "#........",
]

# 9x9 rounded stop square
_STOP_MATRIX = [
    ".#######.",
    "#########",
    "#########",
    "#########",
    "#########",
    "#########",
    "#########",
    "#########",
    ".#######.",
]

# 11x11 trash bin
_TRASH_MATRIX = [
    "...#####...",
    ".#########.",
    ".#.......#.",
    "..#######..",
    "..#.#.#.#..",
    "..#.#.#.#..",
    "..#.#.#.#..",
    "..#.#.#.#..",
    "..#.#.#.#..",
    "..#.....#..",
    "...#####...",
]

# 11x11 download tray arrow
_DOWNLOAD_MATRIX = [
    "....###....",
    "....###....",
    "....###....",
    "..#######..",
    "...#####...",
    "....###....",
    ".....#.....",
    "#.........#",
    "#.........#",
    "###########",
    ".#########.",
]

# 11x11 circle-i info icon
_INFO_MATRIX = [
    "...#####...",
    ".##.....##.",
    ".#...#...#.",
    "#.........#",
    "#...##....#",
    "#....#....#",
    "#....#....#",
    "#...###...#",
    ".#.......#.",
    ".##.....##.",
    "...#####...",
]

# 11x11 gear / cog icon
_GEAR_MATRIX = [
    "....###....",
    ".#..###..#.",
    ".####.####.",
    "..##...##..",
    "###.....###",
    "##..###..##",
    "###.....###",
    "..##...##..",
    ".####.####.",
    ".#..###..#.",
    "....###....",
]

# 10x11 document icon
_DOC_MATRIX = [
    "#######...",
    "#.....##..",
    "#.....#.#.",
    "#..####.##",
    "#........#",
    "#.######.#",
    "#........#",
    "#.######.#",
    "#........#",
    "#.####...#",
    "##########",
]

# 11x11 clock icon
_CLOCK_MATRIX = [
    "...#####...",
    ".##.....##.",
    ".#...#...#.",
    "#....#....#",
    "#....#....#",
    "#....###..#",
    "#.........#",
    "#.........#",
    ".#.......#.",
    ".##.....##.",
    "...#####...",
]

# 13x10 pulse / live waveform icon
_PULSE_MATRIX = [
    ".....#.......",
    ".....#.......",
    "....#.#......",
    "....#.#......",
    "###.#.#...###",
    "..#.#..#.#...",
    "...#...#.#...",
    "...#...#.#...",
    "........#....",
    "........#....",
]

# 12x9 folder icon (solid bright retro look matching screenshot)
_FOLDER_MATRIX = [
    ".####.......",
    "######......",
    "############",
    "############",
    "############",
    "############",
    "############",
    "############",
    ".##########.",
]

# 13x15 shield with padlock inside
_SHIELD_LOCK_MATRIX = [
    ".....###.....",
    "..###...###..",
    "##.........##",
    "#...........#",
    "#....###....#",
    "#...#...#...#",
    "#...#...#...#",
    "#..#######..#",
    "#..###.###..#",
    "#..###.###..#",
    ".#.#######.#.",
    ".#.........#.",
    "..##.....##..",
    "....##.##....",
    "......#......",
]

# 9x9 small sparkle star
_SPARKLE_LG = [
    "....#....",
    "....#....",
    "...###...",
    "..##.##..",
    "###...###",
    "..##.##..",
    "...###...",
    "....#....",
    "....#....",
]

_SPARKLE_SM = [
    "..#..",
    "..#..",
    "#####",
    "..#..",
    "..#..",
]

# 9x9 window control icons
_WIN_MIN = [
    ".........",
    ".........",
    ".........",
    ".........",
    ".........",
    ".........",
    ".#######.",
    ".#######.",
    ".........",
]

_WIN_MAX = [
    ".#######.",
    ".#######.",
    ".#.....#.",
    ".#.....#.",
    ".#.....#.",
    ".#.....#.",
    ".#.....#.",
    ".#######.",
    ".........",
]

_WIN_RESTORE = [
    "..######.",
    "..#....#.",
    ".######.#",
    ".#....#.#",
    ".#....###",
    ".#....#..",
    ".#....#..",
    ".######..",
    ".........",
]

_WIN_CLOSE = [
    "#.......#",
    "##.....##",
    ".##...##.",
    "..##.##..",
    "...###...",
    "..##.##..",
    ".##...##.",
    "##.....##",
    "#.......#",
]


class IconSet:
    """Caches generated pixel-art PhotoImages bound to the Tk root."""

    def __init__(self, master: tk.Misc) -> None:
        self.master = master
        self._cache: dict[tuple[str, str, int], tk.PhotoImage] = {}

    def get(self, name: str, color: str = COLORS["neon"], scale: int = 2) -> tk.PhotoImage:
        key = (name, color, scale)
        if key in self._cache:
            return self._cache[key]

        matrices = {
            "keyboard": _KEYBOARD_MATRIX,
            "play": _PLAY_MATRIX,
            "stop": _STOP_MATRIX,
            "trash": _TRASH_MATRIX,
            "download": _DOWNLOAD_MATRIX,
            "info": _INFO_MATRIX,
            "gear": _GEAR_MATRIX,
            "doc": _DOC_MATRIX,
            "clock": _CLOCK_MATRIX,
            "pulse": _PULSE_MATRIX,
            "folder": _FOLDER_MATRIX,
            "shield_lock": _SHIELD_LOCK_MATRIX,
            "sparkle_lg": _SPARKLE_LG,
            "sparkle_sm": _SPARKLE_SM,
            "win_min": _WIN_MIN,
            "win_max": _WIN_MAX,
            "win_restore": _WIN_RESTORE,
            "win_close": _WIN_CLOSE,
        }
        matrix = matrices[name]
        img = _render_matrix(self.master, matrix, {"#": color}, scale=scale)
        self._cache[key] = img
        return img


def draw_keycap_logo(
    canvas: tk.Canvas,
    cx: float,
    cy: float,
    width: float = 132,
    height: float = 86,
    font: tuple = ("Consolas", 18, "bold"),
    tags: str = "keycap_logo",
) -> None:
    """Draw a flat, 2D pixel-inspired keyboard keycap with the </> symbol.

    Includes subtle pixel bevel lines and floating 4-point retro sparkles,
    keeping strictly flat 2D CRT terminal aesthetics (no 3D gloss).
    """
    canvas.delete(tags)
    hw = width / 2.0
    hh = height / 2.0
    x1, y1 = cx - hw, cy - hh
    x2, y2 = cx + hw, cy + hh

    # Top face slightly narrower than base for classic retro keycap silhouette
    top_inset = width * 0.12
    face_bottom = y2 - height * 0.24

    # Outer trapezoid body (subtle glow layers)
    outer_pts = [
        x1 + top_inset, y1 + 4,
        x1 + top_inset + 6, y1,
        x2 - top_inset - 6, y1,
        x2 - top_inset, y1 + 4,
        x2 - 2, y2 - 6,
        x2 - 6, y2,
        x1 + 6, y2,
        x1 + 2, y2 - 6,
    ]
    canvas.create_polygon(
        outer_pts, fill="", outline=COLORS["glow_outer"], width=6, joinstyle="miter", tags=tags
    )
    canvas.create_polygon(
        outer_pts, fill="", outline=COLORS["glow_mid"], width=3.5, joinstyle="miter", tags=tags
    )
    # Dark interior fill + bright outline
    canvas.create_polygon(
        outer_pts, fill="#081e10", outline=COLORS["neon"], width=2.4, joinstyle="miter", tags=tags
    )

    # Pixel-inspired side/bottom shading stripes (flat 2D hatch marks)
    left_face_pts = [
        x1 + top_inset + 2, y1 + 6,
        x1 + top_inset + 8, face_bottom - 4,
        x1 + 6, y2 - 4,
        x1 + 4, y2 - 8,
    ]
    canvas.create_polygon(left_face_pts, fill="#0e3a1d", outline="", tags=tags)

    right_face_pts = [
        x2 - top_inset - 2, y1 + 6,
        x2 - top_inset - 8, face_bottom - 4,
        x2 - 6, y2 - 4,
        x2 - 4, y2 - 8,
    ]
    canvas.create_polygon(right_face_pts, fill="#0e3a1d", outline="", tags=tags)

    # Recessed top face rectangle
    fx1 = x1 + top_inset + 7
    fy1 = y1 + 6
    fx2 = x2 - top_inset - 7
    fy2 = face_bottom
    face_pts = [
        fx1 + 4, fy1,
        fx2 - 4, fy1,
        fx2, fy1 + 4,
        fx2, fy2 - 4,
        fx2 - 4, fy2,
        fx1 + 4, fy2,
        fx1, fy2 - 4,
        fx1, fy1 + 4,
    ]
    canvas.create_polygon(
        face_pts, fill="#05130a", outline=COLORS["primary"], width=2.0, joinstyle="miter", tags=tags
    )

    # Vertical pixel hatching on bottom skirt matching retro illustration feel
    skirt_y1 = fy2 + 3
    skirt_y2 = y2 - 4
    num_ticks = 9
    for i in range(num_ticks):
        t = (i + 0.5) / num_ticks
        tx = x1 + 10 + t * (width - 20)
        tick_top = skirt_y1 if 1 < i < num_ticks - 2 else skirt_y1 + 2
        color = COLORS["mid"] if i % 2 == 0 else COLORS["border_dim"]
        canvas.create_line(tx, tick_top, tx, skirt_y2, fill=color, width=2, tags=tags)

    # Side diagonal bevel seams
    canvas.create_line(fx1 + 2, fy2 - 1, x1 + 6, y2 - 3, fill=COLORS["bright"], width=1.8, tags=tags)
    canvas.create_line(fx2 - 2, fy2 - 1, x2 - 6, y2 - 3, fill=COLORS["bright"], width=1.8, tags=tags)

    # Inner bottom edge highlight line
    canvas.create_line(fx1 + 6, fy2 + 2, fx2 - 6, fy2 + 2, fill=COLORS["glow_mid"], width=1.2, tags=tags)

    # Crisp </> symbol centered inside keycap face with subtle phosphor shadow
    fcx = (fx1 + fx2) / 2.0
    fcy = (fy1 + fy2) / 2.0
    canvas.create_text(fcx + 1, fcy + 1, text="</>", font=font, fill=COLORS["glow_mid"], tags=tags)
    canvas.create_text(fcx, fcy, text="</>", font=font, fill=COLORS["neon"], tags=tags)


def draw_circuit_flourish(
    canvas: tk.Canvas,
    x: float,
    y: float,
    width: float = 92,
    tags: str = "flourish",
) -> None:
    """Draw a minimal retro green circuit-trace underline matching the screenshot bottom-left."""
    canvas.delete(tags)
    c1 = COLORS["primary"]
    c2 = COLORS["mid"]
    # Stepped retro pixel trace
    canvas.create_line(
        x, y, x + 16, y, x + 20, y - 4, x + 36, y - 4,
        x + 40, y, x + 58, y, x + 62, y - 5, x + 76, y - 5, x + 80, y,
        x + width, y,
        fill=c1, width=2, tags=tags,
    )
    canvas.create_rectangle(x + 2, y + 3, x + 6, y + 6, fill=c2, outline="", tags=tags)
    canvas.create_rectangle(x + 24, y - 2, x + 28, y + 1, fill=c1, outline="", tags=tags)
    canvas.create_rectangle(x + 65, y - 2, x + 70, y + 1, fill=c2, outline="", tags=tags)
    canvas.create_rectangle(x + width - 4, y - 2, x + width, y + 2, fill=c1, outline="", tags=tags)
