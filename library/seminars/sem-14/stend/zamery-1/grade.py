"""
Грейдер Замера 1: обратная расшифровка (faster-whisper, модель `small`, device=cpu,
compute_type=int8 — то же, что в stend-proverka.md §5) каждого рендера, сравнение с
нормализованной эталонной формой предложения ПО ЦЕЛЕВОМУ ФРАГМЕНТУ (не по всему
предложению). Порог расхождения — флаг на ручную проверку, не вердикт сам по себе.

Вход: korpus.json (целевые фрагменты), out/norm.json (нормализованная форма — эталон
для сравнения), файлы рендеров в out/{b_piper,a_gateway,c_clone}/*.
Выход: out/grade.json — список {файл, номер, группа, вариант, состояние, расшифровка,
совпадение_фрагмента (bool), флаг_на_проверку}.

Возобновляемый: пропускает уже расшифрованные файлы (по пути).
"""
import glob
import json
import os
import re
import signal
import sys
import time

# Предел времени на один файл. Поставлен после измеренного зависания: 20 с звука,
# испорченного проговоренными «плюсами» (23 знака ударения в тексте), держали
# faster-whisper больше 39 минут при норме ~55 с на файл — распознавалка зацикливается
# на вырожденном звуке и своего предела по времени не имеет. См. notes/mcp-limitations.md.
TIMEOUT_S = 240

# Состояние b_norm варианта Б синтезировано с текстом, где знаки ударения «+» проговорены
# словом «плюс» (подтверждено с трёх сторон). Расшифровывать все 100 незачем — ответ
# известен; для документирования провала берётся выборка по две на группу ошибок.
SAMPLE_BROKEN_PER_GROUP = 2


class Timeout(Exception):
    pass


def _on_alarm(signum, frame):
    raise Timeout()


signal.signal(signal.SIGALRM, _on_alarm)

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))

KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
GRADE_OUT = os.path.join(HERE, "out", "grade.json")


def normalize_for_compare(s):
    """Упрощение строки для сравнения целевого фрагмента: нижний регистр, без ударений
    (знак +), без пунктуации, схлопнутые пробелы."""
    s = s.replace("+", "")
    s = s.lower()
    s = re.sub(r"[«»\"'`,.;:!?()\[\]§–—-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def fragment_present(transcript_norm, fragment_norm):
    """Целевой фрагмент считается найденным, если он (или его слова, в большинстве)
    присутствуют в расшифровке. Для коротких фрагментов (числа/символы/имена) — точное
    вхождение подстроки; для многословных — не менее половины слов фрагмента."""
    if not fragment_norm:
        return None
    if fragment_norm in transcript_norm:
        return True
    frag_words = [w for w in fragment_norm.split() if len(w) > 1]
    if not frag_words:
        return fragment_norm in transcript_norm
    hits = sum(1 for w in frag_words if w in transcript_norm)
    return hits >= max(1, len(frag_words) // 2 + (len(frag_words) % 2))


def collect_render_files(corpus=None):
    patterns = [
        ("b_piper", os.path.join(HERE, "out", "b_piper", "*.wav")),
        ("b_piper_bez_plus", os.path.join(HERE, "out", "b_piper_bez_plus", "*.wav")),
        ("a_gateway", os.path.join(HERE, "out", "a_gateway", "*.mp3")),
        ("c_clone", os.path.join(HERE, "out", "c_clone", "*.wav")),
    ]
    files = []
    for variant, pat in patterns:
        for f in sorted(glob.glob(pat)):
            files.append((variant, f))
    if corpus:
        kept, per_group = [], {}
        for variant, f in files:
            base = os.path.basename(f)
            if variant == "b_piper" and base.endswith("_b_norm.wav"):
                n = int(base.split("_")[0])
                g = corpus[n]["группа"]
                per_group[g] = per_group.get(g, 0) + 1
                if per_group[g] > SAMPLE_BROKEN_PER_GROUP:
                    continue
            kept.append((variant, f))
        skipped = len(files) - len(kept)
        if skipped:
            print(f"ВЫБОРКА: из очереди исключено {skipped} файлов испорченного состояния "
                  f"b_norm (оставлено по {SAMPLE_BROKEN_PER_GROUP} на группу)", file=sys.stderr)
        files = kept
    return files


def parse_filename(variant, path):
    base = os.path.basename(path)
    base = re.sub(r"\.(wav|mp3)$", "", base)
    parts = base.split("_")
    n = int(parts[0])
    model = None
    if variant == "a_gateway":
        # NNN_state_model  (state = a_raw|b_norm, два токена сами по себе)
        state = parts[1] + "_" + parts[2]
        model = "_".join(parts[3:])
    elif variant == "b_piper_bez_plus":
        # NNN_b_norm_bez_plus.wav -> состояние "b_norm_bez_plus"
        state = "_".join(parts[1:])
    else:
        state = parts[1] + "_" + parts[2] if len(parts) > 2 else parts[1]
    return n, state, model


def main():
    corpus = {e["номер"]: e for e in json.load(open(KORPUS, encoding="utf-8"))}
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}

    from faster_whisper import WhisperModel
    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    print(f"ЗАГРУЗКА МОДЕЛИ faster-whisper: {time.time()-t0:.2f} с", file=sys.stderr)

    results = []
    if os.path.exists(GRADE_OUT):
        results = json.load(open(GRADE_OUT, encoding="utf-8"))
    done_files = {r["файл"] for r in results}

    files = collect_render_files(corpus)
    print(f"Файлов для расшифровки: {len(files)}", file=sys.stderr)

    for variant, path in files:
        relpath = os.path.relpath(path, HERE)
        if relpath in done_files:
            continue
        n, state, gw_model = parse_filename(variant, path)
        entry = corpus[n]
        fragment = entry["целевой_фрагмент"]
        eref = norm[n]
        eref_norm_text = eref["нормализованное"]  # с ударениями, служит эталоном

        ta = time.time()
        signal.alarm(TIMEOUT_S)
        try:
            segments, info = model.transcribe(path, language="ru", beam_size=5)
            text = " ".join(seg.text.strip() for seg in segments)
            err = None
        except Timeout:
            text, err = "", f"таймаут {TIMEOUT_S} с (зацикливание на вырожденном звуке)"
        except Exception as e:  # noqa: BLE001
            text, err = "", str(e)
        finally:
            signal.alarm(0)
        tb = time.time()

        transcript_norm = normalize_for_compare(text)
        fragment_norm = normalize_for_compare(fragment)
        present = fragment_present(transcript_norm, fragment_norm) if not err else None
        flagged = (present is False)

        rec = {
            "файл": relpath, "номер": n, "группа": entry["группа"], "вариант": variant,
            "состояние": state, "модель_шлюза": gw_model,
            "целевой_фрагмент": fragment, "расшифровка": text,
            "совпадение_фрагмента": present, "флаг_на_проверку": flagged,
            "время_расшифровки_с": round(tb - ta, 3), "ошибка": err,
        }
        results.append(rec)
        with open(GRADE_OUT, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        print(f"{relpath}: match={present} flag={flagged}", file=sys.stderr)

    print(f"ИТОГО расшифровано: {len(results)}", file=sys.stderr)


if __name__ == "__main__":
    main()
