"""Пульт управления подводным аппаратом.

Структура:
  main.py      — запуск
  config.py    — все настройки
  state.py     — общее состояние (положение джойстиков, камера, голос, запись)
  utils.py     — мелкие функции
  interface/   — окно, шкалы, панель камеры, шапка, справка, фоновое фото
  control/     — голос, клавиатура, плавный газ, команды, аварийный стоп
  video/       — приём видео с камеры и запись
  vision/      — распознавание объектов (сейчас заглушка) и рамки на видео
  web/         — связь с ESP32 по HTTP
"""
import time
import tkinter as tk

import control
import interface
import video
import vision
import web


def main():
    root = tk.Tk()
    header = interface.build(root)

    def refresh():
        header.refresh()
        root.after(100, refresh)

    def on_close():
        video.stop_recording()     # дать рекордеру закрыть файл, иначе видео повредится
        time.sleep(0.3)
        root.destroy()

    web.start()
    video.start()
    vision.start()
    control.start(root)
    refresh()
    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
