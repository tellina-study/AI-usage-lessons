"""
Замер 8 (issue #383): СБОРКА ПРЕДЛОЖЕННОЙ ПАРТИТУРЫ с эффектами и мужским городовым.

Каталог `zamery-7/partitury/` правит другая сессия — этот скрипт его только ЧИТАЕТ,
а результат кладёт сюда, в `effekty/`, как предложение. Текст Чехова не меняется ни
в одном знаке: скрипт переносит поле `text`/`phonetic_text` каждой реплики как есть
и проверяет это сравнением строк в конце.

Что меняется против исходной партитуры — ровно три вещи:
  1. городовой Елдырин: silero/xenia (женский, F0 202,8 Гц) -> piper/denis
     (мужской, F0 136-138 Гц, лицензия датасета CC0 — публикуемо);
  2. добавлены элементы эффектов (sfx и sfx_overlay);
  3. ничего больше.

Уровни эффектов НЕ выбраны на слух: `gain_db` считается от ИЗМЕРЕННОЙ громкости
подготовленного файла (effekty/poisk/podgotovka.json) и ИЗМЕРЕННОЙ громкости шины
речи сцены (render/out/audiokniga/03_sceny.json) по объявленным правилам:
  событие на переднем плане (визг, крик, кашель) — на 6 дБ ниже речи сцены;
  шаги (фоновая деталь)                          — на 15 дБ ниже речи;
  гул толпы (подкладка)                          — на 20 дБ ниже речи (то же правило,
                                                    что bg_below_speech_db у подложки).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
ISH = os.path.join(STEND, "zamery-7", "partitury", "audiokniga.json")
PODG = os.path.join(HERE, "poisk", "podgotovka.json")
SCENY = os.path.join(STEND, "zamery-7", "render", "out", "audiokniga", "03_sceny.json")
# Поправки по ЗАМЕРУ предыдущего прогона: правило уровней считается по интегральной
# громкости файла, а проверяется среднеквадратичным уровнем в окне собранной сцены —
# это разные меры, и на первом прогоне они разошлись от 1,3 до 8,7 дБ (худшее — крики
# толпы: файл звучит всплесками, его интегральная громкость считается по всей длине).
# Поэтому второй прогон берёт гейн не из формулы, а из формулы + измеренное расхождение:
# тот же приём, которым рендерер выставляет уровень подложки (etap3 — круги с замером).
ZAMER_EFF = os.path.join(STEND, "zamery-7", "render", "out", "audiokniga_s_effektami",
                         "zamer_effektov.json")
TL_PRED = os.path.join(STEND, "zamery-7", "render", "out", "audiokniga_s_effektami",
                       "02_timeline.json")
OUT = os.path.join(HERE, "audiokniga_s_effektami.json")

NIZHE = {"событие": 6.0, "деталь": 15.0, "подкладка": 20.0}

# сцена -> список добавлений.
#   ("после", номер_элемента_в_ИСХОДНОЙ_партитуре, роль, класс, поля...)  -> sfx своим временем
#   ("поверх", номер, роль, класс, поля...)                               -> sfx_overlay
# Точки вставки заданы НЕ номером элемента, а началом текста реплики: партитуру
# правит другая сессия, и за время этого замера она уже один раз пересобрала её
# (9 элементов сцены 1 -> 17; sha256 сменился в 13:34). Привязка по номеру после
# такой пересборки молча уезжает на чужую реплику — привязка по тексту отказывает
# громко (см. проверку «не найдено» в конце).
#   ("после", "начало текста", роль, класс, поля, зачем) -> sfx своим временем
#   ("поверх", "начало текста", роль, класс, поля, зачем) -> sfx_overlay
DOBAVLENIYA = {
    "scene_01_bazarnaya_ploshchad": [
        ("поверх", "Через базарную площадь идёт", "shagi", "деталь",
         {"offset_sec": 1.2, "pan": -0.25, "fade_in_sec": 0.4, "fade_out_sec": 1.0},
         "шаги Очумелова по пустой площади — под первой фразой рассказчика"),
        ("после", "А… а!", "vizg-sobaki", "событие",
         {"pause_after": 0.35, "pan": 0.3, "fade_out_sec": 0.3},
         "первый собачий визг звучит ДО того, как рассказчик его называет "
         "(следующая реплика — «Слышен собачий визг»)"),
        ("после", "Он бежит за ней", "vizg-rezkiy", "событие",
         {"pause_after": 0.15, "pan": 0.35, "fade_out_sec": 0.3},
         "второй визг, резче первого — перед «Слышен вторично собачий визг»"),
        ("после", "Он бежит за ней", "kriki-tolpy", "событие",
         {"pause_after": 0.3, "pan": -0.15, "fade_in_sec": 0.3, "fade_out_sec": 0.8,
          "gain_popravka_db": -4.0},
         "«и крик: „Не пущай!“» — крики сбегающихся людей, на 4 дБ тише события "
         "переднего плана: толпа ещё поодаль"),
        ("поверх", "Из лавок высовываются", "gul-tolpy", "подкладка",
         {"offset_sec": 1.0, "fade_in_sec": 2.0, "fade_out_sec": 2.0, "trim_sec": 6.0},
         "«собирается толпа» — гул начинается ровно там, где толпа появляется в тексте"),
    ],
    "scene_02_tolpa": [
        ("поверх", "Очумелов делает полуоборот", "shagi", "деталь",
         {"offset_sec": 0.3, "pan": -0.2, "fade_in_sec": 0.3, "fade_out_sec": 0.8,
          "trim_sec": 3.0},
         "«шагает к сборищу» — шаги под этой же фразой"),
        ("поверх", "Около самых ворот склада", "gul-tolpy", "подкладка",
         {"offset_sec": 0.0, "fade_in_sec": 1.5, "fade_out_sec": 2.0, "trim_sec": 13.0},
         "гул собравшейся толпы под описанием сборища"),
    ],
    "scene_03_dopros": [
        ("после", "Иду я, ваше благородие", "kashel-1", "событие",
         {"overlap_prev_sec": 0.25, "pause_after": 0.2, "gain_popravka_db": -2.0},
         "ремарка «кашляя в кулак»: кашель начинается на 0,25 с РАНЬШЕ, чем Хрюкин "
         "договорил — накладывается на хвост его реплики, а не стоит после неё"),
        ("поверх", "Насчёт дров с Митрий", "gul-tolpy", "подкладка",
         {"offset_sec": 0.0, "fade_in_sec": 1.5, "fade_out_sec": 2.0, "trim_sec": 10.0},
         "гул толпы под длинной речью Хрюкина"),
        ("поверх", "Хорошо…", "kashel-2", "событие",
         {"offset_sec": 0.5, "fade_out_sec": 0.3},
         "ремарка «кашляя и шевеля бровями»: кашель ПОВЕРХ реплики «Хорошо…», "
         "со сдвигом 0,5 с от её начала"),
        ("поверх", "Чья это собака, спрашиваю?", "gul-tolpy", "подкладка",
         {"offset_sec": 0.0, "fade_in_sec": 1.0, "fade_out_sec": 2.0, "trim_sec": 8.0,
          "gain_popravka_db": 3.0},
         "гул толпы перед выкриком «Это, кажись, генерала Жигалова!» — на 3 дБ громче "
         "прочего гула: толпа подаёт голос"),
    ],
}


def _popravki():
    """eid эффекта -> (гейн, которым он звучал, расхождение факт−правило в дБ).

    Берём гейн из ТАЙМ-ЛАЙНА прошлого прогона, а не из партитуры: на первом прогоне
    файл kriki-tolpy.opus был переобрезан уже ПОСЛЕ разбора партитуры, и в выпуске он
    звучал с гейном −11,6 (посчитанным для прежнего, тихого файла), тогда как в
    партитуре стояло −18,0. Поправку надо считать от того, что реально звучало.
    """
    if not (os.path.exists(ZAMER_EFF) and os.path.exists(TL_PRED)):
        return {}
    z = json.load(open(ZAMER_EFF, encoding="utf-8"))
    tl = json.load(open(TL_PRED, encoding="utf-8"))
    gein = {x["eid"]: x["gain_db"] for sc in tl["сцены"].values() for x in sc["эффекты"]}
    out = {}
    for r in z["по_эффектам"]:
        if r["расхождение_дБ"] is None or r["eid"] not in gein:
            continue
        out[r["eid"]] = (gein[r["eid"]], r["расхождение_дБ"], r["ниже_речи_факт_дБ"])
    return out


def main():
    ish = json.load(open(ISH, encoding="utf-8"))
    podg = json.load(open(PODG, encoding="utf-8"))
    sceny = json.load(open(SCENY, encoding="utf-8"))["сцены"]
    new = json.loads(json.dumps(ish))          # глубокая копия, чтобы исходник не трогать
    new["release_id"] = "audiokniga_02_effekty"
    new["_источник"] = {
        "исходная_партитура": os.path.relpath(ISH, STEND),
        "sha256_исходной": __import__("hashlib").sha256(open(ISH, "rb").read()).hexdigest(),
        "_что_это": ("ПРЕДЛОЖЕНИЕ стенда (Замер 8), не партитура владельца. Каталог partitury/ "
                     "правит другая сессия — здесь он только прочитан. Текст Чехова перенесён "
                     "дословно и сверен строкой."),
    }
    popravki = _popravki()
    reshenia, texty_do, texty_posle = [], [], []
    for sc in ish["scenes"]:
        for el in sc["timeline"]:
            if el.get("type") == "speech":
                texty_do.append((el.get("text"), el.get("phonetic_text")))

    for sc in new["scenes"]:
        sid = sc["scene_id"]
        rech_lufs = sceny[sid]["речь_шина_LUFS"]
        # 1. мужской городовой
        for el in sc["timeline"]:
            if el.get("character") == "eldyrin":
                bylo = (el.get("voice_engine"), el.get("voice_preset"))
                el["voice_engine"], el["voice_preset"] = "piper", "denis"
                reshenia.append({
                    "сцена": sid, "что": "голос городового Елдырина",
                    "было": f"{bylo[0]}/{bylo[1]}", "стало": "piper/denis",
                    "почему": ("у Silero два мужских голоса на четырёх говорящих мужчин "
                               "«Хамелеона», городовому достался женский xenia (измерено: "
                               "F0 202,8 Гц против 239,8 Гц у рассказчицы — 37 Гц разницы, "
                               "меньше, чем разброс F0 внутри одного персонажа). Piper/denis "
                               "измерен на этой же реплике: F0 136-138 Гц, датасет CC0."),
                })
        # 2. эффекты
        vstavki = DOBAVLENIYA.get(sid, [])
        # Якорь обязан указывать на РОВНО ОДНУ реплику: сначала ищем дословное
        # совпадение, и только если его нет — совпадение по началу текста. Два
        # подходящих кандидата — отказ, а не «возьмём первый»: партитура уже содержит
        # и «Хорошо…», и «Хорошо… Чья собака?», и по началу текста это одно и то же.
        yakorya = {}
        for v in vstavki:
            tochno = [i for i, e in enumerate(sc["timeline"])
                      if e.get("type") == "speech" and (e.get("text") or "") == v[1]]
            po_nachalu = [i for i, e in enumerate(sc["timeline"])
                          if e.get("type") == "speech" and (e.get("text") or "").startswith(v[1])]
            kand = tochno or po_nachalu
            if len(kand) != 1:
                raise SystemExit(
                    f"сцена {sid}: якорь «{v[1]}» подходит к {len(kand)} репликам "
                    f"(дословно {len(tochno)}, по началу {len(po_nachalu)}) — "
                    "точку вставки надо уточнить, молча брать первую нельзя")
            yakorya[(v[0], v[1], v[2])] = kand[0]
        novyy = []
        for i, el in enumerate(sc["timeline"]):
            for kuda, yak, rol, klass, polya, zachem in vstavki:
                if kuda == "поверх" and yakorya[(kuda, yak, rol)] == i:
                    novyy.append(_element("sfx_overlay", rol, klass, dict(polya), zachem,
                                          podg, rech_lufs, sid, yak, reshenia))
            novyy.append(el)
            for kuda, yak, rol, klass, polya, zachem in vstavki:
                if kuda == "после" and yakorya[(kuda, yak, rol)] == i:
                    novyy.append(_element("sfx", rol, klass, dict(polya), zachem,
                                          podg, rech_lufs, sid, yak, reshenia))
        sc["timeline"] = novyy
        # Поправка по замеру прошлого прогона — по eid, который складывается из номера
        # элемента в НОВОЙ нумерации (та же формула, что у рендерера).
        for j, el in enumerate(sc["timeline"]):
            if el.get("type") not in ("sfx", "sfx_overlay"):
                continue
            suf = "sfx" if el["type"] == "sfx" else "sfx_overlay"
            eid = f"{sid}__{j:02d}_{suf}"
            if eid not in popravki:
                continue
            zvuchal, rash, fakt = popravki[eid]
            novyy_gain = round(zvuchal + rash, 2)
            el["_gain_db_po_formule"] = el["gain_db"]
            el["gain_db"] = novyy_gain
            el["_popravka_po_zameru"] = {
                "eid": eid, "гейн_которым_звучал_в_прошлом_прогоне": zvuchal,
                "измерено_ниже_речи_дБ": fakt, "расхождение_с_правилом_дБ": rash,
                "итоговый_gain_db": novyy_gain,
                "почему": ("правило уровня считается по интегральной громкости файла, а "
                           "проверяется среднеквадратичным уровнем в окне сцены — меры разные; "
                           "гейн доведён измерением, как уровень подложки в etap3"),
            }
            for r in reshenia:
                if r.get("файл") and r["что"].endswith(f"({el['type']})") and \
                        r["уровень"]["итоговый_gain_db"] == el["_gain_db_po_formule"] and \
                        r["сцена"] == sid and "поправка_по_замеру" not in r:
                    r["поправка_по_замеру"] = el["_popravka_po_zameru"]
                    break
        # «over» у наложений — номер реплики-якоря в НОВОЙ нумерации (наложение
        # вставлено ПЕРЕД своей репликой, значит якорь — ближайшая следующая речь)
        for j, el in enumerate(sc["timeline"]):
            if el.get("type") == "sfx_overlay" and "_якорь_текст" in el:
                el["over"] = next(k for k in range(j + 1, len(sc["timeline"]))
                                  if sc["timeline"][k].get("type") == "speech")

    for sc in new["scenes"]:
        for el in sc["timeline"]:
            if el.get("type") == "speech":
                texty_posle.append((el.get("text"), el.get("phonetic_text")))
    assert texty_do == texty_posle, "ТЕКСТ ИЗМЕНИЛСЯ — так нельзя"
    new["_решения_замера_8"] = reshenia
    new["_проверка_текста"] = {
        "реплик": len(texty_do),
        "текст_совпадает_дословно": texty_do == texty_posle,
        "как_проверено": "посимвольное сравнение пар (text, phonetic_text) всех реплик до и после",
    }
    json.dump(new, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"готово: {OUT}", file=sys.stderr)
    for r in reshenia:
        print("  -", r["сцена"], "|", r["что"], "|", r.get("стало", r.get("файл")), file=sys.stderr)


def _element(tip, rol, klass, polya, zachem, podg, rech_lufs, sid, yakor, reshenia):
    p = podg[rol]
    cel = rech_lufs - NIZHE[klass]
    popravka = polya.pop("gain_popravka_db", 0.0)
    gain = round(cel - p["измерено_LUFS"] + popravka, 2)
    el = {"type": tip, "file": "effekty/" + p["путь_в_prepared"], "gain_db": gain,
          "zametka": zachem, "_роль": rol, "_класс_уровня": klass}
    el.update(polya)
    if tip == "sfx_overlay":
        el["_якорь_текст"] = yakor
    reshenia.append({
        "сцена": sid, "что": f"эффект {rol} ({tip})", "файл": p["путь_в_prepared"],
        "якорь_текст_реплики": yakor, "зачем": zachem,
        "уровень": {"класс": klass, "правило": f"на {NIZHE[klass]} дБ ниже речи сцены",
                    "речь_сцены_LUFS": rech_lufs, "целевой_LUFS": round(cel, 2),
                    "измерено_у_файла_LUFS": p["измерено_LUFS"],
                    "поправка_дБ": popravka, "итоговый_gain_db": gain},
    })
    return el


if __name__ == "__main__":
    main()
