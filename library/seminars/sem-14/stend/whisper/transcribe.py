import sys, time
from faster_whisper import WhisperModel

t0 = time.time()
model = WhisperModel("small", device="cpu", compute_type="int8")
t1 = time.time()
print(f"ЗАГРУЗКА МОДЕЛИ: {t1-t0:.2f} с", file=sys.stderr)

for path in sys.argv[1:]:
    t2 = time.time()
    segments, info = model.transcribe(path, language="ru", beam_size=5)
    text = " ".join(seg.text.strip() for seg in segments)
    t3 = time.time()
    print(f"=== {path} ===")
    print("время расшифровки:", round(t3 - t2, 2), "с; язык определён:", info.language, info.language_probability)
    print("текст:", text)
