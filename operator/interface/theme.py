"""Цвета, шрифт и общие функции рисования."""
import tkinter as tk

BG, PANEL, EDGE = "#08121c", "#0f1f2e", "#1d3a52"
CYAN, GREEN, AMBER, RED = "#38d6ff", "#3ddc97", "#ffb020", "#ff4d5e"
TXT, DIM = "#d6e6f2", "#5b7a92"
FONT = "Arial"


def mix(a, b, t):
    """Смешать два hex-цвета: t=0 -> a, t=1 -> b."""
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def grad(t):
    """Зелёный -> жёлтый -> красный."""
    return mix(GREEN, AMBER, t * 2) if t < .5 else mix(AMBER, RED, (t - .5) * 2)


def rrect(c, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


def knob(c, bg=PANEL):
    """Светящаяся ручка. Возвращает move(x, y, цвет)."""
    rings = [(17, .86), (12, .6), (8, 0)]
    ids = [c.create_oval(0, 0, 0, 0, outline="") for _ in rings]
    core = c.create_oval(0, 0, 0, 0, fill="#ffffff", outline="")

    def move(x, y, col):
        for i, (r, t) in zip(ids, rings):
            c.coords(i, x - r, y - r, x + r, y + r)
            c.itemconfig(i, fill=mix(col, bg, t))
        c.coords(core, x - 3, y - 3, x + 3, y + 3)
    return move


def panel(parent, title, w, h):
    f = tk.Frame(parent, bg=PANEL, highlightbackground=EDGE, highlightthickness=1)
    tk.Label(f, text=title, bg=PANEL, fg=DIM,
             font=(FONT, 9, "bold")).pack(anchor="w", padx=12, pady=(8, 0))
    c = tk.Canvas(f, width=w, height=h, bg=PANEL, highlightthickness=0, cursor="hand2")
    c.pack(padx=4, pady=(0, 6))
    return f, c
