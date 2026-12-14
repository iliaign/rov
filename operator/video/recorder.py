"""Запись видео в файл в отдельном потоке (не мешает управлению и показу)."""
import os
import time
from datetime import datetime

from config import REC_FPS, VIDEO_DIR
from state import cam, rec
from video.cvlib import cv2


def recorder_loop():
    writer, size, nxt = None, None, 0.0
    while True:
        if not rec["on"]:
            if writer:
                writer.release()
                writer, size = None, None
            time.sleep(0.05)
            continue

        frame = rec["frame"]
        if frame is None or not cam["ok"]:       # нет сигнала — ждём
            time.sleep(0.05)
            continue

        if writer is None:
            try:
                os.makedirs(VIDEO_DIR, exist_ok=True)
                h, w = frame.shape[:2]
                path = os.path.join(VIDEO_DIR, rec["name"])
                writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"),
                                         REC_FPS, (w, h))
                if not writer.isOpened():
                    raise RuntimeError("не удалось открыть файл")
            except Exception as e:
                print("[rec] error:", e)
                rec["err"] = "ошибка записи"
                rec["on"] = False
                writer = None
                continue
            size = (w, h)
            nxt = time.monotonic()

        if (frame.shape[1], frame.shape[0]) != size:   # сменили канал — подгоняем размер
            frame = cv2.resize(frame, size)
        writer.write(frame)

        nxt += 1.0 / REC_FPS                           # держим реальную скорость
        delay = nxt - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        elif delay < -1:
            nxt = time.monotonic()


def toggle_rec():
    if rec["on"]:
        rec["on"] = False
    else:
        rec["err"] = ""
        rec["name"] = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".mp4"
        rec["t0"] = time.time()
        rec["on"] = True
