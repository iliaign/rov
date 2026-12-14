"""Константы приложения. Значения берутся из settings.json (см. settings.py).

Здесь только то, что читается один раз при запуске. То, что можно менять «на лету»
(кодовое слово, песня, фон, режим управления, параметры клавиш, адрес ESP32),
читается напрямую через settings.S.
"""
import os

from settings import BASE_DIR, S

# --- Камера ---
CAM_IP = S.s("camera.ip")
CAM_PORT = S.i("camera.port")
CAM_PATH = S.s("camera.path")                         # {ch} подставится
CAM_USER, CAM_PASS = S.s("camera.user"), S.s("camera.password")
VW, VH = S.i("camera.preview_width"), S.i("camera.preview_height")   # область видео в окне
VIDEO_DIR = os.path.join(BASE_DIR, "videos")
REC_FPS = S.f("camera.record_fps")
VIDEO_WINDOW_FPS = max(1.0, S.f("video_window.fps"))  # частота кадров отдельного окна

# --- Голос (офлайн, Vosk) ---
SAMPLE_RATE = 16000
VOICE_COMMANDS = [                 # (фраза, имя команды)
    ("полный вперед", "full"),
    ("полный газ", "full"),
    ("средний газ", "medium"),
    ("малый газ", "small"),
    ("вправо", "right"),
    ("влево", "left"),
    ("всплытие", "up"),
    ("вверх", "up"),
    ("погружение", "down"),
    ("вниз", "down"),
    ("стоп", "stop"),
]
SMALL_THROTTLE = S.f("voice.small_throttle")      # "малый газ" — отметка МАЛЫЙ на шкале
MEDIUM_THROTTLE = S.f("voice.medium_throttle")    # "средний газ" — отметка СРЕДНИЙ
GAS_RAMP_SECONDS = max(0.1, S.f("voice.ramp_seconds"))   # плавность разгона 0..100%
VOICE_RUDDER = S.f("voice.rudder")                # отклонение руля голосом (0..1)
VOICE_DIVE = S.f("voice.dive")                    # погружение/всплытие голосом (0..1)

# --- Клавиатура (служебное) ---
KEY_TICK = 0.03                    # шаг обновления клавиатурного управления, сек
KEY_RELEASE_DEBOUNCE_MS = 40       # защита от «дребезга» автоповтора клавиш

# --- Распознавание объектов (CV) ---
VISION_ON_START = S.b("vision.enabled_on_start")
VISION_DETECTOR = S.s("vision.detector")
VISION_FPS = max(1.0, S.f("vision.fps"))
VISION_MAX_OBJECTS = S.i("vision.max_objects")
VISION_MIN_AREA = S.f("vision.min_area")
VISION_MAX_AREA = S.f("vision.max_area")
VISION_STALE_SECONDS = S.f("vision.stale_seconds")
