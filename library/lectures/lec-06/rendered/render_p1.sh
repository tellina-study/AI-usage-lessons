#!/bin/bash
# Пересборка + снимки первой половины деки (слайды s01–s35).
set -e
cd "$(dirname "$0")"
source /home/harness/.local/lo-portable-env.sh
python3 build_lec06_p1.py
rm -rf /tmp/lo-p1 && mkdir -p snapshots-p1 && rm -f snapshots-p1/*.png
timeout 900 soffice --headless -env:UserInstallation=file:///tmp/lo-p1 \
  --convert-to pdf --outdir . lec-06-p1.pptx >/dev/null 2>&1
pdftoppm -r 110 -png lec-06-p1.pdf snapshots-p1/p
python3 - <<'PY'
import glob, os
for i, f in enumerate(sorted(glob.glob('snapshots-p1/p-*.png'))):
    os.rename(f, f"snapshots-p1/s{i+1:02d}.png")
PY
ls snapshots-p1/*.png | wc -l
