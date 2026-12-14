"""Клавиатурное управление (работает в режиме «КЛАВИАТУРА»).

  W / S        — газ больше / меньше (значение фиксируется)
  1 2 … 9      — газ 10% 20% … 90% (плавно, см. control.digit_smooth)
  0            — ОТРУБИТЬ ГАЗ: сразу 0%
  A / D        — руль влево / вправо        (без фиксации, возврат в центр)
  ↑ / ↓        — всплытие / погружение      (без фиксации, возврат в центр)

Руль и глубина: чем дольше держится клавиша, тем быстрее растёт отклонение
(скорость = rate0 + accel * время_удержания, предел — "max" в settings.json).

Клавиши определяются по ФИЗИЧЕСКОМУ положению (в Windows — по коду клавиши), поэтому
работают в любой раскладке: русской, украинской, английской и т.д.
В полях ввода (IP, логин, пароль, настройки) клавиатурное управление отключено.

Диагностика: запустите программу с переменной окружения PULT_KEY_DEBUG=1 —
в консоль будет печататься каждое нажатие и то, как оно понято.
    Windows (cmd):  set PULT_KEY_DEBUG=1  &  python main.py
"""
import os
import time
import tkinter as tk

from config import KEY_RELEASE_DEBOUNCE_MS, KEY_TICK
from control import actuators as act
from control.mode import is_touch
from control.ramp import cancel_ramp, ramp_to
from settings import S
from state import v
from utils import clamp

DEBUG = os.environ.get("PULT_KEY_DEBUG", "") == "1"
STALE_FOCUS_SECONDS = 1.2     # приложение потеряло фокус и клавиши молчат — считаем их отпущенными
BLOCK_EXPIRE_SECONDS = 1.5    # блокировка клавиши после аварийного стопа не может «залипнуть»

# По символу / имени клавиши (запасной вариант, если код клавиши неизвестен)
KEYMAP = {
    "w": "gas_up", "s": "gas_down", "a": "left", "d": "right",
    "ц": "gas_up", "ы": "gas_down", "ф": "left", "в": "right",
    "і": "gas_down", "ukrainian_i": "gas_down",                    # S в украинской раскладке
    "cyrillic_tse": "gas_up", "cyrillic_yeru": "gas_down",
    "cyrillic_ef": "left", "cyrillic_ve": "right",
    "up": "surface", "down": "dive",
}
for _d in "1234567890":
    _pct = "pct_%d" % (int(_d) * 10)          # «0» -> pct_0 -> газ в ноль
    KEYMAP[_d] = _pct
    KEYMAP["kp_" + _d] = _pct

# Windows: коды клавиш (VK) не зависят от раскладки
WIN_VK = {87: "gas_up", 83: "gas_down", 65: "left", 68: "right", 38: "surface", 40: "dive"}
for _i in range(10):
    WIN_VK[48 + _i] = "pct_%d" % (_i * 10)    # цифры верхнего ряда
    WIN_VK[96 + _i] = "pct_%d" % (_i * 10)    # цифры на NumPad


def _log(*a):
    if DEBUG:
        print("[key]", *a)


class KeyboardControl:
    def __init__(self):
        self.root = None
        self.phys = {}           # физические коды клавиш (заполняется в attach)
        self.down = set()        # удерживаемые сейчас действия
        self.blocked = {}        # клавиши, зажатые в момент аварийного стопа: имя -> время
        self._rel = {}           # отложенные "отпускания" (защита от автоповтора)
        self._t = time.monotonic()
        self._last_ev = time.monotonic()
        self.axis = {
            "rudder": dict(key="control.rudder", plus="right", minus="left", set=act.set_rudder),
            "dive": dict(key="control.dive", plus="surface", minus="dive", set=act.set_dive),
        }
        for a in self.axis.values():
            a.update(val=0.0, hold=0.0, dir=0, on=False)

    # ---- подключение к окну ----
    def attach(self, root):
        self.root = root
        try:
            ws = root.tk.call("tk", "windowingsystem")
        except Exception:
            ws = ""
        self.phys = WIN_VK if ws == "win32" else {}
        root.bind_all("<KeyPress>", self._press, add="+")
        root.bind_all("<KeyRelease>", self._release, add="+")
        self._t = time.monotonic()
        self._tick()

    def typing(self):
        """True, если фокус в поле ввода — клавиши тогда не управляют."""
        try:
            return isinstance(self.root.focus_get(), tk.Entry)
        except Exception:
            return False

    def _name(self, e):
        n = self.phys.get(e.keycode)
        if n:
            return n
        for k in (e.keysym.lower(), (e.char or "").lower()):
            if k in KEYMAP:
                return KEYMAP[k]
        return None

    # ---- события клавиш ----
    def _press(self, e):
        n = self._name(e)
        if not n:
            return
        now = time.monotonic()
        self._last_ev = now
        t = self._rel.pop(n, None)
        if t:
            self.root.after_cancel(t)
        if isinstance(e.state, int) and e.state & 0x4:      # Ctrl+клавиша — не управление
            return
        if is_touch():
            self.down.clear()
            _log("нажато", n, "keycode=%s keysym=%s" % (e.keycode, e.keysym), "-> игнор: режим СЕНСОР")
            return
        if self.typing():
            self.down.clear()
            _log("нажато", n, "-> игнор: фокус в поле ввода")
            return
        if n in self.blocked:                               # зажата с момента стопа — ждём отпускания
            self.blocked[n] = now
            _log("нажато", n, "-> игнор: блок после аварийного стопа")
            return
        fresh = n not in self.down
        self.down.add(n)
        if fresh:
            _log("нажато", n, "keycode=%s keysym=%s char=%r" % (e.keycode, e.keysym, e.char))
        if fresh and n.startswith("pct_"):                  # цифры срабатывают один раз на нажатие
            self._set_gas_percent(int(n[4:]) / 100.0)

    def _release(self, e):
        n = self._name(e)
        if not n:
            return
        self._last_ev = time.monotonic()
        t = self._rel.pop(n, None)
        if t:
            self.root.after_cancel(t)
        self._rel[n] = self.root.after(KEY_RELEASE_DEBOUNCE_MS, lambda: self._drop(n))

    def _drop(self, n):
        self._rel.pop(n, None)
        self.down.discard(n)
        self.blocked.pop(n, None)

    def _set_gas_percent(self, f):
        if f <= 0:                                  # «0» — отрубить газ сразу
            cancel_ramp()
            act.set_throttle(0.0)
        elif S.b("control.digit_smooth"):
            ramp_to(f)
        else:
            cancel_ramp()
            act.set_throttle(f)

    # ---- сброс (аварийный стоп, смена режима) ----
    def reset(self):
        now = time.monotonic()
        for n in self.down:
            self.blocked[n] = now
        self.down.clear()
        for a in self.axis.values():
            a.update(val=0.0, hold=0.0, dir=0, on=False)

    # ---- основной цикл ----
    def _tick(self):
        now = time.monotonic()
        dt = min(now - self._t, 0.1)
        self._t = now
        try:
            self._step(dt, now)
        finally:
            self.root.after(int(KEY_TICK * 1000), self._tick)

    def _step(self, dt, now):
        # блокировки после стопа не залипают навсегда
        for n, t in list(self.blocked.items()):
            if now - t > BLOCK_EXPIRE_SECONDS:
                del self.blocked[n]
        # приложение потеряло фокус, а «отпускание» клавиши не пришло — не даём клавише залипнуть
        if self.down and now - self._last_ev > STALE_FOCUS_SECONDS:
            try:
                lost = self.root.focus_displayof() is None
            except Exception:
                lost = False
            if lost:
                _log("окно потеряло фокус — клавиши отпущены")
                self.down.clear()

        if is_touch():
            return
        d = ("gas_up" in self.down) - ("gas_down" in self.down)
        if d:
            cancel_ramp()                          # ручное управление перехватывает газ
            secs = max(0.2, S.f("control.gas_full_seconds"))
            cur = (v[1] - 2048) / 2047
            act.set_throttle(clamp(cur + d * dt / secs, 0.0, 1.0))
        for a in self.axis.values():
            self._axis(a, dt)

    def _axis(self, a, dt):
        d = (a["plus"] in self.down) - (a["minus"] in self.down)
        k = a["key"]
        if d:
            vmax = clamp(S.f(k + ".max"), 0.0, 1.0)
            if d != a["dir"]:                      # сменили направление — отсчёт заново
                a["dir"], a["hold"] = d, 0.0
            a["on"] = True
            a["hold"] += dt
            speed = max(0.0, S.f(k + ".rate0")) + max(0.0, S.f(k + ".accel")) * a["hold"]
            a["val"] = clamp(a["val"] + d * speed * dt, -vmax, vmax)
            a["set"](a["val"])
        elif a["on"]:                              # отпустили — плавно в центр
            a["dir"], a["hold"] = 0, 0.0
            step = max(0.1, S.f("control.return_speed")) * dt
            if abs(a["val"]) <= step:
                a["val"], a["on"] = 0.0, False
            else:
                a["val"] -= step if a["val"] > 0 else -step
            a["set"](a["val"])


kb = KeyboardControl()