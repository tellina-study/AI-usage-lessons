"""Замер (б).1 Кейса 4 — разбор сырых байтов ответа шлюза на сигнатуры манифеста/C2PA/EXIF/XMP.
Не полагается на какую-либо библиотеку C2PA — только структурный разбор контейнера (PNG-чанки
/ JPEG-сегменты) и поиск байтовых сигнатур. Честная оговорка из плана §4.2 п.1: если ничего не
найдено, это может значить и "манифеста нет", и "шлюз/base64-доставка его срезали" — разбор
этого скрипта сам по себе не различает два случая (различение — в manifest-gen-log.json,
где видно что отдаёт шлюз напрямую, без локальной пересборки).
"""
import json
import struct
import sys

SIGNATURES = [b"c2pa", b"C2PA", b"jumb", b"JUMB", b"urn:uuid", b"caBX", b"XML:com.adobe.xmp",
              b"http://ns.adobe.com/xap/"]


def png_chunks(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    chunks = []
    pos = 8
    while pos < len(data) - 8:
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8].decode("latin1")
        chunks.append((ctype, length))
        pos += 8 + length + 4  # length + type + data + crc
    return chunks


def jpeg_segments(data):
    if data[:2] != b"\xff\xd8":
        return None
    segs = []
    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9):  # SOI/EOI, no length field
            pos += 2
            continue
        if 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        if pos + 4 > len(data):
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        segs.append((hex(marker), length))
        if marker == 0xDA:  # start of scan — rest is entropy-coded data
            break
        pos += 2 + length
    return segs


def byte_signature_scan(data):
    found = {}
    for sig in SIGNATURES:
        idx = data.find(sig)
        found[sig.decode("latin1")] = idx
    return found


def inspect(path):
    with open(path, "rb") as f:
        data = f.read()
    report = {"path": path, "n_bytes": len(data)}
    report["byte_signatures"] = {k: v for k, v in byte_signature_scan(data).items() if v != -1}
    chunks = png_chunks(data)
    if chunks is not None:
        report["container"] = "png"
        report["png_chunks"] = [c for c, _ in chunks]
    else:
        segs = jpeg_segments(data)
        if segs is not None:
            report["container"] = "jpeg"
            report["jpeg_segments"] = segs
        else:
            report["container"] = "unknown"
    try:
        from PIL import Image
        im = Image.open(path)
        report["pillow_info_keys"] = list(im.info.keys())
    except Exception as e:
        report["pillow_error"] = str(e)
    return report


def main():
    paths = sys.argv[1:]
    out = [inspect(p) for p in paths]
    print(json.dumps(out, ensure_ascii=False, indent=2))
    with open("manifest-bytes-report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
