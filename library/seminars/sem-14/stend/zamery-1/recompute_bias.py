"""
Пересчёт совпадения для групп, где RUNorm меняет саму строку целевого фрагмента
(сокращения, числа, даты, §, латиница) — эталон для состояния (б', нормализованное)
берётся НЕ из сырого korpus.json, а из нормализованной формы самого фрагмента (RUNorm
применён к фрагменту изолированно, тем же вызовом, что и к полному предложению).
Не трогает исходные grade.json/grade_bez_plus.json — пишет отдельный файл с пересчётом.
"""
import json, os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))

import grade as g  # normalize_for_compare, fragment_present

BIAS_GROUPS = {"сокращения и аббревиатуры", "числа", "даты", "«§» и структурные символы",
               "латиница внутри русского текста"}

def main():
    korpus = {e["номер"]: e for e in json.load(open("korpus.json", encoding="utf-8"))}
    bez = json.load(open("out/grade_bez_plus.json", encoding="utf-8"))
    raw = json.load(open("out/grade.json", encoding="utf-8"))
    raw_a = {r["номер"]: r for r in raw if r["состояние"] == "a_raw"}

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
    print("RUNorm loaded", file=sys.stderr)

    out = []
    for r in bez:
        n = r["номер"]
        e = korpus[n]
        if e["группа"] not in BIAS_GROUPS:
            continue
        frag = e["целевой_фрагмент"]
        try:
            frag_norm = normalizer.norm(frag).strip()
        except Exception as ex:
            frag_norm = frag
            print(f"#{n} norm() failed on fragment alone: {ex}", file=sys.stderr)
        transcript_norm = g.normalize_for_compare(r["расшифровка"])
        new_match = g.fragment_present(transcript_norm, g.normalize_for_compare(frag_norm))
        old_match = r["совпадение_фрагмента"]
        rec = {
            "номер": n, "группа": e["группа"], "фрагмент_сырой": frag,
            "фрагмент_нормализованный_изолированно": frag_norm,
            "match_по_сырому_(старое)": old_match, "match_по_нормализованному_(новое)": new_match,
            "расшифровка": r["расшифровка"],
        }
        out.append(rec)
        print(f"#{n} [{e['группа']}] '{frag}' -> '{frag_norm}' | старое={old_match} новое={new_match}", file=sys.stderr)

    json.dump(out, open("out/grade_bez_plus_recompute.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ИТОГО пересчитано: {len(out)}", file=sys.stderr)

if __name__ == "__main__":
    main()
