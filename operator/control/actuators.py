"""Мост между управлением и интерфейсом: интерфейс регистрирует функции органов управления,
а голос / клавиатура / рампа вызывают их, не зная ничего про tkinter."""
_fn = {"throttle": None, "rudder": None, "dive": None}


def bind(throttle, rudder, dive):
    _fn["throttle"], _fn["rudder"], _fn["dive"] = throttle, rudder, dive


def set_throttle(f):        # газ 0..1
    if _fn["throttle"]:
        _fn["throttle"](f)


def set_rudder(s):          # руль -1..1 (минус — влево)
    if _fn["rudder"]:
        _fn["rudder"](s)


def set_dive(s):            # >0 всплытие, <0 погружение, -1..1
    if _fn["dive"]:
        _fn["dive"](s)
