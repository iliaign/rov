"""Команды управления (общие для голоса и кнопок)."""
from config import MEDIUM_THROTTLE, SMALL_THROTTLE, VOICE_DIVE, VOICE_RUDDER
from control import actuators as act
from control.keyboard import kb
from control.ramp import cancel_ramp, ramp_to


def stop_all():
    """Стоп: сразу (без плавности) газ в ноль, руль прямо, глубина держим."""
    cancel_ramp()
    kb.reset()
    act.set_throttle(0)
    act.set_rudder(0)
    act.set_dive(0)


ACTIONS = {
    "full":   lambda: ramp_to(1.0),
    "small":  lambda: ramp_to(SMALL_THROTTLE),
    "medium": lambda: ramp_to(MEDIUM_THROTTLE),
    "right":  lambda: act.set_rudder(VOICE_RUDDER),
    "left":   lambda: act.set_rudder(-VOICE_RUDDER),
    "up":     lambda: act.set_dive(VOICE_DIVE),
    "down":   lambda: act.set_dive(-VOICE_DIVE),
    "stop":   stop_all,
}
