"""Связь с ESP32: каждые 50 мс отправляет положение джойстиков по HTTP."""
import threading
import time
import urllib.request

from settings import S
from state import link, v


def send_loop():
    while True:
        try:
            urllib.request.urlopen(
                "http://%s/joy?x=%d&y=%d&x2=%d&y2=%d" % (S.s("esp.host").strip(), *v),
                timeout=0.5).read()
            link["ok"] = True
        except Exception:
            link["ok"] = False
        time.sleep(0.05)


def start():
    threading.Thread(target=send_loop, daemon=True).start()
