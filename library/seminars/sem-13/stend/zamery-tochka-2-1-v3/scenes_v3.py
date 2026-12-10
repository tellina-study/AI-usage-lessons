"""Семинар 13, Блок 2, такт 2.1, ВЕРСИЯ 3 — гибрид: эталонный кадр через
`input_references` (как в версии 2) ПЛЮС три hex-кода палитры словами в тексте промта
(как в версии 1).

Материал НЕ переопределяется: палитра, 12 сюжетов, тройка моделей и эталонный кадр берутся
из `../zamery-tochka-2-1/scenes.py` импортом, а не копией — чтобы гибрид мерился на том же
материале, что версии 1 и 2, и расхождение было физически невозможно.

Промт версии 3 собирается как МИНИМАЛЬНАЯ ПРАВКА `build_v2_prompt`: берётся его вывод слово
в слово и в него вставляется один фрагмент про hex, причём сама строка с hex-кодами
ИЗВЛЕКАЕТСЯ ИЗ ВЫВОДА `build_v1_prompt` (а не перепечатывается руками) — дословность
гарантирована кодом, а не обещанием. Единственные слова, написанные этой сессией, —
короткая строка-врезка перед hex-строкой (названа в README дословно).
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "zamery-tochka-2-1"
sys.path.insert(0, str(BASE))
import scenes  # noqa: E402  — материал версий 1/2, не копия

MODELS = scenes.MODELS
PALETTE = scenes.PALETTE
SUJETS = scenes.SUJETS

# Три сюжета из тестовой шестёрки версий 1/2 — один «лёгкий» (python) и два «трудных»
# (ohrana-truda, kulinariya). Выбраны не этой сессией: заданы постановкой задачи.
# Сравнение с версиями 1/2 ведётся ТОЛЬКО по этим трём сюжетам (9 карточек против 9),
# а не против их полных 18 — см. README § «Честность сравнения».
V3_IDS = ["python", "ohrana-truda", "kulinariya"]
assert all(i in scenes.TEST_IDS for i in V3_IDS), "сюжеты обязаны быть из шестёрки v1/v2"

# Эталонный кадр — тот же файл, что в версии 2 (md5 сверен в README), не перегенерируется.
REFERENCE_PNG = Path(__file__).parent / "final" / "reference.png"

# Якорь вставки: абзац build_v2_prompt, после которого встаёт фрагмент про hex.
_ANCHOR = "\n\nЕдинственное, что должно поменяться"

# Единственные слова этой сессии в промте версии 3.
_LEAD_IN = "Палитра задана числами, а не на глаз по эталону:"


def _palette_line(sujet_name):
    """Строка с тремя hex-кодами — ДОСЛОВНО из build_v1_prompt, извлечением, не копией."""
    for line in scenes.build_v1_prompt(sujet_name).split("\n"):
        if line.startswith("- Палитра строго из трёх цветов"):
            return line
    raise RuntimeError("строка про палитру не найдена в build_v1_prompt — молча не угадываем")


def build_v3_prompt(sujet_name):
    """Версия 2 слово в слово + один вставленный фрагмент про hex."""
    v2 = scenes.build_v2_prompt(sujet_name)
    if _ANCHOR not in v2:
        raise RuntimeError("якорь вставки не найден в build_v2_prompt — молча не угадываем")
    fragment = f"\n\n{_LEAD_IN}\n{_palette_line(sujet_name)}"
    head, _, tail = v2.partition(_ANCHOR)
    out = head + fragment + _ANCHOR + tail
    # Сторож дословности: убрав вставленный фрагмент, обязаны получить ровно версию 2.
    assert out.replace(fragment, "", 1) == v2, "правка не минимальна — версия 2 изменена"
    return out


if __name__ == "__main__":
    for sid in V3_IDS:
        print(f"───── {sid} ─────")
        print(build_v3_prompt(SUJETS[sid]))
        print()
