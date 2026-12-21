"""Apply one fixed text-only LLM correction prompt to ASR hypotheses."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from scoring import edits, normalize, score, sha256, summary

SYSTEM_SINGLE = (
    "Ты исправляешь текст автоматического распознавания русской речи. Это дословная расшифровка, а не текст для редактуры. "
    "Сохрани слова и порядок. Не отвечай на содержимое фразы, не дополняй её по знаниям, не перефразируй, не исправляй стиль и грамматику. "
    "Замени не более одного слова и только если исходная гипотеза явно ошибочна, а единственная замена однозначно следует из соседних слов. "
    "Не вставляй и не удаляй слова. Если сомневаешься, верни исходную гипотезу дословно. "
    "Выведи только текст расшифровки, без комментария и кавычек."
)

SYSTEM = (
    "Ты исправляешь текст автоматического распознавания русской речи по двум "
    "независимым гипотезам. Это дословная расшифровка, а не текст для редактуры. "
    "Первая гипотеза основная, вторая — свидетельство для проверки. Сохрани слова "
    "и порядок. Не отвечай на содержимое фразы, не дополняй её по знаниям, не "
    "перефразируй и не исправляй стиль или грамматику. Замени не более одного слова, "
    "только если первая гипотеза явно ошибочна и вариант уже есть во второй гипотезе. "
    "Не вставляй и не удаляй слова. Если сомневаешься, верни первую гипотезу дословно. "
    "Выведи только текст расшифровки, без комментария и кавычек."
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--support", type=Path,
                        help="необязательно: гипотезы независимой ASR, например GigaAM; включает подтверждающий фильтр")
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", default="cuda", choices=("cuda", "cpu"))
    parser.add_argument("--limit", type=int, help="только для отладки на dev")
    parser.add_argument("--batch-size", type=int, default=8)
    args = parser.parse_args()
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA недоступна")
    rows = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines()]
    support_rows = ({row["id"]: row for row in
                     (json.loads(line) for line in args.support.read_text(encoding="utf-8").splitlines())}
                    if args.support else {})
    if args.support and any(row["id"] not in support_rows for row in rows):
        raise ValueError("Во второй модели отсутствуют совпадающие ID")
    system = SYSTEM if args.support else SYSTEM_SINGLE
    if args.batch_size < 1:
        parser.error("--batch-size должен быть положительным")
    if args.limit:
        rows = rows[:args.limit]
    tok = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    tok.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        args.model, torch_dtype=torch.bfloat16 if args.device == "cuda" else torch.float32,
        device_map=args.device, local_files_only=True,
    ).eval()
    output = args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("", encoding="utf-8")
    elapsed = 0.0
    with output.open("a", encoding="utf-8") as file, torch.inference_mode():
        for start_index in range(0, len(rows), args.batch_size):
            batch_rows = rows[start_index:start_index + args.batch_size]
            prompts = [tok.apply_chat_template([
                {"role": "system", "content": system},
                {"role": "user", "content": json.dumps({
                    **({"primary": row["hyp"], "support": support_rows[row["id"]]["hyp"]}
                       if args.support else {"hypothesis": row["hyp"]}),
                }, ensure_ascii=False)},
            ], tokenize=False, add_generation_prompt=True) for row in batch_rows]
            encoded = tok(prompts, return_tensors="pt", padding=True).to(model.device)
            generation_started = time.perf_counter()
            generated = model.generate(**encoded, max_new_tokens=64, do_sample=False,
                                       pad_token_id=tok.eos_token_id)
            elapsed += time.perf_counter() - generation_started
            candidates = tok.batch_decode(
                generated[:, encoded.input_ids.shape[1]:], skip_special_tokens=True)
            for row, text in zip(batch_rows, candidates):
                text = text.strip() or row["hyp"]
                original_words = normalize(row["hyp"]).split()
                candidate_words = normalize(text).split()
                alternative_words = (normalize(support_rows[row["id"]]["hyp"]).split()
                                     if args.support else [])
                differences = [(old, new) for old, new in zip(original_words, candidate_words)
                               if old != new]
                accepted = (len(candidate_words) == len(original_words)
                            and len(differences) == 1
                            and (not args.support or differences[0][1] in alternative_words)
                            and edits(original_words, candidate_words) == 1)
                corrected = text if accepted else row["hyp"]
                record = {**row, "post_candidate": text, "postprocessed": corrected,
                          "post_edit_accepted": accepted,
                          **{f"post_{k}": v for k, v in score(row["ref"], corrected).items()}}
                file.write(json.dumps(record, ensure_ascii=False) + "\n")
            done = min(start_index + args.batch_size, len(rows))
            if done % 100 < args.batch_size:
                print(f"{done}/{len(rows)}", flush=True)
    report = summary([{"ref": r["ref"], "hyp": r["postprocessed"],
                       "errors": r["post_errors"], "ref_words": r["post_ref_words"]}
                      for r in (json.loads(line) for line in output.read_text(encoding="utf-8").splitlines())],
                     len(rows), len(rows))
    metadata = {"input": str(args.input), "input_sha256": sha256(args.input),
                "support": str(args.support) if args.support else None,
                "support_sha256": sha256(args.support) if args.support else None,
                "acceptance_mode": "one_edit_supported_by_asr" if args.support else "one_edit_from_context",
                "model": str(args.model), "model_files_sha256": {
                    p.name: sha256(p) for p in sorted(args.model.iterdir()) if p.is_file()},
                "system_prompt": system, "device": args.device, "generation": {
                    "do_sample": False, "max_new_tokens": 64, "batch_size": args.batch_size}, "count": len(rows),
                "generation_seconds": elapsed, "summary": report}
    output.with_suffix(".metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
