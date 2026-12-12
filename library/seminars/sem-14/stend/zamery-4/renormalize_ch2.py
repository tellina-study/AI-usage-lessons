"""Точечная пересборка нормализации для audiobook_ch2.txt после добавления абзаца
про тарифы вендоров (нужно для длины аудиокниги 10-15 мин, было 9:22). Не трогает
остальные 5 файлов в norm.json."""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ZAMERY1_CACHE = os.path.join(HERE, "..", "zamery-1", "cache")
os.environ.setdefault("HF_HOME", os.path.join(ZAMERY1_CACHE, "hf"))
os.environ.setdefault("TORCH_HOME", os.path.join(ZAMERY1_CACHE, "torch"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(ZAMERY1_CACHE, "xdg"))

OUT = os.path.join(HERE, "out", "norm.json")
TXT = os.path.join(HERE, "text", "audiobook_ch2.txt")

t0 = time.time()
from runorm import RUNorm

def _patched_predict_anglicizms(self, prompt):
    data = self.angl_tokenizer("<pad><pad><pad>" + prompt, return_tensors="pt")
    data.pop("token_type_ids", None)
    data = {k: v.to(self.angl_model.device) for k, v in data.items()}
    output_ids = self.angl_model.generate(**data, do_sample=False, max_new_tokens=128, repetition_penalty=1.0)[0]
    out = self.angl_tokenizer.decode(output_ids.tolist())
    out = out.replace("<s>", "").replace("</s>", "").replace("<pad>", "").strip()
    return self.kirillizator(out)

RUNorm.predict_anglicizms = _patched_predict_anglicizms
normalizer = RUNorm()
normalizer.load(model_size="small", device="cpu")
t1 = time.time()
print(f"RUNorm загружен: {t1-t0:.2f} с", file=sys.stderr)

raw = open(TXT, encoding="utf-8").read().strip()
paragraphs = [p.strip().replace("\n", " ") for p in raw.split("\n\n") if p.strip()]
ta = time.time()
norm_paragraphs = [normalizer.norm(p) for p in paragraphs]
tb = time.time()
normalized_text = "\n\n".join(norm_paragraphs)
assert "+" not in normalized_text

results = json.load(open(OUT, encoding="utf-8"))
results["audiobook_ch2.txt"] = {
    "сырое_слов": len(raw.split()),
    "нормализованное_слов": len(normalized_text.split()),
    "runorm_с": round(tb - ta, 3),
    "сырое": raw,
    "нормализованное": normalized_text,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
print(f"ch2 пересчитан: {tb-ta:.3f} с, {len(normalized_text.split())} слов", file=sys.stderr)
