"""ЗАГЛУШКА детектора: находит контрастные «объекты» классическим OpenCV (края + контуры).

Это НЕ настоящее распознавание: классов нет, все рамки подписаны «объект».
Нужна, чтобы весь конвейер (поток -> рамки на видео -> кнопка) работал,
пока не подключена настоящая модель. Заменяется одним классом (см. vision/__init__.py).
"""
from config import VISION_MAX_AREA, VISION_MAX_OBJECTS, VISION_MIN_AREA
from vision.detector import Detection, Detector
from video.cvlib import cv2

WORK_WIDTH = 320          # кадр уменьшается до этой ширины — быстро и без шума


class StubDetector(Detector):
    def __init__(self):
        self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    def detect(self, frame):
        h, w = frame.shape[:2]
        k = min(1.0, WORK_WIDTH / w)
        small = cv2.resize(frame, (max(1, int(w * k)), max(1, int(h * k)))) if k < 1 else frame
        sh, sw = small.shape[:2]

        gray = cv2.GaussianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), (5, 5), 0)
        edges = cv2.Canny(gray, 50, 150)
        edges = cv2.dilate(edges, self.kernel, iterations=2)
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, self.kernel, iterations=2)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        total = float(sw * sh)
        found = []
        for c in contours:
            x, y, bw, bh = cv2.boundingRect(c)
            frac = bw * bh / total
            if frac < VISION_MIN_AREA or frac > VISION_MAX_AREA:
                continue
            found.append((frac, Detection(x / sw, y / sh, bw / sw, bh / sh,
                                          "объект", min(1.0, 0.5 + frac * 2))))
        found.sort(key=lambda t: -t[0])                      # крупные первыми
        return [d for _, d in found[:VISION_MAX_OBJECTS]]
