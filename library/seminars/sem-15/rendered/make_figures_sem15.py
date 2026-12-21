"""Draw original explanatory figures for Seminar 15."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math, wave, struct
O=Path(__file__).parent/'figures'; O.mkdir(exist_ok=True)
W,H=2400,840; NAVY='#172B4D'; BLUE='#087EAD'; PALE='#EAF4F8'; GOLD='#F2B544'; INK='#223044'; MUTED='#65758B'; GREEN='#2B8A66'; RED='#BD4A4A'; LINE='#C9D7E0'; WHITE='#FFFFFF'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s,b=False): return ImageFont.truetype(BOLD if b else REG,s)
def C(): return Image.new('RGB',(W,H),WHITE)
def t(d,x,y,s,size=32,c=INK,b=False,a='la'): d.text((x,y),s,font=F(size,b),fill=c,anchor=a)
def box(d,xy,fill=PALE,edge=LINE,r=24,w=4): d.rounded_rectangle(xy,radius=r,fill=fill,outline=edge,width=w)
def ar(d,a,b,c=BLUE,w=8):
 d.line((a,b),fill=c,width=w); ang=math.atan2(b[1]-a[1],b[0]-a[0]); n=25
 p=[b,(b[0]-n*math.cos(ang-.55),b[1]-n*math.sin(ang-.55)),(b[0]-n*math.cos(ang+.55),b[1]-n*math.sin(ang+.55))]; d.polygon(p,fill=c)
def save(im,n): im.save(O/n)
# Dataset profile
im=C();d=ImageDraw.Draw(im);t(d,65,58,'Golos Farfield · 12 419 коротких русских запросов',42,NAVY,True)
for i,(lab,v,c,sub) in enumerate([('train',9570,BLUE,'обновляем веса модели'),('validation',933,GOLD,'сравниваем варианты и считаем WER'),('test',1916,MUTED,'закрытая оценка · не запускалась')]):
 y=180+i*205;t(d,80,y+36,lab,36,NAVY,True);box(d,(400,y,1840,y+90),'#EFF3F6',LINE,18,0);d.rounded_rectangle((400,y,400+max(24,int(1440*v/9570)),y+90),radius=18,fill=c);t(d,1910,y+45,f'{v:,}'.replace(',',' '),38,INK,True,'lm');t(d,400,y+135,sub,29,MUTED)
save(im,'dataset-profile.png')
# Three ASR architectures and actual same-file outputs
im=C();d=ImageDraw.Draw(im);t(d,50,45,'ТРИ МОДЕЛИ · ТРИ ПУТИ ОТ WAV К ТЕКСТУ',40,NAVY,True)
box(d,(40,250,365,605),'#F5F7FA',LINE);t(d,202,310,'WAV',40,NAVY,True,'mm');t(d,202,365,'16 kHz · mono',28,MUTED,False,'mm')
wavpath=Path(__file__).parents[4]/'library/seminars/sem-15/data/golos-farfield/validation/000089.wav'
with wave.open(str(wavpath),'rb') as wf:
 raw=wf.readframes(wf.getnframes()); vals=struct.unpack('<'+'h'*(len(raw)//2),raw)
pts=[]
peak=max(abs(v) for v in vals) or 1
for i in range(66):
 chunk=vals[int(i*len(vals)/66):max(int(i*len(vals)/66)+1,int((i+1)*len(vals)/66))]
 amp=max(abs(v) for v in chunk)/peak
 pts.extend([(70+i*4,int(460-amp*85)),(70+i*4,int(460+amp*85))])
d.line(pts,fill=BLUE,width=3);t(d,202,555,'норм. амплитуда',24,MUTED,False,'mm')
rows=[('GigaAM v3 CTC','акустика → CTC','кадры → метки → текст',GREEN),('Whisper small','encoder → decoder','токен за токеном',BLUE),('Qwen3-ASR-0.6B','audio tower → LM','аудио-токены → слова',GOLD)]
for i,(name,how,out,c) in enumerate(rows):
 y=90+i*240;ar(d,(385,y+80),(465,y+80),c,6);box(d,(480,y,1200,y+165),'#F7FAFC',c);t(d,520,y+48,name,34,NAVY,True);t(d,520,y+112,how,29,MUTED);ar(d,(1210,y+80),(1280,y+80),c,6);box(d,(1300,y,2350,y+165),PALE,LINE);t(d,1340,y+50,'ДЕКОДИРОВАНИЕ',25,MUTED,True);t(d,1340,y+115,out,34,INK,True)
save(im,'asr-architectures.png')
# Baseline results
im=C();d=ImageDraw.Draw(im);t(d,55,50,'WER на validation · 933 реплики · 5 784 слов · test не оценён',40,NAVY,True)
for i,(lab,v,c) in enumerate([('GigaAM v3 CTC',2.90,GREEN),('Qwen3-ASR-0.6B',24.93,BLUE),('Whisper small',37.72,GOLD)]):
 y=175+i*205;t(d,70,y+40,lab,34,NAVY,True);box(d,(560,y,1900,y+85),'#EDF1F4',LINE,18,0);d.rounded_rectangle((560,y,560+int(v/40*1340),y+85),radius=18,fill=c);t(d,1970,y+42,f'{v:.2f}%',38,INK,True,'lm')
save(im,'wer-baseline.png')
# WER alignment
im=C();d=ImageDraw.Draw(im);t(d,60,55,'WER: выравниваем слова, считаем замену и вставку',42,NAVY,True);t(d,75,215,'ЭТАЛОН',29,MUTED,True);t(d,75,440,'QWEN',29,MUTED,True)
xs=[470,950,1430,1910]
for i,x in enumerate(xs[:3]): box(d,(x-180,165,x+180,290),'#FCECEC' if i==0 else '#E7F5ED',RED if i==0 else GREEN);t(d,x,228,['сбер','облачность','вечером'][i],32,INK,True,'mm')
for i,x in enumerate(xs): box(d,(x-180,395,x+180,520),'#FCECEC' if i<2 else '#E7F5ED',RED if i<2 else GREEN);t(d,x,458,['с','две','облачность','вечером'][i],32,INK,True,'mm')
for i in range(3): ar(d,(xs[i],300),(xs[i if i==0 else i+1],380),RED if i==0 else GREEN,4)
box(d,(340,600,2110,770),'#FFF7E5',GOLD);t(d,400,650,'1 замена: сбер → с  +  1 вставка: две',33,NAVY,True);t(d,400,715,'2 ошибки / 3 эталонных слова = WER 66,7% для этой фразы',28,INK)
save(im,'wer-alignment.png')
# Model improvement chart
im=C();d=ImageDraw.Draw(im);t(d,55,42,'Сравнение вариантов Qwen на одном validation/dev split',40,NAVY,True)
for i,(lab,v,c) in enumerate([('Qwen baseline',24.93,MUTED),('LLM · 1 гипотеза',25.28,RED),('LLM · Qwen + GigaAM',23.27,BLUE),('Text-only',13.90,GREEN),('Full fine-tuning',13.23,GOLD)]):
 y=125+i*133;t(d,70,y+30,lab,29,NAVY,True);box(d,(610,y,1960,y+70),'#EDF1F4',LINE,16,0);d.rounded_rectangle((610,y,610+int(v/28*1350),y+70),radius=16,fill=c);t(d,2020,y+35,f'{v:.2f}%',32,INK,True,'lm')
t(d,610,800,'WER ниже — лучше. Тренировки начинаются от исходной Qwen, не от LLM.',25,MUTED)
save(im,'wer-improvement.png')
# Qwen architecture: frozen vs full
for full,name in [(False,'qwen-text-only.png'),(True,'qwen-full.png')]:
 im=C();d=ImageDraw.Draw(im);t(d,55,50,'Qwen3-ASR · путь аудио → представление → текст',40,NAVY,True)
 specs=[(55,260,470,545,'WAV','речь'),(610,185,1190,600,'audio_tower','признаки звука'),(1360,185,1870,600,'model','контекст токенов'),(2025,260,2350,545,'lm_head','следующий токен')]
 cols=[(PALE,BLUE),('#FFF5DF',GOLD) if full else ('#EDF1F4',MUTED),('#FFF5DF',GOLD) if full else ('#E7F5ED',GREEN),('#FFF5DF',GOLD) if full else ('#E7F5ED',GREEN)]
 for (x1,y1,x2,y2,h,s),(f,e) in zip(specs,cols):box(d,(x1,y1,x2,y2),f,e);t(d,(x1+x2)//2,y1+115,h,32,NAVY,True,'mm');t(d,(x1+x2)//2,y1+220,s,27,MUTED,False,'mm')
 for a,b in [((485,400),(590,400)),((1205,400),(1340,400)),((1885,400),(2005,400))]:ar(d,a,b)
 if full: t(d,640,685,'ОБУЧАЕТСЯ',28,GOLD,True);t(d,1390,685,'ОБУЧАЕТСЯ',28,GOLD,True);t(d,2040,685,'ОБУЧАЕТСЯ',28,GOLD,True);t(d,55,765,'Full: обновляются акустические и текстовые веса',28,MUTED)
 else:t(d,640,685,'ЗАМОРОЖЕН',28,MUTED,True);t(d,1390,685,'ОБУЧАЕТСЯ',28,GREEN,True);t(d,2040,685,'ОБУЧАЕТСЯ',28,GREEN,True);t(d,55,765,'Text-only: audio_tower остаётся неизменным',28,MUTED)
 save(im,name)
# diarization conceptual timeline
im=C();d=ImageDraw.Draw(im);t(d,55,50,'Диаризация: кто говорит и в какой момент записи',40,NAVY,True);t(d,70,245,'speaker A',30,NAVY,True);t(d,70,465,'speaker B',30,NAVY,True)
for x1,x2,y,c,l in [(390,840,225,BLUE,'A'),(880,1300,445,GOLD,'B'),(1340,1770,225,BLUE,'A'),(1810,2240,445,GOLD,'B')]:box(d,(x1,y,x2,y+112),PALE if c==BLUE else '#FFF5DF',c);t(d,(x1+x2)//2,y+56,'голос '+l,29,NAVY,True,'mm')
d.line((390,650,2240,650),fill=MUTED,width=4)
for i in range(7):x=390+i*308;d.line((x,638,x,663),fill=MUTED,width=3);t(d,x,700,f'{i*2}с',22,MUTED,False,'mm')
t(d,430,780,'Синтетический монтаж С14 · метки A/B не устанавливают личность',27,RED,True)
save(im,'diarization-timeline.png')
# Sound scene timeline, not fabricated model outputs
im=C();d=ImageDraw.Draw(im);t(d,55,45,'Классификатор событий оценивает короткие окна звука',40,NAVY,True);t(d,65,230,'Речь',30,NAVY,True);t(d,65,425,'Музыка',30,NAVY,True)
box(d,(350,205,2250,305),PALE,BLUE);t(d,400,255,'речь в обоих вариантах',29,NAVY,True,'lm');box(d,(600,400,1510,500),'#FFF5DF',GOLD);t(d,650,450,'подложка под речью',29,NAVY,True,'lm');box(d,(1750,400,2220,500),'#FFF5DF',GOLD);t(d,1790,450,'отбивка',29,NAVY,True,'lm')
t(d,350,600,'окна YAMNet: 0,96 с',28,MUTED,True);t(d,350,665,'шаг: 0,48 с',28,MUTED);box(d,(350,730,2250,815),'#EEF1F4',MUTED,15,2);t(d,400,773,'СХЕМА метода. Оценки YAMNet на этих дорожках не измерялись.',27,MUTED,True,'lm')
save(im,'audio-events-timeline.png')
# Alcohol Language Corpus research protocol
im=C();d=ImageDraw.Draw(im);t(d,50,42,'Опубликованный benchmark · не распознавание личности и не диагноз',39,NAVY,True)
steps=[('Запись','немецкая речь\n154 участника'),('Признаки','openSMILE\nакустические'),('Классификатор','линейный\nSVM'),('Метка','BAC > 0,5‰\nили ≤ 0,5‰')];xs=[45,650,1255,1860]
for i,((h,s),x) in enumerate(zip(steps,xs)):
 box(d,(x,205,x+470,565),PALE if i<3 else '#FFF5DF',BLUE if i<3 else GOLD);t(d,x+235,300,h,32,NAVY,True,'mm');t(d,x+235,425,s,29,MUTED,False,'mm')
 if i<3:ar(d,(x+485,385),(x+585,385))
box(d,(100,650,2300,800),'#FCECEC',RED);t(d,155,700,'65,9% UAR · 66,4% accuracy',33,NAVY,True);t(d,155,760,'Публикация не сообщает FPR напрямую · нижний класс не равен «трезвым»',27,INK)
save(im,'alc-study-pipeline.png')
# Training loss from recorded optimizer updates (10-step moving average).
import json
from pathlib import Path
root=Path(__file__).parents[4]/'library/seminars/sem-15/stend/asr/runs'
def read_losses(pattern):
 f=next(root.glob(pattern)); return [json.loads(x)['train_loss'] for x in f.read_text().splitlines() if json.loads(x).get('event')=='update']
series=[('text-only',read_losses('train-text_only-*/events.jsonl'),GREEN),('full',read_losses('train-full-*/events.jsonl'),BLUE)]
im=C();d=ImageDraw.Draw(im);t(d,55,45,'Реальные train-loss по журналу 599 обновлений · не WER',40,NAVY,True)
x0,y0,x1,y1=170,160,2200,680;d.line((x0,y1,x1,y1),fill=MUTED,width=3);d.line((x0,y0,x0,y1),fill=MUTED,width=3)
for v in [0,.2,.4,.6,.8,1.0]:
 y=y1-int(v/(1.0)*(y1-y0));d.line((x0,y,x1,y),fill='#E0E7EC',width=2);t(d,x0-25,y,f'{v:g}',22,MUTED,False,'rm')
for label,vals,color in series:
 smooth=[sum(vals[max(0,i-9):i+1])/len(vals[max(0,i-9):i+1]) for i in range(len(vals))]
 pts=[(x0+int(i/(len(vals)-1)*(x1-x0)),y1-int(min(1.0,max(0,v))/(1.0)*(y1-y0))) for i,v in enumerate(smooth)]
 d.line(pts,fill=color,width=5)
for i,(label,vals,color) in enumerate(series):
 x=1650+i*330;d.line((x,760,x+55,760),fill=color,width=8);t(d,x+70,760,label,27,INK,True,'lm')
t(d,170,790,'Обучающая потеря сглажена по 10 шагам; проверочная WER измерялась отдельно после запуска.',24,MUTED)
save(im,'training-loss.png')

# Outcomes of the single-input LLM branch against its Qwen baseline.
im=C();d=ImageDraw.Draw(im);t(d,55,48,'Одна гипотеза + LLM · 172 принятые замены',40,NAVY,True)
for i,(lab,v,c) in enumerate([('Фраза стала лучше',30,GREEN),('Фраза стала хуже',50,RED),('Текст изменился, ошибок столько же',92,GOLD)]):
 y=205+i*180;t(d,75,y+38,lab,32,NAVY,True);box(d,(820,y,1990,y+82),'#EDF1F4',LINE,18,0);d.rounded_rectangle((820,y,820+int(v/100*1170),y+82),radius=18,fill=c);t(d,2060,y+40,str(v),36,INK,True,'lm')
t(d,820,790,'WER: 24,93% → 25,28%  (+0,35 п.п.)',31,RED,True)
save(im,'llm-single-outcomes.png')

# LLM correction pipeline with the two tested conditions kept distinct.
im=C();d=ImageDraw.Draw(im);t(d,55,45,'Два разных эксперимента с внешней LLM · один формат результата',40,NAVY,True)
for y,title,inputs,gate,c in [(160,'ОДИН ВХОД','Qwen transcript','one word, justified by local context',BLUE),(470,'ДВА ВХОДА','Qwen transcript + GigaAM transcript','one replacement must occur in GigaAM',GREEN)]:
 box(d,(65,y,540,y+220),'#F5F7FA',LINE);t(d,300,y+55,'ASR текст',31,NAVY,True,'mm');t(d,300,y+130,inputs,25,MUTED,False,'mm')
 ar(d,(560,y+110),(690,y+110),c,7);box(d,(710,y,1260,y+220),PALE,c);t(d,985,y+70,'LLM редактор',34,NAVY,True,'mm');t(d,985,y+135,'аудио ей не дают',25,MUTED,False,'mm')
 ar(d,(1280,y+110),(1400,y+110),c,7);box(d,(1420,y,2325,y+220),'#FFF7E5',GOLD);t(d,1870,y+65,'GATE',29,NAVY,True,'mm');t(d,1870,y+135,gate,25,INK,False,'mm')
t(d,70,785,'Вход и правило принятия отличаются: эффект каждого фактора отдельно не измерен.',27,RED,True)
save(im,'llm-pipelines.png')
# Supported two-ASR branch: accepted edits compared to baseline Qwen.
im=C();d=ImageDraw.Draw(im);t(d,55,48,'Qwen + GigaAM gate · 112 принятых замен',40,NAVY,True)
for i,(lab,v,c) in enumerate([('Фраза стала лучше',102,GREEN),('Фраза стала хуже',6,RED),('Ошибок столько же, текст изменился',4,GOLD)]):
 y=200+i*180;t(d,75,y+38,lab,30,NAVY,True);box(d,(920,y,1990,y+82),'#EDF1F4',LINE,18,0);d.rounded_rectangle((920,y,920+int(v/110*1070),y+82),radius=18,fill=c);t(d,2060,y+40,str(v),36,INK,True,'lm')
t(d,920,790,'WER: 24,93% → 23,27%  (−1,66 п.п.)',31,GREEN,True)
save(im,'llm-supported-outcomes.png')
# Narrative map for the seminar: follow one error through measurable interventions.
im=C();d=ImageDraw.Draw(im);t(d,55,48,'Главный вопрос: какой шаг помог — и какую ошибку добавил?',40,NAVY,True)
items=[('1','ЗАДАЧА','что распознаём'),('2','ТЕОРИЯ И МОДЕЛИ','как звук становится текстом'),('3','СРАВНЕНИЕ','одинаковые WAV и эталон'),('4','УЛУЧШЕНИЯ','LLM и два вида обучения'),('5','ВЫБОР','точность и цена')]
xs=[65,525,985,1445,1905]
for i,((n,h,b),x) in enumerate(zip(items,xs)):
 box(d,(x,235,x+400,580),PALE if i<4 else '#FFF5DF',BLUE if i<4 else GOLD,26,4);t(d,x+45,295,n,43,GOLD,True);t(d,x+45,385,h,28,NAVY,True);t(d,x+45,470,b,26,MUTED)
 if i<4:ar(d,(x+410,410),(x+450,410))
t(d,65,710,'От одной записи — к проверенному выбору системы',31,INK,True)
save(im,'story-arc.png')

# Actual waveform and STFT spectrogram of validation:000089.wav, then the conceptual ASR path.
import numpy as np
wavpath=Path(__file__).parents[4]/'library/seminars/sem-15/data/golos-farfield/validation/000089.wav'
with wave.open(str(wavpath),'rb') as wf:
 sr=wf.getframerate();raw=wf.readframes(wf.getnframes());vals=np.frombuffer(raw,dtype='<i2').astype(np.float32)
# 25 ms Hann frames with 10 ms hop and 512-point real FFT.
win=np.hanning(400).astype(np.float32);hop=160
frames=np.stack([vals[i:i+400]*win for i in range(0,len(vals)-400,hop)])
spec=np.abs(np.fft.rfft(frames,n=512,axis=1)).T
spec=np.log1p(spec);lo,hi=np.percentile(spec,[10,99.5]);spec=np.clip((spec-lo)/(hi-lo+1e-8),0,1)
heat=np.zeros((spec.shape[0],spec.shape[1],3),dtype=np.uint8)
heat[:,:,0]=(35+180*spec).astype(np.uint8);heat[:,:,1]=(55+150*spec).astype(np.uint8);heat[:,:,2]=(90+120*spec).astype(np.uint8)
specim=Image.fromarray(np.transpose(heat,(1,0,2))).resize((600,350))
im=C();d=ImageDraw.Draw(im);t(d,55,42,'ASR: из непрерывного сигнала получить последовательность слов',39,NAVY,True)
# waveform panel
box(d,(50,190,500,630),'#F5F7FA',LINE);t(d,275,235,'ВОЛНА · 16 kHz',27,NAVY,True,'mm')
peak=np.max(np.abs(vals)) or 1
for i in range(350):
 chunk=vals[int(i*len(vals)/350):max(int(i*len(vals)/350)+1,int((i+1)*len(vals)/350))]
 amp=float(np.max(np.abs(chunk))/peak);x=80+i;hh=int(150*amp);d.line((x,430-hh,x,430+hh),fill=BLUE,width=2)
t(d,275,560,'2,445 секунды',25,MUTED,False,'mm')
# actual spectrogram
box(d,(560,190,1210,630),'#F5F7FA',LINE);t(d,885,235,'STFT · частота × время',27,NAVY,True,'mm');im.paste(specim,(585,270));t(d,885,595,'время →',24,MUTED,False,'mm')
# path boxes
for i,(x,h,b,c) in enumerate([(1300,'АКУСТИЧЕСКАЯ','что услышано?',BLUE),(1830,'ДЕКОДЕР / LM','какие слова?',GOLD)]):
 box(d,(x,245,x+500,540),PALE if c==BLUE else '#FFF5DF',c,28,5);t(d,x+250,340,h,30,NAVY,True,'mm');t(d,x+250,425,b,28,MUTED,False,'mm')
 if i==0: ar(d,(1815,390),(1820,390))
t(d,1300,620,'Для разных моделей различаются блоки и способ декодирования.',25,MUTED)
save(im,'asr-theory.png')

# Experiment exposition and baseline WER in one visual.
im=C();d=ImageDraw.Draw(im);t(d,50,42,'Эксперимент: сравниваем системы по WER = (S + D + I) / N',40,NAVY,True)
box(d,(55,125,735,750),'#F5F7FA',LINE);t(d,395,185,'ПРОТОКОЛ',30,NAVY,True,'mm')
for i,line in enumerate(['933 validation WAV','5 784 эталонных слова','16 kHz · mono','1 декодированный текст / WAV','одна нормализация и WER','test: 1 916 WAV · не запускали']):
 y=265+i*74;d.ellipse((100,y-9,118,y+9),fill=GOLD if i<5 else RED);t(d,145,y,line,26,INK,i==0)
# baseline bars
vals=[('GigaAM v3 CTC',2.90,GREEN),('Qwen3-ASR-0.6B',24.93,BLUE),('Whisper small',37.72,GOLD)]
for i,(lab,v,c) in enumerate(vals):
 y=185+i*175;t(d,835,y+25,lab,28,NAVY,True);box(d,(835,y+65,2185,y+115),'#EDF1F4',LINE,15,0);d.rounded_rectangle((835,y+65,835+int(v/40*1350),y+115),radius=15,fill=c);t(d,2230,y+90,f'{v:.2f}%',31,INK,True,'lm')
t(d,840,735,'Применяется на том же split только после описания входа и единицы счёта.',25,MUTED)
save(im,'wer-experiment.png')
# Intro: expose the real signal before showing any transcript.
with wave.open(str(wavpath),'rb') as wf: intro_vals=np.frombuffer(wf.readframes(wf.getnframes()),dtype='<i2').astype(np.float32)
im=C();d=ImageDraw.Draw(im);t(d,60,55,'Один сигнал. Три системы. Один вопрос: какой текст они услышат?',40,NAVY,True)
box(d,(70,180,2330,700),'#F5F7FA',LINE,32,4);t(d,120,245,'validation:000089.wav · 16 kHz · 2,445 с',30,NAVY,True)
for i in range(950):
 a=int(i*len(intro_vals)/950);b=max(a+1,int((i+1)*len(intro_vals)/950));amp=float(np.max(np.abs(intro_vals[a:b]))/(np.max(np.abs(intro_vals)) or 1));x=130+i*2.25;hh=int(195*amp);d.line((x,470-hh,x,470+hh),fill=BLUE,width=2)
t(d,120,610,'Вопрос залу: все ли распознаватели восстановят одну и ту же фразу?',32,INK,True)
save(im,'opening-waveform.png')
# The exposed hypotheses for the opening WAV: same recording, common reference.
im=C();d=ImageDraw.Draw(im);t(d,55,42,'validation:000089.wav · одна запись → четыре строки для сравнения',39,NAVY,True)
rows=[('ЭТАЛОН','афина завтра будет дождь или солнечно',GREEN),('GigaAM v3 CTC','афина завтра будет дождь или солнечно',GREEN),('Whisper small','а вилль завтра будет дождь и солнечный',RED),('Qwen3-ASR-0.6B','официально будет дождь или солнечный',GOLD)]
for i,(lab,phrase,c) in enumerate(rows):
 y=145+i*155;box(d,(55,y,450,y+112),PALE if i<2 else '#F7F9FA',c,22,4);t(d,85,y+56,lab,28,NAVY,True,'lm');box(d,(485,y,2340,y+112),'#F5F7FA',LINE,22,2);t(d,530,y+56,phrase,34,INK,i==0,'lm')
t(d,60,790,'Проверяем гипотезы после прослушивания; эталон задаёт единое основание сравнения.',26,MUTED)
save(im,'sample-transcripts-000089.png')
