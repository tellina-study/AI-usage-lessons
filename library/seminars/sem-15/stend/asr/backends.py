"""Model downloads are explicit. Inference uses only verified local files."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import urllib.request
from pathlib import Path

from scoring import sha256

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache"
MODELS = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))
MODELS.pop("schema")
for name, path in {
    "XDG_CACHE_HOME": CACHE,
    "HF_HOME": CACHE / "hf",
    "TORCH_HOME": CACHE / "torch",
    "NUMBA_CACHE_DIR": CACHE / "numba",
    "TRITON_CACHE_DIR": CACHE / "triton",
    "CUDA_CACHE_PATH": CACHE / "cuda",
    "MPLCONFIGDIR": CACHE / "matplotlib",
}.items():
    os.environ[name] = str(path)
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["HF_HUB_DISABLE_XET"] = "1"


def weights(name: str, download=False) -> tuple[Path, dict]:
    config = MODELS[name]
    if name == "gigaam":
        directory = CACHE / name
        directory.mkdir(parents=True, exist_ok=True)
        checkpoint = directory / "v3_ctc.ckpt"
        if download and not checkpoint.exists():
            temporary = checkpoint.with_suffix(".part")
            with urllib.request.urlopen(config["url"], timeout=90) as src, temporary.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            with temporary.open("rb") as stream:
                if hashlib.file_digest(stream, "md5").hexdigest() != config["md5"]:
                    raise ValueError(f"Контрольная сумма GigaAM не совпала: {temporary}")
            temporary.replace(checkpoint)
        with checkpoint.open("rb") as stream:
            if hashlib.file_digest(stream, "md5").hexdigest() != config["md5"]:
                raise ValueError(f"Контрольная сумма GigaAM не совпала: {checkpoint}")
        actual = sha256(checkpoint)
        if actual != config["sha256"]:
            raise ValueError(f"SHA-256 GigaAM не совпала: {checkpoint}")
        return directory, {checkpoint.name: actual}

    from huggingface_hub import snapshot_download

    directory = Path(snapshot_download(
        config["model"], revision=config["revision"], local_files_only=not download,
        allow_patterns=list(config["files"]), max_workers=2,
    ))
    digests = {file.name: sha256(file) for file in sorted(directory.iterdir()) if file.is_file()}
    if digests != config["files"]:
        raise ValueError(f"Отсутствуют файлы или неверные контрольные суммы в {directory}")
    return directory, digests


def recognizer(name: str, directory: Path, device: str):
    import torch

    options = MODELS[name]["params"].copy()
    fp16 = device == "cuda"
    dtype = torch.float16 if fp16 else torch.float32

    if name == "gigaam":
        import imageio_ffmpeg
        import gigaam

        # Public transcribe() calls ffmpeg by executable name.
        binary = CACHE / "bin" / "ffmpeg"
        binary.parent.mkdir(parents=True, exist_ok=True)
        if not binary.exists():
            binary.symlink_to(imageio_ffmpeg.get_ffmpeg_exe())
        os.environ["PATH"] = str(binary.parent) + os.pathsep + os.environ["PATH"]
        model = gigaam.load_model(
            MODELS[name]["model"], device=device, download_root=str(directory),
            use_flash=options.pop("use_flash"), fp16_encoder=fp16,
        )
        return lambda path, audio: model.transcribe(str(path), **options).text

    if name == "whisper":
        from transformers import WhisperForConditionalGeneration, WhisperProcessor

        processor = WhisperProcessor.from_pretrained(directory, local_files_only=True)
        model = WhisperForConditionalGeneration.from_pretrained(
            directory, dtype=dtype, local_files_only=True, use_safetensors=True,
        ).to(device).eval()
        model.generation_config.forced_decoder_ids = None

        def transcribe(path, audio):
            batch = processor(audio, sampling_rate=16000, return_tensors="pt", return_attention_mask=True)
            tokens = model.generate(
                input_features=batch.input_features.to(device, dtype=dtype),
                attention_mask=batch.attention_mask.to(device), **options,
            )
            return processor.batch_decode(tokens, skip_special_tokens=True)[0].strip()

        return transcribe

    from qwen_asr import Qwen3ASRModel

    model = Qwen3ASRModel.from_pretrained(
        str(directory), dtype=dtype, device_map={"": device}, local_files_only=True,
        max_inference_batch_size=1, max_new_tokens=options.pop("max_new_tokens"),
    )
    model.model.eval()
    model.model.generation_config.do_sample = False
    return lambda path, audio: model.transcribe(audio=(audio, 16000), **options)[0].text
