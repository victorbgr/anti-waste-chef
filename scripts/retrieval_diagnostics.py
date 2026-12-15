"""Additional contrastive retrieval diagnostics, separate from the frozen 40-case benchmark."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from chef.retrieval import Retriever
r=Retriever()
cases=[json.loads(s) for s in (ROOT/'diagnostics.jsonl').read_text().splitlines()]
rows=[]
for c in cases:
    row=dict(c)
    for mode in ('dense','hybrid'):
        docs=r.search(c['prompt'],hybrid=mode=='hybrid',k=len(r.docs))
        row[mode+'_rank']=next(i+1 for i,d in enumerate(docs) if d['id'] in c['relevant'])
        row[mode+'_top5']=[d['id'] for d in docs[:5]]
    rows.append(row)
result={'scope':'Additional diagnostics only; not mixed into the 40 primary cases.',
        'n':len(rows),'dense_mrr':sum(1/x['dense_rank'] for x in rows)/len(rows),
        'hybrid_mrr':sum(1/x['hybrid_rank'] for x in rows)/len(rows),'cases':rows}
(ROOT/'results/retrieval_diagnostics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print([(x['id'],x['dense_rank'],x['hybrid_rank']) for x in rows])
print('MRR dense',result['dense_mrr'],'hybrid',result['hybrid_mrr'])
