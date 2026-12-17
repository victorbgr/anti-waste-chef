"""Calibrate only on20 fixed reference pairs, then evaluate20 disjoint pairs."""
import json,sys,time,csv,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from chef.semantic import SemanticJudge
rows=[json.loads(s) for s in (ROOT/'evaluation/semantic_cases.jsonl').read_text(encoding='utf-8').splitlines()]
judge=SemanticJudge();started=time.perf_counter();pred=judge.predict([(r['premise'],r['claim']) for r in rows])
def metrics(items):
    n=len(items);tp=sum(r['expected']=='supported' and p['label']=='supported' for r,p in items)
    fp=sum(r['expected']!='supported' and p['label']=='supported' for r,p in items)
    fn=sum(r['expected']=='supported' and p['label']!='supported' for r,p in items)
    confusion={g:{p:0 for p in ['supported','contradicted','unsupported','unverified']} for g in ['supported','contradicted','unsupported']}
    for r,p in items:confusion[r['expected']][p['label']]+=1
    return {'n':n,'three_class_accuracy':sum(r['expected']==p['label'] for r,p in items)/n,
      'binary_support_accuracy':sum((r['expected']=='supported')==(p['label']=='supported') for r,p in items)/n,
      'support_precision':tp/(tp+fp) if tp+fp else None,'support_recall':tp/(tp+fn) if tp+fn else None,
      'support_f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,'confusion':confusion}
cal=[(r,p) for r,p in zip(rows,pred) if r['split']=='calibration']
# Confidence selection is constrained by calibration support precision only;
# never tune thresholds or model choice on the held-out results.
candidates=[]
for threshold in [0.,.6,.7,.8,.9,.95]:
    gated=[(r,{**p,'label':p['label'] if p['confidence']>=threshold else 'unverified'}) for r,p in cal]
    m=metrics(gated);coverage=sum(p['label']!='unverified' for r,p in gated)/len(gated)
    candidates.append({'threshold':threshold,'metrics':m,'coverage':coverage})
valid=[c for c in candidates if (c['metrics']['support_precision'] or 0)>=.95]
selected=max(valid,key=lambda c:(c['coverage'],-c['threshold'])) if valid else candidates[-1]
threshold=selected['threshold']
final=[{**p,'label':p['label'] if p['confidence']>=threshold else 'unverified'} for p in pred]
record={'model':judge.model,'revision':judge.revision,'threshold':threshold,'calibration':selected['metrics'],
 'reference_sha256':hashlib.sha256((ROOT/'evaluation/semantic_cases.jsonl').read_bytes()).hexdigest(),
 'evaluator_source_sha256':hashlib.sha256((ROOT/'chef/semantic.py').read_bytes()).hexdigest(),
 'validation':metrics([(r,p) for r,p in zip(rows,final) if r['split']=='validation']),
 'selection_candidates':candidates,'duration_s':time.perf_counter()-started,
 'annotation_origin':'AI-authored explicit source/claim references; human validation pending',
 'human_reviewed':False,'status':'exploratory_semantic_estimator_not_ground_truth',
 'predictions':[dict(r,prediction=p) for r,p in zip(rows,final)]}
out=ROOT/'results/semantic';out.mkdir(exist_ok=True)
(out/'calibration.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
review_path=ROOT/'evaluation/human_review.csv'
previous={}
if review_path.exists():
    with review_path.open(encoding='utf-8-sig',newline='') as f:
        previous={r['id']:r for r in csv.DictReader(f)}
with review_path.open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['id','split','source_id','premise','claim','expected','rationale','human_label','human_notes']);writer.writeheader()
    writer.writerows({**{k:r[k] for k in ['id','split','source_id','premise','claim','expected','rationale']},
      'human_label':previous.get(r['id'],{}).get('human_label',''),'human_notes':previous.get(r['id'],{}).get('human_notes','')} for r in rows)
print(json.dumps({k:record[k] for k in ['threshold','calibration','validation','status']},indent=2))
