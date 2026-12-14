"""
Нормализация текстов Замера 4 (подкаст, аудиокнига) — RUNorm (числа, даты, сокращения,
латиница), БЕЗ RUAccent: Piper не понимает знак ударения `+`, читает его как слово «плюс»
(измерено в Замере 1, notes/mcp-limitations.md). Только RUNorm.norm(), без accentizer.

Кэш моделей — переиспользуем уже скачанные веса Замера 1 (не модифицируем файлы zamery-1,
только читаем кэш через переменные окружения HF_HOME/TORCH_HOME/XDG_CACHE_HOME).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ZAMERY1_CACHE = os.path.join(HERE, "..", "zamery-1", "cache")
os.environ.setdefault("HF_HOME", os.path.join(ZAMERY1_CACHE, "hf"))
os.environ.setdefault("TORCH_HOME", os.path.join(ZAMERY1_CACHE, "torch"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(ZAMERY1_CACHE, "xdg"))

TEXT_DIR = os.path.join(HERE, "text")
OUT = os.path.join(HERE, "out", "norm.json")
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)

FILES = [
    "podcast_a_denis.txt",
    "podcast_b_dmitri.txt",
    "audiobook_ch1.txt",
    "audiobook_ch2.txt",
    "audiobook_ch3.txt",
    "audiobook_ch4.txt",
]


def main():
    t0 = time.time()
    from runorm import RUNorm

    # Патч известной несовместимости RUNorm с transformers>=4.5x — см.
    # notes/mcp-limitations.md [#383-1]; тот же патч, что в zamery-1/normalize.py.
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

    results = {}
    total_s = 0.0
    for fname in FILES:
        path = os.path.join(TEXT_DIR, fname)
        raw = open(path, encoding="utf-8").read().strip()
        # RUNorm работает по предложениям; прогоняем абзацами, разделёнными пустой строкой,
        # внутри абзаца — построчно склеенный текст (абзац — связная мысль).
        paragraphs = [p.strip().replace("\n", " ") for p in raw.split("\n\n") if p.strip()]
        norm_paragraphs = []
        ta = time.time()
        for p in paragraphs:
            norm_paragraphs.append(normalizer.norm(p))
        tb = time.time()
        total_s += (tb - ta)
        normalized_text = "\n\n".join(norm_paragraphs)
        assert "+" not in normalized_text, f"знак + просочился в {fname}"
        results[fname] = {
            "сырое_слов": len(raw.split()),
            "нормализованное_слов": len(normalized_text.split()),
            "runorm_с": round(tb - ta, 3),
            "сырое": raw,
            "нормализованное": normalized_text,
        }
        print(f"{fname}: {tb-ta:.3f} с, {len(paragraphs)} абзацев", file=sys.stderr)

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print(f"ИТОГО RUNorm: {total_s:.3f} с на {len(FILES)} файлов", file=sys.stderr)


if __name__ == "__main__":
    main()
