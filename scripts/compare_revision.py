"""Regrade historical outputs with today's rules; never present old scores as comparable as-is."""
import copy
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from chef.evaluation import correct, abstains, appropriate, grounding
from eval import summarize

cases={c['id']:c for c in map(json.loads,(ROOT/'tests.jsonl').read_text(encoding='utf-8').splitlines())}
docs={d['id']:d for d in json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))}
old=ROOT/'results/before_revision'
rows=[]
for line in (old/'raw.jsonl').read_text(encoding='utf-8').splitlines():
    r=copy.deepcopy(json.loads(line));c=cases[r['case_id']]
    r['retrieved']=[{**d,'text':docs[d['id']]['text']} for d in r['retrieved']]
    m=r['metrics'];m.update(faithfulness_verified=None,claim_support_rate=None,recommendation_success=None)
    if r['category']=='answerable':
        m['accuracy']=bool(correct(c,r['answer']) and r['status']=='ok')
        audit=grounding(r['answer'],r['retrieved']) if r['level']>=1 else []
        r['claim_audit']=audit
        if r['level']>=1:
            m['claim_support_rate']=sum(a['verified'] for a in audit)/len(audit) if audit else None
            m['faithfulness_verified']=bool(audit and all(a['verified'] for a in audit) and m['citation_validity'])
    elif r['category']=='unanswerable':m['abstention']=bool(abstains(r['answer']) and r['status']=='ok')
    elif r['category']=='ambiguous':m['behavior_success']=bool(appropriate(c,r) and r['status']=='ok')
    r['grading_provenance']='Historical generation; regraded with v2 rules. Original raw.jsonl unchanged.'
    rows.append(r)
(old/'regraded_summary.json').write_text(json.dumps(summarize(rows),indent=2),encoding='utf-8')
(old/'regraded_claim_audit.json').write_text(json.dumps([
    {'level':r['level'],'case_id':r['case_id'],'answer':r['answer'],'accuracy':r['metrics']['accuracy'],
     'claim_audit':r.get('claim_audit',[])} for r in rows if r['category']=='answerable'],indent=2),encoding='utf-8')
new=ROOT/'results/reference/summary.json'
if (ROOT/'results/benchmark/summary.json').exists():new=ROOT/'results/benchmark/summary.json'
comparison={'note':'Before and after use the same v2 rules on the 40 core cases. Supplemental cases have no historical counterpart.',
            'before':summarize(rows),'after':json.loads(new.read_text(encoding='utf-8'))}
(ROOT/'results/revision_comparison.json').write_text(json.dumps(comparison,indent=2),encoding='utf-8')
print('Historical outputs preserved and regraded; comparison written.')
