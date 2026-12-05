"""Шаг 4 (§3.2) — разбор файла после каждого способа: EXIF, XMP, встроенная
миниатюра (и видна ли в ней номер). Инструментарий — Pillow + piexif + ручной
разбор байтов (exiftool на машине нет, §0.3 плана).

Работает и с PNG (ответы способа B приходят PNG от шлюза — свой набор чанков:
eXIf, iTXt/XML:com.adobe.xmp), и с JPEG (APPn-сегменты).
"""
import json
import os

import piexif
from PIL import Image

RAW = os.path.join(os.path.dirname(__file__), "raw")


def find_app1_segments(data, marker_needle):
    """Возвращает список (offset, length, payload) APP1-сегментов JPEG, чей payload
    начинается с marker_needle (b'Exif\\x00\\x00' или XMP-идентификатор)."""
    out = []
    i = 2
    while i < len(data) - 4:
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        if marker == 0xDA:  # Start of Scan — дальше идут данные изображения, стоп
            break
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        payload = data[i + 4:i + 2 + seg_len]
        if marker == 0xE1 and payload.startswith(marker_needle):
            out.append((i, seg_len, payload))
        i += 2 + seg_len
    return out


def check_jpeg(path):
    with open(path, "rb") as f:
        data = f.read()
    result = {"format": "jpeg", "file": os.path.basename(path), "size_bytes": len(data)}

    xmp_segs = find_app1_segments(data, b"http://ns.adobe.com/xap/1.0/\x00")
    result["xmp_present"] = len(xmp_segs) > 0
    if xmp_segs:
        xml = xmp_segs[0][2][len(b"http://ns.adobe.com/xap/1.0/\x00"):]
        result["xmp_snippet"] = xml.decode("utf-8", errors="replace")[:200]

    try:
        exif_dict = piexif.load(path)
        has_0th = len(exif_dict.get("0th", {})) > 0
        has_exif = len(exif_dict.get("Exif", {})) > 0
        thumb = exif_dict.get("thumbnail")
        result["exif_0th_present"] = has_0th
        result["exif_ifd_present"] = has_exif
        result["thumbnail_present"] = thumb is not None
        if has_0th:
            soft = exif_dict["0th"].get(piexif.ImageIFD.Software)
            desc = exif_dict["0th"].get(piexif.ImageIFD.ImageDescription)
            result["software_tag"] = soft.decode("utf-8", "replace") if soft else None
            result["image_description_tag"] = desc.decode("utf-8", "replace") if desc else None
        if thumb:
            thumb_path = path + ".thumb.jpg"
            with open(thumb_path, "wb") as tf:
                tf.write(thumb)
            result["thumbnail_saved_to"] = os.path.basename(thumb_path)
            result["thumbnail_bytes"] = len(thumb)
    except Exception as e:
        result["exif_0th_present"] = False
        result["exif_ifd_present"] = False
        result["thumbnail_present"] = False
        result["piexif_error"] = str(e)

    return result


def check_png(path):
    with open(path, "rb") as f:
        data = f.read()
    result = {"format": "png", "file": os.path.basename(path), "size_bytes": len(data)}
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    i = 8
    chunks = []
    while i < len(data) - 8:
        length = int.from_bytes(data[i:i + 4], "big")
        ctype = data[i + 4:i + 8].decode("ascii", errors="replace")
        chunks.append((ctype, length))
        i += 8 + length + 4  # length + type + data + crc
        if ctype == "IEND":
            break
    result["chunks"] = [c[0] for c in chunks]
    result["exif_0th_present"] = "eXIf" in result["chunks"]
    result["exif_ifd_present"] = "eXIf" in result["chunks"]
    result["c2pa_cabx_present"] = "caBX" in result["chunks"]  # C2PA-манифест (Кейс 4, не наш фокус)
    result["xmp_present"] = "iTXt" in result["chunks"]  # грубая проверка; уточняем ниже
    # iTXt может быть не-XMP (напр. обычный tEXt-аналог) — проверим содержимое ключа
    xmp_found = False
    j = 8
    while j < len(data) - 8:
        length = int.from_bytes(data[j:j + 4], "big")
        ctype = data[j + 4:j + 8].decode("ascii", errors="replace")
        payload = data[j + 8:j + 8 + length]
        if ctype == "iTXt" and payload.startswith(b"XML:com.adobe.xmp"):
            xmp_found = True
        j += 8 + length + 4
        if ctype == "IEND":
            break
    result["xmp_present"] = xmp_found
    result["thumbnail_present"] = False  # PNG не несёт стандартного IFD1-превью
    return result


def check_file(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".jpg", ".jpeg"):
        return check_jpeg(path)
    if ext == ".png":
        return check_png(path)
    raise ValueError(f"неизвестное расширение: {path}")


FILES = [
    ("A: пикселизация", os.path.join(RAW, "easy_a_pixelated.png")),
    ("A: пикселизация (трудный)", os.path.join(RAW, "hard_a_pixelated.jpg")),
    ("A: blur (трудный)", os.path.join(RAW, "hard_a_blurred.jpg")),
    ("B: gemini-3.1-flash (лёгкий)", os.path.join(RAW, "b_easy_google_gemini-3.1-flash-image.png")),
    ("B: gpt-5.4-image-2 (лёгкий)", os.path.join(RAW, "b_easy_openai_gpt-5.4-image-2.png")),
    ("B: gemini-3.1-flash (трудный)", os.path.join(RAW, "b_hard_google_gemini-3.1-flash-image.png")),
    ("C: заливка+снятие (лёгкий)", os.path.join(RAW, "easy_c_filled.png")),
    ("C: заливка+снятие (трудный)", os.path.join(RAW, "hard_c_filled.jpg")),
    ("исходник (для сравнения)", os.path.join(RAW, "hard_full.jpg")),
]


if __name__ == "__main__":
    results = []
    for label, path in FILES:
        if not os.path.exists(path):
            print(f"{label}: ФАЙЛ НЕ НАЙДЕН ({path}) — пропуск")
            continue
        r = check_file(path)
        r["label"] = label
        results.append(r)
        print(f"\n=== {label} ({r['file']}, {r['format']}) ===")
        print(f"  EXIF 0th present: {r.get('exif_0th_present')}")
        print(f"  EXIF IFD present: {r.get('exif_ifd_present')}")
        print(f"  XMP present:      {r.get('xmp_present')}")
        print(f"  Thumbnail present:{r.get('thumbnail_present')}")
        if r.get("thumbnail_saved_to"):
            print(f"  -> миниатюра извлечена в raw/{r['thumbnail_saved_to']}")

    with open(os.path.join(RAW, "metadata_check.json"), "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\nПолный отчёт в raw/metadata_check.json")
