"""Органы управления: газ, руль, погружение/всплытие."""
import math
import random

from interface.theme import (AMBER, BG, CYAN, DIM, EDGE, FONT, GREEN, PANEL, RED, TXT,
                             grad, knob, mix, rrect)
from control.mode import is_touch
from state import v
from utils import clamp


def touch_bind(c, press, release=None):
    """Мышь/палец управляют шкалой только в режиме СЕНСОР (в режиме КЛАВИАТУРА — игнорируются)."""
    for ev in ("<Button-1>", "<B1-Motion>"):
        c.bind(ev, lambda e: press(e) if is_touch() else None)
    if release:
        c.bind("<ButtonRelease-1>", lambda e: release(e) if is_touch() else None)


# ---------- газ: фиксируется, реверса нет (2048..4095) ----------
def throttle(c):
    W, H, N = 340, 300, 20
    top, bot = 22, H - 22
    sh = (bot - top) / N

    rrect(c, 28, top - 8, 114, bot + 8, 8, fill=BG, outline=EDGE)
    segs = []
    for i in range(N):
        col = grad(i / (N - 1))
        y2 = bot - i * sh
        off = mix(col, PANEL, .85)
        sid = c.create_rectangle(38, y2 - sh + 3, 104, y2, fill=off, outline="")
        segs.append((sid, col, off))

    for f, name in ((0, "СТОП"), (1 / 3, "МАЛЫЙ"), (2 / 3, "СРЕДНИЙ"), (1, "ПОЛНЫЙ")):
        y = bot - f * (bot - top)
        c.create_line(118, y, 130, y, fill=DIM)
        c.create_text(136, y - 6, text=name, anchor="w", fill=TXT, font=(FONT, 10, "bold"))
        c.create_text(136, y + 8, text="%d%%" % round(f * 100), anchor="w",
                      fill=DIM, font=(FONT, 8))

    mk = c.create_polygon(0, 0, 0, 0, 0, 0, fill=TXT, outline="")
    c.create_text(280, H / 2 - 40, text="ТЯГА", fill=DIM, font=(FONT, 9, "bold"))
    pct = c.create_text(280, H / 2, text="0%", font=(FONT, 30, "bold"))
    c.create_text(280, H / 2 + 34, text="только вперёд", fill=DIM, font=(FONT, 9))

    def put(y):
        f = clamp((bot - y) / (bot - top), 0, 1)
        v[1] = 2048 + round(f * 2047)
        for i, (sid, on, off) in enumerate(segs):
            c.itemconfig(sid, fill=on if i / N < f else off)
        my = bot - f * (bot - top)
        c.coords(mk, 26, my, 14, my - 6, 14, my + 6)
        c.itemconfig(pct, text="%d%%" % round(f * 100), fill=grad(f))

    touch_bind(c, lambda e: put(e.y))
    put(bot)
    return lambda f: put(bot - clamp(f, 0, 1) * (bot - top))   # газ 0..1 для голоса/клавиш


# ---------- руль: без фиксации (0..4095) ----------
def rudder(c):
    W, H = 340, 120
    cx, half, y0 = W / 2, 140, 58

    rrect(c, cx - half - 8, y0 - 8, cx + half + 8, y0 + 8, 8, fill=BG, outline=EDGE)
    bar = c.create_rectangle(0, 0, 0, 0, outline="")
    for k in range(-10, 11):
        x = cx + k * half / 10
        ln = 12 if k % 5 == 0 else 6
        c.create_line(x, y0 + 14, x, y0 + 14 + ln,
                      fill=TXT if k == 0 else DIM, width=2 if k == 0 else 1)
    c.create_text(cx - half, 22, text="◀ ЛЕВО", fill=RED, anchor="w", font=(FONT, 10, "bold"))
    c.create_text(cx + half, 22, text="ПРАВО ▶", fill=GREEN, anchor="e", font=(FONT, 10, "bold"))
    move = knob(c)
    txt = c.create_text(cx, 102, text="ПРЯМО", font=(FONT, 11, "bold"))

    def put(x):
        x = clamp(x, cx - half, cx + half)
        v[0] = round((x - (cx - half)) / (2 * half) * 4095)
        s = (x - cx) / half
        col = RED if s < 0 else GREEN
        c.coords(bar, min(cx, x), y0 - 3, max(cx, x), y0 + 3)
        c.itemconfig(bar, fill=col)
        move(x, y0, col if abs(s) > .02 else CYAN)
        if abs(s) < .02:
            c.itemconfig(txt, text="ПРЯМО", fill=CYAN)
        else:
            c.itemconfig(txt, text="%s %d%%" % ("ПРАВО" if s > 0 else "ЛЕВО", round(abs(s) * 100)),
                         fill=col)

    touch_bind(c, lambda e: put(e.x), lambda e: put(cx))
    put(cx)
    return lambda s: put(cx + clamp(s, -1, 1) * half)   # руль -1..1


# ---------- погружение / всплытие: без фиксации, реверс есть (0..4095) ----------
def dive(c):
    W, H = 300, 464
    sx, top, bot = 64, 50, H - 30
    mid, half = (top + bot) / 2, (bot - top) / 2

    steps = 60                                  # водный градиент
    for i in range(steps):
        c.create_rectangle(0, i * H / steps, W, (i + 1) * H / steps + 1,
                           fill=mix("#10527a", "#040b12", i / (steps - 1)), outline="")
    random.seed(7)                              # пузырьки
    for _ in range(16):
        r, x, y = random.randint(2, 6), random.randint(10, W - 10), random.randint(40, H - 10)
        c.create_oval(x - r, y - r, x + r, y + r, outline="#2f7fa6")
    wave = []                                   # линия поверхности
    for x in range(0, W + 1, 6):
        wave += [x, 16 + 3 * math.sin(x / 12)]
    c.create_line(*wave, fill=CYAN, width=2)

    rrect(c, sx - 10, top - 10, sx + 10, bot + 10, 8, fill="#061520", outline=EDGE)
    bar = c.create_rectangle(0, 0, 0, 0, outline="")
    for k in range(-10, 11):
        y = mid + k * half / 10
        ln = 12 if k % 5 == 0 else 6
        c.create_line(sx + 14, y, sx + 14 + ln, y,
                      fill=TXT if k == 0 else "#4f7a96", width=2 if k == 0 else 1)
    c.create_text(104, top, text="ВСПЛЫТИЕ ▲", anchor="w", fill=CYAN, font=(FONT, 10, "bold"))
    c.create_text(104, bot, text="ПОГРУЖЕНИЕ ▼", anchor="w", fill=AMBER, font=(FONT, 10, "bold"))
    move = knob(c, bg="#0a3350")
    pct = c.create_text(222, mid - 10, text="0%", font=(FONT, 30, "bold"))
    cap = c.create_text(222, mid + 26, text="ДЕРЖИМ", font=(FONT, 9, "bold"))

    def put(y):
        y = clamp(y, top, bot)
        v[2] = round((bot - y) / (bot - top) * 4095)
        s = (mid - y) / half                    # >0 всплытие, <0 погружение
        col = CYAN if s > 0 else AMBER
        c.coords(bar, sx - 3, min(mid, y), sx + 3, max(mid, y))
        c.itemconfig(bar, fill=col)
        flat = abs(s) < .02
        move(sx, y, CYAN if flat else col)
        c.itemconfig(pct, text="%d%%" % round(abs(s) * 100), fill=TXT if flat else col)
        c.itemconfig(cap, text="ДЕРЖИМ" if flat else ("ВСПЛЫТИЕ" if s > 0 else "ПОГРУЖЕНИЕ"),
                     fill=DIM if flat else col)

    touch_bind(c, lambda e: put(e.y), lambda e: put(mid))
    put(mid)
    return lambda s: put(mid - clamp(s, -1, 1) * half)  # >0 всплытие, <0 погружение
