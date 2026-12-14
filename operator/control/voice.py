"""Голосовое управление (офлайн, Vosk)."""
import json
import os
import queue
import time

from config import BASE_DIR, SAMPLE_RATE, VOICE_COMMANDS
from settings import S
from state import voice, voice_cmds

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    from vosk import Model, KaldiRecognizer, SetLogLevel   # pip install vosk
    import sounddevice as sd                               # pip install sounddevice
except ImportError:
    Model = KaldiRecognizer = SetLogLevel = sd = None

try:
    import pygame                                          # pip install pygame
except ImportError:
    pygame = None


def find_model_path():
    """Ищет рядом со скриптом папку vosk-model* (в том числе вложенную)."""
    for root_dir, dirs, _ in os.walk(BASE_DIR):
        for d in dirs:
            if d.startswith("vosk-model"):
                cand = os.path.join(root_dir, d)
                if os.path.isdir(os.path.join(cand, "am")):   # признак настоящей модели
                    return cand
    return None


def codeword():
    """Кодовое слово для песни из настроек (пусто — песня выключена)."""
    return S.s("voice.codeword").strip().lower()


def build_grammar(word):
    phrases = [p for p, _ in VOICE_COMMANDS] + ([word] if word else []) + ["[unk]"]
    return json.dumps(phrases, ensure_ascii=False)


def play_track():
    path = S.path("voice.track_path")
    if pygame is None or not path or not os.path.isfile(path):
        return False
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play(start=S.f("voice.track_start"))
        return True
    except Exception:
        return False


def voice_worker():
    if Model is None or sd is None:
        voice["state"] = "err:нужны vosk и sounddevice"
        return
    path = find_model_path()
    if not path:
        voice["state"] = "err:нет модели vosk"
        return

    try:
        SetLogLevel(-1)
        model = Model(path)
        word = codeword()
        recog = KaldiRecognizer(model, SAMPLE_RATE, build_grammar(word))
        audio_q = queue.Queue()

        def cb(indata, frames, t, status):
            audio_q.put(bytes(indata))

        stream = sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000,
                                   dtype="int16", channels=1, callback=cb)
        voice["state"] = "ok"
        ignore_until = 0.0
        try:
            while True:
                # кодовое слово изменили в настройках — пересобираем грамматику
                new_word = codeword()
                if new_word != word:
                    word = new_word
                    recog = KaldiRecognizer(model, SAMPLE_RATE, build_grammar(word))

                # включение / выключение микрофона кнопкой
                if voice["on"] and not stream.active:
                    recog.Reset()
                    stream.start()
                elif not voice["on"] and stream.active:
                    stream.stop()
                    recog.Reset()
                    while not audio_q.empty():
                        audio_q.get_nowait()

                try:
                    data = audio_q.get(timeout=0.2)
                except queue.Empty:
                    continue
                if not voice["on"] or time.monotonic() < ignore_until:
                    continue                              # выключен или пауза: речь отбрасываем
                if not recog.AcceptWaveform(data):
                    continue
                text = json.loads(recog.Result()).get("text", "")
                if not text or text == "[unk]":
                    continue

                # обычные команды — в том порядке, в котором их сказали
                found = sorted((text.find(p), p, name)
                               for p, name in VOICE_COMMANDS if p in text)
                for _, phrase, name in found:
                    print(phrase)
                    voice_cmds.put(name)

                if word and word in text:
                    if play_track():
                        ignore_until = time.monotonic() + S.f("voice.ignore_after_track")
                        recog.Reset()
        finally:
            stream.close()
    except Exception as e:
        print("[voice] error:", e)
        voice["state"] = "err:ошибка микрофона"
