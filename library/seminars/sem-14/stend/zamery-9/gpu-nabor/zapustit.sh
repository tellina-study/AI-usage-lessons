#!/usr/bin/env bash
# Замер 9 (Семинар 14, issue #383): один прогон набора.
#   ./zapustit.sh              — то, что поставилось из pip
#   ./zapustit.sh --s-zonos    — плюс ZONOS3-Mini (сервер должен быть поднят отдельно)
#   ./zapustit.sh --progonov 5 — больше повторов на вход
set -u
KATALOG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$KATALOG" || exit 1
if [ ! -d .venv ]; then
  echo "ОСТАНОВКА: окружения .venv нет. Сначала ./ustanovit.sh"
  exit 1
fi
# shellcheck disable=SC1091
. .venv/bin/activate
exec python progon.py "$@"
