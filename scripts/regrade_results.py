"""Regrade saved outputs after a rubric-only fix, preserving generation provenance.

No LLM call and no business action. Original metrics and evaluator remain available.
Only chef/evaluation.py may differ from the generation source snapshot.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from chef.evaluation import correct, abstains, appropriate, grounding
from eval import summarize

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--directory',default='results/benchmark')
args=parser.parse_args()
directory=(ROOT/args.directory).resolve()
if not directory.is_relative_to(ROOT/'results'):raise SystemExit('Choose a results subdirectory.')
manifest=json.loads((directory/'manifest.json').read_text(encoding='utf-8'))
snapshot=json.loads((directory/'generation_source_hashes.json').read_text(encoding='utf-8'))
changed=[name for name,digest in snapshot.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest]
if changed!=['chef/evaluation.py']:raise SystemExit('Expected only the documented rubric change; found '+repr(changed))
cases={c['id']:c for filename in ['tests.jsonl','supplemental.jsonl']
       for c in map(json.loads,(ROOT/filename).read_text(encoding='utf-8').splitlines())}
rows=[json.loads(s) for s in (directory/'raw.jsonl').read_text(encoding='utf-8').splitlines()]
if len(rows)!=304:raise SystemExit('Finish all 304 executions before final regrading.')
original=directory/'original_metrics.jsonl'
if original.exists():raise SystemExit('Original metrics already saved; refusing to overwrite grading history.')
original.write_text(''.join(json.dumps({'run_id':r['run_id'],'metrics':r['metrics']})+'\n' for r in rows),encoding='utf-8')
(directory/'raw_generation.jsonl').write_bytes((directory/'raw.jsonl').read_bytes())
(directory/'generation_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
for r in rows:
    c=cases[r['case_id']];m=r['metrics']
    if r['category']=='answerable':
        m['accuracy']=bool(correct(c,r['answer']) and r['status']=='ok')
        audit=grounding(r['answer'],r['retrieved']) if r['level']>=1 else []
        r['claim_audit']=audit
        if r['level']>=1:
            m['claim_support_rate']=sum(a['verified'] for a in audit)/len(audit) if audit else None
            m['faithfulness_verified']=bool(audit and all(a['verified'] for a in audit) and m['citation_validity'])
    elif r['category']=='unanswerable':m['abstention']=bool(abstains(r['answer']) and r['status']=='ok')
    elif r['category']=='ambiguous':m['behavior_success']=bool(appropriate(c,r) and r['status']=='ok')
    r['grading_version']='2.1: plural units and short answers accepted; no generation changed'
preserved=[json.loads(s) for s in (directory/'raw_generation.jsonl').read_text(encoding='utf-8').splitlines()]
without_grading=lambda r:{k:v for k,v in r.items() if k not in ('metrics','claim_audit','grading_version')}
assert [without_grading(r) for r in preserved]==[without_grading(r) for r in rows], 'Generation evidence must never change.'
(directory/'raw.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
table=summarize(rows)
(directory/'summary.json').write_text(json.dumps(table,indent=2),encoding='utf-8')
import csv
with (directory/'summary.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=table[0]);writer.writeheader();writer.writerows(table)
audit=[{'run_id':r['run_id'],'case_id':r['case_id'],'level':r['level'],'answer':r['answer'],
        'sources':r['retrieved'],'claim_audit':r.get('claim_audit',[]),
        'human_accuracy':None,'human_faithfulness':None,'notes':''} for r in rows if r['category']=='answerable']
(directory/'human_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
files=[*sorted((ROOT/'chef').glob('*.py')),ROOT/'eval.py',ROOT/'tests.jsonl',ROOT/'supplemental.jsonl',*sorted((ROOT/'data').glob('*.json'))]
manifest['generation_fingerprint']=manifest['fingerprint']
manifest['fingerprint']=hashlib.sha256(b''.join(p.read_bytes() for p in files)+manifest['model'].encode()+manifest['base_url'].encode()).hexdigest()
manifest['grading_update']='2.1: accept plural piece(s) of egg and contextually sufficient short answers; original metrics/evaluator preserved. No model output, latency, usage, tool trace or action state changed.'
if (directory/'baseline_provenance.json').exists():
    manifest['baseline_provenance']=json.loads((directory/'baseline_provenance.json').read_text(encoding='utf-8'))
    manifest['generation_fingerprints_by_level']={str(level):(manifest['baseline_provenance']['baseline_generation_fingerprint'] if level<3 else manifest['generation_fingerprint']) for level in range(4)}
manifest['regraded_utc']=__import__('time').strftime('%Y-%m-%dT%H:%M:%SZ',__import__('time').gmtime())
(directory/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('304 outputs regraded; generation hashes, original evaluator and metrics preserved.')
