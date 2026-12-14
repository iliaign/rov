"""Настройки пульта: чтение и запись settings.json (лежит рядом с main.py).

Если файла нет — он создаётся со значениями по умолчанию. Недостающие ключи
берутся из DEFAULTS, поэтому файл можно править руками и удалять из него лишнее.
"""
import copy
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")

DEFAULTS = {
    "esp": {"host": "192.168.4.1"},
    "camera": {
        "ip": "192.168.1.108",
        "port": 554,
        "path": "cam/realmonitor?channel={ch}&subtype=0",
        "user": "",
        "password": "",
        "preview_width": 520,
        "preview_height": 390,
        "record_fps": 20.0,
    },
    "control": {
        "mode": "keyboard",            # keyboard | touch
        "gas_full_seconds": 5.0,       # W/S: за сколько секунд удержания газ проходит 0..100%
        "digit_smooth": True,          # клавиши 1..0: плавно (true) или сразу (false)
        "return_speed": 1.5,           # возврат руля/глубины в центр, доля шкалы в секунду
        "rudder": {"max": 1.0, "rate0": 0.08, "accel": 0.12},
        "dive": {"max": 1.0, "rate0": 0.08, "accel": 0.12},
    },
    "voice": {
        "codeword": "династия",
        "track_path": "1.mp3",
        "track_start": 59.0,
        "ignore_after_track": 5.0,
        "small_throttle": 0.3333,
        "medium_throttle": 0.6667,
        "ramp_seconds": 3.0,
        "rudder": 0.6,
        "dive": 0.6,
    },
    "background": {"path": "", "dim": 0.55},   # path пустой — стандартный фон
    "video_window": {"width": 1980, "height": 720, "fps": 20},
    "vision": {
        "enabled_on_start": False,
        "detector": "stub",
        "fps": 8,
        "max_objects": 10,
        "min_area": 0.004,
        "max_area": 0.6,
        "stale_seconds": 1.0,
    },
}


def _dig(d, key):
    for part in key.split("."):
        d = d[part]
    return d


def _merge(base, over):
    for k, val in over.items():
        if isinstance(val, dict) and isinstance(base.get(k), dict):
            _merge(base[k], val)
        else:
            base[k] = val


class Settings:
    def __init__(self):
        self.data = copy.deepcopy(DEFAULTS)
        self.rev = 0
        self.load()

    def load(self):
        if not os.path.isfile(SETTINGS_PATH):
            self.save()                              # первый запуск — создаём файл
            return
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                over = json.load(f)
            if isinstance(over, dict):
                _merge(self.data, over)
            else:
                print("[settings] settings.json: ожидался объект, берём значения по умолчанию")
        except Exception as e:
            print("[settings] не удалось прочитать settings.json:", e)

    def save(self):
        try:
            tmp = SETTINGS_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, SETTINGS_PATH)
            return True
        except Exception as e:
            print("[settings] не удалось сохранить settings.json:", e)
            return False

    # ---- чтение ----
    def get(self, key):
        try:
            return _dig(self.data, key)
        except (KeyError, TypeError):
            return _dig(DEFAULTS, key)

    def s(self, key):
        v = self.get(key)
        return "" if v is None else str(v)

    def f(self, key):
        try:
            return float(self.get(key))
        except (TypeError, ValueError):
            return float(_dig(DEFAULTS, key))

    def i(self, key):
        try:
            return int(float(self.get(key)))
        except (TypeError, ValueError):
            return int(_dig(DEFAULTS, key))

    def b(self, key):
        v = self.get(key)
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.strip().lower() in ("1", "true", "yes", "on", "да")
        if isinstance(v, (int, float)):
            return bool(v)
        return bool(_dig(DEFAULTS, key))

    def path(self, key):
        """Путь из настроек: пусто -> '', относительный считается от папки программы."""
        p = self.s(key).strip()
        if not p:
            return ""
        p = os.path.expandvars(os.path.expanduser(p))
        return p if os.path.isabs(p) else os.path.join(BASE_DIR, p)

    # ---- запись ----
    def set(self, key, value):
        parts = key.split(".")
        d = self.data
        for p in parts[:-1]:
            if not isinstance(d.get(p), dict):
                d[p] = {}
            d = d[p]
        d[parts[-1]] = value
        self.rev += 1


S = Settings()
