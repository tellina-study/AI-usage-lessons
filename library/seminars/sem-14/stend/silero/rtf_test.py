import time, torch, wave
import numpy as np

t0 = time.time()
model, _ = torch.hub.load(repo_or_dir='snakers4/silero-models', model='silero_tts',
                           language='ru', speaker='v3_1_ru', trust_repo=True)
t1 = time.time()
print(f"ЗАГРУЗКА МОДЕЛИ: {t1-t0:.3f} с")

sentences = [
    "В две тысячи двадцать шестом году процесс озвучил главу.",
    "Модель предсказывает спектр, а вокодер превращает его в звук.",
    "Подготовка текста решает больше, чем выбор генератора.",
    "Курс разбирает устройство современных систем синтеза речи.",
    "Склейка и нормализация громкости делаются отдельным шагом.",
    "Лицензия весов определяет, можно ли публиковать результат.",
    "Клонирование голоса не требует обучения модели заново.",
    "Дообученный голос устойчивее на длинных репликах.",
    "Обратная расшифровка проверяет точность синтеза без прослушивания.",
    "Выпуск собирается из голоса, музыки и звуковых эффектов.",
]
sample_rate = 48000
total_audio_s = 0.0
t2 = time.time()
chunks = []
for s in sentences:
    audio = model.apply_tts(text=s, speaker='xenia', sample_rate=sample_rate)
    chunks.append(audio.numpy())
    total_audio_s += len(audio) / sample_rate
t3 = time.time()
synth_s = t3 - t2
print(f"СИНТЕЗ {len(sentences)} предложений: {synth_s:.3f} с (без учёта загрузки модели)")
print(f"аудио получено: {total_audio_s:.3f} с")
print(f"RTF (синтез/аудио): {synth_s/total_audio_s:.4f}")
print(f"в среднем на предложение: {synth_s/len(sentences):.3f} с")

pcm16 = (np.concatenate(chunks) * 32767).astype(np.int16)
with wave.open('rtf_batch.wav', 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sample_rate)
    wf.writeframes(pcm16.tobytes())
