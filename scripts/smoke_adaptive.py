import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from chef.engine import Engine
from chef.retrieval import Retriever
from chef.tools import Tools
engine=Engine(Retriever())
cases=[(3,'How much pasta in the tomato pasta recipe for two servings?'),
 (3,'Read my pantry, plan tomato pasta for 4 servings and submit the missing-ingredient shopping proposal for my confirmation.'),
 (3,'Compare spinach omelette and spinach rice for 2 servings, prioritize expiry and submit a shopping proposal for the best recipe.')]
if '--question-only' in sys.argv:cases=cases[:1]
print('Adaptive model ready',flush=True)
for level,prompt in cases:
    t=Tools();r=engine.run(prompt,level,t)
    print(json.dumps({k:r.get(k) for k in ['status','answer','total_tokens','workflow']},ensure_ascii=True),flush=True)
    if r['status']!='ok':print(json.dumps(r['steps'],ensure_ascii=True),flush=True)
    with (ROOT/'tmp/adaptive_smoke.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    t.close()
