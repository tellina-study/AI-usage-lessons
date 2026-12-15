#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Переносимый набор Замера 9 (Семинар 14, issue #383) — ГЛАВНЫЙ скрипт.

Что делает за один запуск:
  1. печатает, что это за видеокарта и сколько на ней памяти;
  2. по каждому движку печатает, сколько памяти он просит и откуда это число;
  3. те, что не влезают или не установились, ПРОПУСКАЕТ с внятным сообщением,
     а не роняет прогон;
  4. синтезирует один и тот же русский текст (frazy.json) каждым движком, в
     нескольких вариантах эмоции и в нескольких прогонах на вариант;
  5. считает те же метрики, что стенд (metriki.py), и пишет out/izmereniya.json
     + out/svodka.json;
  6. складывает по одному короткому файлу на кандидата в
     out/poslushat/ — чтобы сравнить ушами.

НИ ОДИН сбой движка не прекращает прогон целиком: он записывается в
out/progon_otchyot.json со своей причиной. Это сделано намеренно — набор
запускается на чужой видеокарте, и набор, который падает на третьем шаге,
хуже набора из двух движков, который дошёл до чисел.
"""
import argparse
import json
import os
import shutil
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import obshchee  # noqa: E402
import metriki  # noqa: E402

OTCHYOT = os.path.join(HERE, "out", "progon_otchyot.json")
POSLUSHAT = os.path.join(HERE, "out", "poslushat")
ZAPAS_GB = 1.5          # сколько памяти оставляем системе поверх запроса модели


def gde_zapushcheno():
    """Linux или WSL — печатается, потому что набор обязан работать в обоих, и
    при разборе чужой выдачи полезно знать, что это было."""
    try:
        with open("/proc/version", encoding="utf-8", errors="replace") as f:
            v = f.read()
    except Exception:  # noqa: BLE001
        return "не определено"
    nizhe = v.lower()
    if "microsoft" in nizhe or "wsl" in nizhe:
        return "WSL (Windows)"
    return "Linux"


def dvizhki_spisok(vkluchit_zonos):
    """ПОРЯДОК ЗНАЧИМ — по возрастанию риска, а не по силе управления эмоцией.

    1. Chatterbox — ставится одной строкой pip, встроенный голос, токен не
       нужен: наибольшая вероятность завестись. Он и даёт первые числа.
    2. VoxCPM2 — тоже pip, но тяжелее, и единственный с числом видеопамяти от
       авторов.
    3. ZONOS3-Mini — сильнее всех по управлению (число, привязанное к слову),
       и рискованнее всех (uv, CUDA 12.8, сборка ядер, сервер, видеопамять не
       названа). Поэтому последним и только по ключу --s-zonos.

    Прерванный на середине прогон при таком порядке возвращает осмысленное, а
    не пустой каталог."""
    spisok = []
    try:
        from dvizhki.chatterbox import Chatterbox
        spisok.append(Chatterbox())
    except Exception as e:  # noqa: BLE001
        spisok.append(("chatterbox-v3", f"модуль не импортировался: {type(e).__name__}: {e}"))
    try:
        from dvizhki.voxcpm import VoxCPM2
        spisok.append(VoxCPM2())
    except Exception as e:  # noqa: BLE001
        spisok.append(("voxcpm2", f"модуль не импортировался: {type(e).__name__}: {e}"))
    if vkluchit_zonos:
        try:
            from dvizhki.zonos3 import Zonos3Mini
            spisok.append(Zonos3Mini())
        except Exception as e:  # noqa: BLE001
            spisok.append(("zonos3-mini", f"модуль не импортировался: {type(e).__name__}: {e}"))
    return spisok


def progon_dvizhka(d, frazy, progonov, vsego_vram, otchyot):
    zap = {
        "движок": d.kluch,
        "просит_видеопамяти_гб": d.vram_gb,
        "откуда_это_число": d.istochnik_vram,
        "нужна_опорная_запись": d.nuzhen_obrazec,
        "лицензия_весов": d.licenziya_vesov,
        "лицензия_вывода": d.licenziya_vyvoda,
        "эмоция": d.emociya,
        "качает_гб": getattr(d, "kachaet_gb", None),
        "файлов": 0,
    }
    print(f"\n=== {d.kluch} ===")
    print(f"  просит видеопамяти: {d.vram_gb if d.vram_gb else 'НЕ НАЗВАНО АВТОРАМИ'} ГБ")
    print(f"  откуда это число:   {d.istochnik_vram}")
    print(f"  качает с сети:      {getattr(d, 'kachaet_gb', '?')} ГБ")
    print(f"  эмоция:             {d.emociya}")

    # Память НЕ отбраковывает кандидата заранее: 16 ГБ хватает почти всему
    # нынешнему поколению, и предварительный отказ по заявленному числу
    # отбросил бы модель, которая на деле влезает. Число печатается, запуск
    # делается всегда; не влезло — это выяснится отказом по памяти ниже, и
    # тогда отказ будет НАСТОЯЩИМ, измеренным, а не предсказанным.
    if d.vram_gb and vsego_vram and d.vram_gb + ZAPAS_GB > vsego_vram:
        print(f"  на вид тесно: просит {d.vram_gb} ГБ, на карте {vsego_vram} ГБ. "
              "Всё равно пробую — заявленное число бывает завышено.")
    if d.vram_gb is None:
        print("  сколько памяти просит эта модель — авторы НЕ НАЗЫВАЮТ. "
              "Пробую запустить; не влезет — запишу отказ и пойду дальше.")

    obshchee.vram_sbros()
    t0 = time.time()
    try:
        info = d.zagruzit() or {}
    except Exception as e:  # noqa: BLE001
        tekst = f"{type(e).__name__}: {e}"
        pamyat = ("out of memory" in tekst.lower() or "CUDA out of memory" in tekst
                  or "OutOfMemoryError" in type(e).__name__)
        zap["статус"] = "НЕ ВЛЕЗ В ПАМЯТЬ" if pamyat else "НЕ ЗАПУСТИЛСЯ"
        zap["причина"] = tekst
        if pamyat:
            zap["причина"] = (f"не хватило видеопамяти: модель просит ~{d.vram_gb} ГБ, "
                              f"на карте {vsego_vram} ГБ. Исходная ошибка: {tekst}")
        zap["подробно"] = traceback.format_exc()[-1500:]
        print(f"  {zap['статус']}: {zap['причина'][:300]}")
        otchyot.append(zap)
        return
    zap["загрузка_с"] = round(time.time() - t0, 1)
    zap["сведения_движка"] = info
    zap["видеопамять_после_загрузки_гб"] = obshchee.vram_zanyato_gb()
    print(f"  загрузился за {zap['загрузка_с']} с; "
          f"занято видеопамяти: {zap['видеопамять_после_загрузки_гб']} ГБ")

    varianty = d.varianty() if hasattr(d, "varianty") else [None]
    sboi = 0
    for variant in varianty:
        for fr in frazy:
            for progon in range(1, progonov + 1):
                kluch_imeni = d.kluch if variant in (None, "") else f"{d.kluch}-{variant}"
                kluch_imeni = kluch_imeni.replace("_", "-")
                path = obshchee.put_wav(kluch_imeni, fr["ключ"], progon)
                if os.path.exists(path):
                    print(f"    есть: {os.path.basename(path)}")
                    zap["файлов"] += 1
                    continue
                try:
                    ta = time.time()
                    audio, sr = (d.sintez(fr["текст"], variant) if variant is not None
                                 else d.sintez(fr["текст"]))
                    obshchee.zapisat_wav(path, audio, sr)
                    print(f"    {os.path.basename(path)}: {time.time()-ta:.1f} с")
                    zap["файлов"] += 1
                except Exception as e:  # noqa: BLE001
                    sboi += 1
                    print(f"    СБОЙ {os.path.basename(path)}: {type(e).__name__}: {e}")
                    zap.setdefault("сбои_синтеза", []).append(
                        {"файл": os.path.basename(path), "ошибка": f"{type(e).__name__}: {e}"})
                    if sboi >= 3:
                        print("    три сбоя подряд — бросаю этот движок, иду дальше")
                        break
            if sboi >= 3:
                break
        if sboi >= 3:
            break
    zap["видеопамять_пик_гб"] = obshchee.vram_zanyato_gb()
    zap["статус"] = "ok" if zap["файлов"] else "НИ ОДНОГО ФАЙЛА"
    print(f"  готово: {zap['файлов']} файлов, пик видеопамяти {zap['видеопамять_пик_гб']} ГБ")
    try:
        d.osvobodit()
    except Exception:  # noqa: BLE001
        pass
    obshchee.vram_sbros()
    otchyot.append(zap)


def razlozhit_na_poslushat():
    """По одному короткому файлу на кандидата, одинаковый текст — чтобы
    сравнить ушами. Берётся восклицание (03): на нём монотонность слышна
    сильнее всего."""
    os.makedirs(POSLUSHAT, exist_ok=True)
    wavdir = os.path.join(HERE, "out", "wav")
    if not os.path.isdir(wavdir):
        return []
    vzyato = []
    for f in sorted(os.listdir(wavdir)):
        if not f.endswith("__03_vosklicanie__p1.wav"):
            continue
        dvizhok = f.split("__")[0]
        dst = os.path.join(POSLUSHAT, f"{dvizhok}__vosklicanie.wav")
        shutil.copyfile(os.path.join(wavdir, f), dst)
        vzyato.append(os.path.basename(dst))
    return vzyato


def main():
    ap = argparse.ArgumentParser(description="Замер 9: прогон движков озвучки на видеокарте")
    ap.add_argument("--progonov", type=int, default=int(os.environ.get("PROGONOV", "3")),
                    help="сколько раз повторить каждый вход (собственный шум движка); по умолчанию 3")
    ap.add_argument("--s-zonos", action="store_true",
                    help="включить ZONOS3-Mini (требует отдельной установки и поднятого сервера)")
    ap.add_argument("--bez-izmereniy", action="store_true",
                    help="только синтез, без подсчёта метрик")
    a = ap.parse_args()

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    vsego = obshchee.vram_vsego_gb()
    karta = obshchee.imya_karty()
    print("=" * 64)
    print("Замер 9 (Семинар 14, issue #383): живость речи — прогон на видеокарте")
    print("=" * 64)
    print(f"запущено в:     {gde_zapushcheno()}")
    print(f"видеокарта:     {karta or 'НЕ ВИДНО (ни torch.cuda, ни nvidia-smi)'}")
    print(f"видеопамяти:    {vsego if vsego else '?'} ГБ")
    print(f"прогонов на вход: {a.progonov}  (повтор нужен, чтобы показать собственный шум движка)")
    if not vsego:
        print("\nВИДЕОКАРТЫ НЕ ВИДНО. Движки этого набора без неё не пойдут "
              "(или пойдут неприемлемо долго). Прогон продолжится и честно "
              "запишет отказы — но числа будут только у тех, кто заработает.")

    frazy = obshchee.frazy()
    print(f"текст:          {len(frazy)} фразы, "
          f"{sum(len(f['текст']) for f in frazy)} символов — тот же, что на стенде")

    print("порядок движков: по возрастанию риска — первым идёт тот, что заведётся")
    print("                 с наибольшей вероятностью, и он сразу даёт числа и звук.")
    otchyot = [{"видеокарта": karta, "видеопамяти_гб": vsego,
                "где_запущено": gde_zapushcheno(),
                "прогонов_на_вход": a.progonov,
                "запас_оставляемый_системе_гб": ZAPAS_GB,
                "дата": time.strftime("%Y-%m-%d %H:%M:%S")}]
    for d in dvizhki_spisok(a.s_zonos):
        if isinstance(d, tuple):
            print(f"\n=== {d[0]} ===\n  НЕ УСТАНОВЛЕН: {d[1]}")
            otchyot.append({"движок": d[0], "статус": "НЕ УСТАНОВЛЕН", "причина": d[1]})
            continue
        progon_dvizhka(d, frazy, a.progonov, vsego, otchyot)
        # Результат отдаётся ПОСЛЕ КАЖДОГО движка, а не в конце прогона:
        # движки идут по возрастанию риска, и прерванный на середине прогон
        # обязан вернуть числа и файлы на прослушивание по тем, кто уже
        # отработал, а не пустой каталог.
        metriki.save_json(OTCHYOT, otchyot)
        if not a.bez_izmereniy:
            try:
                import izmerit_vse
                izmerit_vse.main()
            except Exception as e:  # noqa: BLE001
                print(f"  (метрики пока не посчитались: {type(e).__name__}: {e})")
        vz = razlozhit_na_poslushat()
        print(f"  на прослушивание готово файлов: {len(vz)}")

    if not a.s_zonos:
        otchyot.append({"движок": "zonos3-mini", "статус": "НЕ ЗАПРАШИВАЛСЯ",
                        "причина": "не передан ключ --s-zonos; ставится отдельно, см. README §4 — "
                                   "это единственный кандидат с эмоцией, привязанной к слову"})

    metriki.save_json(OTCHYOT, otchyot)

    if not a.bez_izmereniy:
        print("\n--- считаю метрики ---")
        import izmerit_vse
        izmerit_vse.main()

    vzyato = razlozhit_na_poslushat()
    print(f"\n--- на прослушивание разложено файлов: {len(vzyato)} -> out/poslushat/")
    print("\nГОТОВО. Что отправить обратно:")
    print("  out/izmereniya.json      — числа по каждому файлу")
    print("  out/svodka.json          — свод по движкам + собственный шум каждого")
    print("  out/progon_otchyot.json  — что запустилось, что нет и почему, сколько памяти заняло")
    print("  out/poslushat/*.wav      — по одному файлу на кандидата, одинаковый текст")


if __name__ == "__main__":
    main()
