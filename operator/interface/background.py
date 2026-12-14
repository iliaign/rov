"""Фоновое фото. Путь задаётся в настройках (background.path); пусто — стандартный фон."""
import math
import os
import tkinter as tk

from settings import S
from video.cvlib import cv2


def _load_cv2(path, w, h, dim):
    if cv2 is None:
        return None
    import numpy as np
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return None
    ih, iw = img.shape[:2]
    k = max(w / iw, h / ih)                                  # масштаб "cover"
    img = cv2.resize(img, (max(w, math.ceil(iw * k)), max(h, math.ceil(ih * k))),
                     interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    nh, nw = img.shape[:2]
    x0, y0 = (nw - w) // 2, (nh - h) // 2
    img = img[y0:y0 + h, x0:x0 + w]
    img = (img.astype(np.float32) * dim).astype(np.uint8)
    ok, buf = cv2.imencode(".ppm", img)
    return tk.PhotoImage(data=buf.tobytes()) if ok else None


def _load_pil(path, w, h, dim):
    from PIL import Image, ImageEnhance, ImageOps, ImageTk
    img = ImageOps.fit(Image.open(path).convert("RGB"), (w, h))
    img = ImageEnhance.Brightness(img).enhance(dim)
    return ImageTk.PhotoImage(img)


def _load_tk(path, w, h, dim):
    return tk.PhotoImage(file=path)                          # png/gif без масштабирования


def apply_background(root):
    """Ставит (или убирает) фото под всеми панелями. Возвращает (ok, сообщение)."""
    old = getattr(root, "_bg_label", None)
    if old is not None:
        old.destroy()
        root._bg_label = None

    path = S.path("background.path")
    if not path:
        return False, "стандартный фон"
    if not os.path.isfile(path):
        return False, "файл фона не найден — стандартный фон"

    root.update_idletasks()
    w, h = root.winfo_reqwidth(), root.winfo_reqheight()
    dim = max(0.0, min(1.0, S.f("background.dim")))
    img = None
    for loader in (_load_cv2, _load_pil, _load_tk):
        try:
            img = loader(path, w, h, dim)
        except Exception as e:
            print("[bg] %s: %s" % (loader.__name__, e))
        if img is not None:
            break
    if img is None:
        return False, "не удалось открыть картинку — стандартный фон"
    lbl = tk.Label(root, image=img, bd=0, highlightthickness=0)
    lbl.image = img
    lbl.place(x=0, y=0, width=w, height=h)
    lbl.lower()                                              # под все остальные виджеты
    root._bg_label = lbl
    return True, "фото фона применено"
