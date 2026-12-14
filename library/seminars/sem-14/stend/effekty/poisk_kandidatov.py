"""
Замер 8 (issue #383): поиск кандидатов CC0 на эффекты под «Хамелеона».

Путь ровно тот же, что у библиотеки оформления (stend/oformlenie/README.md §6):
Openverse (license=cc0) -> прямая CDN-ссылка на превью Freesound. Здесь — только
ПОИСК и сбор карточек; скачивание и детальная сверка лицензии — следующим шагом
(skachat.py), по образцу oformlenie/proishozhdenie.json.
"""
import json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "poisk", "kandidaty.json")
UA = "sem14-stend-effekty/1.0 (course material research)"

ROLI = {
    "kriki_lyudey":   ["crowd shouting", "people shouting", "angry crowd voices", "man shouting"],
    "gul_tolpy":      ["crowd murmur", "crowd ambience talking", "people talking background crowd"],
    "kashel":         ["cough", "man coughing", "coughing"],
    "sobachiy_vizg":  ["dog yelp", "dog whine", "puppy whimper", "dog squeal"],
    "sobachiy_lay":   ["dog barking", "small dog bark"],
    "shagi":          ["footsteps gravel", "footsteps boots walking", "footsteps dirt"],
    "bazarnyy_shum":  ["market ambience", "marketplace crowd", "street market ambience"],
}


def search(q, page_size=12):
    url = ("https://api.openverse.org/v1/audio/?"
           + urllib.parse.urlencode({"q": q, "license": "cc0", "page_size": page_size}))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    res = {}
    for rol, queries in ROLI.items():
        res[rol] = []
        for q in queries:
            try:
                d = search(q)
            except Exception as ex:
                print(f"{rol} / {q}: ОШИБКА {ex}", file=sys.stderr)
                continue
            for it in d.get("results", []):
                res[rol].append({
                    "запрос": q,
                    "openverse_id": it.get("id"),
                    "название": it.get("title"),
                    "автор": it.get("creator"),
                    "лицензия": f"{it.get('license')} {it.get('license_version')}",
                    "провайдер": it.get("provider"),
                    "url_превью": it.get("url"),
                    "страница": it.get("foreign_landing_url"),
                    "теги": [t.get("name") for t in (it.get("tags") or [])],
                    "размер_байт": it.get("filesize"),
                    "тип": it.get("filetype"),
                    "длительность_мс": it.get("duration"),
                })
            print(f"{rol} / {q}: {len(d.get('results', []))} шт (всего {d.get('result_count')})",
                  file=sys.stderr)
            time.sleep(0.5)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ИТОГО ролей:", len(res), "кандидатов:", sum(len(v) for v in res.values()), file=sys.stderr)


if __name__ == "__main__":
    main()
