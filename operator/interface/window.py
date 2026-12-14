"""Сборка главного окна."""
import tkinter as tk

from config import VH, VW
from control import actuators
from control.commands import stop_all
from control.keyboard import kb
from control.mode import is_touch
from control.ramp import cancel_ramp
from interface.background import apply_background
from interface.camera_panel import camera
from interface.gauges import dive, rudder, throttle
from interface.header import Header
from interface.theme import BG, FONT, RED, panel


def build(root):
    """Строит окно и возвращает шапку (у неё есть refresh() для индикаторов)."""
    root.title("ТНПА")
    root.configure(bg=BG)
    root.resizable(False, False)

    header = Header(root, on_mode=lambda: apply_mode())

    f1, c1 = panel(root, "ГАЗ  ·  реверса нет", 340, 300)
    f2, c2 = panel(root, "РУЛЬ", 340, 120)
    f3, c3 = panel(root, "ПОГРУЖЕНИЕ / ВСПЛЫТИЕ  ·  реверс есть", 300, 464)
    f4, c4 = panel(root, "КАМЕРА", VW, VH)

    # Панели лежат прямо на окне (без общих рамок), чтобы между ними было видно фото.
    header.frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=12, pady=(10, 4))
    f1.grid(row=1, column=0, sticky="n", padx=(12, 0), pady=(4, 0))
    f2.grid(row=2, column=0, sticky="n", padx=(12, 0), pady=(8, 0))
    f4.grid(row=1, column=1, rowspan=2, sticky="n", padx=(8, 0), pady=(4, 0))   # камера — по центру
    f3.grid(row=1, column=2, rowspan=2, sticky="n", padx=(8, 12), pady=(4, 0))  # погружение — справа
    root.rowconfigure(2, weight=1)

    set_throttle = throttle(c1)
    set_rudder = rudder(c2)
    set_dive = dive(c3)
    actuators.bind(set_throttle, set_rudder, set_dive)
    camera(root, f4, c4)

    # ручное управление пальцем/мышью перехватывает газ у голосовой рампы
    for ev in ("<Button-1>", "<B1-Motion>"):
        c1.bind(ev, lambda e: cancel_ramp() if is_touch() else None, add="+")

    def apply_mode():
        """Смена режима КЛАВИАТУРА <-> СЕНСОР: сбросить клавиши, руль и глубину в центр."""
        kb.reset()
        actuators.set_rudder(0)
        actuators.set_dive(0)
        cur = "hand2" if is_touch() else "arrow"
        for cv in (c1, c2, c3):
            cv.config(cursor=cur)

    # ---------- большая аварийная кнопка СТОП ----------
    def emergency_stop(_e=None):
        stop_all()
        estop.config(bg="#ffffff", fg=RED)                   # короткая вспышка для обратной связи
        root.after(150, lambda: estop.config(bg=RED, fg="#ffffff"))

    estop = tk.Button(root, text="■  АВАРИЙНЫЙ СТОП   (Esc / Пробел)", command=emergency_stop,
                      bg=RED, fg="#ffffff", activebackground="#ff8090", activeforeground="#ffffff",
                      bd=0, pady=16, font=(FONT, 22, "bold"), cursor="hand2")
    estop.grid(row=3, column=0, columnspan=3, sticky="ew", padx=12, pady=12)

    def key_stop(e):
        if e.keysym == "space" and isinstance(e.widget, tk.Entry):
            return                                           # пробел в поле ввода не трогаем
        emergency_stop()

    root.bind_all("<Escape>", key_stop)
    root.bind_all("<space>", key_stop)

    # клик вне полей ввода возвращает фокус окну — клавиатурное управление снова работает
    def defocus(e):
        if not isinstance(e.widget, tk.Entry):
            root.focus_set()

    root.bind_all("<Button-1>", defocus, add="+")

    apply_background(root)       # фото из настроек; нет пути/файла — стандартный фон
    apply_mode()
    return header
