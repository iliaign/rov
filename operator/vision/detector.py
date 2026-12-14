"""Общий интерфейс детектора. Любой детектор (заглушка, YOLO, ONNX...) — это класс с detect()."""
from dataclasses import dataclass


@dataclass
class Detection:
    x: float            # левый верхний угол, доля ширины кадра (0..1)
    y: float            # левый верхний угол, доля высоты кадра (0..1)
    w: float            # ширина рамки, доля ширины кадра
    h: float            # высота рамки, доля высоты кадра
    label: str = "объект"
    score: float = 1.0  # уверенность 0..1


class Detector:
    """Наследуйтесь и реализуйте detect(frame): на входе BGR-кадр OpenCV (numpy),
    на выходе список Detection с координатами в долях 0..1."""

    def detect(self, frame):
        raise NotImplementedError
