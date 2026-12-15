---
семинар: 14
kejs: 4
part: 1
parts: 2
title: "Кейс 4 — обзор, часть 1: рецепты склейки ffmpeg, установка без root, диалоговый синтез"
issue: 383
knowledge_cutoff_agent: "январь 2026"
today: "2026-12-12"
method: >
  Прямое чтение первичных источников через `curl -sL` (документация ffmpeg, GitHub/Hugging Face
  карточки моделей синтеза, страницы лицензий) предпочтительно перед WebFetch/WebSearch —
  платформенное ограничение [#225-1] (суммаризация длинных страниц через вспомогательную модель
  документированно выдумывает детали). Где использован WebFetch/WebSearch, это помечено явно.
status: >
  Часть 1 из 2 (лимит 600 строк на файл, см. CLAUDE.md «Document Size Limit»). Часть 2 —
  `kejs-4-obzor-part2.md` (§5 машинная проверка, §6 требования площадок/закона, §7 граница
  оркестратора n8n, §8 провалы, §9 выводы для плана, §10 пробелы, §11 источники).
---

# Кейс 4 — обзор: сборка выпуска (подкаст и аудиокнига) — часть 1

Отчёт готовится по заданию к Кейсу 4 Семинара 14 (`library/seminars/sem-14/ARCHITECTURE.md` §4,
§7). Каждое утверждение помечено: **прямое чтение** (первичный источник открыт и процитирован
дословно в этой сессии) / **поиск** (из вторичного источника, первичный не открывался) /
**не подтверждено** (не удалось проверить, пробел называется прямо). Выдумывать запрещено.

**Карта отчёта (2 части, см. CLAUDE.md «Document Size Limit» — файл >600 строк обязан
делиться):** §1 Что проверялось · §2 Рецепты ffmpeg · §3 Установка без root · §4 Диалоговый
синтез — **эта часть**; §5 Машинная проверка · §6 Требования площадок/закона · §7 Граница
оркестратора (n8n) · §8 Провалы · §9 Выводы для плана · §10 Пробелы · §11 Источники — см.
[`kejs-4-obzor-part2.md`](kejs-4-obzor-part2.md).

---

## 1. Что проверялось и чем

Метод — прямое чтение (`curl -sL`, иногда с конвертацией HTML→текст через `python3` без прохода
через суммаризирующую модель), для каждого раздела отдельно. Порядок разделов ниже — по
приоритету координатора (не по порядку исходного задания): граница оркестратора → рецепты
ffmpeg → машинная проверка и маркировка → диалоговый синтез → требования площадок/закона и
провалы.

---


---

## 2. Рецепты склейки: громкость, автоприглушение, кроссфейды, главы и метаданные

*Состояние: прямое чтение официальной документации ffmpeg — `ffmpeg.org/ffmpeg-filters.html`
(раздел 8, фильтры `loudnorm`, `sidechaincompress`, `acrossfade`, `silencedetect`, `ebur128`,
`concat`), `ffmpeg.org/ffmpeg-formats.html` (разделы «3.6 concat», «4.33 ffmetadata», «5
Metadata», «4.66 mp3», опции `mov,mp4,m4a`-мьюксера), и исходный код `libavfilter/af_loudnorm.c`
(ветка `master`, `github.com/FFmpeg/FFmpeg`) — для точных имён полей JSON-вывода двухпроходного
`loudnorm`, которых нет в тексте самой страницы документации.*

### 2.1 Выравнивание громкости по EBU R128 — `loudnorm`, двухпроходный режим

Документация описывает фильтр так: «EBU R128 loudness normalization. Includes both dynamic and
linear normalization modes. Support for both single pass (livestreams, files) and double pass
(files) modes.» Опции (дословно, с диапазонами): `I`/`i` — целевая интегральная громкость
(диапазон -70.0…-5.0, по умолчанию **-24.0**), `LRA`/`lra` — целевой диапазон громкости (1.0…50.0,
по умолчанию 7.0), `TP`/`tp` — максимальный истинный пик (-9.0…+0.0, по умолчанию -2.0),
`linear` — включает линейную нормализацию (по умолчанию `true`, но требует все четыре
`measured_*` и откатывается на динамический режим, если целевой `LRA` меньше измеренного или
изменение громкости привело бы к превышению целевого пика).

**Проход 1 — анализ (ничего не меняет в файле, только измеряет):**

```bash
ffmpeg -i vypusk.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2> pass1.log
```

Вывод — JSON-блок в stderr. Точные имена полей (подтверждено прямым чтением
`libavfilter/af_loudnorm.c`, строки 883–894 исходника, а не только текста страницы
документации, где даны только имена опций фильтра, не имена полей JSON):

```json
{
  "input_i" : "-27.43",
  "input_tp" : "-6.21",
  "input_lra" : "8.30",
  "input_thresh" : "-38.10",
  "output_i" : "-16.00",
  "output_tp" : "-1.50",
  "output_lra" : "11.00",
  "output_thresh" : "-27.20",
  "normalization_type" : "dynamic",
  "target_offset" : "0.70"
}
```

**Проход 2 — применение измеренных значений (линейная нормализация, без повторного «на слух»
пересчёта):**

```bash
ffmpeg -i vypusk.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:\
measured_I=-27.43:measured_TP=-6.21:measured_LRA=8.30:measured_thresh=-38.10:\
linear=true:print_format=summary -ar 48000 vypusk_norm.wav
```

Значения `measured_I`/`measured_TP`/`measured_LRA`/`measured_thresh` — это `input_i`/`input_tp`/
`input_lra`/`input_thresh` из JSON прохода 1 (имя опции фильтра и имя поля JSON не совпадают
буквально — частый источник ошибки при переносе числа из лога в команду). `-ar 48000` — явный
ресэмплинг на выходе, документация отдельно предупреждает: «the audio stream will be upsampled
to 192 kHz [в динамическом режиме]. Use the -ar option or aresample filter to explicitly set an
output sample rate» — без этого выходной файл может остаться на нестандартной частоте.

**Целевые значения.** Документация фильтра `ebur128` (не `loudnorm`, но та же метрика и тот же
стандарт) содержит прямую рекомендацию по площадкам, процитированную целиком: «The green area
marks a +/- 1LU target range around the target loudness (**-23LUFS by default, unless modified
through target**)… the default value of **-23LUFS as specified by EBU R128**. However, **material
published online may prefer a level of -16LUFS (e.g. for use with podcasts or video
platforms)**.» Это прямая, а не предположенная рекомендация -16 LUFS для подкастов — из
собственной документации ffmpeg, не из стороннего блога. Для `TP` типичная практика — не выше
-1…-2 dBTP (значение по умолчанию у `loudnorm` — ровно -2.0), чтобы оставить запас на
перекодирование в lossy-формат после нормализации.

**Аудиокнига — отдельная метрика, не то же самое число.** Выпуск §6 (требования площадок)
проверяет ACX/Audible отдельно: там требование задано в **RMS**, не в LUFS — это разные
измерения (интегральная громкость по модели восприятия EBU R128 против среднеквадратичного
уровня сигнала), и подставлять цифру ACX напрямую в `I=` фильтра `loudnorm` методологически
неверно без отдельного замера RMS. Подробности и точные цифры ACX — §6, не дублируются здесь.

**Измерение без изменения** — тот же стандарт, фильтр `ebur128`:

```bash
ffmpeg -i vypusk.wav -af ebur128=peak=true -f null -
```

Документация: «By default, it logs a message at a frequency of 10Hz with the Momentary loudness
(M), Short-term loudness (S), Integrated loudness (I) and Loudness Range (LRA)» — и с опцией
`peak=true` (режим `true`) дополнительно печатает истинный пик (TPK/FTPK; примечание
документации: «This mode requires a build with libswresample»). Это используется как
проверочный шаг **после** монтажа — число, а не «на слух».

### 2.2 Автоприглушение подкладки под речь — `sidechaincompress`

Документация: «This filter acts like normal compressor but has the ability to compress detected
signal using second input signal… It needs two input streams and returns one output stream.
First input stream will be processed depending on second stream signal.» То есть первый вход —
то, что приглушается (подкладка), второй вход — сигнал-триггер (голос); компрессия первого
входа управляется громкостью второго.

Параметры (дословно): `threshold` — порог второго (голосового) сигнала, при превышении которого
начинается приглушение первого (по умолчанию 0.125, диапазон 0.00097563–1); `ratio` — степень
приглушения (по умолчанию 2, диапазон 1–20); `attack`/`release` — скорость входа/выхода из
приглушения в миллисекундах (по умолчанию 20/250 мс); `makeup` — компенсирующее усиление после
обработки; `detection` — `rms` (по умолчанию, «mainly smoother») или `peak`.

**Полный рабочий пример — дословно из документации** (раздел 8.105.2 Examples): «Full ffmpeg
example taking 2 audio inputs, 1st input to be compressed depending on the signal of 2nd input
and later compressed signal to be merged with 2nd input»:

```bash
ffmpeg -i podkladka.flac -i golos.flac -filter_complex \
  "[1:a]asplit=2[sc][mix];[0:a][sc]sidechaincompress[compr];[compr][mix]amerge" \
  vypusk.flac
```

Разбор синтаксиса: `[1:a]asplit=2[sc][mix]` — голосовой вход (`1:a`) дублируется на два потока:
один (`sc`) идёт триггером в `sidechaincompress`, второй (`mix`) — для финального сведения.
`[0:a][sc]sidechaincompress[compr]` — подкладка (`0:a`) приглушается по сигналу `sc`.
`[compr][mix]amerge` — приглушённая подкладка сводится с голосом в общий поток.

### 2.3 Кроссфейды — `acrossfade`

Документация: «Apply cross fade from one input audio stream to another input audio stream. The
cross fade is applied for specified duration near the end of first stream.» Параметры: `duration`/
`d` — длительность эффекта (если задана, перекрывает `nb_samples`); `overlap`/`o` — перекрывать
ли конец первого потока с началом второго (по умолчанию включено); `curve1`/`curve2` — форма
кривой перехода для каждого потока (типы те же, что у фильтра `afade`).

**Два примера дословно из документации:**

```bash
# кроссфейд 10 секунд, экспоненциальные кривые на обоих потоках
ffmpeg -i first.flac -i second.flac -filter_complex \
  acrossfade=d=10:c1=exp:c2=exp output.flac

# то же, но без перекрытия потоков
ffmpeg -i first.flac -i second.flac -filter_complex \
  acrossfade=d=10:o=0:c1=exp:c2=exp output.flac

# склейка трёх фрагментов с кроссфейдом между каждой парой
ffmpeg -i first.flac -i second.flac -i third.flac -filter_complex \
  acrossfade=n=3 output.flac
```

### 2.4 Паузы и склейка — `concat` (фильтр и демьюксер), вставка тишины

**Фильтр `concat`** (раздел 20.9, для случая, когда нужна перекодировка или фрагменты разного
формата): «Concatenate audio and video streams, joining them together one after the other… All
segments must have the same number of streams of each type.» Пример только для аудио (по
документации, адаптирован под обозначения реплик):

```bash
ffmpeg -i replika1.wav -i replika2.wav -i replika3.wav -filter_complex \
  "[0:a][1:a][2:a]concat=n=3:v=0:a=1[out]" -map "[out]" vypusk.wav
```

Документация отдельно предупреждает: «Related streams do not always have exactly the same
duration… The concat filter will use the duration of the longest stream in each segment… and if
necessary pad shorter audio streams with silence» и «For this filter to work correctly, all
segments must start at timestamp 0.»

**Демьюксер `concat`** (раздел 3.6 `ffmpeg-formats.html`, для случая, когда все файлы — один и
тот же кодек/параметры, и перекодирование не нужно — быстрее и без потери качества): «Virtual
concatenation script demuxer. This demuxer reads a list of files and other directives from a
text file.» Файл-список (`filelist.txt`):

```
ffconcat version 1.0
file 'jingl.wav'
file 'replika1.wav'
file 'replika2.wav'
file 'podkladka-fade.wav'
```

```bash
ffmpeg -f concat -safe 0 -i filelist.txt -c copy vypusk.wav
```

(`-safe 0` разрешает пути вне каталога списка; без перекодирования — `-c copy` — работает только
если все входные файлы физически в одном кодеке/частоте/битности).

**Вставка паузы заданной длительности** — генератор тишины `anullsrc` (стандартный источник
ffmpeg, не из цитированного фрагмента документации фильтров выше, но тот же принцип filter-графа):

```bash
ffmpeg -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=48000 \
  -t 1.5 pauza_1500ms.wav
```

— создаёт 1.5 секунды цифровой тишины, которую затем включают в список `concat` между репликами
как обычный файл.

### 2.5 Главы и метаданные

**Формат файла глав — `ffmetadata`** (раздел «5 Metadata» `ffmpeg-formats.html`, дословно):
«FFmpeg is able to dump metadata from media files into a simple UTF-8-encoded INI-like text file
and then load it back using the metadata muxer/demuxer.» Структура (дословный пример из
документации, раздел целиком процитирован):

```
;FFMETADATA1
title=glava kursa
artist=nazvanie kursa

[CHAPTER]
TIMEBASE=1/1000
START=0
END=60000
title=glava \#1
```

«At the beginning of a chapter section there may be an optional timebase… It must be in form
`TIMEBASE=num/den`… If the timebase is missing then start/end times are assumed to be in
nanoseconds.» Специальные символы (`=`, `;`, `#`, `\`, перевод строки) экранируются обратным
слэшем.

**Команда расстановки глав в m4b (аудиокнига):**

```bash
ffmpeg -i audio.m4a -i chapters.txt -map_metadata 1 -codec copy audiobook.m4b
```

Это ровно команда из документации («Reinserting edited metadata information… can be done as:
`ffmpeg -i INPUT -i FFMETADATAFILE -map_metadata 1 -codec copy OUTPUT`»), применённая к
аудиокниге: расширение выходного файла `.m4b` заставляет ffmpeg использовать тот же MOV/MP4
мьюксер, что и для `.m4a`/`.mp4` — подтверждено документацией опций этого мьюксера (раздел про
флаг `disable_chpl`, дословно): «Normally, **both Nero chapters and a QuickTime chapter track**
are written to the file [для контейнеров семейства MOV/MP4]. With this option set, only the
QuickTime chapter track will be written.» То есть главы из `ffmetadata`-файла при выводе в
`.m4b` автоматически попадают в файл **в обоих** форматах (Nero `chpl` и QuickTime chapter
track) без дополнительных флагов — именно то поведение, которое нужно для совместимости
плееров аудиокниг.

**Главы в MP3 через ID3 (CHAP/CTOC) — ffmpeg этого НЕ делает нативно.** Прямое чтение раздела
«4.66 mp3» документации мьюксеров перечисляет исчерпывающе, что именно пишет MP3-мьюксер: ID3v2
заголовок (версии 2.3/2.4, опция `id3v2_version`), прикреплённые изображения как APIC-фреймы,
Xing/LAME-фрейм, легаси ID3v1-хвост (`write_id3v1`). **Фреймы глав ID3v2 (`CHAP`/`CTOC`) в этом
списке не упомянуты ни разу** — ffmpeg не умеет писать главы в MP3 через собственный мьюксер.
Для MP3-глав нужен сторонний инструмент после ffmpeg: `mp3chaps`, `id3v2`-совместимые библиотеки
(например, Python `mutagen`, умеющий писать CHAP/CTOC-фреймы программно) или Mp3Tag (GUI,
Windows/Wine). Для курса это значит: если аудиокнига публикуется в MP3 (не m4b), глава как
навигационная точка требует **второго шага** после ffmpeg, не одной команды.

**Метаданные автора/названия** — опция `-metadata`, пример по аналогии с документированным для
картинки-обложки (раздел «4.66 mp3», дословно): «To attach a picture to an mp3 file select both
the audio and the picture stream with map: `ffmpeg -i input.mp3 -i cover.png -c copy -map 0 -map
1 -metadata:s:v title="Album cover" -metadata:s:v comment="Cover (Front)" out.mp3`» — общий
механизм `-metadata key=value` (глобально) и `-metadata:s:N key=value` (на конкретный поток)
подтверждён этим примером документации; для аудиокниги — `-metadata title="..." -metadata
artist="..." -metadata album="Семинар 14"`.

### 2.6 Детекция обрывов и тишины — `silencedetect`

Документация: «This filter logs a message when it detects that the input audio volume is less
or equal to a noise tolerance value for a duration greater or equal to the minimum detected
noise duration.» Метаданные `lavfi.silence_start`/`lavfi.silence_duration`/`lavfi.silence_end`
проставляются на кадрах — то есть можно программно собрать список всех пауз с точными
тайм-кодами, а не просматривать запись целиком.

**Пример из документации (раздел 8.107.1, дословно):**

```bash
ffmpeg -i silence.mp3 -af silencedetect=noise=0.0001 -f null -
```

(порог задаётся либо в dB с суффиксом — `n=-50dB`, либо напрямую амплитудным отношением, как в
примере выше). Результат — лог в stderr, а не изменённый файл; для автоматической проверки
«нет ли случайного обрыва в середине реплики» этот лог парсится скриптом на пороговые значения
длительности (например, флаг на любую паузу тишины дольше 3 секунд внутри реплики, которая
короче этого по сценарию).

---


---

## 3. Как поставить инструмент склейки на стенд без root — письменный вариант

*Состояние: прямое чтение страниц-источников и HTTP-заголовков файлов (без установки на стенд —
по указанию координатора это отдельно проверяет другой агент; здесь только откуда брать и какая
лицензия.) Проверено 2026-12-12.*

На стенде курса (`ARCHITECTURE.md` §9, `OBZOR-INSTRUMENTOV.md` §1) нет ни `apt`/`sudo`, ни
`ffmpeg`/`sox`/`espeak-ng`. Нужна статическая сборка — бинарник без системной установки,
запускаемый из домашнего каталога через `chmod +x`.

### 3.1 BtbN/FFmpeg-Builds (GitHub Releases) — рекомендуемый вариант

**Прямое чтение** `api.github.com/repos/BtbN/FFmpeg-Builds/releases/latest`: последний релиз
опубликован **2026-12-11** (за сутки до этой проверки — проект активно поддерживается, сборки
идут ежедневно: README репозитория, дословно, «Builds run daily at 12:00 UTC… and are
automatically released on success»). Нужный файл для amd64/x86_64 Linux —
`ffmpeg-master-latest-linux64-gpl.tar.xz`, размер по заголовкам ответа GitHub API —
**64 988 764 байт (≈62 МБ)**; есть более лёгкий `-shared`-вариант (динамически слинкованный,
**≈55 МБ**, но тогда нужны вместе с ним и `.so`-библиотеки из архива, не один файл).

Лицензия — вариант **`gpl`** (README, дословно): «`gpl` Includes all dependencies, even those
that require full GPL instead of just LGPL» — то есть выбор `gpl`-варианта означает лицензию
GPL на сам бинарник целиком (из-за линковки `libx264`/`libx265` и похожих зависимостей); есть и
вариант `lgpl`, «Lacking libraries that are GPL-only. Most prominently libx264 and libx265» — для
задачи курса (кодирование речи/подкаста в MP3/AAC, не видео через x264) `lgpl`-вариант, скорее
всего, достаточен и даёт более мягкую лицензию, но это не проверено отдельно (не смотрела список
кодеков внутри `lgpl`-архива построчно).

Целевая платформа по README: «Linux builds are targetting RHEL/CentOS 8 (glibc-2.28 + linux-4.18)
and anything more recent» — Ubuntu 24.04 (glibc 2.39, ядро 6.8) этому условию удовлетворяет.

Установка без root — распаковка архива и прямой запуск бинарника из `bin/` внутри архива:
`tar xf ffmpeg-master-latest-linux64-gpl.tar.xz && ./ffmpeg-*/bin/ffmpeg -version` — ни `sudo`,
ни запись в системные каталоги не требуются, бинарник статически линкован (кроме `-shared`
варианта).

### 3.2 johnvansickle.com — более известный, но **устаревший на эту дату**

Страница `johnvansickle.com/ffmpeg/` (прямое чтение) прямо называет лицензию: «All static builds
available here are licensed under the **GNU General Public License version 3**.» Страница
объявляет «release: 7.0.2» и «git master: built on 20240629».

**Находка, которую нельзя не назвать прямо:** прямой `curl -sI` на файл
`releases/ffmpeg-release-amd64-static.tar.xz` отдаёт заголовок `last-modified: Sat, 24 Aug 2024`,
размер **41 888 096 байт (≈40 МБ)** — то есть ресурс физически не обновлялся **больше двух лет**
к моменту этой проверки (2026-12-12), хотя сам HTML-текст страницы по-прежнему звучит как
актуальный («here you'll find the **latest** versions»). Для занятия это значит: этот источник
исторически был стандартной рекомендацией (его до сих пор советуют в большинстве гайдов по
статическим сборкам ffmpeg), но на декабрь 2026 он **не самый свежий** — BtbN (§3.1) обновляется
ежедневно, этот — не обновлялся с августа 2024. Лицензия GPLv3 (а не LGPL) совпадает с
`gpl`-вариантом BtbN.

### 3.3 Вариант без бинарника с GitHub — conda-forge/micromamba (не проверено прямым чтением
страницы пакета в этой сессии)

**Не подтверждено прямым чтением** в рамках этого отчёта (ограничение по времени на эту сессию):
`micromamba` — однофайловый бинарник-пакетный менеджер, устанавливаемый в домашний каталог без
root, умеет ставить пакет `ffmpeg` из канала `conda-forge` целиком пользовательским профилем
(`micromamba install ffmpeg -c conda-forge`). Это упомянуто как теоретически рабочий путь по
общим знаниям об экосистеме conda-forge, **не проверено** в этой сессии прямым чтением страницы
пакета/лицензии — если курс решит пойти этим путём, лицензию и актуальную версию нужно сверить
отдельно перед использованием на кадре.

### 3.4 Рекомендация

Для стенда без root — **BtbN `gpl`-сборка** (§3.1): свежая (вчерашняя на дату проверки), точный
размер и лицензия подтверждены прямым чтением API GitHub и README репозитория, целевая glibc/ядро
подходят под Ubuntu 24.04. johnvansickle (§3.2) — рабочий запасной вариант с той же лицензией
(GPLv3), но подать его как «последнюю» сборку на кадре было бы фактической ошибкой — он не
обновлялся больше двух лет.

---


---

## 4. Диалоговый синтез: таблица (лицензия · русский · длина · железо · сверка)

*Состояние: прямое чтение README и `LICENSE` файлов через `curl -sL raw.githubusercontent.com`,
карточек моделей на Hugging Face, и GitHub API (`archived`, `pushed_at`) для проверки
актуальности. Проверено 2026-12-12.*

| Модель | Лицензия | Русский | Длина/говорящие | Железо | Сверка выхода |
|---|---|---|---|---|---|
| **MOSS-TTSD v1.0** (OpenMOSS) | **Apache 2.0** | **Да** — явно в таблице из 20 языков README | 1–5 говорящих, до **60 минут** в одной сессии | 8B параметров; GPU-ориентирована (flash-attn/SGLang), CPU — технически есть в коде (`device = "cuda" if … else "cpu"`), но без замеренной скорости | Нет встроенного транскрипта/таймстемпов; собственная оценка модели — внешний forced alignment (MMS-FA) + speaker embedding (wespeaker) |
| **VibeVoice-TTS** (Microsoft) | **MIT** | **Нет** — прямая цитата модели-карточки: «the model is trained only on English and Chinese data; outputs in other languages are unsupported» | до **90 минут**, до **4 говорящих** | VRAM не названа числом в README | Нет транскрипта на выходе; у Microsoft есть отдельный продукт VibeVoice-ASR для сверки, но это другой шаг |
| **Dia** (Nari Labs, 1.6B) | **Apache 2.0** | **Нет** — прямая цитата: «The model only supports English generation at the moment» | 2 говорящих (`[S1]`/`[S2]`), фиксировано | Только GPU: «Dia has been tested on only GPUs (pytorch 2.0+, CUDA 12.6). CPU support is to be added soon»; VRAM ≈4.4 ГБ (bfloat16/float16) | Нет транскрипта/таймстемпов на выходе |
| **MoonCast** | **MIT** | **Не упомянут вообще** — в README нет раздела о языках, только `zh_`/`en_` скрипты генерации сценария | явного числа длины нет; по структуре файлов — 2 голоса (host/guest) | Нужен GPU (`flash-attn`, `CUDA_VISIBLE_DEVICES`); CPU-путь не упомянут | Нет транскрипта/таймстемпов |
| **OpenRouter — multi-speaker TTS** (агрегатор) | по модели у каждого провайдера своя | **Gemini TTS — да** (прямая строка в таблице языков Google: «Russian ✔️ ✔️»); Fish Audio/Speechify по русскому в этой сессии не проверялись отдельно | Reплики синтезируются в один аудио-поток по списку `input` (роль/голос на реплику); поддержано у Gemini TTS, Fish Audio (кроме S1), Speechify dialogue; у остальных — ошибка 400 | Облачный API, своего железа не требует | Выход — просто аудио-байты; нет встроенного транскрипта диалога |

### 4.1 MOSS-TTSD — единственная из проверенных локальных моделей с подтверждённым русским

Прямое чтение README (`raw.githubusercontent.com/OpenMOSS/MOSS-TTSD/main/README.md`): «MOSS-
TTSD currently supports **20 languages**» — в таблице есть строка `Russian | ru | 🇷🇺`. Там же:
«It supports **1 to 5 speakers** with flexible control» и «supporting up to **60 minutes** of
coherent audio in a single session with consistent identity». Лицензия — явный значок в
README: «License: Apache 2.0». Модель — 8B параметров (`MossTTSDelay`, таблица моделей семейства
в конце README). Железо: явного требования GPU в README не сформулировано как жёсткий запрет
(в отличие от Dia/MoonCast ниже), но код инференса (`device = "cuda" if torch.cuda.is_available()
else "cpu"`) и упор документации на `flash-attn`/SGLang-ускорение показывают, что практичная
скорость рассчитана на GPU — CPU-режим технически не заблокирован, но не бенчмаркнут.
Собственная методика оценки модели (README, ссылка на `TTSD-eval`) использует **внешний**
forced alignment (MMS-FA) и speaker-embedding (wespeaker) для метрик точности и схожести голоса
— то есть даже у разработчика сверка качества идёт отдельным шагом ASR/aligner, не встроена в
сам синтез.

### 4.2 VibeVoice — не «снятая модель», а снятая конкретно TTS-часть кода при живом репозитории

Прямое чтение GitHub API (`api.github.com/repos/microsoft/VibeVoice`): `archived: false`,
`pushed_at: 2026-10-08` — репозиторий жив и обновляется. Прямая цитата из README (раздел с
датой): «**2025-09-05**: VibeVoice is an open-source research framework intended to advance
collaboration in the speech synthesis community. After release, we discovered instances where
the tool was used in ways inconsistent with the stated intent. Since responsible use of AI is
one of Microsoft's guiding principles, **we have removed the VibeVoice-TTS code from this
repository**.» В таблице моделей строка «VibeVoice-TTS-1.5B» в столбце «Quick Try» помечена
дословно «**Disabled**».

Лицензия (прямое чтение файла `LICENSE`) — MIT, копирайт Microsoft 2025. Длина/говорящие —
прямая цитата карточки модели на Hugging Face (`huggingface.co/microsoft/VibeVoice-1.5B`): «The
model can synthesize speech up to **90 minutes** long with up to **4 distinct speakers**,
surpassing the typical 1-2 speaker limits of many prior models.»

**Русский язык — прямое опровержение, две отдельные цитаты карточки модели:** «Unsupported
language – the model is trained only on English and Chinese data; outputs in other languages
are unsupported and **may be unintelligible or offensive**» и отдельно, в разделе рекомендаций:
«English and Chinese only: Transcripts in language other than English or Chinese may result in
unexpected audio outputs.» Для русскоязычного кейса эта модель не годится ни в каком виде, не
только «не идеальна».

После удаления кода из основного репозитория работоспособную копию TTS-части хранит
неофициальный форк `vibevoice-community/VibeVoice` (прямое чтение GitHub API: `archived: false`,
`pushed_at: 2026-11-28`, 1692 звезды) — то есть на декабрь 2026 реально запустить TTS-часть
локально можно только через community-форк, не через официальный репозиторий Microsoft.

### 4.3 Dia и MoonCast — только английский/китайский, не годятся для русского кейса напрямую

**Dia** (Nari Labs, 1.6B): лицензия Apache 2.0 (значок + LICENSE-файл, прочитаны прямо).
Прямая цитата README: «The model weights are hosted on Hugging Face… **The model only supports
English generation at the moment.**» Говорящие — жёстко 2 (`[S1]`/`[S2]`, обязательное
чередование тегов). Железо — прямая цитата: «Dia has been tested on only GPUs (pytorch 2.0+,
CUDA 12.6). **CPU support is to be added soon.**» VRAM: таблица в README — `bfloat16`/`float16`
≈ **4.4 ГБ**.

**MoonCast**: лицензия MIT (прочитан файл `LICENSE` напрямую, копирайт Zeqian Ju, 2025). Русский
язык в README **не упомянут вообще** — нет ни раздела про языки, ни запрета; структурно
поддержаны только `zh_llmprompt_script_gen.py` (китайский) и `en_llmprompt_script_gen.py`
(английский) сценарии генерации диалога, других языковых файлов в репозитории нет. Требует GPU
(`pip install flash-attn`, запуск через `CUDA_VISIBLE_DEVICES=0 python inference.py`), CPU-путь
не упомянут. **Отдельная находка про актуальность, важная для кейса о «инструмент может
исчезнуть/устареть»:** прямое чтение GitHub API показывает `archived: false`, но
`pushed_at: 2025-04-11` — то есть на дату проверки (2026-12-12) проект формально доступен, но
без единого изменения уже **более 1.5 лет**.

### 4.4 OpenRouter — путь к русскому диалогу через закрытую модель, если локальные не подходят

Прямое чтение `openrouter.ai/docs/guides/overview/multimodal/tts.md`, раздел «Multi-Speaker
Input» (дословно): «Some models can voice a conversation between several speakers in one
request. To use this, pass `input` as a list of turns instead of a string. Each turn has a
`text` field and may set its own `voice` and `instructions`… The turns are synthesized in order
into a single audio stream.» Пример из документации:

```json
{
  "model": "google/gemini-3.8-flash-lite-tts",
  "input": [
    { "text": "How's it going today, Jane?", "voice": "Kore" },
    { "text": "Not too bad, how about you?", "voice": "Puck", "instructions": "tired, yawning" }
  ],
  "instructions": "cheerful",
  "response_format": "pcm"
}
```

Явное ограничение по провайдерам (дословно): «Multi-speaker input is supported by **Gemini TTS
models, by Fish Audio models other than S1, and by Speechify dialogue models**. Other providers
return a 400 error for it.» Дополнительно у Speechify: «need a voice for every turn and at
least two distinct voices… limit each request to about **2 minutes of `pcm` audio or 6 minutes
of `mp3` audio**» — то есть у этого провайдера жёсткий потолок длины на один запрос, заметно
короче, чем подкастовые 3–5 минут одним куском (нужна склейка нескольких запросов).

Русский для Gemini TTS подтверждён **прямым чтением** отдельной страницы документации Google
(`ai.google.dev/gemini-api/docs/speech-generation`, таблица поддерживаемых языков): строка
«Russian ✔️ ✔️». Для Fish Audio (кроме S1) и Speechify dialogue — наличие русского в этой сессии
**не проверялось прямым чтением** их страниц языковой поддержки, это пробел, не вывод.

### 4.5 Вывод для раздела курса

Для русскоязычного диалогового подкаста единственная из проверенных **локальных** (self-hosted)
моделей с прямо подтверждённым русским — **MOSS-TTSD v1.0** (Apache 2.0, 1–5 говорящих, до 60
минут), но и у неё нет встроенной сверки выхода — нужен отдельный ASR/aligner (то же самое,
что §5 описывает как общий паттерн проверки). VibeVoice и Dia — прямо и однозначно **не для
русского** (явные цитаты карточек моделей, не предположение). MoonCast — русский не заявлен и
структурно не поддержан, а сам проект на практике заброшен (>1.5 года без изменений при
формально открытом репозитории). Путь «одна модель озвучивает весь диалог» через закрытую
модель (вариант А вопроса-дизайна кейса, ARCHITECTURE.md §4) для русского держится на **Gemini
TTS через OpenRouter** — единственном из multi-speaker-провайдеров, где русский подтверждён
прямым чтением официальной документации в этой сессии.

---

