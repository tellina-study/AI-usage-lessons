#!/usr/bin/env bash
# Замер 9 (Семинар 14, issue #383): установка переносимого набора.
# Запускать так:  ./ustanovit.sh          — два движка, которые ставятся из pip
#                 ./ustanovit.sh --s-zonos — плюс ZONOS3-Mini (см. предупреждения ниже)
#
# Linux и WSL. Ничего не требует делать руками: ни «скачайте веса отсюда»,
# ни «положите файл туда». Всё, что скачивается, скачивается отсюда.
set -u
KATALOG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$KATALOG" || exit 1
S_ZONOS=0
[ "${1:-}" = "--s-zonos" ] && S_ZONOS=1

echo "================================================================"
echo " Замер 9: установка набора для прогона движков озвучки"
echo "================================================================"
echo
echo "ЧТО БУДЕТ СКАЧАНО И СКОЛЬКО ЭТО МЕСТА (говорю заранее, а не по ходу):"
echo "  * питоновское окружение .venv + torch (сборка CUDA 12.8, нужна    ~ 7–9 ГБ"
echo "    для видеокарт Blackwell/RTX 50xx — sm_120, без неё CUDA-ошибка)"
echo "  * веса Chatterbox Multilingual V3 (ставится из GitHub main, а не ~ 3,2 ГБ"
echo "    из PyPI: pip-версии 0.1.7 не хватает кейворда t3_model='v3' —"
echo "    без него грузится V2 под маской V3)"
echo "  * веса VoxCPM2                                     ~ 5,0 ГБ"
echo "  * russian-text-stresser (ударения для Chatterbox-RU; без него    ~ десятки МБ"
echo "    T3 не знает, куда ставить ударение, — звучит заметно роботичнее)"
echo "  * опорный отрывок живого голоса (общественное достояние) ~ 2,5 МБ"
if [ "$S_ZONOS" = "1" ]; then
echo "  * ZONOS3-Mini (исходники + веса)                   ~ 9–10 ГБ"
fi
echo "  ИТОГО примерно 15 ГБ (с ZONOS3 — около 25 ГБ)."
echo
echo "СОГЛАСИЕ НА ЛИЦЕНЗИЮ Hugging Face НЕ НУЖНО НИ ДЛЯ ОДНОЙ модели этого"
echo "набора: у Chatterbox, VoxCPM2 и ZONOS3-Mini поле gated = false"
echo "(проверено прямым чтением huggingface.co/api/models/<id>). Ни"
echo "huggingface-cli login, ни токен не потребуются. Если установка"
echo "всё-таки попросит токен — это изменение на стороне модели, а не"
echo "забытый шаг набора."
echo
sleep 2

# --- 1. питон и окружение ------------------------------------------------
PY=python3
if ! command -v $PY >/dev/null 2>&1; then
  echo "ОСТАНОВКА: не найден python3. Поставьте его (Ubuntu/WSL: sudo apt install python3 python3-venv)."
  exit 1
fi
VER=$($PY -c 'import sys;print(f"{sys.version_info[0]}.{sys.version_info[1]}")')
echo "питон: $VER"
case "$VER" in
  3.1[0-9]) : ;;
  *) echo "ВНИМАНИЕ: движки набора просят python >= 3.10, у вас $VER. Пробую всё равно." ;;
esac

if [ ! -d .venv ]; then
  echo "создаю окружение .venv ..."
  $PY -m venv .venv || { echo "ОСТАНОВКА: не удалось создать venv. Ubuntu/WSL: sudo apt install python3-venv"; exit 1; }
fi
# shellcheck disable=SC1091
. .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel >/dev/null 2>&1
echo "окружение готово: $(python -c 'import sys;print(sys.executable)')"

# --- 2. движки: каждый отдельным шагом, отказ одного не отменяет другого ---
SVODKA_USTANOVKI=""
postavit() {
  local paket="$1" imya="$2"
  echo
  echo "--- ставлю $imya ($paket) ---"
  if python -m pip install "$paket"; then
    echo "  $imya: поставлен"
    SVODKA_USTANOVKI="${SVODKA_USTANOVKI}  $imya: ПОСТАВЛЕН\n"
  else
    echo "  $imya: НЕ ПОСТАВИЛСЯ — прогон пойдёт без него, остальное не отменяется"
    SVODKA_USTANOVKI="${SVODKA_USTANOVKI}  $imya: НЕ ПОСТАВИЛСЯ\n"
  fi
}
postavit "git+https://github.com/resemble-ai/chatterbox.git" \
         "Chatterbox Multilingual V3 (GitHub main — t3_model='v3' доступен только там, не в pip 0.1.7)"
postavit "voxcpm==2.0.3" "VoxCPM2"

# --- 2b. torch под CUDA 12.8 (Blackwell/RTX 50xx, sm_120) -----------------
# pip-колёса chatterbox-tts/voxcpm тянут дефолтный torch (сборка cu124,
# ядра максимум до sm_90). На RTX 50xx это даёт не варнинг, а жёсткий сбой
# синтеза: "CUDA error: no kernel image is available for execution on the
# device". cu128-колесо обратно совместимо со старыми картами, апгрейд
# безопасен даже если видеокарта не Blackwell.
echo
echo "--- апгрейжу torch на сборку CUDA 12.8 (нужно для sm_120/RTX 50xx) ---"
if python -m pip install --upgrade torch torchaudio --index-url https://download.pytorch.org/whl/cu128; then
  SVODKA_USTANOVKI="${SVODKA_USTANOVKI}  torch cu128: ПОСТАВЛЕН\n"
else
  echo "  torch cu128: НЕ ПОСТАВИЛСЯ — на старых картах (до sm_90) синтез всё равно пойдёт на дефолтном torch"
  SVODKA_USTANOVKI="${SVODKA_USTANOVKI}  torch cu128: НЕ ПОСТАВИЛСЯ\n"
fi

# --- 2c. ударения для Chatterbox-RU (russian-text-stresser) ---------------
# Код chatterbox (tokenizer.py) сам пытается импортировать
# russian_text_stresser и молча едет дальше без ударений, если его нет —
# "russian_text_stresser not available - Russian stress labeling skipped".
# Без ударений T3 не знает, на какой слог ставить акцент: заметно
# роботичнее звучит именно русский текст. В pip пакета нет — только
# git+Vuizur/add-stress-to-epub, и он объявляет requires-python <3.12,
# хотя реально запускается и на 3.12 (чистая метадата, не баг рантайма).
echo
echo "--- ставлю ударения для русского Chatterbox (russian-text-stresser) ---"
if python -m pip install spacy \
  && python -m pip install beautifulsoup4 lxml pymorphy2 pymorphy2-dicts-ru \
       stressed-cyrillic-tools transliterate \
  && python -m pip install --no-deps --ignore-requires-python \
       "git+https://github.com/Vuizur/add-stress-to-epub"; then
  echo "  russian-text-stresser: поставлен"
  SVODKA_USTANOVKI="${SVODKA_USTANOVKI}  russian-text-stresser: ПОСТАВЛЕН\n"
else
  echo "  russian-text-stresser: НЕ ПОСТАВИЛСЯ — Chatterbox-RU пойдёт без ударений (звучит роботичнее)"
  SVODKA_USTANOVKI="${SVODKA_USTANOVKI}  russian-text-stresser: НЕ ПОСТАВИЛСЯ\n"
fi

# --- 3. измерители: ПОСЛЕ движков, последним словом (см. trebovaniya.txt) --
echo
echo "--- ставлю измерители (Praat/librosa — те же версии, что на стенде) ---"
python -m pip install "praat-parselmouth==0.4.7" "librosa==1.0.1" "soundfile==0.14.0" \
  || echo "  ВНИМАНИЕ: измерители не поставились — синтез пойдёт, числа считать будет нечем"

# --- 4. опорный отрывок живого голоса (общественное достояние) ------------
echo
echo "--- опорный отрывок настоящего человеческого голоса ---"
echo "Зачем он: это ЖИВОЙ ЭТАЛОН. Без него числа по гласным не читаются —"
echo "непонятно, 1,5% джиттера это много или мало. Плюс он нужен тем движкам,"
echo "которые без образца голоса не работают (в этом наборе таких нет)."
echo "Это LibriVox: проект сам объявляет все свои записи общественным достоянием."
mkdir -p opornyj_otryvok/raw
URL="https://www.archive.org/download/childhood_russian_librivox/Leo-Tolstoy-Detstvo-RUSSIAN-02-Maman_64kb.mp3"
OZHID_SHA="d13f9972c0a6ea36f61b2da395a7a19e0ed5fff3a2c0c69e359d25bfd15b348a"
if [ ! -f opornyj_otryvok/raw/detstvo_02_maman.mp3 ]; then
  curl -sL -m 300 -o opornyj_otryvok/raw/detstvo_02_maman.mp3 "$URL" \
    || echo "  не скачалось (сеть). Набор пойдёт без живого эталона."
fi
if [ -f opornyj_otryvok/raw/detstvo_02_maman.mp3 ]; then
  FAKT=$(sha256sum opornyj_otryvok/raw/detstvo_02_maman.mp3 | cut -d' ' -f1)
  if [ "$FAKT" = "$OZHID_SHA" ]; then
    echo "  скачан, sha256 совпал с записанным в паспорте"
  else
    echo "  ВНИМАНИЕ: sha256 НЕ совпал с паспортом (ожидался $OZHID_SHA)."
    echo "  Файл на источнике изменился — пользуйтесь им с оговоркой."
  fi
  if command -v ffmpeg >/dev/null 2>&1; then
    ffmpeg -hide_banner -v error -y -ss 16.0 -t 12.0 -i opornyj_otryvok/raw/detstvo_02_maman.mp3 \
      -ac 1 -ar 24000 -af "highpass=f=60,loudnorm=I=-20:TP=-3:LRA=11" \
      opornyj_otryvok/opornyj_ru_muzh_24k.wav 2>/dev/null
    ffmpeg -hide_banner -v error -y -ss 16.0 -t 12.0 -i opornyj_otryvok/raw/detstvo_02_maman.mp3 \
      -ac 1 -ar 48000 -af "highpass=f=60,loudnorm=I=-20:TP=-3:LRA=11" \
      opornyj_otryvok/opornyj_ru_muzh_48k.wav 2>/dev/null
    mkdir -p out/wav && cp -f opornyj_otryvok/opornyj_ru_muzh_48k.wav \
      out/wav/zhivoyetalon__00_etalon__p1.wav 2>/dev/null
    echo "  отрывок вырезан (16,0–28,0 с) и положен в таблицу отдельной строкой"
  else
    echo "  ffmpeg не найден — отрывок не вырезан. Поставьте ffmpeg"
    echo "  (Ubuntu/WSL: sudo apt install ffmpeg), если хотите живой эталон в таблице."
    echo "  На сам прогон движков это не влияет."
  fi
fi

# --- 5. ZONOS3-Mini: только по явному ключу -------------------------------
if [ "$S_ZONOS" = "1" ]; then
  echo
  echo "--- ZONOS3-Mini ---"
  echo "ЧЕСТНО ЗАРАНЕЕ: это единственный кандидат, где эмоция задаётся ЧИСЛОМ"
  echo "и привязывается К ОТДЕЛЬНОМУ СЛОВУ. И он же — самый рискованный:"
  echo "  * сколько видеопамяти просит, авторы НЕ НАЗЫВАЮТ (веса ~9 ГБ,"
  echo "    сервер проверялся на H100). Влезет ли в 16 ГБ — неизвестно."
  echo "  * нужен uv, набор инструментов CUDA 12.8 (CUDA_HOME), для ветки"
  echo "    ggml ещё и Rust."
  echo "  * первый запуск собирает ядра CUDA на лету — несколько минут."
  echo "  * работает не библиотекой, а СЕРВЕРОМ на 127.0.0.1:1919."
  echo "  * русского голоса среди 27 встроенных НЕТ — по-русски будет"
  echo "    говорить неродной голос."
  echo "  * русский текст он не нормализует: числа и проценты надо"
  echo "    разворачивать словами до вызова."
  if ! command -v uv >/dev/null 2>&1; then
    echo "  uv не найден — ставлю (официальный установщик astral.sh)"
    curl -LsSf https://astral.sh/uv/install.sh | sh || echo "  uv не поставился"
    export PATH="$HOME/.local/bin:$PATH"
  fi
  if [ ! -d ZONOS3-Mini ]; then
    git clone --recurse-submodules https://github.com/Zyphra/ZONOS3-Mini.git \
      || echo "  git clone не удался (в README проекта адрес написан по SSH и без -Mini; рабочий — этот)"
  fi
  if [ -d ZONOS3-Mini ]; then
    ( cd ZONOS3-Mini && uv sync --locked --all-packages ) \
      || echo "  uv sync не прошёл — ZONOS3 останется невключённым, остальной набор работает"
  fi
  echo "  ПОДНИМАТЬ СЕРВЕР ОТДЕЛЬНО, в другом окне:"
  echo "    cd $KATALOG/ZONOS3-Mini && servers/sgl/scripts/serve.sh"
  echo "  затем:  ./zapustit.sh --s-zonos"
fi

# --- 6. что получилось ----------------------------------------------------
echo
echo "================================================================"
echo " ИТОГ УСТАНОВКИ"
echo "================================================================"
printf "%b" "$SVODKA_USTANOVKI"
python - <<'PYCHECK'
try:
    import torch
    print(f"  torch: {torch.__version__}, CUDA доступна: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        p = torch.cuda.get_device_properties(0)
        print(f"  видеокарта: {p.name}, видеопамяти {round(p.total_memory/1024**3, 2)} ГБ")
    else:
        print("  ВИДЕОКАРТЫ НЕ ВИДНО. Движки без неё не пойдут. Проверьте драйвер NVIDIA")
        print("  и то, что torch собран под CUDA (torch.version.cuda:", getattr(torch.version, 'cuda', None), ")")
except Exception as e:
    print(f"  torch не импортировался: {type(e).__name__}: {e}")
try:
    import parselmouth, librosa
    print(f"  измерители: parselmouth {parselmouth.VERSION}, librosa {librosa.__version__}")
except Exception as e:
    print(f"  измерители не импортировались: {type(e).__name__}: {e}")
PYCHECK
echo
echo "ДАЛЬШЕ:  ./zapustit.sh"
echo "Весь прогон — примерно 20–40 минут на 16-гигабайтной карте, из них"
echo "большая часть уходит на первое скачивание весов."
