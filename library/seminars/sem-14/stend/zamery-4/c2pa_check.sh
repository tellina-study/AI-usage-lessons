#!/bin/bash
# C2PA на выпуске подкаста: подпись манифеста (встроенный тест-сертификат c2patool,
# "development only" — без сертификата опция не задана ВООБЩЕ, см. docs/signing.md),
# проверка чтения манифеста, и проверка выживания после перекодирования/нормализации.
set +e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FF="$HERE/../ffmpeg/ffmpeg-7.0.2-amd64-static/ffmpeg"
C2PATOOL="$HERE/out/c2patool/c2patool"
OUT="$HERE/out"
VYPUSK="$HERE/vypusk"
REPORT="$OUT/c2pa_report.json"

SRC_MP3="$VYPUSK/podkast-zamer4.mp3"
SIGNED="$OUT/c2pa_signed.mp3"
RECODED="$OUT/c2pa_signed_recoded.mp3"
LOUDNORMED="$OUT/c2pa_signed_loudnorm.mp3"


t0=$(date +%s.%N)
"$C2PATOOL" "$SRC_MP3" -m "$HERE/c2pa_manifest.json" -o "$SIGNED" -f > "$OUT/c2pa_sign.log" 2>&1
sign_rc=$?
t1=$(date +%s.%N)
sign_time=$(echo "$t1 - $t0" | bc)
echo "подпись: код=$sign_rc время=${sign_time}с" >&2

t0=$(date +%s.%N)
"$C2PATOOL" "$SIGNED" > "$OUT/c2pa_read_signed.json" 2> "$OUT/c2pa_read_signed.err"
read_rc=$?
t1=$(date +%s.%N)
read_time=$(echo "$t1 - $t0" | bc)
echo "чтение подписанного: код=$read_rc время=${read_time}с" >&2

# (а) перекодирование (меняем битрейт — реальное перекодирование, не просто копия контейнера)
"$FF" -y -i "$SIGNED" -c:a libmp3lame -b:a 96k "$RECODED" > "$OUT/c2pa_recode.log" 2>&1
"$C2PATOOL" "$RECODED" > "$OUT/c2pa_read_recoded.json" 2> "$OUT/c2pa_read_recoded.err"
recode_read_rc=$?
echo "чтение после перекодирования 96k: код=$recode_read_rc" >&2

# (б) двухпроходный loudnorm повторно
"$FF" -y -i "$SIGNED" -af "loudnorm=I=-16:TP=-1:LRA=11:print_format=summary" -c:a libmp3lame -b:a 128k "$LOUDNORMED" > "$OUT/c2pa_loudnorm.log" 2>&1
"$C2PATOOL" "$LOUDNORMED" > "$OUT/c2pa_read_loudnormed.json" 2> "$OUT/c2pa_read_loudnormed.err"
loudnorm_read_rc=$?
echo "чтение после loudnorm: код=$loudnorm_read_rc" >&2

python3 - "$sign_rc" "$sign_time" "$read_rc" "$read_time" "$recode_read_rc" "$loudnorm_read_rc" "$REPORT" <<'PYEOF'
import json, sys
sign_rc, sign_time, read_rc, read_time, recode_read_rc, loudnorm_read_rc, report_path = sys.argv[1:8]
data = {
    "подпись_код_возврата": int(sign_rc),
    "подпись_время_с": round(float(sign_time), 3),
    "чтение_подписанного_код": int(read_rc),
    "чтение_подписанного_время_с": round(float(read_time), 3),
    "чтение_после_перекодирования_96k_код": int(recode_read_rc),
    "чтение_после_loudnorm_код": int(loudnorm_read_rc),
    "интерпретация": "код 0 = манифест прочитан валидным (C2PA READ validation passed); ненулевой код или ошибка в .err-файле = манифест не найден/невалиден после этого преобразования.",
}
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print(json.dumps(data, ensure_ascii=False, indent=1))
PYEOF
