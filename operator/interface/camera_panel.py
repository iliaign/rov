"""Панель камеры: картинка, распознавание, отдельное окно, канал, запись, IP / логин / пароль."""
import time
import tkinter as tk

import vision as cvision
from config import CAM_IP, VH, VISION_STALE_SECONDS, VW
from interface.overlay import draw_boxes
from interface.theme import AMBER, BG, CYAN, DIM, EDGE, FONT, GREEN, PANEL, RED, TXT
from interface.video_window import open_video_window
from state import auth, cam, rec, vision
from video import toggle_rec
from video.cvlib import cv2


def camera(root, f, c):
    c.config(bg="#000", cursor="arrow")
    pic = c.create_image(VW / 2, VH / 2)
    msg = c.create_text(VW / 2, VH / 2, fill=DIM, font=(FONT, 14, "bold"),
                        text="НЕТ СИГНАЛА" if cv2 else "pip install opencv-python")

    # ---- распознавание объектов + отдельное окно ----
    vrow = tk.Frame(f, bg=PANEL)
    vrow.pack(fill="x", padx=10, pady=(0, 6))
    vbtn = tk.Button(vrow, command=cvision.toggle, bd=0, padx=10, pady=5,
                     font=(FONT, 9, "bold"), cursor="hand2",
                     state="normal" if cv2 else "disabled")
    vbtn.pack(side="left")
    tk.Button(vrow, text="⛶ ОТДЕЛЬНОЕ ОКНО", command=lambda: open_video_window(root),
              bd=0, padx=10, pady=5, bg=EDGE, fg=CYAN, activebackground=CYAN,
              activeforeground=BG, font=(FONT, 9, "bold"), cursor="hand2",
              state="normal" if cv2 else "disabled").pack(side="left", padx=(6, 0))
    vcnt = tk.Label(vrow, bg=PANEL, fg=DIM, font=(FONT, 9, "bold"))
    vcnt.pack(side="right")

    # ---- выбор канала ----
    ctrl = tk.Frame(f, bg=PANEL)
    ctrl.pack(fill="x", padx=10, pady=(0, 6))
    chv = tk.IntVar(value=cam["ch"])

    def pick():
        cam["ch"] = chv.get()

    for n in (1, 2):
        tk.Radiobutton(ctrl, text="Канал %d" % n, variable=chv, value=n, command=pick,
                       indicatoron=False, bd=0, padx=14, pady=5, bg=EDGE, fg=TXT,
                       selectcolor="#17607f", activebackground="#17607f",
                       activeforeground=TXT, font=(FONT, 10, "bold")
                       ).pack(side="left", padx=(0, 6))
    recbtn = tk.Button(ctrl, text="● ЗАПИСЬ", command=toggle_rec, bd=0, width=18,
                       pady=5, bg=EDGE, fg=RED, activebackground=RED,
                       activeforeground="#ffffff", font=(FONT, 10, "bold"),
                       cursor="hand2", state="normal" if cv2 else "disabled")
    recbtn.pack(side="left", padx=(8, 0))
    cst = tk.Label(ctrl, bg=PANEL, font=(FONT, 9, "bold"))
    cst.pack(side="right")

    # ---- IP камеры + кнопка ОК ----
    tk.Label(f, text="IP камеры (например 192.168.1.108)", bg=PANEL, fg=DIM,
             font=(FONT, 8)).pack(anchor="w", padx=12)
    urlrow = tk.Frame(f, bg=PANEL)
    urlrow.pack(fill="x", padx=10, pady=(0, 6))

    ent = tk.Entry(urlrow, bg=BG, fg=TXT, insertbackground=TXT, relief="flat",
                   highlightthickness=1, highlightbackground=EDGE,
                   highlightcolor=CYAN, font=(FONT, 9))
    ent.pack(side="left", fill="x", expand=True)
    ent.insert(0, CAM_IP)

    def apply(_e=None):
        auth["ip"] = ent.get().strip() or CAM_IP
        auth["user"], auth["pass"] = ue.get(), pe.get()
        cam["ok"] = False
        cam["ppm"] = None
        root.focus_set()           # вернуть фокус окну, чтобы клавиатурное управление работало

    tk.Button(urlrow, text="ОК · подключить", command=apply,
              bg="#17607f", fg=TXT, activebackground=CYAN, activeforeground=BG,
              bd=0, padx=14, pady=5, font=(FONT, 9, "bold"), cursor="hand2"
              ).pack(side="left", padx=(6, 0))

    # ---- логин / пароль ----
    row = tk.Frame(f, bg=PANEL)
    row.pack(fill="x", padx=10, pady=(0, 10))
    opts = dict(bg=BG, fg=TXT, insertbackground=TXT, relief="flat", highlightthickness=1,
                highlightbackground=EDGE, highlightcolor=CYAN, font=(FONT, 9), width=14)
    tk.Label(row, text="логин", bg=PANEL, fg=DIM, font=(FONT, 8)).pack(side="left")
    ue = tk.Entry(row, **opts)
    ue.pack(side="left", padx=(4, 10))
    tk.Label(row, text="пароль", bg=PANEL, fg=DIM, font=(FONT, 8)).pack(side="left")
    pe = tk.Entry(row, show="*", **opts)
    pe.pack(side="left", padx=4)
    ue.insert(0, auth["user"])
    pe.insert(0, auth["pass"])

    for w in (ent, ue, pe):
        w.bind("<Return>", apply)

    shown = [-1]
    okey = [None]

    def overlay():
        """Рамки найденных объектов поверх картинки (рисуются на canvas, запись не трогают)."""
        key = (cam["n"], vision["rev"], vision["on"])
        if key == okey[0]:
            return
        okey[0] = key
        c.delete("det")
        if not vision["on"]:
            vcnt.config(text="")
            return
        fresh = time.time() - vision["t"] < VISION_STALE_SECONDS
        boxes = vision["boxes"] if fresh else []
        vcnt.config(text=vision["err"] or "объектов: %d" % len(boxes),
                    fg=AMBER if vision["err"] else DIM)
        img = getattr(c, "img", None)
        if img:
            draw_boxes(c, boxes, img.width(), img.height(), VW, VH)

    def show():
        if vision["on"]:
            vbtn.config(text="◎ РАСПОЗНАВАНИЕ: ВКЛ", bg=CYAN, fg=BG, activebackground=CYAN,
                        activeforeground=BG)
        else:
            vbtn.config(text="◎ РАСПОЗНАВАНИЕ: ВЫКЛ", bg=EDGE, fg=TXT, activebackground="#17607f",
                        activeforeground=TXT)
        if rec["on"]:
            t = int(time.time() - rec["t0"])
            recbtn.config(text="■ СТОП  %02d:%02d" % (t // 60, t % 60),
                          bg=RED, fg="#ffffff")
        else:
            recbtn.config(text=rec["err"] or "● ЗАПИСЬ", bg=EDGE, fg=RED)
        try:
            if cam["ok"] and time.time() - cam["t"] < 3:
                if cam["n"] != shown[0]:
                    shown[0] = cam["n"]
                    c.img = tk.PhotoImage(data=cam["ppm"])
                    c.itemconfig(pic, image=c.img)
                c.itemconfig(msg, state="hidden")
                cst.config(text="● ЭФИР", fg=GREEN)
                overlay()
            else:
                shown[0] = -1
                okey[0] = None
                c.delete("det")
                c.itemconfig(pic, image="")
                c.itemconfig(msg, state="normal")
                cst.config(text="● нет сигнала", fg=RED)
        except tk.TclError:
            cst.config(text="● ошибка кадра", fg=AMBER)
        root.after(33, show)

    show()
