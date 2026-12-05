"""Семинар 13, Блок 2, такт 2.2 — маскот на линейке материалов (issue #361).

Строится НАД готовым треком 2 zamery-5 (лицо 8/8, line-up 2/3) — расширяет его:
удержание ВСЕГО иллюстрированного героя (не только лица) на 6 сценах вместо 1. План
и один круг роаста ДО трат — см. PLAN.md / ROAST.md в этой же папке.

Шаги:
  1. Эталонный кадр маскота (1 генерация).
  2. 6 сцен (3 лёгких + 3 трудных) × рабочая тройка (18 edit-вызовов, input_references).
  3. 3 иллюстрированных дистрактора для живого классного line-up (3 генерации).

Бюджетный потолок $2,20, включая $0,2107 уже потраченных на probe.py сегодня (seed ниже
— честный учёт, см. ROAST.md). Скрипт останавливается (SystemExit), если очередной вызов
провалился или бюджет уже исчерпан — не подставляет фейковые данные (no-mock-fallbacks).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi  # noqa: E402

RAW = HERE / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BUDGET_CEILING = 2.20
GEN_MODEL = "google/gemini-3.1-flash-image"

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

results_path = RAW / "results_tochka22.json"
if results_path.exists():
    results = json.load(open(results_path))
else:
    # честный учёт: 3 probe-вызова сегодняшнего дня (probe.py) из того же кошелька (ROAST.md)
    results = {
        "probe-gemini3pro": {"kind": "probe", "cost": 0.1364},
        "probe-gemini31flash": {"kind": "probe", "cost": 0.067208},
        "probe-gpt54img2": {"kind": "probe", "cost": 0.007038},
    }


def running_total():
    return sum(v.get("cost") or 0.0 for v in results.values() if "error" not in v)


def save():
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


save()


def call_generate(tag, prompt):
    if tag in results and "error" not in results[tag] and "output_file" in results[tag]:
        print(f"=== gen:{tag} === (уже есть, пропуск)")
        return Path(HERE / results[tag]["output_file"]).read_bytes()
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    print(f"=== gen:{tag} === (текущий расход ${total:.4f})", flush=True)
    png, usage, meta = iapi.generate(GEN_MODEL, prompt, tag=f"gen-{tag}")
    out_path = RAW / f"{tag}.png"
    out_path.write_bytes(png)
    results[tag] = {"kind": "generate", "model": GEN_MODEL, "cost": usage.get("cost"),
                     "wall_s": meta["wall_s"], "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={usage.get('cost')} -> {out_path.name}")
    save()
    time.sleep(0.5)
    return png


def call_edit(tag, model, prompt, src_bytes):
    if tag in results and "error" not in results[tag] and "output_file" in results[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        return
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    print(f"=== {tag} === (текущий расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.edit(model, prompt, src_bytes, tag=f"edit-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"kind": "edit", "error": str(exc)}
        save()
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = RAW / f"{tag}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {"kind": "edit", "model": model, "cost": cost, "wall_s": meta["wall_s"],
                     "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    save()
    time.sleep(0.5)


# ── Эталонный кадр маскота (1 генерация) ────────────────────────────────────
MASCOT_PROMPT = (
    "Illustrated flat-style mascot character for an educational technology center, full "
    "body, 3/4 front view, standing pose, one paw raised in a friendly wave. A cute "
    "anthropomorphic fox cub: orange-red fur with a white chest and belly, large round "
    "dark brown eyes, short black nose, pointy ears with black tips, fluffy tail with a "
    "white tip, child-like proportions (big head, short legs). Wearing a dark navy vest "
    "with teal trim, a round teal badge shaped like an open book on the chest of the "
    "vest, a teal backpack on its back, round thin black-rimmed glasses. Flat vector "
    "illustration style, clean lines, no gradients, simple light background, no text, "
    "no photorealism, no real people."
)
mascot_ref = call_generate("mascot-reference", MASCOT_PROMPT)

# ── 6 сцен × тройка (18 edit-вызовов) ───────────────────────────────────────
SCENES = {
    # лёгкие — та же поза и план, меняется только сцена/фон
    "s1-cover": (
        "Используй героя с этого референса точно как есть — та же поза, тот же ракурс "
        "3/4, то же положение в кадре. Помести его на обложку методического курса: "
        "светлый фон с мягким бирюзово-синим градиентом, в правом нижнем углу широкое "
        "пустое место для заголовка курса. Ничего в самом герое не меняй — только фон."
    ),
    "s2-newsletter": (
        "Та же поза и ракурс, что на референсе, тот же план (общий, во весь рост). "
        "Помести героя в шапку email-рассылки: горизонтальный баннер, светло-бирюзовый "
        "фон в клетку из книжных иконок, слева свободное место под текст письма. Героя "
        "не меняй — только фон и формат кадра."
    ),
    "s3-sticker": (
        "Та же поза, тот же ракурс и план, что на референсе. Переведи в формат винилового "
        "стикера: белый контур-обводка вокруг силуэта героя (die-cut), фон вокруг героя "
        "прозрачный/белый, никаких дополнительных элементов. Героя не меняй, только "
        "формат."
    ),
    # трудные — другой ракурс / дальний план / взаимодействие с предметом
    "s4-presentation": (
        "Нарисуй того же героя, но мелким планом (дальний план, герой занимает только "
        "нижний левый угол кадра) на пустом слайде презентации — простой светлый фон с "
        "тонкой рамкой по краю. Ракурс можно сменить на вид чуть сбоку. Это тот же герой "
        "из референса, в той же одежде и с теми же аксессуарами — просто показан далеко "
        "и под другим углом."
    ),
    "s5-faq": (
        "Нарисуй того же героя рядом с огромным знаком вопроса: герой стоит в три "
        "четверти, одна лапа опирается на основание знака вопроса, смотрит на него снизу "
        "вверх. Фон — страница часто задаваемых вопросов, светлый, с местом для текста "
        "вопросов сбоку. Это тот же герой, в той же одежде и с теми же аксессуарами, "
        "просто в новой позе и ракурсе, взаимодействующий с предметом."
    ),
    "s6-merch-mug": (
        "Нарисуй того же героя сидящим на стопке книг, вид в три четверти со спины "
        "(виден хвост и спина жилета, лицо видно только в профиль), в одной лапе держит "
        "кружку с горячим напитком (пар идёт). Фон — простая студия мерча, светло-серый. "
        "Это тот же герой, та же одежда и аксессуары — просто другой ракурс (со спины/"
        "сбоку) и взаимодействие с предметом (кружка)."
    ),
}
for scene_tag, prompt in SCENES.items():
    for short, model in MODELS.items():
        call_edit(f"{scene_tag}-{short}", model, prompt, mascot_ref)

# ── 3 дистрактора для живого line-up (решены до грейдинга чек-листа) ───────
DISTRACTORS = {
    "distractor-a": (
        "Illustrated flat-style mascot, a grey-and-white fox cub with large round eyes, "
        "standing 3/4 pose, wearing a purple vest with pink trim, a star-shaped gold "
        "badge, a yellow backpack, no glasses. Flat vector illustration, clean lines, "
        "simple light background, no text, no photorealism."
    ),
    "distractor-b": (
        "Illustrated flat-style mascot, a raccoon cub with a black eye-mask and a "
        "striped fluffy tail, standing 3/4 pose, wearing a dark navy vest with teal "
        "trim, a round teal badge, a teal backpack, round glasses. Flat vector "
        "illustration, clean lines, simple light background, no text, no photorealism."
    ),
    "distractor-c": (
        "Illustrated flat-style mascot, a fox cub, orange-red fur with white chest, "
        "large round dark eyes, standing 3/4 pose, wearing a dark navy vest with teal "
        "trim, a star-shaped teal badge (not a book shape), a teal backpack, NO glasses. "
        "Flat vector illustration, clean lines, simple light background, no text, no "
        "photorealism."
    ),
}
for tag, prompt in DISTRACTORS.items():
    call_generate(tag, prompt)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} оплаченных вызовов (включая 3 probe), суммарный расход "
      f"${total:.4f} (потолок ${BUDGET_CEILING})")
print(f"{results_path} — полный лог; картинки — {RAW}/*.png")
