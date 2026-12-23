#!/usr/bin/env python3
"""Embed on-click audio buttons into the built Seminar 15 PowerPoint.

PowerPoint stores trim boundaries in p14:media. The media source remains the
unaltered licensed file; only playback start/end are trimmed for the excerpt.
"""
from pathlib import Path
import sys
from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Inches
import yaml

HERE=Path(__file__).resolve().parent
AUDIO=HERE/'audio'
PPTX=HERE/'sem-15.pptx'
P14='http://schemas.microsoft.com/office/powerpoint/2010/main'
etree.register_namespace('p14',P14)

MEDIA=yaml.safe_load((HERE/'audio/media.yaml').read_text(encoding='utf-8'))['clips']

def mp3_duration(path:Path)->float:
    data=path.read_bytes(); i=0
    if data[:3]==b'ID3' and len(data)>=10:
        size=((data[6]&0x7f)<<21)|((data[7]&0x7f)<<14)|((data[8]&0x7f)<<7)|(data[9]&0x7f)
        i=10+size+(10 if data[5]&0x10 else 0)
    bitrate_tables={
      (3,1):[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320,0],
      (2,1):[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160,0],
      (0,1):[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160,0],
    }
    sample_base={3:[44100,48000,32000],2:[22050,24000,16000],0:[11025,12000,8000]}
    frames=0; total=0.0; first=None
    while i+4<=len(data):
        h=int.from_bytes(data[i:i+4],'big')
        if h>>21 != 0x7ff: i+=1; continue
        ver=(h>>19)&3; layer=(h>>17)&3; bi=(h>>12)&15; si=(h>>10)&3; pad=(h>>9)&1
        if ver==1 or layer!=1 or bi in (0,15) or si==3: i+=1; continue
        vkey=3 if ver==3 else (2 if ver==2 else 0)
        br=bitrate_tables[(vkey,1)][bi]*1000; sr=sample_base[vkey][si]
        if br==0 or sr==0: i+=1; continue
        length=int((144 if ver==3 else 72)*br/sr)+pad
        if length<24 or i+length>len(data): i+=1; continue
        samples=1152 if ver==3 else 576
        if first is None: first=(sr,ver)
        elif first[0]!=sr: i+=length; continue
        frames+=1; total+=samples/sr; i+=length
    if not frames: raise ValueError(f'Could not parse MP3 frames: {path}')
    return total

def poster(path:Path,label:str):
    im=Image.new('RGB',(800,220),'#14284B');d=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44)
    d.rounded_rectangle((24,24,776,196),radius=30,fill='#14284B',outline='#FFC14B',width=5)
    d.polygon([(75,72),(75,148),(142,110)],fill='#FFC14B')
    d.text((178,110),label,font=font,fill='white',anchor='lm')
    p=HERE/'audio'/('poster-'+''.join(c if c.isalnum() else '-' for c in label.lower())+'.png')
    im.save(p); return p

def main():
    if not PPTX.exists(): raise FileNotFoundError(PPTX)
    pres=Presentation(str(PPTX)); total=0
    grouped={}
    for item in MEDIA: grouped.setdefault(item['slide'],[]).append(item)
    for slide_no,items in grouped.items():
        slide=pres.slides[slide_no-1]
        titles=[s for s in slide.shapes if s.is_placeholder and s.placeholder_format.type==PP_PLACEHOLDER.TITLE]
        if titles:
            titles[0].width=Inches(10.75)
        for idx,item in enumerate(items):
            filename=item['file']; label=item['label']; start=item.get('start',0.0); end=item.get('end')
            path=AUDIO/filename
            if not path.exists(): raise FileNotFoundError(path)
            if filename.lower().endswith('.mp3'):
                dur=mp3_duration(path)
            else:
                import wave
                with wave.open(str(path),'rb') as w: dur=w.getnframes()/w.getframerate()
            if end is not None and not (0<=start<end<=dur): raise ValueError(f'Invalid trim {filename} {start}:{end} / {dur:.3f}s')
            x=Inches(11.25); y=Inches(.15+idx*.58); w=Inches(1.82); h=Inches(.48)
            shape=slide.shapes.add_movie(str(path),x,y,w,h,poster_frame_image=str(poster(path,label)),mime_type='audio/mpeg' if filename.lower().endswith('.mp3') else 'audio/wav')
            if end is not None:
                media=next(el for el in shape._element.iter() if el.tag==f'{{{P14}}}media')
                trim=etree.Element(f'{{{P14}}}trim')
                trim.set('st',f'{start*1000:g}ms')
                trim.set('end',f'{(dur-end)*1000:g}ms')
                media.insert(0,trim)
            total+=1
    pres.save(str(PPTX))
    print(f'Embedded {total} on-click media objects in {len(grouped)} slides.')
    for fn in ('S14-bez-podkladki.mp3','S14-s-podkladkoy.mp3'):
        print(f'{fn}: {mp3_duration(AUDIO/fn):.3f}s')

if __name__=='__main__': main()
