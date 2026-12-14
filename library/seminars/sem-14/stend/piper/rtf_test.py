import time
from piper import PiperVoice
import wave

t0 = time.time()
voice = PiperVoice.load("voices/ru_RU-denis-medium.onnx", config_path="voices/ru_RU-denis-medium.onnx.json")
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

total_audio_s = 0.0
t2 = time.time()
with wave.open("rtf_batch.wav", "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(voice.config.sample_rate)
    for i, s in enumerate(sentences):
        for chunk in voice.synthesize(s):
            wf.writeframes(chunk.audio_int16_bytes)
            total_audio_s += len(chunk.audio_int16_bytes) / 2 / voice.config.sample_rate
t3 = time.time()
synth_s = t3 - t2
print(f"СИНТЕЗ {len(sentences)} предложений: {synth_s:.3f} с (без учёта загрузки модели)")
print(f"аудио получено: {total_audio_s:.3f} с")
print(f"RTF (синтез/аудио): {synth_s/total_audio_s:.4f}")
print(f"в среднем на предложение: {synth_s/len(sentences):.3f} с")
