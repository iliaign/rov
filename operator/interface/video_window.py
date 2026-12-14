"""Отдельное окно с видео: крупный формат, можно вынести на другой монитор.

Кадр масштабируется под ТЕКУЩИЙ размер окна с сохранением пропорций (чёрные поля).
Пока окно закрыто, большие кадры не готовятся — лишней нагрузки нет.
F11 или двойной клик — полный экран. Esc здесь, как и везде, — аварийный стоп.
"""
import time
import tkinter as tk

from config import VISION_STALE_SECONDS
from interface.overlay import draw_boxes
from interface.theme import DIM, FONT
from settings import S
from state import bigwin, cam, vision

win = [None]


def open_video_window(root):
    w = win[0]
    if w is not None and w.winfo_exists():          # уже открыто — показать поверх
        w.lift()
        w.focus_force()
        return w

    W = max(320, S.i("video_window.width"))
    H = max(180, S.i("video_window.height"))
    top = tk.Toplevel(root)
    win[0] = top
    top.title("Камера · отдельное окно")
    top.configure(bg="#000")
    top.geometry("%dx%d" % (W, H))
    top.minsize(320, 180)

    c = tk.Canvas(top, bg="#000", highlightthickness=0, cursor="arrow")
    c.pack(fill="both", expand=True)
    pic = c.create_image(W / 2, H / 2)
    msg = c.create_text(W / 2, H / 2, fill=DIM, font=(FONT, 20, "bold"), text="НЕТ СИГНАЛА")
    bigwin["size"] = (W, H)                         # видеопоток начинает готовить большие кадры

    def on_configure(e):
        bigwin["size"] = (max(1, e.width), max(1, e.height))
        c.coords(pic, e.width / 2, e.height / 2)
        c.coords(msg, e.width / 2, e.height / 2)

    def toggle_full(_e=None):
        top.attributes("-fullscreen", not bool(top.attributes("-fullscreen")))

    c.bind("<Configure>", on_configure)
    top.bind("<F11>", toggle_full)
    c.bind("<Double-Button-1>", toggle_full)

    def on_close():
        bigwin["size"] = None
        cam["ppm_big"] = None
        win[0] = None
        top.destroy()

    top.protocol("WM_DELETE_WINDOW", on_close)

    shown = [-1]
    okey = [None]

    def show():
        if win[0] is not top:                       # окно закрыто
            return
        try:
            if cam["ok"] and time.time() - cam["t"] < 3 and cam["ppm_big"]:
                if cam["nb"] != shown[0]:
                    shown[0] = cam["nb"]
                    c.img = tk.PhotoImage(data=cam["ppm_big"])
                    c.itemconfig(pic, image=c.img)
                c.itemconfig(msg, state="hidden")
                key = (cam["nb"], vision["rev"], vision["on"], c.winfo_width(), c.winfo_height())
                if key != okey[0]:
                    okey[0] = key
                    img = getattr(c, "img", None)
                    c.delete("det")
                    if vision["on"] and img and time.time() - vision["t"] < VISION_STALE_SECONDS:
                        draw_boxes(c, vision["boxes"], img.width(), img.height(),
                                   c.winfo_width(), c.winfo_height())
            else:
                shown[0] = -1
                okey[0] = None
                c.delete("det")
                c.itemconfig(pic, image="")
                c.itemconfig(msg, state="normal")
        except tk.TclError:
            pass
        top.after(30, show)

    show()
    top.focus_force()
    return top
