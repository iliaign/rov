"""Единственное место, где подключается OpenCV (опции FFmpeg нужно задать ДО импорта cv2)."""
import os

# RTSP по TCP, таймауты, маленький буфер (без накопления задержки)
os.environ.setdefault(
    "OPENCV_FFMPEG_CAPTURE_OPTIONS",
    "rtsp_transport;tcp|stimeout;2000000|max_delay;500000|buffer_size;1024000"
)

try:
    import cv2                 # pip install opencv-python
except ImportError:
    cv2 = None
