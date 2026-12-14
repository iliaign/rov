"""Плавный разгон газа (для голосовых команд)."""
from config import GAS_RAMP_SECONDS
from control import actuators as act
from state import v

RAMP_DT = 0.03                     # шаг обновления, сек
ramp = {"target": None}            # к какому газу (0..1) плавно идём; None — не идём


def ramp_to(f):
    ramp["target"] = f


def cancel_ramp(_e=None):
    ramp["target"] = None


def ramp_step(root):
    """Каждые 30 мс сдвигает газ на шаг к цели — получается плавный разгон."""
    t = ramp["target"]
    if t is not None:
        cur = (v[1] - 2048) / 2047
        step = RAMP_DT / GAS_RAMP_SECONDS
        if abs(t - cur) <= step:
            act.set_throttle(t)
            ramp["target"] = None
        else:
            act.set_throttle(cur + step if t > cur else cur - step)
    root.after(int(RAMP_DT * 1000), lambda: ramp_step(root))
