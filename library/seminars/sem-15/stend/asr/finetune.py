"""One-GPU Qwen3-ASR SFT from the pinned base, with a choice of trainable blocks.

Protocol adapted from QwenLM/Qwen3-ASR, Apache-2.0, Copyright 2026 Alibaba Qwen team.
See FINETUNE.md for the pinned upstream recipe and local changes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import shutil
import sys
import time
import traceback
from pathlib import Path

from backends import MODELS, ROOT, weights
from scoring import read_jsonl, sha256

os.environ["HF_HUB_OFFLINE"] = "1"

import soundfile as sf
import torch
from qwen_asr import Qwen3ASRModel
from transformers import GenerationConfig, set_seed

RECIPE = "7c6daf77a2421100f5fb066495372c00129d39ff"
MANIFEST = ROOT.parents[1] / "data/golos-farfield/manifest.jsonl"
MANIFEST_SHA = "9d22a83f2a767480db4af8658b9ad8607f318443111bd06a31897041356dc7d5"
BLOCKS = ("audio_tower", "model", "lm_head")
PREFIX = "language Russian<asr_text>"


def save_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def log_event(output, **event):
    with (output / "events.jsonl").open("a", encoding="utf-8") as file:
        print(json.dumps(event, ensure_ascii=False, allow_nan=False), file=file)
    print(event, flush=True)


def split_data(output, seed):
    if sha256(MANIFEST) != MANIFEST_SHA:
        raise ValueError("Изменился исходный манифест. Сверьте версию корпуса.")
    splits = {"train": [], "validation": []}
    for row in read_jsonl(MANIFEST):
        if row["split"] in splits:
            splits[row["split"]].append(row)
    train, dev = splits.values()
    if (len(train), len(dev)) != (9570, 933):
        raise ValueError("Нужны 9570 обучающих и 933 проверочных записи")
    if {r["audio_sha256"] for r in train} & {r["audio_sha256"] for r in dev}:
        raise ValueError("Общий WAV между train и dev")
    random.Random(seed).shuffle(train)
    hashes = {}
    for split, rows in splits.items():
        path = output / f"{split}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as file:
            for row in rows:
                print(json.dumps(row, ensure_ascii=False), file=file)
        hashes[split] = sha256(path)
    return train, dev, hashes


def batch_one(row, processor, prefix):
    path = ROOT.parents[1] / row["audio"]
    if sha256(path) != row["audio_sha256"]:
        raise ValueError(f"{row['id']}: неверный SHA-256 WAV")
    audio, rate = sf.read(path, dtype="float32")
    if rate != 16000 or audio.ndim != 1 or not 0 < len(audio) <= 30 * rate:
        raise ValueError(f"{row['id']}: ожидалась короткая запись 16 кГц, моно")
    target = PREFIX + row["text"] + processor.tokenizer.eos_token
    kwargs = dict(audio=[audio], return_tensors="pt", padding=True, truncation=False)
    batch = processor(text=[prefix + target], **kwargs)
    context = processor(text=[prefix], **kwargs)
    n = int(context.attention_mask.sum())
    if not torch.equal(batch.input_ids[:, :n], context.input_ids):
        raise ValueError(f"{row['id']}: токены префикса расходятся")
    labels = batch.input_ids.clone()
    labels[:, :n] = -100
    labels.masked_fill_(batch.attention_mask == 0, -100)
    if labels.shape[1] <= n:
        raise ValueError(f"{row['id']}: нет целевых токенов")
    batch["labels"] = labels
    return {k: v.to("cuda", dtype=torch.bfloat16 if v.is_floating_point() else v.dtype)
            for k, v in batch.items()}


def configure(model, mode, checkpointing):
    thinker = model.thinker
    model.requires_grad_(True)
    if mode == "text_only":
        thinker.audio_tower.requires_grad_(False)
    if checkpointing:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    counts = {}
    for name in BLOCKS:
        params = list(getattr(thinker, name).parameters())
        expected = name != "audio_tower" or mode == "full"
        if not params or any(p.requires_grad != expected for p in params):
            raise RuntimeError(f"Неверное состояние блока {name}")
        counts[name] = sum(p.numel() for p in params)
    selected = [(name, p) for name, p in model.named_parameters() if p.requires_grad]
    if any(not name.startswith(tuple(f"thinker.{k}." for k in BLOCKS))
           for name, _ in model.named_parameters()):
        raise RuntimeError("Обнаружены параметры вне ожидаемых блоков")
    return [p for _, p in selected], {
        "elements_by_block": counts,
        "unique_total": sum(p.numel() for p in model.parameters()),
        "unique_trainable": sum(p.numel() for _, p in selected),
        "shared_embedding_and_head": thinker.model.embed_tokens.weight is thinker.lm_head.weight,
        "optimized_names": [name for name, _ in selected],
    }


def block_hashes(thinker):
    result = {}
    for name in BLOCKS:
        h = hashlib.sha256()
        for key, p in getattr(thinker, name).named_parameters():
            h.update(key.encode())
            h.update(p.detach().contiguous().view(torch.uint8).cpu().numpy())
        result[name] = h.hexdigest()
    return result


@torch.no_grad()
def evaluate(thinker, dev, make_batch):
    thinker.eval()
    total_loss, tokens = 0.0, 0
    for row in dev:
        batch = make_batch(row)
        count = int((batch["labels"][:, 1:] != -100).sum())
        loss = thinker(**batch, use_cache=False).loss
        total_loss += float(loss) * count
        tokens += count
    if not tokens or not math.isfinite(total_loss):
        raise RuntimeError("Некорректная ошибка на dev")
    return total_loss / tokens


def checkpoint(output, step, model, base, before, mode):
    folder = output / f"checkpoint-{step}"
    temporary = output / f"checkpoint-{step}.partial"
    temporary.mkdir()
    after = block_hashes(model.thinker)
    changed = {k: before[k] != after[k] for k in BLOCKS}
    expected = {"audio_tower": mode == "full", "model": True, "lm_head": True}
    if changed != expected:
        raise RuntimeError(f"Неожиданные изменения параметров: {changed}")
    model.save_pretrained(temporary, safe_serialization=True)
    for name in MODELS["qwen"]["files"]:
        if name.endswith((".json", ".txt")):
            shutil.copyfile(base / name, temporary / name)
    hashes = {p.name: sha256(p) for p in temporary.iterdir() if p.is_file()}
    if not any(k.endswith(".safetensors") for k in hashes):
        raise RuntimeError("Не записаны веса")
    temporary.rename(folder)
    return {"checkpoint": folder.name, "changed": changed, "after": after, "files": hashes}


def train(args, output):
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("Нужна CUDA с поддержкой BF16")
    train_rows, dev, hashes = split_data(output, args.seed)
    base, base_hashes = weights("qwen")
    set_seed(args.seed)
    torch.cuda.reset_peak_memory_stats()
    wrapper = Qwen3ASRModel.from_pretrained(
        str(base), dtype=torch.bfloat16, device_map=None, local_files_only=True,
    )
    model = wrapper.model.to("cuda")
    # As in the official SFT recipe, avoid persisting incompatible sampling flags.
    # The inference configuration is copied verbatim from the base on save.
    model.generation_config = GenerationConfig.from_model_config(model.config)
    processor = wrapper.processor
    params, architecture = configure(model, args.mode, args.gradient_checkpointing)
    optimizer = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0,
                                  betas=(0.9, 0.999), eps=1e-8, fused=True)
    prefix = processor.apply_chat_template([
        {"role": "system", "content": ""},
        {"role": "user", "content": [{"type": "audio", "audio": None}]},
    ], add_generation_prompt=True, tokenize=False)
    before = block_hashes(model.thinker)
    accumulation = 1 if args.smoke else args.accumulation
    if args.smoke:
        train_rows = train_rows[:1]
    steps = math.ceil(len(train_rows) / accumulation)
    warmup = 0 if args.smoke else math.ceil(steps * 0.02)
    config = {
        "recipe_revision": RECIPE, "base": MODELS["qwen"]["revision"],
        "base_hashes": base_hashes, "manifest_sha256": MANIFEST_SHA, "split_hashes": hashes,
        "script_sha256": sha256(Path(__file__)), "lock_sha256": sha256(ROOT / "requirements.lock"),
        "gpu": torch.cuda.get_device_name(), "torch": torch.__version__, "args": vars(args),
        "dtype": "bf16", "microbatch": 1, "accumulation": accumulation, "steps": steps,
        "warmup": warmup, "scheduler": "linear", "optimizer": "AdamW fused",
        "params": architecture, "before": before, "target_prefix": PREFIX,
    }
    save_json(output / "config.json", config)

    def make_batch(row):
        return batch_one(row, processor, prefix)

    model.train()
    if args.mode == "text_only":
        model.thinker.audio_tower.eval()
    started = time.monotonic()
    for step, start in enumerate(range(0, len(train_rows), accumulation), 1):
        rows = train_rows[start:start + accumulation]
        scale = (step / warmup if step <= warmup else
                 (steps - step + 1) / (steps - warmup))
        optimizer.param_groups[0]["lr"] = args.lr * scale
        optimizer.zero_grad(set_to_none=True)
        loss_sum = 0.0
        for row in rows:
            batch = make_batch(row)
            loss = model.thinker(**batch, use_cache=False).loss
            if not torch.isfinite(loss):
                raise FloatingPointError(f"{row['id']}: нечисловая ошибка")
            (loss / len(rows)).backward()
            loss_sum += float(loss.detach())
        grad_norm = torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
        optimizer.step()
        optimizer.zero_grad(set_to_none=True)
        log_event(output, event="update", step=step, seen=start + len(rows),
                  first_id=rows[0]["id"], lr=args.lr * scale, train_loss=loss_sum / len(rows),
                  grad_norm=float(grad_norm), peak_bytes=torch.cuda.max_memory_allocated(),
                  elapsed_s=round(time.monotonic() - started, 3))
    elapsed = time.monotonic() - started
    peak = torch.cuda.max_memory_allocated()
    del optimizer
    saved = checkpoint(output, steps, model, base, before, args.mode)
    log_event(output, event="checkpoint", **saved)
    dev_loss = None if args.smoke else evaluate(model.thinker, dev, make_batch)
    result = {"steps": steps, "train_count": len(train_rows), "dev_loss": dev_loss,
              "dev_count": 0 if args.smoke else len(dev), "train_seconds": elapsed,
              "peak_allocated_bytes": peak, **saved}
    save_json(output / ("smoke.json" if args.smoke else "final.json"), result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=["text_only", "full"])
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--seed", type=int, default=15)
    parser.add_argument("--accumulation", type=int, default=16)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--gradient-checkpointing", action="store_true")
    args = parser.parse_args()
    if args.accumulation <= 0 or not math.isfinite(args.lr) or args.lr <= 0:
        parser.error("Нужны положительные накопление градиентов и скорость обучения")
    tag = "smoke" if args.smoke else "train"
    output = ROOT / "runs" / f"{tag}-{args.mode}-{time.time_ns()}"
    output.mkdir(parents=True)
    print(output, file=sys.stderr, flush=True)
    try:
        train(args, output)
    except Exception as exc:
        save_json(output / "failure.json", {"error": str(exc), "trace": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
