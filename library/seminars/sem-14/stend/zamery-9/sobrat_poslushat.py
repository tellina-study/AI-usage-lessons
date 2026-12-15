#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 9: по одному короткому файлу на кандидата для сравнения УШАМИ.

В каждом файле — все четыре фразы подряд с паузой 0,5 с, один и тот же текст
у всех. Так владельцу нужен один проигрыш на движок, а не четыре; и подъём
тона в вопросе (главная измеренная разница) слышен в том же файле, что и
ровное повествование.

Имена с номером — это ПОРЯДОК ПРОСЛУШИВАНИЯ по измеренному диапазону тона,
от самого живого к самому ровному. Первым идёт живой человек — чтобы ухо
получило точку отсчёта до синтеза, а не после.
"""
import json
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import metriki  # noqa: E402

WAV = os.path.join(HERE, "out", "wav")
OUT = os.path.join(HERE, "out", "poslushat_vladelcu")
os.makedirs(OUT, exist_ok=True)
FRAZY = [f["ключ"] for f in json.load(open(os.path.join(HERE, "frazy.json"),
                                           encoding="utf-8"))["фразы"]]

# человекочитаемое имя + пояснение, которое попадёт в опись
IMENA = {
    "zhivoyetalon": ("zhivoy_chelovek_obshchestvennoe_dostoyanie", "живой человек (LibriVox, общественное достояние) — точка отсчёта"),
    "shlyuz_heygen-voice-1-turbo": ("shlyuz_heygen_zhenskiy", "бесплатная модель шлюза heygen, голос nadine"),
    "piper_denis": ("payper_denis_muzhskoy", "Piper, голос denis (набор CC0)"),
    "silero_kseniya": ("silero_kseniya_zhenskiy", "Silero v3_1_ru, голос kseniya"),
    "shlyuz_s3-pro": ("shlyuz_fish_s3pro", "бесплатная модель шлюза fish-audio s3-pro"),
    "piper_ruslan": ("payper_ruslan_muzhskoy", "Piper, голос ruslan (набор RUSLAN, лицензия NC!)"),
    "shlyuz_s21-pro-free": ("shlyuz_fish_s21pro", "бесплатная модель шлюза fish-audio s2.1-pro"),
    "piper_irina": ("payper_irina_zhenskiy", "Piper, голос irina (лицензия набора НЕИЗВЕСТНА)"),
    "piper_dmitri": ("payper_dmitri_muzhskoy", "Piper, голос dmitri (набор CC0)"),
    "silero_eugene": ("silero_eugene_muzhskoy", "Silero v3_1_ru, голос eugene — ЧЕМ ОЗВУЧИВАЕМ СЕЙЧАС"),
}


def sklеit(dvizhok, dst):
    sr = None
    kuski = []
    if dvizhok == "zhivoyetalon":
        p = os.path.join(WAV, "zhivoyetalon__00_etalon__p1.wav")
        y, sr = metriki.read_wav_mono(p)
        kuski.append(y)
    else:
        for fk in FRAZY:
            p = os.path.join(WAV, f"{dvizhok}__{fk}__p1.wav")
            if not os.path.exists(p):
                print(f"  нет {os.path.basename(p)} — пропуск фразы", file=sys.stderr)
                continue
            y, s = metriki.read_wav_mono(p)
            if sr is None:
                sr = s
            elif s != sr:
                import subprocess
                tmp = p + ".res.wav"
                subprocess.run([metriki.find_ffmpeg(), "-y", "-v", "error", "-i", p,
                                "-ar", str(sr), "-ac", "1", tmp], check=True)
                y, _ = metriki.read_wav_mono(tmp)
                os.remove(tmp)
            kuski.append(y)
    if not kuski or sr is None:
        return None
    pauza = np.zeros(int(0.5 * sr))
    sobrano = []
    for i, k in enumerate(kuski):
        if i:
            sobrano.append(pauza)
        sobrano.append(k)
    a = np.concatenate(sobrano)
    pcm = (np.clip(a, -1, 1) * 32767).astype("<i2")
    with wave.open(dst, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return round(len(a) / sr, 2)


def main():
    svod = json.load(open(os.path.join(HERE, "out", "svodka.json"), encoding="utf-8"))
    poryadok = sorted(
        svod.keys(),
        key=lambda k: -(svod[k]["монотонность"]["f0_диапазон_p5_p95_полутонов_медиана"] or 0))
    opis = []
    for i, dv in enumerate(poryadok, 1):
        imya, pояс = IMENA.get(dv, (dv, ""))
        dst = os.path.join(OUT, f"{i:02d}_{imya}.wav")
        dlit = sklеit(dv, dst)
        if dlit is None:
            print(f"{dv}: не собрался", file=sys.stderr)
            continue
        opis.append({
            "порядок": i, "файл": os.path.basename(dst), "движок": dv,
            "что это": pояс, "длительность_с": dlit,
            "диапазон_тона_полутонов": svod[dv]["монотонность"]["f0_диапазон_p5_p95_полутонов_медиана"],
            "подъём_в_хвосте_вопроса_полутонов": svod[dv]["ик3_вопрос"]["подъём_полутонов_медиана"],
        })
        print(f"{i:02d} {imya}: {dlit} с", file=sys.stderr)
    metriki.save_json(os.path.join(OUT, "opis.json"), {
        "что здесь": "По одному файлу на кандидата. В каждом — одни и те же четыре фразы подряд с паузой 0,5 с (у живого эталона — его собственные 12 с чтения, другого текста у него быть не может). Номер в имени — порядок прослушивания по измеренному диапазону тона, от живого к ровному.",
        "как слушать": "Подряд с первого. Первый — живой человек, это точка отсчёта. Вторая фраза в каждом файле — вопрос «Нешто она достанет до пальца?»: на ней слышно, поднимается ли тон в конце. У всех четырёх голосов Piper он ПАДАЕТ.",
        "файлы": opis})


if __name__ == "__main__":
    main()
