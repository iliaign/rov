"""Приём видео с камеры (RTSP) в отдельном потоке."""
import time
from urllib.parse import quote

from config import CAM_PATH, CAM_PORT, VH, VIDEO_WINDOW_FPS, VW
from state import auth, bigwin, cam, rec
from video.cvlib import cv2


def build_url(ch):
    """Собрать RTSP-адрес из IP, порта, канала и логина/пароля."""
    ip = auth["ip"].strip()
    if "://" in ip:                       # если вдруг вставили полный URL — вытащим хост
        ip = ip.split("://", 1)[1]
    ip = ip.split("/", 1)[0]              # отрезать путь, если есть
    if ":" in ip:                         # если указали порт — берём его
        ip, _, port = ip.partition(":")
        port = port or str(CAM_PORT)
    else:
        port = str(CAM_PORT)
    path = CAM_PATH.format(ch=ch)
    cred = ""
    if auth["user"]:
        cred = "%s:%s@" % (quote(auth["user"], safe=""), quote(auth["pass"], safe=""))
    return "rtsp://%s%s:%s/%s" % (cred, ip, port, path)


def _scaled(src, w, h, tw, th):
    """Вписать кадр в tw x th с сохранением пропорций."""
    k = min(tw / w, th / h)
    interp = cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR
    return cv2.resize(src, (max(1, int(w * k)), max(1, int(h * k))), interpolation=interp)


def video_loop():
    cap, cur, last, last_big = None, None, 0.0, 0.0
    while True:
        url = (auth["ip"], auth["user"], auth["pass"], cam["ch"])
        if cap is None or url != cur:
            if cap:
                cap.release()
            cam["ok"] = False
            cur = url
            real = build_url(cam["ch"])
            print("[cam] opening:", real)
            cap = cv2.VideoCapture(real, cv2.CAP_FFMPEG)
            try:
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            except Exception:
                pass
            print("[cam] isOpened:", cap.isOpened())

        ok, frame = cap.read() if cap.isOpened() else (False, None)
        if not ok:
            cam["ok"] = False
            cap.release()
            cap = None
            print("[cam] read failed, reopening")
            time.sleep(1.0)
            continue

        rec["frame"] = frame          # последний кадр для потока записи и распознавания

        now = time.time()
        if now - last < 0.033:
            continue
        last = now

        h, w = frame.shape[:2]
        small = _scaled(frame, w, h, VW, VH)
        ok_enc, buf = cv2.imencode(".ppm", small)
        if not ok_enc:
            continue
        cam["ppm"] = buf.tobytes()

        size = bigwin["size"]         # отдельное окно открыто — готовим кадр под его размер
        if size and now - last_big >= 1.0 / VIDEO_WINDOW_FPS:
            last_big = now
            ok_big, bbuf = cv2.imencode(".ppm", _scaled(frame, w, h, size[0], size[1]))
            if ok_big:
                cam["ppm_big"] = bbuf.tobytes()
                cam["nb"] += 1

        cam["n"] += 1
        cam["t"] = now
        cam["ok"] = True
