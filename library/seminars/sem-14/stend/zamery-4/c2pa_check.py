"""C2PA (переписано с bash на python — bash-версия глохла на шаге перекодирования под
нагрузкой стенда без диагностируемой причины; этот вариант использует subprocess.run с
явным timeout на каждый шаг, чтобы зависание было видно, а не тихим)."""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
C2PATOOL = os.path.join(HERE, "out", "c2patool", "c2patool")
OUT = os.path.join(HERE, "out")
VYPUSK = os.path.join(HERE, "vypusk")
SRC_MP3 = os.path.join(VYPUSK, "podkast-zamer4.mp3")
SIGNED = os.path.join(OUT, "c2pa_signed.mp3")
RECODED = os.path.join(OUT, "c2pa_signed_recoded.mp3")
LOUDNORMED = os.path.join(OUT, "c2pa_signed_loudnorm.mp3")

steps = []

def run(cmd, label, timeout=300):
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        rc = r.returncode
        err = r.stderr[-1500:] if rc != 0 else ""
    except subprocess.TimeoutExpired:
        rc = None
        err = f"TIMEOUT после {timeout}с"
    t1 = time.time()
    steps.append({"шаг": label, "код": rc, "время_с": round(t1 - t0, 3), "ошибка": err})
    print(f"[{label}] код={rc} время={t1-t0:.2f}с", file=sys.stderr)
    if err:
        print(err, file=sys.stderr)
    return rc


if os.path.exists(SIGNED):
    os.remove(SIGNED)
rc_sign = run([C2PATOOL, SRC_MP3, "-m", os.path.join(HERE, "c2pa_manifest.json"), "-o", SIGNED, "-f"],
              "подпись манифеста", timeout=180)

rc_read_signed = run([C2PATOOL, SIGNED], "чтение подписанного (валидация)", timeout=60)

rc_recode = run([FF, "-y", "-i", SIGNED, "-c:a", "libmp3lame", "-b:a", "96k", RECODED],
                 "перекодирование 128к->96к", timeout=120)
rc_read_recoded = run([C2PATOOL, RECODED], "чтение после перекодирования", timeout=60) if rc_recode == 0 else None

rc_loudnorm = run([FF, "-y", "-i", SIGNED, "-af", "loudnorm=I=-16:TP=-1:LRA=11", "-c:a", "libmp3lame", "-b:a", "128k", LOUDNORMED],
                   "повторный loudnorm на подписанном", timeout=120)
rc_read_loudnormed = run([C2PATOOL, LOUDNORMED], "чтение после loudnorm", timeout=60) if rc_loudnorm == 0 else None

report = {
    "подпись_код": rc_sign,
    "чтение_подписанного_код": rc_read_signed,
    "перекодирование_код": rc_recode,
    "чтение_после_перекодирования_код": rc_read_recoded,
    "loudnorm_код": rc_loudnorm,
    "чтение_после_loudnorm_код": rc_read_loudnormed,
    "интерпретация": "код 0 = манифест прочитан валидным (C2PA READ validation passed). Ни одно из преобразований не ДОЛЖНО менять этот код на не-0, если манифест переживает — C2PA это метаданные/подпись, привязанная к контейнеру, не след в сигнале.",
    "шаги": steps,
}
with open(os.path.join(OUT, "c2pa_report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False, indent=1))
