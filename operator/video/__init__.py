import threading

from video.cvlib import cv2
from video.camera import build_url, video_loop
from video.recorder import recorder_loop, toggle_rec
from state import rec


def start():
    """Запускает потоки приёма видео и записи (только если установлен OpenCV)."""
    if cv2:
        threading.Thread(target=video_loop, daemon=True).start()
        threading.Thread(target=recorder_loop, daemon=True).start()


def stop_recording():
    rec["on"] = False          # дать рекордеру закрыть файл, иначе видео повредится
