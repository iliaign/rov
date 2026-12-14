"""Окно справки со словарём команд."""
import tkinter as tk

from config import MEDIUM_THROTTLE, SMALL_THROTTLE, VOICE_DIVE, VOICE_RUDDER
from interface.theme import BG, CYAN, DIM, EDGE, FONT, PANEL, TXT

help_win = [None]


def pct(x):
    return "%d%%" % round(x * 100)


HELP_GROUPS = [
    ("КЛАВИАТУРА  (режим «КЛАВИАТУРА»)", [
        ("W / S", "газ больше / меньше (значение держится)"),
        ("1 2 … 9 0", "газ 10% 20% … 90%, «0» — 100%"),
        ("A / D", "руль влево / вправо, растёт при удержании"),
        ("↑ / ↓", "всплытие / погружение, растёт при удержании"),
        ("Esc / Пробел", "аварийный стоп (работает в любом режиме)"),
    ]),
    ("СЕНСОР  (режим «СЕНСОР»)", [
        ("палец / мышь", "тянуть по шкалам газа, руля и глубины"),
        ("клавиши", "в этом режиме отключены, кроме Esc / Пробел"),
    ]),
    ("ГАЗ", [
        ("малый газ", "плавно до " + pct(SMALL_THROTTLE)),
        ("средний газ", "плавно до " + pct(MEDIUM_THROTTLE)),
        ("полный газ", "плавно до 100%"),
        ("полный вперед", "то же, что «полный газ»"),
    ]),
    ("РУЛЬ", [
        ("влево", "руль влево на " + pct(VOICE_RUDDER)),
        ("вправо", "руль вправо на " + pct(VOICE_RUDDER)),
    ]),
    ("ГЛУБИНА", [
        ("вверх", "всплытие на " + pct(VOICE_DIVE)),
        ("всплытие", "то же, что «вверх»"),
        ("вниз", "погружение на " + pct(VOICE_DIVE)),
        ("погружение", "то же, что «вниз»"),
    ]),
    ("ОБЩЕЕ", [
        ("стоп", "сразу: газ 0%, руль прямо, глубина — держим"),
    ]),
]


def show_help(root):
    w = help_win[0]
    if w is not None and w.winfo_exists():          # уже открыта — показать поверх
        w.lift()
        w.focus_force()
        return
    w = tk.Toplevel(root)
    help_win[0] = w
    w.title("Справка · команды")
    w.configure(bg=BG)
    w.resizable(False, False)
    w.transient(root)

    tk.Label(w, text="◆ КОМАНДЫ", bg=BG, fg=CYAN,
             font=(FONT, 14, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
    tk.Label(w, text="Голос: говорите чётко, по одной команде. Микрофон включается кнопкой в шапке.",
             bg=BG, fg=DIM, font=(FONT, 9)).pack(anchor="w", padx=16, pady=(0, 8))

    for title, rows in HELP_GROUPS:
        box = tk.Frame(w, bg=PANEL, highlightbackground=EDGE, highlightthickness=1)
        box.pack(fill="x", padx=14, pady=4)
        tk.Label(box, text=title, bg=PANEL, fg=DIM, font=(FONT, 9, "bold")
                 ).grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(8, 2))
        for i, (phrase, desc) in enumerate(rows, start=1):
            tk.Label(box, text="«%s»" % phrase, bg=PANEL, fg=CYAN, anchor="w",
                     font=(FONT, 11, "bold")
                     ).grid(row=i, column=0, sticky="w", padx=(12, 24), pady=2)
            tk.Label(box, text=desc, bg=PANEL, fg=TXT, anchor="w", font=(FONT, 10)
                     ).grid(row=i, column=1, sticky="w", padx=(0, 12), pady=2)
        tk.Frame(box, bg=PANEL, height=6).grid(row=len(rows) + 1, column=0)

    tk.Button(w, text="Закрыть", command=w.destroy, bg="#17607f", fg=TXT,
              activebackground=CYAN, activeforeground=BG, bd=0, padx=18, pady=5,
              font=(FONT, 9, "bold"), cursor="hand2").pack(pady=(8, 14))
