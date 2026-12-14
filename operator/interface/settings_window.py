"""Окно настроек (кнопка ⚙). Сохраняет в settings.json и применяет сразу."""
import os
import tkinter as tk
from tkinter import filedialog

from interface.background import apply_background
from interface.theme import AMBER, BG, CYAN, DIM, EDGE, FONT, GREEN, PANEL, RED, TXT
from settings import BASE_DIR, S

# (подпись, ключ в settings.json, тип, выбор файла, допустимый диапазон, подсказка)
SECTIONS = [
    ("ПЕСНЯ ПО КОДОВОМУ СЛОВУ", [
        ("Кодовое слово", "voice.codeword", "str", None, None,
         "Слово должно быть в словаре модели Vosk. Пусто — песня выключена."),
        ("Файл песни", "voice.track_path", "str", "audio", None,
         "mp3 / wav / ogg. Относительный путь считается от папки программы."),
        ("Начать с секунды", "voice.track_start", "float", None, (0, 86400), ""),
    ]),
    ("ФОН", [
        ("Картинка фона", "background.path", "str", "image", None,
         "Пусто — стандартный фон. Подойдёт jpg / png / bmp / webp."),
    ]),
    ("СВЯЗЬ", [
        ("Адрес ESP32", "esp.host", "str", None, None, "Применяется сразу."),
    ]),
    ("УПРАВЛЕНИЕ С КЛАВИАТУРЫ", [
        ("Макс. руль, %", "control.rudder.max", "pct", None, (0, 100), "Предел отклонения руля клавишами A / D."),
        ("Макс. глубина, %", "control.dive.max", "pct", None, (0, 100), "Предел для клавиш ↑ / ↓."),
        ("Полный газ за, сек", "control.gas_full_seconds", "float", None, (0.2, 600), "За сколько секунд удержания W газ доходит до 100%."),
    ]),
    ("ОТДЕЛЬНОЕ ОКНО ВИДЕО", [
        ("Ширина, px", "video_window.width", "int", None, (320, 16000), "Применится при следующем открытии окна."),
        ("Высота, px", "video_window.height", "int", None, (180, 16000), ""),
    ]),
]

FILETYPES = {
    "audio": [("Аудио", "*.mp3 *.wav *.ogg *.flac"), ("Все файлы", "*.*")],
    "image": [("Картинки", "*.jpg *.jpeg *.png *.bmp *.webp"), ("Все файлы", "*.*")],
}
win = [None]


def _fmt(kind, val):
    if kind == "pct":
        return "%g" % round(float(val) * 100, 1)
    if kind == "float":
        return "%g" % float(val)
    return str(val)


class SettingsWindow:
    def __init__(self, root):
        self.root = root
        self.vars = {}
        self.kinds = {}
        self.labels = {}
        self.ranges = {}
        w = self.top = tk.Toplevel(root)
        w.title("Настройки")
        w.configure(bg=BG)
        w.resizable(False, False)
        w.transient(root)

        tk.Label(w, text="⚙ НАСТРОЙКИ", bg=BG, fg=CYAN,
                 font=(FONT, 14, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        tk.Label(w, text="Сохраняются в settings.json рядом с программой.",
                 bg=BG, fg=DIM, font=(FONT, 9)).pack(anchor="w", padx=16, pady=(0, 6))

        for title, rows in SECTIONS:
            box = tk.Frame(w, bg=PANEL, highlightbackground=EDGE, highlightthickness=1)
            box.pack(fill="x", padx=14, pady=4)
            tk.Label(box, text=title, bg=PANEL, fg=DIM, font=(FONT, 9, "bold")
                     ).grid(row=0, column=0, columnspan=3, sticky="w", padx=12, pady=(8, 2))
            r = 1
            for label, key, kind, pick, rng, hint in rows:
                var = tk.StringVar(value=_fmt(kind, S.get(key)) if kind != "str" else S.s(key))
                self.vars[key], self.kinds[key], self.labels[key], self.ranges[key] = var, kind, label, rng
                tk.Label(box, text=label, bg=PANEL, fg=TXT, anchor="w", font=(FONT, 10)
                         ).grid(row=r, column=0, sticky="w", padx=(12, 12), pady=(4, 0))
                ent = tk.Entry(box, textvariable=var, width=44, bg=BG, fg=TXT,
                               insertbackground=TXT, relief="flat", highlightthickness=1,
                               highlightbackground=EDGE, highlightcolor=CYAN, font=(FONT, 10))
                ent.grid(row=r, column=1, sticky="we", pady=(4, 0))
                if pick:
                    bf = tk.Frame(box, bg=PANEL)
                    bf.grid(row=r, column=2, padx=(6, 12), pady=(4, 0))
                    tk.Button(bf, text="Обзор…", command=lambda k=key, p=pick: self.browse(k, p),
                              bg=EDGE, fg=TXT, activebackground=CYAN, activeforeground=BG, bd=0,
                              padx=8, pady=2, font=(FONT, 9, "bold"), cursor="hand2").pack(side="left")
                    if key == "background.path":
                        tk.Button(bf, text="Стандартный", command=lambda: var.set(""),
                                  bg=EDGE, fg=TXT, activebackground=CYAN, activeforeground=BG,
                                  bd=0, padx=8, pady=2, font=(FONT, 9, "bold"),
                                  cursor="hand2").pack(side="left", padx=(4, 0))
                if hint:
                    tk.Label(box, text=hint, bg=PANEL, fg=DIM, anchor="w", font=(FONT, 8)
                             ).grid(row=r + 1, column=1, columnspan=2, sticky="w")
                    r += 1
                r += 1
            tk.Frame(box, bg=PANEL, height=8).grid(row=r, column=0)
            box.columnconfigure(1, weight=1)

        self.status = tk.Label(w, text="", bg=BG, fg=DIM, font=(FONT, 9, "bold"),
                               wraplength=560, justify="left")
        self.status.pack(anchor="w", padx=16, pady=(6, 0))
        bar = tk.Frame(w, bg=BG)
        bar.pack(pady=(8, 14))
        tk.Button(bar, text="Сохранить", command=self.save, bg=GREEN, fg=BG,
                  activebackground=GREEN, activeforeground=BG, bd=0, padx=20, pady=6,
                  font=(FONT, 10, "bold"), cursor="hand2").pack(side="left", padx=6)
        tk.Button(bar, text="Закрыть", command=w.destroy, bg="#17607f", fg=TXT,
                  activebackground=CYAN, activeforeground=BG, bd=0, padx=20, pady=6,
                  font=(FONT, 10, "bold"), cursor="hand2").pack(side="left", padx=6)

    # ---- выбор файла ----
    def browse(self, key, pick):
        cur = S.path(key) or BASE_DIR
        start = os.path.dirname(cur) if os.path.dirname(cur) else BASE_DIR
        p = filedialog.askopenfilename(parent=self.top, initialdir=start,
                                       filetypes=FILETYPES[pick], title="Выберите файл")
        if p:
            p = os.path.abspath(p)
            if p.startswith(BASE_DIR + os.sep):             # внутри папки программы — храним относительный
                p = os.path.relpath(p, BASE_DIR).replace(os.sep, "/")
            self.vars[key].set(p)

    # ---- чтение и проверка полей ----
    def read(self):
        values, errors = {}, []
        for key, var in self.vars.items():
            kind, raw = self.kinds[key], var.get().strip()
            try:
                if kind == "str":
                    val = raw
                else:
                    num = float(raw.replace(",", "."))
                    rng = self.ranges[key]
                    if rng and not (rng[0] <= num <= rng[1]):
                        raise ValueError
                    val = int(num) if kind == "int" else (num / 100.0 if kind == "pct" else num)
                values[key] = val
            except ValueError:
                rng = self.ranges[key]
                errors.append("«%s»: нужно число%s" % (
                    self.labels[key], " от %g до %g" % rng if rng else ""))
        return values, errors

    def save(self):
        values, errors = self.read()
        if errors:
            self.status.config(text="Не сохранено. " + "; ".join(errors), fg=RED)
            return False
        values["voice.codeword"] = values["voice.codeword"].lower()
        for k, val in values.items():
            S.set(k, val)
        saved = S.save()
        ok, bg_msg = apply_background(self.root)            # фон применяется сразу
        notes = ["сохранено" if saved else "НЕ удалось записать settings.json", "фон: " + bg_msg]
        warn = saved
        track = S.path("voice.track_path")
        if S.s("voice.codeword").strip() and (not track or not os.path.isfile(track)):
            notes.append("файл песни не найден")
            warn = False
        if S.s("background.path").strip() and not ok:
            warn = False
        self.status.config(text=" · ".join(notes), fg=GREEN if warn else AMBER)
        return True


def show_settings(root):
    w = win[0]
    if w is not None and w.top.winfo_exists():
        w.top.lift()
        w.top.focus_force()
        return w
    win[0] = SettingsWindow(root)
    return win[0]
