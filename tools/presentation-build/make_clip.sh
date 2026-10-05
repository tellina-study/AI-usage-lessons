#!/usr/bin/env bash
# Нарезка ролика для встраивания в деку: скачать → вырезать 10-20 с → снять звук → снять кадр-постер.
#
# Использование:
#   tools/presentation-build/make_clip.sh <URL> <начало> <длительность> <выходной-префикс>
#   tools/presentation-build/make_clip.sh "https://www.youtube.com/watch?v=XXX" 00:01:12 14 \
#       library/lectures/lec-06/assets/video/f4-print
#
# Делает три файла: <префикс>.mp4 (вырезка), <префикс>-poster.png (кадр), <префикс>.url (источник).
#
# Почему звук снимается: ролик идёт 10-20 с внутри речи лектора, звук перебивал бы его.
# Почему постер обязателен: PDF-раздатка и публичный сайт видео не несут — там остаётся только кадр
# (см. notes/mcp-limitations.md [#223-2]).
set -euo pipefail

URL="${1:?нужен URL}"; START="${2:?нужно начало, напр. 00:01:12}"
DUR="${3:?нужна длительность в секундах, напр. 14}"; OUT="${4:?нужен выходной префикс}"

YTDLP="$HOME/.local/bin/yt-dlp"
FFMPEG="$(python3 -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')"
[ -x "$YTDLP" ] || { echo "нет yt-dlp: pip install --user --break-system-packages yt-dlp"; exit 1; }

# Потолок по длительности снят (решение владельца, issue #223 2026-10-05):
# сколько ролик занимает времени лекции — решает владелец при приёмке деки, не скрипт.
[ "$DUR" -gt 60 ] && echo "ВНИМАНИЕ: $DUR с — длинный ролик, проверь, что это намеренно"

mkdir -p "$(dirname "$OUT")"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

echo "→ скачиваю (не выше 1080p, mp4)"
"$YTDLP" -f 'bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/b' \
         -o "$TMP/src.%(ext)s" "$URL"
SRC="$(find "$TMP" -maxdepth 1 -name 'src.*' | head -1)"
[ -n "$SRC" ] || { echo "скачать не удалось"; exit 1; }

echo "→ вырезаю $START +${DUR}с, снимаю звук, перекодирую в H.264 (нужен для PowerPoint)"
"$FFMPEG" -nostdin -y -ss "$START" -i "$SRC" -t "$DUR" \
          -an -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
          -movflags +faststart "${OUT}.mp4" 2>/dev/null

echo "→ снимаю кадр-постер с середины вырезки"
MID=$(python3 -c "print(max(0,int($DUR)//2))")
"$FFMPEG" -nostdin -y -ss "$MID" -i "${OUT}.mp4" -frames:v 1 "${OUT}-poster.png" 2>/dev/null

printf '%s\n' "$URL" > "${OUT}.url"

echo
echo "готово:"
ls -lh "${OUT}.mp4" "${OUT}-poster.png" | awk '{print "  "$9" — "$5}'
echo
echo "ПРОВЕРЬ ВРУЧНУЮ (наш PNG-контроль ролик не видит, только постер):"
echo "  1. постер ${OUT}-poster.png осмыслен САМ ПО СЕБЕ — он остаётся вместо видео в PDF и на сайте"
echo "  2. ролик понятен БЕЗ звука"
echo "  3. лицензия разобрана ДВАЖДЫ: показ в аудитории и публикация на сайте — разные решения"
