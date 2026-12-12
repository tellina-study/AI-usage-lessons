"""
Повторяемость: один и тот же текст дважды через одну и ту же модель — совпал ли результат
побитово и на слух-по-расшифровке. Берёт 3 предложения (одно из группы «числа», одно
«латиница», одно «омографы» — по номерам 71, 86, 14 из korpus.json) и для каждого варианта
синтезирует ВТОРОЙ раз в отдельный файл с суффиксом _rep2, не трогая основной прогон.
"""
import hashlib
import json
import os
import sys
import time
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("TORCH_HOME", os.path.join(HERE, "cache", "torch"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))

KORPUS = os.path.join(HERE, "korpus.json")
OUTDIR = os.path.join(HERE, "out", "repeat")
os.makedirs(OUTDIR, exist_ok=True)

REPEAT_NUMBERS = [1, 14, 71]  # по одному из разных групп


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def piper_repeat():
    from piper import PiperVoice
    voice = PiperVoice.load(
        os.path.join(HERE, "..", "piper", "voices", "ru_RU-denis-medium.onnx"),
        config_path=os.path.join(HERE, "..", "piper", "voices", "ru_RU-denis-medium.onnx.json"),
    )
    corpus = {e["номер"]: e for e in json.load(open(KORPUS, encoding="utf-8"))}
    results = []
    for n in REPEAT_NUMBERS:
        text = corpus[n]["предложение"]
        out1 = os.path.join(OUTDIR, f"piper_{n:03d}_run1.wav")
        out2 = os.path.join(OUTDIR, f"piper_{n:03d}_run2.wav")
        for out in (out1, out2):
            with wave.open(out, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(voice.config.sample_rate)
                for chunk in voice.synthesize(text):
                    wf.writeframes(chunk.audio_int16_bytes)
        same = sha256(out1) == sha256(out2)
        results.append({"модель": "piper-denis", "номер": n, "побитово_идентично": same,
                         "файл1": os.path.relpath(out1, HERE), "файл2": os.path.relpath(out2, HERE)})
        print(f"piper #{n}: побитово идентично = {same}", file=sys.stderr)
    return results


def gateway_repeat():
    sys.path.insert(0, os.path.join(HERE, "..", "shluz"))
    import harness_call as hc
    corpus = {e["номер"]: e for e in json.load(open(KORPUS, encoding="utf-8"))}
    results = []
    for n in REPEAT_NUMBERS:
        text = corpus[n]["предложение"]
        sizes = []
        for run in (1, 2):
            body = {"model": "qwen/qwen3-tts-1.7b", "input": text, "voice": "vivian",
                    "response_format": "mp3", "speed": 1}
            res = hc.call_raw("https://openrouter.ai/api/v1/audio/speech", body, timeout=120)
            sizes.append(res.get("node_ms"))
            print(f"gateway qwen3 #{n} run{run}: node_ms={res.get('node_ms')} status={res.get('status')}", file=sys.stderr)
        results.append({"модель": "qwen3-tts-1.7b", "номер": n, "node_ms_run1": sizes[0], "node_ms_run2": sizes[1]})
    return results


if __name__ == "__main__":
    out = {"piper": piper_repeat()}
    with open(os.path.join(HERE, "out", "repeat_check.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Готово (piper). Вызов gateway_repeat() — отдельно, после основного прогона шлюза.", file=sys.stderr)
