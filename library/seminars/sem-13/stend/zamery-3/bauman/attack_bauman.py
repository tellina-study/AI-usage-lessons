"""Атака на bauman_pixelated.png — тот же посимвольный MSE-перебор, что
`../attack_pixelation.py`, адаптированный под шрифт/позицию/бокс этого документа.

Предпосылка (та же, что в основном замере, и та же, что у Depix/Unredacter):
атакующий знает шаблон документа (шрифт, кегль, позицию поля, занятую подложку,
размер блока пикселизации BLOCK_SIZE=8) — но НЕ знает сам номер. Для каждой позиции
номера рендерим кандидата 0-9 на чистом бланке (без номера — `draw_busy_background`
из `generate_bauman.py`, тот же код, что строил материал, не отдельная копия),
пикселизуем ТЕМ ЖЕ box-фильтром (`pix_lib.pixelate_region` — тот же модуль, что
использовал `pixelate_bauman.py`), сравниваем MSE блоков, назначенных этой позиции,
с реальными блоками результата пикселизации. Минимум MSE — предсказанная цифра.

Запуск: python3 attack_bauman.py  → attack_results.json
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)
sys.path.insert(0, HERE)

from pix_lib import pixelate_region  # noqa: E402

from generate_bauman import draw_busy_background  # noqa: E402
from layout_bauman import (  # noqa: E402
    BG_BASE, BLOCK_SIZE, MONO_FONT_PATH, NUMBER, NUMBER_COLOR, NUMBER_FONT_SIZE,
    NUMBER_POS, char_advance, pixelation_box,
)

DIGITS = "0123456789"


def block_cols(x0, x1, block_size):
    return list(range(x0, x1, block_size))


def assign_block_to_char(block_center_x, number_x0, advance, n_chars):
    idx = int((block_center_x - number_x0) // advance)
    return max(0, min(n_chars - 1, idx))


def build_blank(size):
    im = Image.new("RGB", size, BG_BASE)
    draw_busy_background(im)
    return im


def attack(pos, font_size, box, target_path, color):
    target = Image.open(target_path).convert("RGB")
    font = ImageFont.truetype(MONO_FONT_PATH, font_size)
    advance = char_advance(font)
    number_x0 = pos[0]
    n = len(NUMBER)

    x0, y0, x1, y1 = box
    cols = block_cols(x0, x1, BLOCK_SIZE)
    rows = block_cols(y0, y1, BLOCK_SIZE)

    target_blocks = {}
    for bx in cols:
        for by in rows:
            target_blocks[(bx, by)] = target.crop((bx, by, bx + BLOCK_SIZE, by + BLOCK_SIZE))

    block_owner = {}
    for bx in cols:
        for by in rows:
            cx = bx + BLOCK_SIZE / 2
            block_owner[(bx, by)] = assign_block_to_char(cx, number_x0, advance, n)

    predicted = []
    details = []
    for i in range(n):
        my_blocks = [k for k, owner in block_owner.items() if owner == i]
        best_digit, best_mse = None, None
        cand_mse = {}
        for d in DIGITS:
            canvas = build_blank(target.size)
            draw = ImageDraw.Draw(canvas)
            cx = number_x0 + i * advance
            draw.text((cx, pos[1]), d, font=font, fill=color)
            pix_cand = pixelate_region(canvas, box, BLOCK_SIZE)
            total, cnt = 0.0, 0
            for (bx, by) in my_blocks:
                a = pix_cand.crop((bx, by, bx + BLOCK_SIZE, by + BLOCK_SIZE))
                b = target_blocks[(bx, by)]
                pa, pb = list(a.getdata()), list(b.getdata())
                for (r1, g1, b1), (r2, g2, b2) in zip(pa, pb):
                    total += (r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2
                    cnt += 1
            m = total / max(1, cnt * 3)
            cand_mse[d] = m
            if best_mse is None or m < best_mse:
                best_mse, best_digit = m, d
        predicted.append(best_digit)
        details.append({"pos": i, "n_blocks": len(my_blocks), "predicted": best_digit,
                         "mse_by_digit": cand_mse, "true": NUMBER[i]})

    predicted_str = "".join(predicted)
    correct = sum(1 for a, b in zip(predicted_str, NUMBER) if a == b)
    return {
        "kind": "bauman_hard_style", "true_number": NUMBER, "predicted_number": predicted_str,
        "correct_digits": correct, "total_digits": n,
        "accuracy": correct / n, "details": details,
    }


if __name__ == "__main__":
    target_im = Image.open(os.path.join(HERE, "bauman_pixelated.png"))
    box = pixelation_box(target_im.size)

    print("=== Доп.демонстрация bauman (трудный стиль) ===")
    res = attack(NUMBER_POS, NUMBER_FONT_SIZE, box,
                 os.path.join(HERE, "bauman_pixelated.png"), NUMBER_COLOR)
    print(f"истина:        {res['true_number']}")
    print(f"восстановлено: {res['predicted_number']}")
    print(f"верно: {res['correct_digits']}/{res['total_digits']} "
          f"({res['accuracy']*100:.1f}%)")

    with open(os.path.join(HERE, "attack_results.json"), "w") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("\nПодробности сохранены в attack_results.json")
