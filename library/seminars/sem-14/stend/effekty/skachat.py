"""
Замер 8 (issue #383): скачивание отобранных кандидатов CC0 в effekty/raw/.

Перед КАЖДЫМ скачиванием — детальная сверка лицензии через
GET https://api.openverse.org/v1/audio/<id>/ (не по полю из выдачи поиска, а по
карточке самого объекта) — ровно тот порядок, что в oformlenie/README.md §6.
Сразу после скачивания — sha256 и ffprobe(duration), до любой обработки.
"""
import json, os, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
FFPROBE = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffprobe")
KAND = os.path.join(HERE, "poisk", "kandidaty.json")
OUT = os.path.join(HERE, "poisk", "skachano.json")
UA = "sem14-stend-effekty/1.0 (course material research)"

# (роль, автор, кусок названия, имя файла без расширения)
OTBOR = [
    ("kriki_lyudey", "craigsmith", "G29-54-Men Yell Riot", "kriki-men-yell-riot"),
    ("kriki_lyudey", "FillMat", "Crowd/Mob/Riot Noise", "kriki-mob-voices-only"),
    ("kriki_lyudey", "craigsmith", "R21-19-Man Shout", "kriki-man-shout-cattle"),
    ("gul_tolpy", "craigsmith", "S12-07 Crowd murmur at the scene", "gul-murmur-accident"),
    ("gul_tolpy", "craigsmith", "G28-10-Indoor Crowd Murmur - Constant", "gul-murmur-constant"),
    ("gul_tolpy", "DigestContent", "Crowd Murmuring", "gul-murmur-32people"),
    ("kashel", "Fabrizio84", "Cough", "kashel-fabrizio"),
    ("kashel", "ckvoiceover", "Man Coughing", "kashel-ckvoice"),
    ("kashel", "Vospi", "Young Man Cough", "kashel-vospi"),
    ("kashel", "jasonLON", "Man clearing throat", "kashel-throat"),
    ("sobachiy_vizg", "esperri", "Dog Whine 5", "vizg-esperri-5"),
    ("sobachiy_vizg", "AustinXYZ", "Chihuahua Puppy Whine", "vizg-chihuahua"),
    ("sobachiy_vizg", "unfa", "Dog's Yelping 6", "vizg-unfa-6"),
    ("sobachiy_lay", "kwahmah_02", "Single Dog Bark", "lay-single"),
    ("sobachiy_lay", "giddster", "Small dog bark", "lay-small-giddster"),
    ("sobachiy_lay", "michorvath", "Small Dog Barking", "lay-small-michorvath"),
    ("shagi", "HenKonen", "Footsteps Gravel 3", "shagi-gravel-3"),
    ("shagi", "Harris85", "man walking on the street", "shagi-man-street"),
    ("shagi", "Nox_Sound", "Footsteps_Boots_Gritty_Ground", "shagi-boots-gritty"),
    ("bazarnyy_shum", "anotherotaryfatum", "animal market", "bazar-animal-market"),
    ("bazarnyy_shum", "Oscar de Ávila", "Market environment", "bazar-market-env"),
]


def detail(oid):
    req = urllib.request.Request(f"https://api.openverse.org/v1/audio/{oid}/",
                                 headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def probe(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(out.stdout.strip()) if out.stdout.strip() else None


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def main():
    kand = json.load(open(KAND, encoding="utf-8"))
    os.makedirs(os.path.join(HERE, "raw"), exist_ok=True)
    got = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    for rol, avtor, kusok, imya in OTBOR:
        if imya in got:
            print(f"{imya}: уже скачан, пропуск", file=sys.stderr); continue
        nayden = None
        for it in kand.get(rol, []):
            if it["автор"] == avtor and kusok.lower() in (it["название"] or "").lower():
                nayden = it; break
        if not nayden:
            print(f"{imya}: НЕ НАЙДЕН в кандидатах ({rol}/{avtor}/{kusok})", file=sys.stderr)
            got[imya] = {"роль": rol, "исход": "не найден в выдаче поиска"}
            continue
        d = detail(nayden["openverse_id"])
        lic = f"{d.get('license')} {d.get('license_version')}"
        if d.get("license") != "cc0":
            got[imya] = {"роль": rol, "исход": f"ОТКАЗ: лицензия по карточке «{lic}», не CC0",
                         "openverse_id": nayden["openverse_id"]}
            print(f"{imya}: ОТКАЗ по лицензии {lic}", file=sys.stderr); continue
        url = d.get("url") or nayden["url_превью"]
        ext = (d.get("filetype") or "mp3").lower()
        dst = os.path.join(HERE, "raw", f"{imya}.{ext}")
        subprocess.run(["curl", "-sL", "-o", dst, url], check=True)
        rec = {
            "роль": rol, "исход": "скачан",
            "openverse_id": d.get("id"), "название_на_источнике": d.get("title"),
            "автор": d.get("creator"), "страница_источника": d.get("foreign_landing_url"),
            "url": url, "источник": "Openverse (агрегатор) -> Freesound (прямая CDN-ссылка превью)",
            "лицензия_короткая": "CC0 1.0", "лицензия_url": d.get("license_url"),
            "лицензия_дословно_из_карточки": (d.get("attribution") or "")[:400],
            "атрибуция_нужна": False,
            "теги_источника": [t.get("name") for t in (d.get("tags") or [])],
            "путь_в_raw": os.path.relpath(dst, HERE),
            "формат_исходника": ext.upper(),
            "размер_исходника_байт": os.path.getsize(dst),
            "sha256_raw": sha256(dst),
            "длительность_исходника_с": round(probe(dst) or 0, 4),
        }
        got[imya] = rec
        json.dump(got, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{imya}: {rec['длительность_исходника_с']} с, {rec['размер_исходника_байт']} Б", file=sys.stderr)
        time.sleep(0.4)
    json.dump(got, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ИТОГО:", sum(1 for v in got.values() if v.get("исход") == "скачан"), "скачано", file=sys.stderr)


if __name__ == "__main__":
    main()
