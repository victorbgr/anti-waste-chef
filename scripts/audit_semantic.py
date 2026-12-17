"""Independent semantic audit of saved outputs: no generation or action occurs."""
import argparse,json,sys,time,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from chef.semantic import SemanticJudge
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--input',default='results/reference/raw.jsonl');parser.add_argument('--output',default='results/semantic/reference_audit.json');args=parser.parse_args()
cal=json.loads((ROOT/'results/semantic/calibration.json').read_text(encoding='utf-8'))
judge=SemanticJudge(threshold=cal['threshold']);data=(ROOT/args.input).read_bytes();rows=[json.loads(s) for s in data.splitlines()]
started=time.perf_counter();audits=[]
for row in rows:
    if row['category']!='answerable':continue
    claims=judge.audit(row['answer'],row.get('observed_sources',row['retrieved']))
    normalize=lambda text:re.sub(r'\s+',' ',text).strip(' \t\n.\"').lower()
    for claim in claims:
        claim['exact_span_supported']=any(normalize(claim['raw_claim']) in normalize(text) for text in claim['source_texts'].values())
    audits.append({'run_id':row['run_id'],'level':row['level'],'case_id':row['case_id'],'suite':row.get('suite','core'),
       'answer':row['answer'],'claims':claims,'supported_fraction':sum(c['label']=='supported' for c in claims)/len(claims) if claims else None,
       'all_supported':bool(claims and all(c['label']=='supported' for c in claims))})
summary=[]
for level in sorted({a['level'] for a in audits}):
    group=[a for a in audits if a['level']==level and a['suite']=='core'];claims=[c for a in group for c in a['claims']]
    summary.append({'level':level,'n_answers':len(group),'n_claims':len(claims),
      'supported_fraction':sum(c['label']=='supported' for c in claims)/len(claims) if claims else None,
      'all_supported_answers':sum(a['all_supported'] for a in group)/len(group),
      'disagreements_with_exact_copy':sum(c['exact_span_supported'] and c['label']!='supported' for c in claims),
      'labels':{k:sum(c['label']==k for c in claims) for k in ['supported','contradicted','unsupported','unverified']}})
record={'model':judge.model,'revision':judge.revision,'input_sha256':hashlib.sha256(data).hexdigest(),
        'evaluator_sources':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['chef/semantic.py','scripts/audit_semantic.py','results/semantic/calibration.json']},
        'calibration_file':'results/semantic/calibration.json','human_validated':False,'status':cal['status'],
        'duration_s':time.perf_counter()-started,'summary':summary,'audits':audits}
out=ROOT/args.output;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
