#!/bin/bash
# Пересборка + снимки второй половины деки.
set -e
cd "$(dirname "$0")"
source /home/harness/.local/lo-portable-env.sh
python3 build_lec06_p2.py
rm -rf /tmp/lo-p2 && mkdir -p snapshots-p2 && rm -f snapshots-p2/*.png
timeout 900 soffice --headless -env:UserInstallation=file:///tmp/lo-p2 \
  --convert-to pdf --outdir . lec-06-p2.pptx >/dev/null 2>&1
pdftoppm -r 110 -png lec-06-p2.pdf snapshots-p2/p
python3 - <<'PY'
import glob, os
for i, f in enumerate(sorted(glob.glob('snapshots-p2/p-*.png'))):
    os.rename(f, f"snapshots-p2/s{36+i}.png")
PY
ls snapshots-p2/*.png | wc -l
