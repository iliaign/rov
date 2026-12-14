"""Распознавание объектов на видео. Работает в своём потоке и не тормозит показ/запись."""
import threading
import time

from config import VISION_DETECTOR, VISION_FPS
from state import cam, rec, vision
from video.cvlib import cv2
from vision.detector import Detection, Detector
from vision.stub import StubDetector

# Реестр детекторов. Чтобы подключить настоящую модель:
#   1) напишите класс-наследник Detector с методом detect(frame) -> [Detection, ...]
#   2) добавьте его сюда, например "yolo": YoloDetector
#   3) поставьте VISION_DETECTOR = "yolo" в config.py
DETECTORS = {
    "stub": StubDetector,
}


def toggle():
    vision["on"] = not vision["on"]
    if not vision["on"]:
        vision["boxes"] = []
        vision["rev"] += 1


def vision_loop():
    try:
        det = DETECTORS[VISION_DETECTOR]()
    except Exception as e:
        print("[vision] не удалось создать детектор:", e)
        vision["err"] = "ошибка детектора"
        return

    last, period = None, 1.0 / VISION_FPS
    while True:
        t0 = time.monotonic()
        frame = rec["frame"]                      # последний кадр с камеры (его же берёт запись)
        if not vision["on"] or not cam["ok"] or frame is None:
            if vision["boxes"]:
                vision["boxes"] = []
                vision["rev"] += 1
            last = None
            time.sleep(0.1)
            continue
        if frame is last:                         # нового кадра ещё нет
            time.sleep(0.01)
            continue
        last = frame
        try:
            boxes = det.detect(frame)
            vision["err"] = ""
        except Exception as e:
            print("[vision] error:", e)
            vision["err"] = "ошибка детектора"
            boxes = []
        vision["boxes"] = boxes
        vision["t"] = time.time()
        vision["rev"] += 1
        delay = period - (time.monotonic() - t0)
        if delay > 0:
            time.sleep(delay)


def start():
    if cv2:
        threading.Thread(target=vision_loop, daemon=True).start()
