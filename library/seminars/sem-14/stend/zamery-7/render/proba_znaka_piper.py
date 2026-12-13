#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 8 (issue #383): проба, что снятие знака ударения «+» у Piper РАБОТАЕТ.

Зачем отдельная проба. В партитуре аудиокниги `phonetic_text` реплики городового
знаков «+» не содержит — то есть настоящий прогон выпуска этот путь кода НЕ
исполняет, и записать «знак снимается» по итогам прогона было бы заявлением без
проверки. Проба исполняет обе ветки на одной и той же фразе и сверяет результат
обратной расшифровкой.

Ожидание (Замер 1): текст СО знаком Piper читает буквально — «плюс» слышно словом.

Запуск ИЗ каталога stend:
  HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 python3 zamery-7/render/proba_znaka_piper.py
"""
import json, os, subprocess, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(HERE, "out", "proba_znaka_piper")
# Три фразы: реплика городового (та, ради которой движок и подключался) плюс ДВЕ
# фразы Замера 1 дословно — чтобы проба не просто показала «у нас всё хорошо», а
# воспроизвела (или не воспроизвела) его собственную находку на его же материале.
FRAZY = [
    ("gorodovoy", "Ник+ак беспор+ядок, в+аше благор+одие!.."),
    ("zamok_zamery1", "Старый з+амок стоял на горе."),
    ("data_zamery1", "Отчёт за двадц+атое октябр+я дв+е т+ысячи дв+адцать шест+ого г+ода."),
]

sys.path.insert(0, HERE)


def _verdikt(svod):
    hudshee = max(v["удлинение_от_знака_процентов"] for v in svod.values())
    plyus = sum(1 for v in svod.values() if v["слышно_слово_плюс_со_знаком"])
    if hudshee > 5.0 or plyus:
        return (f"находка Замера 1 ВОСПРОИЗВЕДЕНА: знак «+» удлиняет звук до +{hudshee:.1f}% "
                f"и в {plyus} из {len(svod)} фраз распознаватель слышит слово «плюс». "
                "Снятие знака в рендерере — несущая часть пути Piper, а не предосторожность.")
    return ("удлинения от знака НЕ видно — читать расшифровки глазами и проверять, не "
            "сравнивает ли проба снятое со снятым (ровно эта ошибка здесь уже была)")


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    import release_render as rr
    rr._setup_out("proba_znaka_piper")   # нужен D_RECH для временных файлов
    # ВАЖНО: ветка «со знаком» НЕ может идти через _synth_piper — он снимает знак сам,
    # и первая версия этой пробы именно так и сравнивала снятое со снятым (получила
    # разницу −1,1% и чуть не записала, что знак безвреден). Поэтому «со знаком»
    # синтезируется движком НАПРЯМУЮ, в обход рендерера, а «без знака» — через рендерер,
    # то есть через ту самую функцию, которая должна знак снять.
    from piper.config import SynthesisConfig
    sluchai = []
    for imya, fraza in FRAZY:
        # (а) со знаком: напрямую в движок, без всякой обработки рендерера
        dst_a = os.path.join(OUTDIR, f"{imya}_so_znakom.wav")
        raw22 = dst_a + ".22k.wav"
        voice = rr._piper_voice("denis")
        with wave.open(raw22, "wb") as wf:
            voice.synthesize_wav(fraza, wf, syn_config=SynthesisConfig(length_scale=1.0))
        subprocess.run([rr.FF, "-y", "-v", "error", "-i", raw22, "-ar", str(rr.SR), "-ac", "1",
                        dst_a], check=True)
        os.remove(raw22)
        sluchai.append({"фраза": imya, "случай": "so_znakom", "текст_в_партитуре": fraza,
                        "текст_отданный_движку": fraza, "знаков_снято": 0,
                        "как_синтезирован": "напрямую PiperVoice, в обход рендерера",
                        "файл": os.path.relpath(dst_a, HERE),
                        "длительность_с": round(rr.probe_duration(dst_a), 3)})
        # (б) без знака: через рендерер — проверяется именно его снятие
        dst_b = os.path.join(OUTDIR, f"{imya}_bez_znaka.wav")
        rec = rr._synth_piper({"voice_engine": "piper", "voice_preset": "denis",
                               "phonetic_text": fraza}, dst_b)
        sluchai.append({"фраза": imya, "случай": "bez_znaka", "текст_в_партитуре": fraza,
                        "текст_отданный_движку": rec["текст_отданный_движку"],
                        "знаков_снято": rec["знаков_ударения_снято"],
                        "как_синтезирован": "через _synth_piper рендерера (он и снимает знак)",
                        "файл": os.path.relpath(dst_b, HERE),
                        "длительность_с": round(rr.probe_duration(dst_b), 3)})
    env = dict(os.environ)
    env["HF_HOME"] = os.path.join(STEND, "whisper", "cache")
    env["HF_HUB_OFFLINE"] = "1"
    pr = subprocess.run(["timeout", "900", sys.executable, os.path.join(HERE, "whisper_rech.py")]
                        + [os.path.join(HERE, s["файл"]) for s in sluchai],
                        cwd=STEND, env=env, capture_output=True, text=True)
    asr = json.loads(pr.stdout.strip().splitlines()[-1])
    for s in sluchai:
        a = asr.get(os.path.join(HERE, s["файл"]), {})
        s["расшифровка"] = a.get("текст")
        s["слышно_слово_плюс"] = "плюс" in (a.get("текст") or "").lower()
    pary = {}
    for s_ in sluchai:
        pary.setdefault(s_["фраза"], {})[s_["случай"]] = s_
    svod = {}
    for imya, pr_ in pary.items():
        a, b = pr_["so_znakom"], pr_["bez_znaka"]
        svod[imya] = {
            "длительность_со_знаком_с": a["длительность_с"],
            "длительность_без_знака_с": b["длительность_с"],
            "удлинение_от_знака_процентов": round(
                100.0 * (a["длительность_с"] - b["длительность_с"]) / b["длительность_с"], 1),
            "слышно_слово_плюс_со_знаком": a["слышно_слово_плюс"],
            "расшифровка_со_знаком": a["расшифровка"],
            "расшифровка_без_знака": b["расшифровка"],
        }
    itog = {
        "_зачем": ("прогон выпуска этот путь не исполняет (в партитуре нет «+» у реплики Piper) — "
                   "проба исполняет обе ветки отдельно, чтобы «знак снимается» было измерением, "
                   "а не заявлением. Две фразы взяты из Замера 1 дословно: проба обязана "
                   "воспроизвести ЕГО находку, а не только показать, что наш код что-то снял."),
        "случаи": sluchai, "свод_по_фразам": svod,
        "вывод": _verdikt(svod),
        "_как_читать": ("знак вреден там, где он удлиняет звук и портит расшифровку. Если на "
                        "какой-то фразе удлинения нет — значит на НЕЙ знак безвреден, а не "
                        "значит, что находка Замера 1 неверна: он мерил 100 фраз и получил "
                        "+66,9% звука. Снятие знака остаётся обязательным: вреда от него нет "
                        "нигде, а польза измерена там."),
        "_своя_ошибка": ("первая версия пробы гнала ОБЕ ветки через _synth_piper, который "
                         "снимает знак сам, — то есть сравнивала снятое со снятым и показала "
                         "−1,1%. Поймано тем, что число противоречило Замеру 1 и было "
                         "перепроверено прямым вызовом движка. Чужую находку, не сошедшуюся "
                         "с твоим числом, надо перепроверять на СВОЁМ коде первым делом."),
    }
    json.dump(itog, open(os.path.join(OUTDIR, "proba.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(itog, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
