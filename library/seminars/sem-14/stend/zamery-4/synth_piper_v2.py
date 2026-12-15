"""
Синтез v2 (issue #383): по блокам из out/norm_v2.json, через voice.synthesize_wav()
(а не voice.synthesize() построчно, как в synth_piper.py замера 4) — это и есть
исправление находки этой сессии: параметр SynthesisConfig.sentence_silence
РЕАЛЬНО работает только внутри piper_tts.voice._with_sentence_silence(), который
вызывается из synthesize_wav(); прямой цикл по voice.synthesize() (как в
synth_piper.py) эту обёртку не вызывает вовсе, и готовый подкаст Замера 4 получил
ноль управляемых межфразовых пауз (проверено прямым тестом длительности: 0.0/0.5/1.0с
sentence_silence дают один и тот же результат через .synthesize(), и три разных —
через .synthesize_wav()).

Пер-блоковый синтез (один блок = один абзац из текста v2) даёт по-настоящему слышимую
паузу МЕЖДУ предложениями внутри блока (sentence_silence) и позволяет вставить вдох/
более длинную паузу МЕЖДУ блоками на этапе сборки (assemble_v2.py) — там же, где
вставляются настоящие сэмплы вдоха.

Голос и темп — по данным out/golosa_sravnenie/sravnenie_s_f0.json (compare_voices.py):
denis/dmitri — единственные голоса ru_RU на rhasspy/piper-voices с ясной лицензией
(CC0), publishable; length_scale=1.05 — заметно не ускоряет/не тормозит (денис: 7.63с
при 1.0 -> 7.72с при 1.05, +1.2%), но снимает ощущение "слишком быстро начитано".
"""
import json
import os
import sys
import time
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
NORM = os.path.join(HERE, "out", "norm_v2.json")
OUTDIR = os.path.join(HERE, "out", "synth_v2")
TIMING = os.path.join(HERE, "out", "synth_v2_timing.json")
PIPER_DIR = os.path.join(HERE, "..", "piper", "voices")

os.makedirs(OUTDIR, exist_ok=True)

SENTENCE_SILENCE = 0.4
LENGTH_SCALE = 1.05

# (файл_txt, голос, префикс_выходных_файлов)
PLAN = [
    ("podcast_a_denis_v2.txt", "denis", "podcast_a_v2"),
    ("podcast_b_dmitri_v2.txt", "dmitri", "podcast_b_v2"),
]


def main():
    norm = json.load(open(NORM, encoding="utf-8"))
    from piper import PiperVoice
    from piper.config import SynthesisConfig

    syn_cfg = SynthesisConfig(sentence_silence=SENTENCE_SILENCE, length_scale=LENGTH_SCALE)

    voices = {}
    load_timing = {}
    timing = []

    manifest = {}  # fname -> ordered list of {"тип": "речь"/"вдох", "файл": ...}

    for fname, voice_name, prefix in PLAN:
        if voice_name not in voices:
            onnx = os.path.join(PIPER_DIR, f"ru_RU-{voice_name}-medium.onnx")
            cfg = os.path.join(PIPER_DIR, f"ru_RU-{voice_name}-medium.onnx.json")
            tl0 = time.time()
            voices[voice_name] = PiperVoice.load(onnx, config_path=cfg)
            tl1 = time.time()
            load_timing[voice_name] = round(tl1 - tl0, 3)
            print(f"ЗАГРУЗКА {voice_name}: {tl1-tl0:.3f} с", file=sys.stderr)

        voice = voices[voice_name]
        blocks = norm[fname]["блоки"]
        seq = []
        speech_idx = 0
        for b in blocks:
            if b["тип"] == "вдох":
                seq.append({"тип": "вдох"})
                continue
            out_name = f"{prefix}_blk{speech_idx:02d}.wav"
            out_path = os.path.join(OUTDIR, out_name)
            ta = time.time()
            with wave.open(out_path, "wb") as wf:
                voice.synthesize_wav(b["нормализованное"], wf, syn_config=syn_cfg)
            tb = time.time()
            with wave.open(out_path, "rb") as wf:
                audio_s = wf.getnframes() / wf.getframerate()
            rec = {
                "файл_txt": fname, "голос": voice_name, "блок": speech_idx,
                "файл_wav": os.path.relpath(out_path, HERE),
                "слов_нормализованных": b["нормализованное_слов"],
                "синтез_с": round(tb - ta, 4), "аудио_с": round(audio_s, 4),
                "rtf": round((tb - ta) / audio_s, 4) if audio_s else None,
                "sentence_silence": SENTENCE_SILENCE, "length_scale": LENGTH_SCALE,
            }
            timing.append(rec)
            seq.append({"тип": "речь", "файл": os.path.relpath(out_path, HERE)})
            print(f"{fname} блок {speech_idx} ({voice_name}): синтез {tb-ta:.3f} с, "
                  f"аудио {audio_s:.3f} с, RTF={rec['rtf']}", file=sys.stderr)
            speech_idx += 1

        manifest[fname] = {"голос": voice_name, "последовательность": seq}

    with open(TIMING, "w", encoding="utf-8") as f:
        json.dump({"загрузка_модели_с": load_timing, "файлы": timing,
                    "sentence_silence": SENTENCE_SILENCE, "length_scale": LENGTH_SCALE},
                   f, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "out", "synth_v2_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print("ИТОГО готово:", len(timing), "речевых блоков", file=sys.stderr)


if __name__ == "__main__":
    main()
