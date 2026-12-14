"""Шапка окна: статус связи, голос, режим управления, микрофон, настройки, справка."""
import tkinter as tk

from control.keyboard import kb
from control.mode import is_touch, toggle_mode
from interface.help_window import show_help
from interface.settings_window import show_settings
from interface.theme import AMBER, BG, CYAN, DIM, EDGE, FONT, GREEN, RED, TXT
from settings import S
from state import link, voice


class Header:
    def __init__(self, root, on_mode=None):
        self.on_mode = on_mode
        self.frame = head = tk.Frame(root, bg=BG)
        tk.Label(head, text="ТНПА2026", bg=BG, fg=CYAN,
                 font=(FONT, 16, "bold")).pack(side="left")
        self.st = tk.Label(head, text="нет связи", bg=BG, fg=DIM, font=(FONT, 10))
        self.st.pack(side="right")
        self.led = tk.Canvas(head, width=16, height=16, bg=BG, highlightthickness=0)
        self.led.pack(side="right", padx=6)
        self.dot = self.led.create_oval(2, 2, 14, 14, fill=RED, outline=EDGE)
        self.vo = tk.Label(head, text="голос: запуск...", bg=BG, fg=DIM, font=(FONT, 10))
        self.vo.pack(side="right", padx=(0, 14))
        self.kl = tk.Label(head, text="клавиши", bg=BG, fg=DIM, font=(FONT, 10))
        self.kl.pack(side="right", padx=(0, 14))
        self.mic = tk.Button(head, command=self.toggle_mic, bd=0, width=17, pady=4,
                             font=(FONT, 9, "bold"), cursor="hand2")
        self.mic.pack(side="right", padx=(0, 10))
        self.mode = tk.Button(head, command=self.toggle_mode, bd=0, width=25, pady=4,
                              font=(FONT, 9, "bold"), cursor="hand2")
        self.mode.pack(side="right", padx=(0, 10))
        tk.Button(head, text="⚙", command=lambda: show_settings(root), bg=EDGE, fg=CYAN,
                  activebackground=CYAN, activeforeground=BG, bd=0, width=3, pady=2,
                  font=(FONT, 12, "bold"), cursor="hand2").pack(side="right", padx=(0, 10))
        tk.Button(head, text="?", command=lambda: show_help(root), bg=EDGE, fg=CYAN,
                  activebackground=CYAN, activeforeground=BG, bd=0, width=3, pady=3,
                  font=(FONT, 11, "bold"), cursor="hand2").pack(side="right", padx=(0, 10))
        self.paint_mic()
        self.paint_mode()

    def paint_mic(self):
        if voice["on"]:
            self.mic.config(text="МИКРОФОН: ВКЛ", bg=GREEN, fg=BG, activebackground=GREEN,
                            activeforeground=BG)
        else:
            self.mic.config(text="МИКРОФОН: ВЫКЛ", bg=RED, fg="#ffffff", activebackground=RED,
                            activeforeground="#ffffff")

    def toggle_mic(self):
        voice["on"] = not voice["on"]
        self.paint_mic()

    def paint_mode(self):
        if is_touch():
            self.mode.config(text="УПРАВЛЕНИЕ: СЕНСОР", bg=CYAN, fg=BG,
                             activebackground=CYAN, activeforeground=BG)
        else:
            self.mode.config(text="УПРАВЛЕНИЕ: КЛАВИАТУРА", bg="#17607f", fg=TXT,
                             activebackground="#17607f", activeforeground=TXT)

    def toggle_mode(self):
        toggle_mode()
        self.paint_mode()
        if self.on_mode:
            self.on_mode()

    def refresh(self):
        """Обновление индикаторов (вызывается каждые 100 мс)."""
        self.led.itemconfig(self.dot, fill=GREEN if link["ok"] else RED)
        self.st.config(text=("связь: " + S.s("esp.host").strip()) if link["ok"] else "нет связи",
                       fg=TXT if link["ok"] else DIM)

        s = voice["state"]
        if s.startswith("err:"):
            self.vo.config(text="голос: " + s[4:], fg=AMBER)
        elif not voice["on"]:
            self.vo.config(text="голос: выключен", fg=DIM)
        elif s == "ok":
            self.vo.config(text="голос: слушаю", fg=GREEN)

        if is_touch():
            self.kl.config(text="клавиши: отключены", fg=DIM)
        elif kb.typing():
            self.kl.config(text="клавиши: ввод текста", fg=AMBER)
        else:
            self.kl.config(text="клавиши: управление", fg=GREEN)
