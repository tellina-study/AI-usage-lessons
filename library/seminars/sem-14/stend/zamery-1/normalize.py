"""
Нормализация корпуса Замера 1 (Семинар 14, Фаза 0): RUNorm (числа, даты, сокращения,
латиница в кириллицу) + RUAccent (ударения, омографы), в одной строке, как предписано
заданием. Вход — korpus.json, выход — norm.json (список {номер, сырое, нормализованное}).
Процесс персистентный: обе модели грузятся один раз, применяются к 100 предложениям.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("TORCH_HOME", os.path.join(HERE, "cache", "torch"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))

KORPUS = os.path.join(HERE, "korpus.json")
OUT = os.path.join(HERE, "out", "norm.json")


def main():
    corpus = json.load(open(KORPUS, encoding="utf-8"))

    t0 = time.time()
    from runorm import RUNorm

    # Патч известной несовместимости RUNorm с transformers>=4.5x: predict_anglicizms
    # вызывает data.pop("token_type_ids") без default и падает KeyError, если
    # токенизатор (BPE/GPT2-based) не кладёт token_type_ids в выход вовсе — это
    # поведение новых версий transformers (см. notes/mcp-limitations.md [#383-1]).
    # Патч делает .pop(..., None) — безопасно, ключ не обязателен для generate().
    def _patched_predict_anglicizms(self, prompt):
        data = self.angl_tokenizer("<pad><pad><pad>" + prompt, return_tensors="pt")
        data.pop("token_type_ids", None)
        data = {k: v.to(self.angl_model.device) for k, v in data.items()}
        output_ids = self.angl_model.generate(
            **data, do_sample=False, max_new_tokens=128, repetition_penalty=1.0
        )[0]
        out = self.angl_tokenizer.decode(output_ids.tolist())
        out = out.replace("<s>", "").replace("</s>", "").replace("<pad>", "").strip()
        out = self.kirillizator(out)
        return out

    RUNorm.predict_anglicizms = _patched_predict_anglicizms

    normalizer = RUNorm()
    normalizer.load(model_size="small", device="cpu")
    t1 = time.time()
    print(f"RUNorm загружен: {t1-t0:.2f} с", file=sys.stderr)

    from ruaccent import RUAccent
    accentizer = RUAccent()
    accentizer.load(omograph_model_size="turbo3.1", use_dictionary=True)
    t2 = time.time()
    print(f"RUAccent загружен: {t2-t1:.2f} с", file=sys.stderr)

    results = []
    if os.path.exists(OUT):
        results = json.load(open(OUT, encoding="utf-8"))
    done_nums = {r["номер"] for r in results}

    total_norm_s = 0.0
    total_accent_s = 0.0
    for entry in corpus:
        n = entry["номер"]
        if n in done_nums:
            continue
        raw = entry["предложение"]
        ta = time.time()
        normalized = normalizer.norm(raw)
        tb = time.time()
        accented = accentizer.process_all(normalized)
        tc = time.time()
        total_norm_s += (tb - ta)
        total_accent_s += (tc - tb)
        results.append({
            "номер": n,
            "группа": entry["группа"],
            "сырое": raw,
            "runorm": normalized,
            "нормализованное": accented,
        })
        # возобновляемость: пишем после каждого предложения
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        print(f"{n}/100 готово", file=sys.stderr)

    print(f"ИТОГО: RUNorm {total_norm_s:.2f} с, RUAccent {total_accent_s:.2f} с на {len(corpus)} предложений", file=sys.stderr)


if __name__ == "__main__":
    main()
