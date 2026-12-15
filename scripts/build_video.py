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
SCENES=[
 ('01_interface.png','Anti-Waste Chef | measured generative AI',
  'Welcome to Anti Waste Chef, the generative AI project by Baptiste Seitz and Victor Bougro. The assistant works in English. It helps people cook from a synthetic pantry, scale recipes, and prepare a simulated shopping order. This walkthrough uses real application captures, with waiting time removed and a synthetic voice. The selector keeps all four levels available: language model only, retrieval, an agent with tools, and the hybrid retrieval extension.'),
 ('03_corpus.png','1 | A small, explicit reference corpus',
  'The recipe library contains thirty original teaching recipes and seven rule documents. Each recipe stays in one complete chunk, keeping servings, ingredients and method together. The recipe data and the pantry are separate. Level one searches the recipe documents with dense embeddings. Level three adds B M twenty five and reciprocal rank fusion. Both return the top five sources. The extension is compared on the same tests, including any result that shows no improvement.'),
 ('02_pantry.png','2 | Synthetic pantry and expiry priority',
  'Here is the pantry used by the tools. The scenario date is fixed at November twentieth, twenty twenty six, so the results do not depend on today’s date. Lots before that date are excluded. Remaining lots are sorted by the nearest use by date. This is a demonstration of inventory logic, not a food safety assessment. Planning a recipe does not reserve or consume stock. Water is treated as freely available, while every other missing ingredient is calculated explicitly.'),
 ('04_grounded_answer.png','3 | A grounded answer with a source',
  'First, a successful document question. We ask how much pasta is needed in the tomato pasta recipe for two servings. The grounded system retrieves the original recipe and can cite its stable source identifier. The reference says two hundred grams of pasta, three hundred grams of tomato, and twenty millilitres of olive oil. The interface displays the answer, retrieved sources, latency and token count. The raw execution is downloadable, so the answer can be checked against the actual context.'),
 ('05_abstention.png','4 | Declining an undocumented fact',
  'Now we ask for the exact calorie content of banana pancakes. The project does not contain nutritional measurements. An appropriate grounded answer abstains instead of inventing a number. This example illustrates the expected behavior; the benchmark also checks other unknown questions. Merely retrieving related recipes does not make the requested fact available. Our evaluation keeps abstention separate from answer accuracy, and the report explains the limitations of checking the declared behavior automatically.'),
 ('06_confirmation.png','5 | A multi-step task and an exact proposal',
  'At level two, we request tomato pasta for four servings and a shopping proposal. The model chooses three tools: read the pantry, plan the recipe, and request order submission. The code computes the quantities. Four servings require four hundred grams of pasta and six hundred grams of tomato. The pantry provides one hundred and fifty grams of pasta and three hundred grams of tomato. Therefore the exact missing quantities are two hundred and fifty grams of pasta and three hundred grams of tomato. No order has been written yet.'),
 ('07_trace.png','6 | Inspecting the actual tool sequence',
  'The execution trace shows tool names, arguments, outputs and model token usage. The agent loop is written in Python and has explicit step and token limits. Errors from tools return to the model. When submit order returns awaiting confirmation, the loop stops and the application displays the verified proposal. Approval is not an argument the model can invent. A retrieved instruction, a sentence saying confirmed, or a proposal from another session cannot grant permission. The unit tests cover these cases.'),
 ('08_order.png','7 | User confirmation creates the simulated order',
  'The dedicated confirmation button approves this exact proposal in the current session. Only then does the application write a simulated order to SQLite. The order contains the same recipe, serving count and missing ingredients shown before confirmation. Submitting the same approved proposal twice returns the existing order instead of duplicating it. A changed pantry or an expired proposal requires a new plan and a new confirmation. Nothing is sent to a real supermarket, and no payment or external purchase occurs.'),
 ('09_benchmark.png','8 | Results, failures and reproducibility',
  'The final comparison uses forty frozen cases at every level: twenty document questions, five unknown questions, ten multi step tasks, and five ambiguous or unrelated requests. Each task runs with three seeds. Pass cubed requires all three attempts to succeed. The report includes the measured table, five real failures, costs and limitations. Accuracy and source faithfulness are explicitly labeled automatic proxies. The source archive includes the data, tests, raw traces and evaluation command. A simple corpus can make retrieval improvements negligible, and we preserve that conclusion rather than inventing a gain.')
]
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
