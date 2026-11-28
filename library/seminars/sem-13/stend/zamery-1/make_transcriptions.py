"""Строит transcriptions.json из того, что сессия лично увидела на 60 PNG способа A
(Read-инструмент, зрение, §1.2 плана — грейдер ТЫ САМ глазами). По умолчанию строка
«как есть» (точное совпадение); 4 расхождения, реально увиденных на экране, прописаны
руками ниже — это и есть транскрипция, не допущение."""
import json

from names import ALL_NAMES

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

# расхождения, увиденные глазами при просмотре raw/a-<model>-<NN>.png (см. kejs-1-experiment.md)
OVERRIDES = {
    ("google/gemini-3-pro-image", 20): "ПЁРЫШКИН-ЗАБОЛОТНЫЙ И. В.",  # весь капс, буквы верны
    ("openai/gpt-5.4-image-2", 11): "Королёва-Вишневецкая А.С.",  # пробел между инициалами пропал
    ("openai/gpt-5.4-image-2", 18): "Муравьёва-ЗалесскаяО. Ё.",  # пробел перед первым инициалом пропал
    ("openai/gpt-5.4-image-2", 19): "Твёрдохлебова-ЯмпольскаяЭ. Ю.",  # пробел перед первым инициалом пропал
}

rows = []
for model in MODELS:
    for idx, bucket, fio in ALL_NAMES:
        transcribed = OVERRIDES.get((model, idx), fio)
        rows.append({
            "model": model, "idx": idx, "bucket": bucket, "fio": fio,
            "fio_transcribed": transcribed,
        })

with open("transcriptions.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print(f"записано {len(rows)} строк")
