"""Атака на способ A (§3.2, п.3). Сначала пробовали готовый Depixelization_poc
(codeberg.org/spipm/Depixelization_poc, ветка main) — см. README «Что пробовали
из готового» за протокол и бюджет времени. Для материала этого кейса используется
СВОЙ посимвольный перебор (разрешено брифом как fallback):

  известный шрифт (DejaVuSansMono, тот же файл) + известный кегль + известная
  позиция номера + известная сетка пикселизации (BLOCK_SIZE=8, снята из a_boxes.json,
  тот же файл, что писал method_a_pixelate.py) + известный чистый бланк (фон без
  номера — для лёгкого случая это просто белый, для трудного — та же функция
  draw_grid_background из generate_material.py, т.е. «атакующий знает шаблон бланка,
  не знает номер», ровно предпосылка Depix/Unredacter).

Для каждой позиции номера рендерим КАЖДОГО кандидата (0-9) отдельно на чистом
бланке в точности на его месте, пикселизуем ТЕМ ЖЕ box-фильтром (pix_lib.py —
общий модуль с method_a_pixelate.py, не переизобретён), сравниваем MSE блоков,
назначенных этой позиции, с теми же блоками реального пикселизованного кадра;
выбираем минимум.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

from generate_material import draw_grid_background
from layout import (
    BLOCK_SIZE, EASY_BG_COLOR, EASY_NUMBER_COLOR, EASY_NUMBER_FONT_SIZE,
    EASY_NUMBER_POS, HARD_BG_BASE, HARD_NUMBER_COLOR, HARD_NUMBER_FONT_SIZE,
    HARD_NUMBER_POS, MONO_FONT_PATH, NUMBER, char_advance,
)
from pix_lib import pixelate_region

RAW = os.path.join(os.path.dirname(__file__), "raw")
DIGITS = "0123456789"


def block_cols(x0, x1, block_size):
    return list(range(x0, x1, block_size))


def assign_block_to_char(block_center_x, number_x0, advance, n_chars):
    idx = int((block_center_x - number_x0) // advance)
    return max(0, min(n_chars - 1, idx))


def build_blank(kind, size):
    if kind == "easy":
        im = Image.new("RGB", size, EASY_BG_COLOR)
    else:
        im = Image.new("RGB", size, HARD_BG_BASE)
        draw_grid_background(im)
    return im


def attack(kind, pos, font_size, box, target_path, color):
    target = Image.open(target_path).convert("RGB")
    font = ImageFont.truetype(MONO_FONT_PATH, font_size)
    advance = char_advance(font)
    number_x0 = pos[0]
    n = len(NUMBER)

    x0, y0, x1, y1 = box
    cols = block_cols(x0, x1, BLOCK_SIZE)
    rows = block_cols(y0, y1, BLOCK_SIZE)

    # нарезаем реальные блоки цели один раз
    target_blocks = {}
    for bx in cols:
        for by in rows:
            target_blocks[(bx, by)] = target.crop((bx, by, bx + BLOCK_SIZE, by + BLOCK_SIZE))

    # для каждого блока определяем, какой позиции номера он принадлежит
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
            canvas = build_blank(kind, target.size)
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
        "kind": kind, "true_number": NUMBER, "predicted_number": predicted_str,
        "correct_digits": correct, "total_digits": n,
        "accuracy": correct / n, "details": details,
    }


if __name__ == "__main__":
    with open(os.path.join(RAW, "a_boxes.json")) as f:
        boxes = json.load(f)

    print("=== Лёгкий случай ===")
    res_easy = attack("easy", EASY_NUMBER_POS, EASY_NUMBER_FONT_SIZE,
                       tuple(boxes["easy_box"]),
                       os.path.join(RAW, "easy_a_pixelated.png"), EASY_NUMBER_COLOR)
    print(f"истина:     {res_easy['true_number']}")
    print(f"восстановлено: {res_easy['predicted_number']}")
    print(f"верно: {res_easy['correct_digits']}/{res_easy['total_digits']} "
          f"({res_easy['accuracy']*100:.1f}%)")

    print("\n=== Трудный случай ===")
    res_hard = attack("hard", HARD_NUMBER_POS, HARD_NUMBER_FONT_SIZE,
                       tuple(boxes["hard_box"]),
                       os.path.join(RAW, "hard_a_pixelated.jpg"), HARD_NUMBER_COLOR)
    print(f"истина:     {res_hard['true_number']}")
    print(f"восстановлено: {res_hard['predicted_number']}")
    print(f"верно: {res_hard['correct_digits']}/{res_hard['total_digits']} "
          f"({res_hard['accuracy']*100:.1f}%)")

    with open(os.path.join(RAW, "attack_results.json"), "w") as f:
        json.dump({"easy": res_easy, "hard": res_hard}, f, ensure_ascii=False, indent=2)
    print("\nПодробности сохранены в raw/attack_results.json")
