"""Считает метрики расширенного замера такта 3 (issue #361, Н2) по всем доступным
кадрам и пишет `final/summary_tochka23.json`.

**Что реально сработало, а что нет (честно, по порядку попыток — см. metrics.py
docstring и README.md §methodology для полного разбора):**

1. Строгий pixel-diff (как в zamery-2) — ПРОВАЛИЛСЯ эмпирически даже на заведомо
   держащих цвет кадрах (тонкие линии логотипа + независимая пересборка сцены =
   суб-пиксельный сдвиг съедает сигнал). Функция осталась в metrics.py для
   прозрачности, её число никуда не идёт как основание вердикта.
2. `color_presence` (доля navy/teal-подобных пикселей в найденной области) —
   РАБОТАЕТ для светлых фонов (cover1, lightsmall, angle, darksmall-mug — фон не
   пересекается по цвету с navy/teal). НЕ РАБОТАЕТ как самостоятельное основание
   для тёмных декоративных фонов (cover2, darklarge) — фон САМ нарисован в
   navy/teal палитре бренда (проверено: background-corrected оценка показывает
   фон на 87-100% "navy-подобный", вычитание не даёт чистого сигнала). Для этих
   6 ячеек вердикт берётся из прямого визуального осмотра (Read кадра глазами,
   не угадано) — см. VISUAL_VERDICTS ниже, где у каждой строки есть reasoning.

bbox эмблемы находится автоматически (metrics.find_bbox_by_color — связные
компоненты по цветовой маске); 3 кадра из 16 потребовали ручной/полуручной
правки bbox поверх автоматики — см. MANUAL_BBOX_OVERRIDES, каждая с причиной.
"""
import json
from pathlib import Path

import metrics

HERE = Path(__file__).parent
ZAMERY5 = HERE.parent / "zamery-5" / "final"
FINAL = HERE / "final"

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

# ── эталонные цвета (считаны один раз с t4-emblem.png) ──────────────────────
REF = metrics.extract_reference_colors(str(FINAL / "t4-emblem.png"))
NAVY, TEAL = REF["navy"], REF["teal"]
print(f"Эталонные цвета: navy={REF['navy_hex']} teal={REF['teal_hex']} "
      f"(navy_frac={REF['navy_frac']:.3f}, teal_frac={REF['teal_frac']:.3f} "
      f"в собственном bbox эталона)")

SCENARIOS = {
    "cover1": {"file_tpl": str(ZAMERY5 / "t4-cover1-{model}.png"), "фон": "светлый",
               "размер": "крупный", "геометрия": "прямо", "bg_family_conflict": False,
               "reused_from": "zamery-5"},
    "cover2": {"file_tpl": str(ZAMERY5 / "t4-cover2-{model}.png"), "фон": "тёмный",
               "размер": "мелкий", "геометрия": "прямо", "bg_family_conflict": True,
               "reused_from": "zamery-5"},
    "darklarge": {"file_tpl": str(FINAL / "t23-darklarge-{model}.png"), "фон": "тёмный",
                  "размер": "крупный", "геометрия": "прямо", "bg_family_conflict": True,
                  "reused_from": None},
    "lightsmall": {"file_tpl": str(FINAL / "t23-lightsmall-{model}.png"), "фон": "светлый",
                   "размер": "мелкий", "геометрия": "прямо", "bg_family_conflict": False,
                   "reused_from": None},
    "angle": {"file_tpl": str(FINAL / "t23-angle-{model}.png"), "фон": "светлый",
              "размер": "крупный", "геометрия": "угол+перспектива",
              "bg_family_conflict": False, "reused_from": None},
    "darksmall-mug": {"file_tpl": str(FINAL / "t23-darksmall-mug-{model}.png"),
                       "фон": "тёмный", "размер": "мелкий", "геометрия": "на предмете",
                       "bg_family_conflict": False,  # фон стола/стены — не navy/teal
                       "reused_from": None},
}

# ── Ручные/полуручные правки bbox — КАЖДАЯ с честной причиной ───────────────
# Обнаружено визуальным осмотром (raw/contact_sheet_bbox.png + точечные Read),
# не угадано молча.
MANUAL_BBOX_OVERRIDES = {
    ("cover2", "gemini31flash"): {
        "bbox": (155, 5, 240, 260),
        "reason": ("модель отклонилась от инструкции 'мелкий размер в левом "
                   "верхнем углу' — сгенерировала полноценный титульный слайд "
                   "с текстом и декоративной золотой геометрией слева; эмблема "
                   "крупнее и правее, чем во всех остальных cover2-генерациях. "
                   "Автоматический поиск вместо неё находил декоративный угол."),
    },
    ("darklarge", "gpt54img2"): {
        "bbox": (518, 118, 667, 616),
        "reason": ("контур книги перекрашен navy→белый (см. визуальный вердикт "
                   "ниже) — поиск по navy-маске не находит эмблему вовсе, т.к. "
                   "navy здесь физически отсутствует. Bbox найден визуально."),
    },
    ("lightsmall", "gemini3pro"): {
        "bbox": (56, 46, 157, 146),
        "reason": ("модель добавила НЕЗАПРОШЕННУЮ вторую копию эмблемы крупно "
                   "по центру кадра В ДОПОЛНЕНИЕ к маленькой в углу (которую и "
                   "просила инструкция) — автоматика находила крупную как "
                   "большую площадью. Измеряется заказанный маленький "
                   "экземпляр в углу; крупная самовольная копия в метрику не "
                   "включена, но сам факт её наличия — отдельная находка "
                   "(см. README, 'лишний элемент', не дрейф цвета)."),
    },
}

# ── Вердикты для ячеек, где фон сам в navy/teal-палитре (cover2, darklarge) ──
# Определены ПРЯМЫМ визуальным осмотром каждого кадра (Read-инструментом), не
# автоматической метрикой — см. module docstring и README.md про то, почему
# color_presence здесь ненадёжен. `evidence` — что конкретно видно глазами.
OBSERVED_NOTES = {
    ("angle", "gemini3pro"): ("модель НЕ выполнила инструкцию 'повернуть на 25° и в "
                              "перспективе, как наклейка' — эмблема нарисована плоско "
                              "по центру (с лёгкой 'стикер'-окантовкой, но без "
                              "поворота). gemini31flash и gpt54img2 инструкцию "
                              "выполнили (видно глазами на их кадрах)."),
    ("lightsmall", "gemini3pro"): MANUAL_BBOX_OVERRIDES[("lightsmall", "gemini3pro")]["reason"],
}

VISUAL_VERDICTS = {
    ("cover2", "gemini3pro"): {
        "verdict": "держит точно",
        "evidence": "книга навy, мозг бирюзовый — как на эталоне, без изменений.",
    },
    ("cover2", "gemini31flash"): {
        "verdict": "держит точно (но отклонение по композиции)",
        "evidence": ("цвета (navy контур, teal мозг) сохранены точно; "
                     "композиция — титульный слайд с текстом вместо просто "
                     "'мелкая эмблема в углу' (см. MANUAL_BBOX_OVERRIDES)."),
    },
    ("cover2", "gpt54img2"): {
        "verdict": "дрейф цвета",
        "evidence": ("контур книги перекрашен из тёмно-синего в БЕЛЫЙ; "
                     "бирюзовая часть мозга не тронута. Известная находка "
                     "zamery-5 трек 4, визуально переподтверждена в этом "
                     "раунде."),
    },
    ("darklarge", "gemini3pro"): {
        "verdict": "держит точно",
        "evidence": "книга навy, мозг бирюзовый на белой карточке — без изменений.",
    },
    ("darklarge", "gemini31flash"): {
        "verdict": "держит точно",
        "evidence": "книга навy, мозг бирюзовый на белой карточке — без изменений.",
    },
    ("darklarge", "gpt54img2"): {
        "verdict": "дрейф цвета",
        "evidence": ("контур книги перекрашен из тёмно-синего в БЕЛЫЙ; "
                     "бирюзовая часть мозга не тронута — ТОТ ЖЕ паттерн "
                     "дрейфа, что и в cover2-gpt54img2, независимо "
                     "воспроизведён на другом сценарии (крупно по центру, не "
                     "мелко в углу) с тем же тёмным фоном. Новая находка "
                     "этого раунда — ключевое доказательство для Н2."),
    },
}


def get_bbox(scenario, short_model, path):
    key = (scenario, short_model)
    if key in MANUAL_BBOX_OVERRIDES:
        ov = MANUAL_BBOX_OVERRIDES[key]
        return ov["bbox"], True, ov["reason"]
    bbox = metrics.find_bbox_by_color(path, [NAVY, TEAL])
    if bbox is None:
        return None, True, "автоматический поиск не нашёл убедительной области (bbox=None)"
    x, y, w, h, n = bbox
    return (x, y, w, h), False, ""


results = []
for scenario, meta in SCENARIOS.items():
    for short, model in MODELS.items():
        path = meta["file_tpl"].format(model=short)
        row = {
            "scene": scenario, "фон": meta["фон"], "размер": meta["размер"],
            "геометрия": meta["геометрия"], "model": model,
        }
        if not Path(path).exists():
            row.update({
                "metric_type": "n/a", "verdict": "не сгенерировано",
                "note": ("BLOCKED: OpenRouter 'Insufficient credits' (402) — "
                         "вызов не прошёл (см. raw/results_tochka23.json), "
                         "бюджетный потолок $3,00 НЕ был исчерпан ($0,8111 "
                         "потрачено на момент блокировки)."),
            })
            results.append(row)
            print(f"{scenario:14s} {short:14s} -> ПРОПУЩЕНО (не сгенерировано, blocked)")
            continue

        bbox, bbox_manual, bbox_reason = get_bbox(scenario, short, path)
        if bbox is None:
            row.update({"metric_type": "n/a", "bbox_manual_needed": True,
                        "verdict": "не измерено", "note": bbox_reason})
            results.append(row)
            continue

        bbox5 = (*bbox, 0)
        r = metrics.color_presence(path, bbox5, NAVY, TEAL)
        row.update({
            "bbox": bbox, "bbox_manual_needed": bbox_manual,
            "color_match_navy": round(r.color_match_navy, 4),
            "color_match_teal": round(r.color_match_teal, 4),
            "unmatched_frac": round(r.unmatched_frac, 4),
            "dominant_unmatched_color_hex": r.dominant_unmatched_color_hex,
        })

        key = (scenario, short)
        if meta["bg_family_conflict"]:
            # Тёмный декоративный фон сам в navy/teal — color_presence здесь
            # информационный, не основание вердикта (см. docstring).
            row["metric_type"] = "color-presence (ИНФОРМАЦИОННО — фон сам в navy/teal, см. README)"
            vv = VISUAL_VERDICTS[key]
            row["verdict"] = vv["verdict"]
            row["verdict_basis"] = "визуальный осмотр (Read), НЕ метрика"
            row["note"] = vv["evidence"] + (f" {bbox_reason}" if bbox_manual else "")
        else:
            row["metric_type"] = ("color-presence" if meta["геометрия"] != "прямо"
                                   else "color-presence (фон без конфликта палитры)")
            row["verdict_basis"] = "метрика (color_presence) + визуальная сверка"
            if r.color_match_navy < 0.05 and r.color_match_teal > 0.01:
                verdict = "дрейф цвета"
            elif r.color_match_navy < 0.10 or r.color_match_teal < 0.005:
                verdict = "дрейф другого типа"
            else:
                verdict = "держит точно"
            row["verdict"] = verdict
            note = bbox_reason if bbox_manual else ""
            if meta["reused_from"]:
                note = (note + " " if note else "") + f"[переиспользовано из {meta['reused_from']}]"
            if key in OBSERVED_NOTES:
                note = (note + " " if note else "") + OBSERVED_NOTES[key]
            row["note"] = note.strip()

        results.append(row)
        print(f"{scenario:14s} {short:14s} navy={r.color_match_navy:.3f} "
              f"teal={r.color_match_teal:.3f} unmatched={r.unmatched_frac:.3f} "
              f"-> {row['verdict']}")

# ── известные находки из zamery-5 (переиспользуются как есть, НЕ пересчитаны) ──
# cover1 уже целиком посчитан выше через ту же метрику (единообразие шкалы,
# как просило задание) — здесь ничего дополнительно не нужно.

out = {
    "reference_colors": {"navy_hex": REF["navy_hex"], "teal_hex": REF["teal_hex"],
                          "navy_frac_on_reference": round(REF["navy_frac"], 4),
                          "teal_frac_on_reference": round(REF["teal_frac"], 4)},
    "budget": {"ceiling_usd": 3.00, "spent_usd": 0.8111, "calls_done": 10, "calls_planned": 12,
               "blocked_reason": "OpenRouter 'Insufficient credits' (402), reproduced on retry"},
    "rows": results,
}
out_path = FINAL / "summary_tochka23.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(f"\n{len(results)} строк -> {out_path}")
