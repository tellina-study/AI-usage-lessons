import time, torch, os

os.environ.setdefault('HF_HOME', os.path.join(os.path.dirname(__file__), 'cache', 'hf'))

t0 = time.time()
model, example_text = torch.hub.load(
    repo_or_dir='snakers4/silero-models',
    model='silero_tts',
    language='ru',
    speaker='v3_1_ru',
    trust_repo=True,
)
t1 = time.time()
print("ЗАГРУЗКА:", round(t1 - t0, 2), "с")

text = "В две тысячи двадцать шестом году процесс озвучил главу."
sample_rate = 48000
t2 = time.time()
audio = model.apply_tts(text=text, speaker='xenia', sample_rate=sample_rate)
t3 = time.time()
print("СИНТЕЗ:", round(t3 - t2, 2), "с")
print("длина сэмплов:", len(audio), "-> секунд:", round(len(audio) / sample_rate, 3))

import wave
import numpy as np

pcm16 = (audio.numpy() * 32767).astype(np.int16)
with wave.open('test-silero.wav', 'wb') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sample_rate)
    wf.writeframes(pcm16.tobytes())
print("файл записан (wave, без torchaudio/torchcodec)")
