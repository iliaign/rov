import queue

from config import CAM_IP, CAM_PASS, CAM_USER, VISION_ON_START

v = [2048] * 4             # x=руль, y=газ, x2=погружение, y2=не используется
link = {"ok": False}
cam = {"ch": 1, "ok": False, "ppm": None, "n": 0, "t": 0.0,
       "ppm_big": None, "nb": 0}            # ppm_big/nb — кадр для отдельного окна
auth = {"user": CAM_USER, "pass": CAM_PASS, "ip": CAM_IP}
voice = {"state": "start", "on": True}      # state: start | ok | err:<текст>; on: микрофон вкл/выкл
voice_cmds = queue.Queue()                  # команды из голосового потока в интерфейс
rec = {"on": False, "frame": None, "name": "", "t0": 0.0, "err": ""}   # запись видео
bigwin = {"size": None}                     # размер отдельного окна видео; None — окно закрыто

# распознавание: boxes — список vision.detector.Detection (координаты 0..1 от размера кадра)
vision = {"on": VISION_ON_START, "boxes": [], "rev": 0, "t": 0.0, "err": ""}
