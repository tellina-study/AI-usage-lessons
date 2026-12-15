import sys, time, re
from faster_whisper import WhisperModel
import jiwer

GROUND_TRUTH = (
    "В две тысячи двадцать шестом году процесс озвучил главу. "
    "Модель предсказывает спектр, а вокодер превращает его в звук. "
    "Подготовка текста решает больше, чем выбор генератора. "
    "Курс разбирает устройство современных систем синтеза речи. "
    "Склейка и нормализация громкости делаются отдельным шагом. "
    "Лицензия весов определяет, можно ли публиковать результат. "
    "Клонирование голоса не требует обучения модели заново. "
    "Дообученный голос устойчивее на длинных репликах. "
    "Обратная расшифровка проверяет точность синтеза без прослушивания. "
    "Выпуск собирается из голоса, музыки и звуковых эффектов."
)
GROUND_TRUTH_NORM = GROUND_TRUTH.replace("две тысячи двадцать шестом", "2026")

def normalize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s0-9]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def main():
    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    t1 = time.time()
    print(f"ЗАГРУЗКА МОДЕЛИ: {t1-t0:.2f} с", file=sys.stderr)

    gt_norm = normalize(GROUND_TRUTH_NORM)
    gt_raw_norm = normalize(GROUND_TRUTH)

    results = []
    for path in sys.argv[1:]:
        t2 = time.time()
        segments, info = model.transcribe(path, language="ru", beam_size=5)
        text = " ".join(seg.text.strip() for seg in segments)
        t3 = time.time()
        hyp_norm = normalize(text)
        wer_vs_raw = jiwer.wer(gt_raw_norm, hyp_norm)
        wer_vs_numnorm = jiwer.wer(gt_norm, hyp_norm)
        print(f"=== {path} ===")
        print(f"время расшифровки: {t3-t2:.2f} с; язык: {info.language} (p={info.language_probability:.2f})")
        print(f"текст: {text}")
        print(f"WER vs raw ground truth: {wer_vs_raw*100:.1f}%")
        print(f"WER vs normalized (2026) ground truth: {wer_vs_numnorm*100:.1f}%")
        print()
        results.append((path, wer_vs_raw, wer_vs_numnorm, t3-t2))

    print("=== СВОД ===")
    for path, wr, wn, dt in results:
        print(f"{path}: WER-raw={wr*100:.1f}% WER-norm={wn*100:.1f}% время={dt:.2f}с")

if __name__ == "__main__":
    main()
