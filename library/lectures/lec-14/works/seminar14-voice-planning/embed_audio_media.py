#!/usr/bin/env python3
"""Embed seminar audio in the PPTX via a LibreOffice UNO listener, then repair OOXML media links."""
from pathlib import Path
import re
from urllib.parse import unquote, urlparse
from zipfile import ZIP_DEFLATED, ZipFile
import uno
from com.sun.star.beans import PropertyValue
from lxml import etree

ROOT = Path(__file__).resolve().parent
PPTX = ROOT / "seminar14.pptx"
AUDIO = {
    2: [("assets/audio/chameleon/01-hameleon-final-with-sfx.wav", "Финальный Хамелеон")],
    4: [
        ("assets/audio/comparison/chameleon-opening-emotion-voxcpm2.wav", "VoxCPM2: первые две фразы и эмоциональная реплика"),
        ("assets/audio/comparison/chameleon-opening-emotion-silero.wav", "Silero EUGENE: первые две фразы и эмоциональная реплика"),
        ("assets/audio/comparison/chameleon-opening-emotion-espeech.wav", "ESpeech: первые две фразы и эмоциональная реплика"),
    ],
    6: [
        ("assets/audio/comparison/voxcpm-prompt-no-description-normalized.wav", "VoxCPM2: без описания"),
        ("assets/audio/comparison/voxcpm-prompt-short-description-normalized.wav", "VoxCPM2: короткая общая инструкция"),
        ("assets/audio/comparison/voxcpm-prompt-full-description-normalized.wav", "VoxCPM2: полное описание"),
    ],
    9: [
        ("assets/audio/chameleon/roles/normalized/bit-001-narrator-normalized.wav", "Рассказчик"),
        ("assets/audio/chameleon/roles/normalized/bit-005-khryukin-normalized.wav", "Хрюкин"),
        ("assets/audio/chameleon/roles/normalized/bit-014-eldyrin-normalized.wav", "Елдырин"),
        ("assets/audio/chameleon/roles/normalized/bit-024-ochumelov-normalized.wav", "Очумелов"),
        ("assets/audio/chameleon/roles/normalized/bit-038-crowd-normalized.wav", "Толпа"),
    ],
    8: [("assets/audio/chameleon/long/01-ochumelov-long-one-instruction-no-reference.wav", "Длинная реплика: одна инструкция, без референса")],
    10: [("assets/audio/chameleon/long/02-ochumelov-chunks-no-reference.wav", "Чанки Очумелова без референса")],
    11: [("assets/audio/chameleon/long/03-ochumelov-chunks-with-reference.wav", "Сборка чанков с голосовым референсом")],
    13: [
        ("assets/audio/stress/silero-zamok-without-plus.wav", "Silero: без маркера ударения"),
        ("assets/audio/stress/silero-zamok-with-plus.wav", "Silero: с маркером ударения"),
    ],
    16: [("assets/audio/author-voice/levko-voice-clone-seminar14.wav", "Клонированный голос преподавателя")],
}
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
R_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P14 = "{http://schemas.microsoft.com/office/powerpoint/2010/main}"
P_NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main", "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def prop(name, value):
    item = PropertyValue()
    item.Name = name
    item.Value = value
    return item


def add_audio_shapes():
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    ctx = resolver.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext")
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(str(PPTX)), "_blank", 0, (prop("Hidden", True),))
    count = 0
    for slide_number, files in AUDIO.items():
        page = doc.getDrawPages().getByIndex(slide_number - 1)
        for path, title in files:
            source = ROOT / path
            if not source.is_file():
                raise FileNotFoundError(source)
            shape = doc.createInstance("com.sun.star.presentation.MediaShape")
            shape.MediaURL = uno.systemPathToFileUrl(str(source))
            shape.MediaMimeType = "audio/wav"
            shape.Title = title
            shape.Description = title + " · встроенное аудио; нажмите для воспроизведения"
            shape.SoundOn = True
            page.add(shape)
            count += 1
    doc.storeAsURL(uno.systemPathToFileUrl(str(PPTX)), (prop("FilterName", "Impress MS PowerPoint 2007 XML"), prop("Overwrite", True)))
    doc.close(True)
    return count


def package_audio():
    with ZipFile(PPTX) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}

    media_by_source = {}
    rel_count = 0
    for rel_name, data in list(files.items()):
        if not (rel_name.startswith("ppt/slides/_rels/") and rel_name.endswith(".rels")):
            continue
        root = etree.fromstring(data)
        changed = False
        for rel in root:
            if not (rel.get("Type", "").endswith("/audio") or rel.get("Type", "").endswith("/media")):
                continue
            target = rel.get("Target", "")
            if not target.startswith("file:"):
                continue
            source = Path(unquote(urlparse(target).path))
            if source not in media_by_source:
                part = f"ppt/media/audio{len(media_by_source) + 1}.wav"
                media_by_source[source] = part
                files[part] = source.read_bytes()
            rel.set("Target", "../media/" + Path(media_by_source[source]).name)
            rel.attrib.pop("TargetMode", None)
            changed = True
            rel_count += 1
        if changed:
            files[rel_name] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    # PowerPoint treats p14:media with r:link as external media. Embedded audio must use r:embed.
    for name, data in list(files.items()):
        if not (name.startswith("ppt/slides/slide") and name.endswith(".xml")):
            continue
        root = etree.fromstring(data)
        for media in root.iter(P14 + "media"):
            linked = media.attrib.pop(R_NS + "link", None)
            if linked:
                media.set(R_NS + "embed", linked)
        match = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", name)
        if match is None:
            files[name] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            continue
        slide_number = int(match.group(1))
        pics = root.xpath('//p:pic[p:nvPicPr/p:cNvPr[contains(@descr,"встроенное аудио")]]', namespaces=P_NS)
        for index, pic in enumerate(pics):
            xfrm = pic.find("p:spPr/a:xfrm", namespaces=P_NS)
            if xfrm is None:
                continue
            offset = xfrm.find("a:off", namespaces=P_NS)
            extent = xfrm.find("a:ext", namespaces=P_NS)
            if slide_number == 4:
                x_positions = [3749040, 7443216, 11137392]
                offset.set("x", str(x_positions[index]))
                offset.set("y", "1983744")
                extent.set("cx", "274320")
                extent.set("cy", "274320")
            elif slide_number == 6:
                x_positions = [822960, 4495824, 8199120]
                offset.set("x", str(x_positions[index]))
                offset.set("y", "2895600")
                extent.set("cx", "365760")
                extent.set("cy", "365760")
            elif slide_number == 9:
                offset.set("x", "11094720")
                offset.set("y", str(2529840 + index * 621792))
                extent.set("cx", "365760")
                extent.set("cy", "365760")
            elif slide_number == 13:
                x_positions = [914400, 6400800]
                offset.set("x", str(x_positions[index]))
                offset.set("y", "1828800")
                extent.set("cx", "365760")
                extent.set("cy", "365760")
            else:
                offset.set("x", str(9144000 + index * 410000))
                offset.set("y", "1510000")
                extent.set("cx", "365760")
                extent.set("cy", "365760")
        files[name] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    types = etree.fromstring(files["[Content_Types].xml"])
    ct_ns = "{http://schemas.openxmlformats.org/package/2006/content-types}"
    wav_type = next((node for node in types if node.get("Extension") == "wav"), None)
    if wav_type is None:
        wav_type = etree.SubElement(types, ct_ns + "Default")
        wav_type.set("Extension", "wav")
    wav_type.set("ContentType", "audio/wav")
    files["[Content_Types].xml"] = etree.tostring(types, xml_declaration=True, encoding="UTF-8", standalone=True)

    temporary = PPTX.with_suffix(".tmp.pptx")
    with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    temporary.replace(PPTX)

    # Verify every slide media relation resolves to a packaged WAV and p14 uses embed references.
    with ZipFile(PPTX) as archive:
        names = set(archive.namelist())
        embedded = [name for name in names if name.startswith("ppt/media/audio") and name.endswith(".wav")]
        if len(embedded) != len(media_by_source):
            raise RuntimeError(f"Expected {len(media_by_source)} embedded audio files, found {len(embedded)}")
        for name in names:
            if not (name.startswith("ppt/slides/_rels/") and name.endswith(".rels")):
                continue
            rels = etree.fromstring(archive.read(name))
            for rel in rels:
                if rel.get("Type", "").endswith(("/audio", "/media")):
                    if rel.get("TargetMode") == "External":
                        raise RuntimeError(f"External audio link remains in {name}")
                    if not rel.get("Target", "").startswith("../media/audio"):
                        raise RuntimeError(f"Unexpected audio target in {name}: {rel.get('Target')}")
        for number in (2, 4, 6, 9, 8, 10, 11, 13, 16):
            slide = etree.fromstring(archive.read(f"ppt/slides/slide{number}.xml"))
            if not slide.xpath("//p14:media[@r:embed]", namespaces={"p14": P14[1:-1], "r": R_NS[1:-1]}):
                raise RuntimeError(f"Missing embedded media reference on slide {number}")
    return len(media_by_source), rel_count


if __name__ == "__main__":
    shape_count = add_audio_shapes()
    unique_count, rel_count = package_audio()
    print(f"Embedded {unique_count} WAV files in {shape_count} media objects ({rel_count} relationships).")
