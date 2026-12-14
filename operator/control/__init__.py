import queue
import threading

from control.commands import ACTIONS, stop_all
from control.keyboard import kb
from control.ramp import ramp_step
from control.voice import voice_worker
from state import voice_cmds


def _poll_commands(root):
    """Команды от голосового потока выполняются в потоке интерфейса."""
    while True:
        try:
            cmd = voice_cmds.get_nowait()
        except queue.Empty:
            break
        action = ACTIONS.get(cmd)
        if action:
            action()
    root.after(100, lambda: _poll_commands(root))


def start(root):
    """Запуск всего управления: голос, плавный газ, клавиатура."""
    threading.Thread(target=voice_worker, daemon=True).start()
    kb.attach(root)
    ramp_step(root)
    _poll_commands(root)
