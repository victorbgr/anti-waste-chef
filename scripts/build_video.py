"""Narrated 3-5 minute walkthrough from REAL application captures, not mocked UI."""
import json
import os
import re
import subprocess
import sys
import textwrap
import wave
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'deliverables'
WORK=ROOT/'tmp/video';WORK.mkdir(parents=True,exist_ok=True)
SCENES=json.loads((ROOT/'docs/demo_scenes.json').read_text(encoding='utf-8'))
if '--audio-only' not in sys.argv:
    for filename,_,_ in SCENES:
        if not (OUT/'screens'/filename).exists():
            raise SystemExit('Missing real application capture: '+filename)

# SAPI is local Windows text-to-speech. Use UTF-8 input files to avoid shell escaping.
for i,(_,title,text) in enumerate(SCENES):
    (WORK/f'{i:02}.txt').write_text(text,encoding='utf-8')
ps=r'''
Add-Type -AssemblyName System.Speech
$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice.SelectVoice('Microsoft Zira Desktop')
$voice.Rate = 2
Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.txt' | Sort-Object Name | ForEach-Object {
    $target = [System.IO.Path]::ChangeExtension($_.FullName, '.wav')
    $voice.SetOutputToWaveFile($target)
    $voice.Speak([System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8))
}
$voice.Dispose()
'''
(WORK/'voice.ps1').write_text(ps,encoding='utf-8-sig')
subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(WORK/'voice.ps1')],check=True)
durations=[]
for i in range(len(SCENES)):
    with wave.open(str(WORK/f'{i:02}.wav'),'rb') as sound:
        durations.append(max(22,sound.getnframes()/sound.getframerate()+1.5))
if not 180<=sum(durations)<=300:
    raise SystemExit(f'Planned duration {sum(durations):.1f}s falls outside 3-5 minutes. Adjust voice rate.')
if '--audio-only' in sys.argv:
    (OUT/'Script_demonstration.txt').write_text('\n\n'.join(title+'\n'+text for _,title,text in SCENES),encoding='utf-8')
    print(f'Narration prepared: {sum(durations):.1f}s including scene pauses.')
    raise SystemExit(0)
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',34)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
segments=[];srt=[];elapsed=0

def stamp(seconds):
    ms=round(seconds*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

for i,(filename,title,text) in enumerate(SCENES):
    wav=WORK/f'{i:02}.wav'
    with wave.open(str(wav),'rb') as sound:duration=sound.getnframes()/sound.getframerate()
    length=max(22,duration+1.5)
    im=Image.new('RGB',(1600,1120),'#173e2c');draw=ImageDraw.Draw(im)
    draw.text((64,32),title,font=font,fill='white')
    shot=Image.open(OUT/'screens'/filename).convert('RGB');shot.thumbnail((1510,960),Image.Resampling.LANCZOS)
    im.paste(shot,((1600-shot.width)//2,98))
    draw.text((64,1074),'Real application captures | synthetic narration | waiting time shortened',font=small,fill='#dce9df')
    frame=WORK/f'{i:02}.png';im.save(frame)
    video=WORK/f'{i:02}.mp4'
    subprocess.run([ffmpeg,'-y','-loglevel','error','-loop','1','-framerate','1','-i',str(frame),'-i',str(wav),
                    '-t',str(length),'-vf','fps=24,format=yuv420p','-af','apad',
                    '-c:v','libx264','-preset','veryfast','-crf','22','-c:a','aac','-b:a','128k',str(video)],check=True)
    segments.append(video)
    sentences=re.split(r'(?<=[.!?])\s+',text)
    weights=[len(s.split()) for s in sentences];weight=sum(weights)
    pos=elapsed
    for sentence,w in zip(sentences,weights):
        end=pos+duration*w/weight
        srt.append(f'{len(srt)+1}\n{stamp(pos)} --> {stamp(end)}\n'+textwrap.fill(sentence,86)+'\n')
        pos=end
    elapsed+=length

if not 180<=elapsed<=300:
    raise SystemExit(f'Video duration {elapsed:.1f}s falls outside the 3-5 minute requirement. Adjust narration or voice rate.')
(WORK/'concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in segments),encoding='utf-8')
output=OUT/'Demonstration_Anti_Waste_Chef.mp4'
subprocess.run([ffmpeg,'-y','-loglevel','error','-f','concat','-safe','0','-i',str(WORK/'concat.txt'),'-c','copy','-movflags','+faststart',str(output)],check=True)
(OUT/'Demonstration_Anti_Waste_Chef.srt').write_text('\n'.join(srt),encoding='utf-8')
(OUT/'Script_demonstration.txt').write_text('\n\n'.join(title+'\n'+text for _,title,text in SCENES),encoding='utf-8')
(OUT/'video_metadata.json').write_text(json.dumps({'duration_s':elapsed,'width':1600,'height':1120,'voice':'Microsoft Zira Desktop, synthetic','source':'real Streamlit captures','scenes':len(SCENES)},indent=2),encoding='utf-8')
print(f'Created {output}, duration {elapsed:.1f} seconds.')
