"""Seminar 15. Draw slides in presentation order, using the local Golos WAV files.

Run with Python, Pillow, numpy, DejaVu Sans. Audio is only read locally.
The transcript excerpts and counts are from the fixed validation runs listed
in research/asr-dev-baseline-2026-12-20.md. No model is run by this script.
"""
from functools import lru_cache
from pathlib import Path
import math
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / 'figures'
OUT.mkdir(exist_ok=True)
W, H = 2400, 840
INK, BLUE, CYAN, GOLD = '#14284B', '#076C9F', '#48CADB', '#FFC14B'
RED, GREEN, MUTED = '#B5333E', '#087453', '#4E647F'
PALE, MINT, ROSE, CREAM, GREY = '#EAF4FD', '#DFF5EB', '#FDE9E7', '#FFF1CF', '#F1F4F8'
WHITE = '#FFFFFF'


@lru_cache(None)
def font(size, bold):
    name = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/' + name, size)


def start(bg=WHITE, height=H):
    global im, draw
    im = Image.new('RGBA' if bg is None else 'RGB', (W, height), bg)
    draw = ImageDraw.Draw(im)


def finish(name):
    im.save(OUT / (name + '.png'))


def txt(x, y, s, size=48, color=INK, bold=True, width=None, anchor='lm'):
    if width:
        while font(size, bold).getlength(s) > width:
            size -= 1
    draw.text((x, y), s, font=font(size, bold), fill=color, anchor=anchor)


def mid(x, y, *args, **kwargs):
    txt(x, y, *args, anchor='mm', **kwargs)


def panel(x, y, w, h, color=GREY, r=28):
    draw.rounded_rectangle((x, y, x + w, y + h), radius=r, fill=color)


def arrow(x, y, right, color=BLUE):
    draw.line((x, y, right - 12, y), color, 8)
    draw.polygon([(right - 30, y - 19), (right, y), (right - 30, y + 19)], color)


def signal(num):
    p = HERE.parent / 'data/golos-farfield/validation' / f'{num:06}.wav'
    with wave.open(str(p), 'rb') as f:
        samples = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype('f')
    return samples / max(1, np.max(np.abs(samples)))


def waveplot(samples, left, right, y, height, color, step=4):
    for x, part in zip(range(left, right, step), np.array_split(samples, len(range(left, right, step)))):
        draw.line((x, y - max(1, part.max() * height), x, y - min(-1, part.min() * height)), color, step - 1)


def lines(name, rows, label_width=490):
    """Align texts by the words that differ. Asterisks mark the contrasting span."""
    start()
    step = 810 // len(rows)
    for i, (label, text, c) in enumerate(rows):
        y = 16 + step * i
        bg = {GREEN: MINT, RED: ROSE, BLUE: PALE}.get(c, GREY)
        panel(12, y, W - 24, step - 16, bg)
        cy = y + (step - 16) // 2
        txt(55, cy, label, 46, c, True, label_width-85)
        x = label_width
        parts = text.split('*')
        size = min(66, step // 3)
        while sum(font(size, j % 2).getlength(s) for j, s in enumerate(parts)) > W - label_width - 60:
            size -= 1
        for j, s in enumerate(parts):
            txt(x, cy, s, size, c if j % 2 else INK, j % 2)
            x += font(size, j % 2).getlength(s)
    finish(name)


def path(steps, y=195, height=415):
    n = len(steps)
    stride = W // n
    for i, (head, detail, bg) in enumerate(steps):
        x = stride * i
        panel(x+40, y, stride-80, height, bg)
        mid(x+stride/2, y + height*.38, head, 62, WHITE if bg == INK else INK, True, stride-125)
        mid(x+stride/2, y + height*.67, detail, 48, CYAN if bg == INK else MUTED, False, stride-125)
        if i < n-1:
            arrow(x+stride-30, y+height//2, x+stride+30)


def distribution(name, values, heading, subtitle):
    start()
    txt(30, 95, heading, 64, INK, True, 2330)
    x = 30
    for i,(v,c,desc) in enumerate(zip(values,(GREEN, MUTED, RED), ('лучше','столько же ошибок','хуже'))):
        x2 = x + round(2340 * v / sum(values))
        draw.rectangle((x, 240, x2-2, 360), fill=c)
        x = x2
        mid(400+800*i, 485, str(v), 107, c)
        mid(400+800*i, 585, desc, 48, c)
    mid(1200, 748, subtitle, 61, INK, True, 2300)
    finish(name)


def quote(name, label, big, small):
    start()
    panel(10, 25, 2380, 785, INK, 42)
    txt(110, 150, label, 47, CYAN)
    txt(110, 383, big, 126, WHITE, True, 2180)
    txt(110, 647, small, 62, GOLD, True, 2190)
    finish(name)


a = signal(89)
start(None, 460)
waveplot(a, 100, 2300, 225, 222, WHITE, 5)
finish('hero-wave')

start()
panel(10, 25, 2380, 785, INK)
txt(110, 150, 'Запрос к голосовому помощнику', 62, WHITE)
waveplot(a, 112, 2288, 448, 210, CYAN)
txt(110, 710, '0', 46, WHITE)
txt(2070, 710, '2,45 с', 46, WHITE)
finish('opening-waveform')

lines('sample-transcripts-000089', [
    ('Эталон · Golos', 'афина завтра будет дождь или солнечно', INK),
    ('GigaAM v3 CTC', 'афина завтра будет дождь или солнечно', INK),
    ('Whisper small', 'а вилль завтра будет дождь и солнечный', INK),
    ('Qwen3-ASR-0.6B', 'официально будет дождь или солнечный', INK),
], 555)

start()
for i, row in enumerate([('Распознаватель','Погода','Страна'), ('GigaAM v3 CTC','афина завтра','венин'),
                        ('Whisper small','а вилль завтра','бенин'), ('Qwen3-ASR-0.6B','официально','бенин')]):
    y = 102 + i*200
    for j,(s,x) in enumerate(zip(row, (45, 838, 1640))):
        good = (j == 1) == (i == 1)
        if i and j:
            panel(x-25,y-88,745,175,MINT if good else ROSE)
        txt(x, y, s, 53 if i else 43, (GREEN if good else RED) if i and j else (INK if i else MUTED))
finish('benin')

# Spectrogram rows run from high to low frequencies, columns follow time.
start()
frames = np.lib.stride_tricks.sliding_window_view(a,400)[::160]
mag = np.abs(np.fft.rfft(frames*np.hanning(400), n=512, axis=1)).T
power = np.clip(1 + 20*np.log10(np.maximum(mag / mag.max(),1e-6))/75,0,1)
map_colors = np.array([[13,31,61],[12,87,134],[42,185,190],[255,209,94],[255,251,231]])
heat = np.stack([np.interp(power,np.linspace(0,1,len(v)),v) for v in map_colors.T], axis=2)
im.paste(Image.fromarray(heat[::-1].astype('uint8')).resize((2000,400)), (320,300))
waveplot(a,320,2320,155,130,BLUE,3)
txt(25,145,'Волна',49)
for y,lab in [(315,'8 кГц'),(500,'4 кГц'),(685,'0 кГц')]:
    txt(25,y,lab,43,MUTED)
for x,lab in [(320,'0'),(1138,'1 с'),(1956,'2 с'),(2280,'2,45 с')]:
    mid(x,772,lab,43,MUTED)
finish('asr-theory')

start()
txt(25,60,'Учебный пример CTC',46,MUTED)
for i,(label,tokens) in enumerate([('Метки по кадрам','сс∅беерр'),('Объединили повторы','с∅бер'),('Убрали пустую метку','сбер')]):
    y=225+i*225
    txt(27,y,label,51,INK,True,720)
    for j,ch in enumerate(tokens):
        x=805+j*197
        panel(x,y-86,169,172,CREAM if ch=='∅' else MINT if i==2 else PALE)
        mid(x+85,y,ch,87,GREEN if i==2 else INK)
finish('ctc')

start()
panel(20,24,2350,268,INK)
waveplot(a,100,1030,158,115,CYAN)
arrow(1090,158,1260,CYAN)
txt(1320,155,'Кодировщик звука',69,WHITE)
txt(40,400,'Декодер учитывает звук и уже выданные фрагменты текста',51)
path([('завтра','шаг 1',PALE),('будет','шаг 2',PALE),('дождь','шаг 3',PALE),('…','что дальше?',CREAM)],498,295)
finish('whisper')

for name, lab, acoustic, language in [
    ('qwen-base','Qwen3-ASR-0.6B','признаки звука','текст по звуку'),
    ('qwen-text-only','Дообучение языковой части','веса фиксированы','веса обновляются'),
    ('qwen-full','Полное дообучение','веса обновляются','веса обновляются')]:
    start()
    txt(43,82,lab,63)
    path([('Запись','звук',INK), ('Аудиокодер',acoustic, GREY if 'фикс' in acoustic else MINT if 'обнов' in acoustic else PALE),
          ('Языковая часть',language,MINT if 'обнов' in language else PALE), ('Ответ','текст',CREAM)],218,420)
    mid(1200,738,'Во всех вариантах распознаватель получает аудио',48,MUTED)
    finish(name)

lines('sber', [('Эталон','*сбер* облачность вечером',INK),('GigaAM','*сбер* облачность вечером',GREEN),
               ('Whisper','*с две* облачность вечером',RED),('Qwen','*звер* облачность вечером',BLUE)])
start()
txt(40,70,'Три вида словесных операций',58,INK,True)
items=[('ЗАМЕНА','слово эталона заменено другим','завтра → сегодня',ROSE,RED),
       ('ПРОПУСК','слово эталона отсутствует','завтра → —',CREAM,INK),
       ('ВСТАВКА','лишнее слово добавлено в ответ','— → сейчас',PALE,BLUE)]
for i,(head,desc,ex,bg,c) in enumerate(items):
    x=25+i*800
    panel(x,150,760,380,bg,r=25)
    txt(x+36,225,head,50,c,True,680)
    txt(x+36,325,desc,33,INK,True,680)
    txt(x+36,435,ex,42,c,True,680)
panel(50,600,2300,160,INK,r=24)
mid(1200,680,'WER = (замены + пропуски + вставки) ÷ слова эталона',54,WHITE,True,2180)
finish('wer-alignment')

start()
txt(40,65,'Golos Farfield · русские запросы к голосовому устройству',55,INK,True,2300)
path([('9 570 записей','train · обучение',GREY),('933 записи','validation · сравнение',INK),('1 916 записей','test · отложен',GREY)],160,350)
mid(1200,555,'Одинаковые записи · проверенные человеком транскрипции',42,BLUE,True,2200)
mid(1200,625,'Моно WAV · 16 кГц · микрофон на расстоянии 1, 3 или 5 м',37,INK,True,2250)
mid(1200,695,'Validation: 5 784 эталонных слова · test не запускался',35,MUTED,True,2250)
mid(1200,765,'Нормализация: нижний регистр · ё→е · без пунктуации · числа словами',29,MUTED,True,2300)
finish('dataset-profile')

results=[('GigaAM v3 CTC',2.90,GREEN),('Whisper small',37.72,MUTED),('Qwen3-ASR-0.6B',24.93,BLUE),
         ('Qwen + редактор',25.28,RED),('Qwen + GigaAM + редактор',23.27,BLUE),
         ('Qwen + Whisper + редактор',24.64,BLUE),
         ('Qwen · языковая часть',13.90,BLUE),('Qwen · все веса',13.23,BLUE)]
for all_versions, name in [(False,'wer-baseline'),(True,'wer-improvement')]:
    start()
    txt(18,56,'WER на 933 записях   ·   Чем меньше, тем лучше',49)
    if all_versions: txt(1780,56,'Обучение · время и память',38)
    for i,(label,v,c) in enumerate(results if all_versions else results[:3]):
        y=160+i*87 if all_versions else 224+i*228
        x=710 if all_versions else 680
        length=780 if all_versions else 1330
        h=26 if all_versions else 50
        txt(20,y,label,43 if all_versions else 59,INK,True,x-55)
        panel(x,y-h,length,2*h,GREY,10)
        panel(x,y-h,round(length*v/40),2*h,c,10)
        txt(x+length+33,y,f'{v:.2f}%'.replace('.',','),45 if all_versions else 65,c)
        if i>=len(results)-2:
            txt(1780,y,['955 с   ·   6,30 ГБ','2 002 с   ·   7,68 ГБ'][i-len(results)+2],46,INK,True,600)
    finish(name)

quote('llm-input','Что получает внешний редактор Qwen3-4B-Instruct','официально будет дождь или солнечный',
      'Разрешена одна замена. Вставлять и удалять слова нельзя.')
lines('llm-edits', [
    ('Qwen · 000062','…куда впадает река *ангаро*',INK),
    ('После правки','…куда впадает река *ангара*',GREEN),
    ('Qwen · 000076','…сколько *углерода* концентрируется в атмосфере…',INK),
    ('После правки','…сколько *угля* концентрируется в атмосфере…',RED),
], 560)
distribution('llm-single-outcomes',(30,92,50),'Редактор видел одну расшифровку','WER вырос с 24,93% до 25,28%')
lines('llm-pipelines', [
    ('Qwen','сбер подключи *киноужус*',BLUE),
    ('GigaAM и эталон','сбер подключи *киноужас*',INK),
    ('После правки','сбер подключи *киноужас*',GREEN),
])
start()
txt(25,75,'112 принятых замен в режиме с GigaAM',55)
for i,(value,desc,col) in enumerate([('102','убрали ошибку',GREEN),('4','счёт сохранился',MUTED),('6','добавили ошибку',RED)]):
    mid(i*800+400,222,value,111,col)
    mid(i*800+400,347,desc,49,col)
panel(22,440,2350,355,INK)
txt(89,520,'821 строка без правок',48,CYAN)
txt(89,614,'1 225 ошибок сохранились',55,WHITE)
txt(1240,520,'112 строк с правками',48,CYAN)
txt(1240,614,'217 → 121 ошибка',55,WHITE)
mid(1200,727,'Итого 1 346 ошибок · WER снизился с 24,93% до 23,27%',52,WHITE)
finish('llm-supported-outcomes')

start()
path([('Учебная запись','звук и начало текста',PALE),('Прогноз','следующий токен',INK),('Сравнение','с верным токеном',CREAM)],42,340)
draw.line([(1998,410),(1998,630),(1500,630)],BLUE,8)
arrow(1500,630,1510)
panel(252,492,1260,275,MINT)
mid(882,579,'Обновляем веса',61,GREEN)
mid(882,691,'чтобы снизить ошибку прогноза',50,GREEN,False)
draw.polygon([(1510,630),(1544,611),(1544,649)],BLUE)
finish('learning')

start()
panel(25,248,660,334,INK)
mid(355,370,'Исходная Qwen',61,WHITE)
mid(355,480,'одни и те же веса',48,CYAN,False)
draw.line([(685,415),(804,415)],BLUE,9)
draw.line([(803,220),(803,611)],BLUE,9)
for i,label in enumerate(['Учим языковую часть','Учим всю модель']):
    y=220+391*i
    arrow(803,y,955)
    panel(975,y-151,1380,302,PALE if i==0 else MINT)
    txt(1025,y-54,label,63)
    txt(1025,y+59,'9 570 записей · 1 проход · 599 обновлений',48,MUTED,False,1280)
finish('training-branches')

lines('text-result', [
    ('Исходная Qwen','*официально* будет дождь или солнечный',RED),
    ('Языковая часть','*афина завтра* будет дождь или солнечный',GREEN),
    ('Эталон','афина завтра будет дождь или *солнечно*',INK),
],575)
lines('full-result', [
    ('Языковая часть','афина завтра будет дождь или *солнечный*',RED),
    ('Все веса','афина завтра будет дождь или *солнечно*',GREEN),
    ('Эталон','афина завтра будет дождь или солнечно',INK),
],575)

start()
panel(10,25,2380,785,INK)
txt(105,180,'сбер предоставь справку о переводе …',85,WHITE,True,2200)
waveplot(signal(175),110,2290,495,212,CYAN)
finish('missing-zero')
distribution('full-outcomes',(118,717,98),'Все веса по сравнению с языковой частью','804 → 765 ошибок   ·   WER ниже на 0,67 п. п.')

quote('beyond-text','Фрагмент подкаста с двумя синтетическими голосами','Где сменился голос?', 'Что ещё слышно между репликами?')
start()
txt(22,66,'Подкаст   ·   Монтаж двух синтетических голосов',54)
for x,w,label,c,bg in [(60,975,'Голос А',BLUE,PALE),(1174,1166,'Голос Б',GREEN,MINT)]:
    panel(x,291,w,232,bg)
    mid(x+w/2,406,label,78,c)
panel(1035,291,139,232,GOLD,4)
mid(1105,182,'Музыкальная отбивка',48)
draw.line((1105,225,1105,290),INK,4)
for x,label in [(117,'02:16'),(970,'02:22,568'),(1256,'02:23,486'),(2266,'02:31')]:
    mid(x,599,label,41,MUTED)
mid(1200,743,'Границы взяты из монтажа. Это схема задачи диаризации.',48)
finish('diarization-timeline')

start()
path([('Реплика','голос',PALE), ('ECAPA-TDNN','вектор голоса',INK), ('Сходство','с образцами',PALE)],26,305)
mid(1200,422,'Достаточно ли высоко сходство с ближайшим образцом?',54)
for i,(title,desc,bg) in enumerate([('Да','Есть кандидат',MINT),('Нет','Голос неизвестен',CREAM)]):
    x=30+i*1200
    panel(x,527,1140,263,bg)
    mid(x+570,607,title,55)
    mid(x+570,712,desc,56)
finish('voice-search')

start()
txt(25,74,'Один фрагмент подкаста   ·   00:20–00:30',55)
for i,lab in enumerate(['Без подложки','С подложкой']):
    y=180+203*i
    txt(25,y+66,lab,50)
    panel(525,y,1815,133,PALE)
    txt(570,y+67,'Речь',49,BLUE)
    if i:
        panel(523,y+140,1816,89,CREAM)
        txt(570,y+184,'Тихая музыка',46)
txt(24,724,'YAMNet',51)
for i in range(4):
    x=530+218*i
    draw.rounded_rectangle((x,666+24*i,x+436,741+24*i),radius=10,outline=BLUE,width=6)
txt(1665,732,'0,96 с  ·  шаг 0,48 с',49)
finish('audio-events-timeline')

start()
txt(30,60,'INTERSPEECH 2011   ·   Немецкая речь   ·   154 участника',51)
path([('openSMILE','признаки речи',PALE),('Линейный SVM','два класса',INK),('Порог в крови','выше 0,5‰ или нет',CREAM)],152,306)
for i,(val,desc) in enumerate([('65,9%','средняя полнота двух классов'),('66,4%','доля верных ответов')]):
    mid(600+1200*i,608,val,104,BLUE)
    mid(600+1200*i,738,desc,49,MUTED)
finish('alc-study-pipeline')

lines('afina-return',[
    ('Эталон','афина завтра будет дождь или солнечно',INK),
    ('Qwen  ·  3 ошибки','*официально* будет дождь или *солнечный*',RED),
    ('Редактор  ·  3','*официально* будет дождь или *солнечный*',RED),
    ('С GigaAM  ·  2','*официально* будет дождь или солнечно',BLUE),
    ('Языковая часть  ·  1','афина завтра будет дождь или *солнечный*',BLUE),
    ('Все веса  ·  0','*афина завтра будет дождь или солнечно*',GREEN),
],650)
start()
for i,(label,first,second,c,bg) in enumerate([
    ('Прогноз погоды','официально','афина завтра',GREEN,MINT),
    ('Справка о переводе','два ноль три','двадцать три',RED,ROSE)]):
    x=20+1200*i
    panel(x,26,1160,780,bg,48)
    mid(x+580,166,label,57,INK)
    mid(x+580,353,first,81,MUTED,False)
    mid(x+580,471,'↓',76,c)
    mid(x+580,622,second,97,c,True,1080)
finish('decision')

# Small aliases for the two added introductory diagrams.
NAVY=INK
LINE='#C9D7E0'
def C(): return Image.new('RGB', (W, H), WHITE)
def t(d, x, y, text, size=32, color=INK, bold=True, anchor='la'): d.text((x,y),text,font=font(size,bold),fill=color,anchor=anchor)
def box(d, xy, fill=PALE, edge=BLUE, radius=24, width=4): d.rounded_rectangle(xy, radius=radius, fill=fill, outline=edge, width=width)
def ar(d, a, b, color=BLUE, width=8):
    d.line((a, b), fill=color, width=width)
    angle=math.atan2(b[1]-a[1],b[0]-a[0]); n=25
    d.polygon([b,(b[0]-n*math.cos(angle-.55),b[1]-n*math.sin(angle-.55)),(b[0]-n*math.cos(angle+.55),b[1]-n*math.sin(angle+.55))],fill=color)
def save(im, name): im.save(OUT/name)

# Case scene: identify user, action, and the price of losing a critical word.
im=C();d=ImageDraw.Draw(im);t(d,55,42,'Сцена кейса · короткий голосовой запрос',40,NAVY,True)
box(d,(70,155,690,620),'#F3F7FA',LINE);t(d,380,220,'ПОЛЬЗОВАТЕЛЬ',30,MUTED,True,'mm');t(d,380,320,'«Афина, завтра…»',39,NAVY,True,'mm');t(d,380,420,'говорит в устройство',28,INK,False,'mm')
ar(d,(720,380),(870,380),GOLD,9)
box(d,(900,155,1530,620),PALE,BLUE);t(d,1215,220,'ГОЛОСОВОЙ СЕРВИС',30,BLUE,True,'mm');t(d,1215,325,'аудио → текст',40,NAVY,True,'mm');t(d,1215,420,'текст → погодное приложение',28,INK,False,'mm')
ar(d,(1560,380),(1705,380),GOLD,9)
box(d,(1740,155,2330,620),'#FFF6E5',GOLD);t(d,2035,220,'ЦЕНА ОШИБКИ',30,GOLD,True,'mm');t(d,2035,320,'нет «завтра»',40,NAVY,True,'mm');t(d,2035,420,'день прогноза неизвестен',28,INK,False,'mm')
t(d,65,710,'Задача кейса: выбрать распознаватель и проверить способы снизить ошибки.',27,INK,True)
save(im,'intro-audio-check.png')

# Live classroom prompt: no prerecorded sound button on this slide.
im=C();d=ImageDraw.Draw(im);box(d,(70,90,2330,740),NAVY,NAVY,42,4)
t(d,150,180,'ЖИВОЙ ГОЛОС ЛЕКТОРА',38,CYAN,True)
t(d,150,365,'«Афина, завтра будет дождь',76,WHITE,True)
t(d,150,475,'или солнечно?»',76,WHITE,True)
t(d,150,625,'Слушаем запрос до просмотра ответов моделей',34,'#D6E4F0',False)
save(im,'live-prompt.png')

# New framing slide makes the two error costs explicit before any audience prompt.
im=C();d=ImageDraw.Draw(im);t(d,55,42,'Для проверки важны и смысл, и точные слова',40,NAVY,True)
for i,(head,body,sub,col) in enumerate([
 ('СМЫСЛ','«Погода завтра»','тема запроса сохранилась',BLUE),
 ('ДЕТАЛИ','дата · имя · номер','одна потеря меняет действие',GOLD)]):
 x=85+i*1160;box(d,(x,180,x+1050,605),PALE if i==0 else '#FFF6E5',col,30,5);t(d,x+55,245,head,30,col,True);t(d,x+55,355,body,43,NAVY,True);t(d,x+55,465,sub,30,MUTED)
t(d,90,710,'Сначала слушаем и сравниваем готовые модели. Потом спрашиваем, что может исправить каждый следующий шаг.',28,INK,True)
save(im,'intro-why-check.png')

def protocol(name, cards, footer):
    """Readable experiment passports for projection."""
    start()
    gap = 28
    width = (W - 2 * gap - (len(cards) - 1) * gap) // len(cards)
    for i, (heading, details) in enumerate(cards):
        x = gap + i * (width + gap)
        panel(x, 35, width, 515, PALE if i % 2 == 0 else GREY)
        txt(x + 35, 122, heading, 57, BLUE, True, width - 70)
        for j, detail in enumerate(details):
            txt(x + 35, 235 + 88 * j, detail, 48, INK, False, width - 70)
    for j, line in enumerate(footer):
        txt(45, 600 + 79 * j, line, 47, INK, True, W - 90)
    finish(name)


protocol('asr-passport', [
    ('GigaAM v3 CTC', ['Русская модель', 'Декодирование CTC', 'Таймкоды отключены']),
    ('Whisper small', ['Язык: русский', 'Режим: расшифровка', 'Один вариант декодирования']),
    ('Qwen3-ASR-0.6B', ['Язык: русский', 'Контекст пустой', 'До 256 новых токенов']),
], ['Всем моделям дают одни и те же 933 WAV целиком, без фильтра речи.',
    'Ответы сверяют с эталоном. WER = сумма ошибок / 5 784 слова.'])

protocol('editor-passport', [
    ('1. Правка по контексту', ['Запись → Qwen → одна строка', 'Редактор ищет явную ошибку.', 'Подсказка — соседние слова.', 'Фильтр проверяет замену.']),
    ('2. Правка с подтверждением', ['Запись → две модели → две строки', 'Редактор правит только текст Qwen.', 'Подсказка — слово из второй строки.', 'Фильтр проверяет и это слово.']),
], ['В обоих режимах редактор Qwen3-4B-Instruct-2507 видит только текст.',
    'Эталон нужен для оценки. Звук получают только распознаватели.',
    'Вторую строку дадут по очереди GigaAM и Whisper. Проверим все 933 записи.'])

protocol('train-passport', [
    ('Языковая часть', ['Аудиокодер зафиксирован', 'Языковой блок обновляется', 'Выходной слой обновляется']),
    ('Все веса', ['Аудиокодер обновляется', 'Языковой блок обновляется', 'Выходной слой обновляется']),
], ['Старт: одна исходная Qwen. Данные: те же 9 570 пар «аудио и текст».',
    'Одна эпоха · 599 шагов · AdamW · BF16 · скорость обучения 2×10⁻⁵.',
    'После обучения обе копии заново распознают 933 записи validation.'])

lines('benin-review', [
    ('Эталон · Golos', 'джой в стране *бенин* какая валюта', INK),
    ('GigaAM v3 CTC', 'джой в стране *венин* какая валюта', RED),
    ('Whisper small', 'джой в стране *бенин* какая валюта', GREEN),
    ('Qwen3-ASR-0.6B', 'джой в стране *бенин* какая валюта', GREEN),
], 555)

lines('editor-problem', [
    ('Эталон', 'афина *завтра* будет дождь или солнечно', INK),
    ('Текст для редактора', '*официально* будет дождь или *солнечный*', RED),
], 660)

lines('editor-examples', [
    ('Эталон · 000007', 'сбер подключи *киноужас*', INK),
    ('Qwen', 'сбер подключи *киноужус*', RED),
    ('GigaAM и редактор', 'сбер подключи *киноужас*', GREEN),
    ('Эталон · 000116', 'вопрос такой хотела через *сбер*', INK),
    ('Qwen', '*ты* вопрос такой хотела через', RED),
    ('Предложение LLM', 'ты вопрос такой хотела через *сбер*', BLUE),
], 625)
# Reserve space above the first transcript for the second audio control.
transcripts = im.resize((W, 735))
start()
im.paste(transcripts, (0, 105))
finish('editor-examples')

start()
for i, (heading, detail) in enumerate([
    ('Кто и когда говорил?', 'Сверяем границы реплик и распределение голосов по времени.'),
    ('Знаком ли нам этот голос?', 'Сравниваем с образцами и учитываем неизвестных говорящих.'),
    ('Что слышно за голосом?', 'Проверяем, когда звучат речь, музыка и другие события.'),
    ('Как оценить признаки опьянения?', 'Сверяем прогноз с независимым измерением и считаем ложные тревоги.'),
]):
    y = 16 + 205 * i
    panel(20, y, 2360, 188, PALE if i % 2 == 0 else GREY)
    txt(65, y + 54, heading, 53, BLUE)
    txt(65, y + 132, detail, 48, INK, False, 2260)
finish('audio-guide')

start()
for i, (heading, expected, language, full) in enumerate([
    ('000013 · Просьба позвонить папе', 'видеозвонок', 'видео звонок', 'видеозвонок'),
    ('000175 · Справка о переводе', 'два ноль три', 'два ноль три', 'двадцать три'),
]):
    x = 20 + i * 1200
    panel(x, 20, 1160, 790, PALE if not i else CREAM)
    txt(x + 40, 100, heading, 51, INK, True, 1080)
    for j, (label, value) in enumerate([
        ('Эталон', expected), ('Языковая часть', language), ('Все веса', full)
    ]):
        y = 220 + 195 * j
        txt(x + 40, y, label, 46, MUTED)
        color = INK if not j else GREEN if value == expected else RED
        txt(x + 40, y + 80, value, 70, color)
finish('error-cost')


protocol('training-scene', [
    ('Правка текста', ['На входе готовая строка Qwen.', 'Редактор видит «официально».', 'День прогноза так и неизвестен.']),
    ('Дообучение', ['На входе запись и верный текст.', 'В эталоне есть «афина завтра».', 'Учимся связывать звук со словами.']),
], ['Вопрос команды: какие веса обновить, чтобы вернуть пропущенные слова?',
    'Сравним точность, время обучения и расход памяти.'])

def comparison(name, rows):
    """Show the same validation denominator for every method."""
    start()
    columns = [45, 1110, 1410, 1910, 2310]
    for i, label in enumerate(['Способ', 'Ошибки', 'WER', 'Точные фразы', 'Время, с']):
        txt(columns[i], 70, label, 46, MUTED, True, anchor='lm' if not i else 'rm')
    for i, row in enumerate(rows):
        y = 167 + i * 124 if len(rows) == 5 else 182 + i * 151
        best = row[0] == 'Только GigaAM'
        half_height = 54 if len(rows) == 5 else 64
        panel(15, y - half_height, 2370, 2 * half_height, MINT if best else GREY)
        for j, value in enumerate(row):
            txt(columns[j], y, value, 54, GREEN if best else INK, True,
                width=840 if not j else 310, anchor='lm' if not j else 'rm')
    if len(rows) == 3:
        mid(1200, 655, 'Точная фраза совпадает с эталоном во всех словах после нормализации.', 47, BLUE)
    mid(1200, 790, '933 записи · 5 784 слова · сумма времени вызовов моделей без загрузки и чтения файлов', 43, MUTED)
    finish(name)


comparison('exact-requests', [
    ('Только GigaAM', '168', '2,90%', '809 из 933', '35,7'),
    ('Только Qwen', '1 442', '24,93%', '262 из 933', '274,9'),
    ('Только Whisper', '2 182', '37,72%', '199 из 933', '98,8'),
])

comparison('editor-comparison', [
    ('Только Qwen', '1 442', '24,93%', '262 из 933', '274,9'),
    ('Qwen → редактор', '1 462', '25,28%', '263 из 933', '577,6'),
    ('Qwen и GigaAM → редактор', '1 346', '23,27%', '304 из 933', '627,2'),
    ('Qwen и Whisper → редактор', '1 425', '24,64%', '271 из 933', '1 074,6'),
    ('Только GigaAM', '168', '2,90%', '809 из 933', '35,7'),
])

start()
for i, (heading, question, result) in enumerate([
    ('1. Длина', 'Число слов одинаковое?', 'Нет → сохраняем Qwen'),
    ('2. Замена', 'Изменилось ровно одно слово?', 'Нет → сохраняем Qwen'),
    ('3. Вторая модель', 'Есть ли новое слово во второй строке?', 'Нет → сохраняем Qwen'),
]):
    y = 40 + i * 198
    panel(20, y, 2360, 175, PALE if i < 2 else CREAM)
    txt(60, y + 86, heading, 49, BLUE, True, 625)
    txt(725, y + 86, question, 45, INK, True, 1000)
    txt(1770, y + 86, result, 42, RED, True, 560)
mid(1200, 683, 'При правке по контексту достаточно первых двух проверок.', 48, INK)
mid(1200, 765, 'Для GigaAM и Whisper проверяем слово в любой позиции второй строки.', 46, INK)
finish('editor-filter')

lines('editor-weather', [
    ('Эталон', 'афина завтра будет дождь или солнечно', INK),
    ('Qwen · 3 ошибки', '*официально* будет дождь или *солнечный*', RED),
    ('По контексту · 3', '*официально* будет дождь или *солнечный*', RED),
    ('Правка с GigaAM · 2', '*официально* будет дождь или солнечно', BLUE),
    ('GigaAM · 0', '*афина завтра* будет дождь или солнечно', GREEN),
], 650)

start()
for i, (heading, expected, primary, support, final) in enumerate([
    ('000062 · Куда впадает река?', 'ангара', 'ангаро', 'ангара', 'ангара'),
    ('000066 · Ставки по кредиту', 'кредиту', 'кредиту', 'кредитам', 'кредитам'),
]):
    x = 20 + i * 1200
    panel(x, 20, 1160, 790, MINT if i == 0 else ROSE)
    txt(x + 40, 100, heading, 51, INK, True, 1080)
    for j, (label, value) in enumerate([
        ('Эталон', expected), ('Qwen', primary), ('Whisper', support), ('После правки', final)
    ]):
        y = 235 + 142 * j
        txt(x + 40, y, label, 46, MUTED)
        color = INK if not j else GREEN if value == expected else RED
        txt(x + 475, y, value, 64, color)
finish('whisper-support')
