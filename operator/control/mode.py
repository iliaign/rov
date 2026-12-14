"""Режим управления: клавиатура или сенсор (экранные шкалы пальцем/мышью)."""
from settings import S


def is_touch():
    return S.s("control.mode") == "touch"


def set_mode(mode):
    S.set("control.mode", "touch" if mode == "touch" else "keyboard")
    S.save()


def toggle_mode():
    set_mode("keyboard" if is_touch() else "touch")
