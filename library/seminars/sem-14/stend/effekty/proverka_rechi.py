"""
Замер 8 (issue #383): проверка скачанных эффектов на РАЗБОРЧИВУЮ ЧУЖУЮ РЕЧЬ.

Зачем. Библиотека оформления уже отклонила кандидата `weekend.wav` именно за
мужской голос с английскими словами: наложение чужой разборчивой речи на русский
текст Чехова недопустимо. Для толпы и базара это главный риск — почти любая
запись толпы снята в какой-то стране и на каком-то языке.

Как. faster-whisper `small`, int8, ОБЯЗАТЕЛЬНО с `vad_filter=True` — без него
модель сочиняет на неречевом звуке и сочиняет правдоподобно (notes/mcp-limitations.md
[#383-9]: на джингле выдала `www.mooji.org`). Прогон делается дважды: `language=None`
(автоопределение — что это за язык вообще) и с VAD. Результат — не вердикт, а
материал для вердикта: разборчивые слова в выдаче = повод слушать и, скорее всего,
отклонять; пусто = разборчивой речи нет.

Запускать ИЗ каталога stend с HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 ([#383-7]).
"""
import json, os, signal, sys, time
from faster_whisper import WhisperModel

PREDEL_S = 300


class Taimaut(Exception):
    pass


def _alarm(s, f):
    raise Taimaut()


def main():
    paths = sys.argv[1:]
    signal.signal(signal.SIGALRM, _alarm)
    t0 = time.time()
    m = WhisperModel("small", device="cpu", compute_type="int8")
    out = {"_модель": "faster-whisper small, cpu, int8",
           "_загрузка_модели_с": round(time.time() - t0, 2),
           "_vad_filter": True,
           "_почему_vad": "без VAD модель сочиняет на неречевом звуке ([#383-9])"}
    for path in paths:
        t1 = time.time()
        signal.alarm(PREDEL_S)
        try:
            segs, info = m.transcribe(path, beam_size=5, vad_filter=True)
            segs = list(segs)
            signal.alarm(0)
            out[path] = {
                "исход": "готово",
                "сегментов_речи": len(segs),
                "текст": " ".join(x.text.strip() for x in segs)[:600],
                "язык_определён_как": info.language,
                "вероятность_языка": round(info.language_probability, 4),
                "секунд_речи": round(sum(x.end - x.start for x in segs), 2),
                "время_с": round(time.time() - t1, 2),
            }
        except Taimaut:
            signal.alarm(0)
            out[path] = {"исход": f"таймаут {PREDEL_S} с", "время_с": round(time.time() - t1, 2)}
        except Exception as exc:  # noqa: BLE001
            signal.alarm(0)
            out[path] = {"исход": f"ошибка: {exc}"}
        print(f"  {os.path.basename(path)}: сегментов "
              f"{out[path].get('сегментов_речи')}, «{(out[path].get('текст') or '')[:90]}»",
              file=sys.stderr)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
