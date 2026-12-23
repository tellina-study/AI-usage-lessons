#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
RENDERED="$ROOT/library/seminars/sem-15/rendered"
cd "$ROOT"

python3 library/seminars/sem-15/rendered/make_figures_sem15.py
python3 tools/seminar-build/make_deck_yaml.py --seminar 15
python3 tools/seminar-build/make_svodka.py --seminar 15
python3 tools/seminar-build/build.py --seminar 15 --all
python3 "$RENDERED/embed_audio.py"
python3 tools/seminar-build/notes_budget.py --seminar 15 --pptx "$RENDERED/sem-15.pptx"

PDF_TMP="$(mktemp -d)"
trap 'python3 -c "import shutil,sys; shutil.rmtree(sys.argv[1], ignore_errors=True)" "$PDF_TMP"' EXIT
libreoffice --headless --convert-to pdf --outdir "$PDF_TMP" "$RENDERED/sem-15.pptx" >/dev/null
cp "$PDF_TMP/sem-15.pdf" "$RENDERED/sem-15.pdf"
printf 'Built %s and %s\n' "$RENDERED/sem-15.pptx" "$RENDERED/sem-15.pdf"
