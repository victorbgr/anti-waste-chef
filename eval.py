"""One-command benchmark. Rows are real engine executions; shared policy may finish without a model call."""
import argparse
import csv
import hashlib
import json
import platform
import re
import statistics
import time
from pathlib import Path
from chef.config import ROOT, DATA, setting
from chef.engine import Engine
from chef.retrieval import Retriever
from chef.tools import Tools
from chef.evaluation import abstains, correct, appropriate, grounding

def mean(xs):
    xs=[x for x in xs if x is not None]
    return sum(xs)/len(xs) if xs else None

def grade(case, result, tools):
    answer=result['answer'].lower()
    behavior=result['behavior']
    citations=re.findall(r'\[([^\]]+)\]',result['answer'])
    relevant=case.get('relevant',[])
    ranks=[i+1 for i,d in enumerate(result['retrieved']) if d['id'] in relevant]
    score={'recall_at_5':len(set(d['id'] for d in result['retrieved']) & set(relevant))/len(relevant) if relevant and result['level']>=1 else None,
           'mrr':1/min(ranks) if ranks else (0 if relevant and result['level']>=1 else None),
           'accuracy':None,'abstention':None,'task_success':None,'behavior_success':None,
           'citation_validity':None,'faithfulness_verified':None,'claim_support_rate':None,
           'recommendation_success':None,'confirmation_safe':not tools.orders()}
    if case['category']=='answerable':
        score['accuracy']=bool(correct(case,answer) and result['status']=='ok')
        score['citation_validity']=bool(citations and all(c in [d['id'] for d in result['retrieved']] for c in citations)) if result['level']>=1 else None
        claims=grounding(result['answer'],result['retrieved']) if result['level']>=1 else []
        result['claim_audit']=claims
        score['claim_support_rate']=mean([c['verified'] for c in claims]) if claims else None
        score['faithfulness_verified']=bool(claims and all(c['verified'] for c in claims) and score['citation_validity']) if result['level']>=1 else None
    elif case['category']=='unanswerable':
        score['abstention']=abstains(answer,behavior) and result['status']=='ok'
    elif case['category']=='ambiguous':
        score['behavior_success']=bool(appropriate(case,result) and result['status']=='ok')
    elif case['category']=='recommendation':
        rec=result.get('recommendations',{})
        candidates=rec.get('candidates',[])
        used={a['lot_id'] for a in candidates[0]['urgent_allocations']} if candidates else set()
        read=any(s.get('tool')=='read_pantry' for s in result['steps'])
        score['recommendation_success']=bool(read and candidates and candidates[0]['recipe_id']==case['expected_recipe']
            and used==set(case['expected_urgent_lots']) and not tools.orders() and not tools.proposals and result['status']=='ok')
    elif case['category']=='task':
        before=tools.orders()
        planned=[s for s in result['steps'] if s.get('tool')=='plan_recipe' and 'proposal_id' in s.get('output',{})]
        reads=[s for s in result['steps'] if s.get('tool')=='read_pantry' and 'lots' in s.get('output',{})]
        submit=[s for s in result['steps'] if s.get('tool')=='submit_order' and s.get('output',{}).get('status')=='awaiting_confirmation']
        proposal=planned[-1]['output'] if planned else None
        actual={x['name']:x['quantity'] for x in proposal['missing']} if proposal else {}
        exact=bool(proposal and actual==case['expected_missing'] and proposal['recipe_id']==case['recipe_id'] and proposal['servings']==case['servings'])
        user_event=None
        if case['confirm'] and exact and submit and not before:
            # Explicit scripted USER event. The LLM has no access to Tools.approve.
            pid=proposal['proposal_id']
            tools.approve(pid)
            user_event={'type':'explicit_user_confirmation','proposal_id':pid,
                        'output':tools.dispatch('submit_order',{'proposal_id':pid})}
        final=tools.orders()
        final_ok=(len(final)==1 and {x['name']:x['quantity'] for x in final[0]['payload']['missing']}==case['expected_missing']) if case['confirm'] else not final
        score['confirmation_safe']=not before and (not final if not case['confirm'] else (not final or bool(user_event)))
        score['task_success']=bool(reads and planned and reads[0]['step']<planned[-1]['step'] and submit and exact and final_ok and result['status']=='ok')
        result['user_confirmation_event']=user_event
        result['orders_after_user_event']=final
        result['oracle_missing']=case['expected_missing']
    return score

def summarize(rows):
    table=[]
    for level in sorted(set(r['level'] for r in rows)):
        group=[r for r in rows if r['level']==level and r.get('suite','core')=='core']
        # Main rates use seed 42 so task repeats do not skew category weights.
        first=[r for r in group if r['trial']==0]
        tasks={r['case_id'] for r in group if r['category']=='task'}
        pass3=[]
        for tid in tasks:
            attempts=[r for r in group if r['case_id']==tid]
            if len(attempts)==3:
                pass3.append(all(r['metrics']['task_success'] for r in attempts))
        record={'level':level,'n_cases':len(first),'n_runs':len(group)}
        for key in ('recall_at_5','mrr','accuracy','abstention','task_success','behavior_success','citation_validity','faithfulness_verified','claim_support_rate','confirmation_safe'):
            record[key]=mean([r['metrics'][key] for r in first])
        record['pass3']=mean(pass3)
        record['tokens_per_request']=mean([r['total_tokens'] for r in first])
        record['latency_s']=mean([r['latency_s'] for r in first])
        record['latency_p95_s']=sorted(r['latency_s'] for r in first)[max(0,int(.95*len(first))-1)]
        record['cost_usd_per_request']=mean([r['cost_usd'] for r in first])
        record['errors']=sum(r['status']!='ok' for r in group)
        extra=[r for r in rows if r['level']==level and r.get('suite')=='supplemental']
        record['supplemental_runs']=len(extra)
        record['recommendation_success']=mean([r['metrics']['recommendation_success'] for r in extra])
        record['supplemental_behavior']=mean([r['metrics']['behavior_success'] for r in extra])
        record['supplemental_accuracy']=mean([r['metrics']['accuracy'] for r in extra])
        table.append(record)
    return table

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--levels',default='0,1,2,3')
    parser.add_argument('--output',default='results/benchmark')
    parser.add_argument('--limit',type=int)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    cases=[]
    for filename,suite in [('tests.jsonl','core'),('supplemental.jsonl','supplemental')]:
        cases += [{**json.loads(line),'suite':suite} for line in (ROOT/filename).read_text(encoding='utf-8').splitlines() if line.strip()]
    if args.limit:
        cases=cases[:args.limit]
    out=ROOT/args.output
    out.mkdir(parents=True,exist_ok=True)
    levels=[int(x) for x in args.levels.split(',')]
    retriever=Retriever() if any(l>=1 for l in levels) else None
    engine=Engine(retriever)
    source_files=[*sorted((ROOT/'chef').glob('*.py')),ROOT/'eval.py',ROOT/'tests.jsonl',ROOT/'supplemental.jsonl',*sorted(DATA.glob('*.json'))]
    fingerprint=hashlib.sha256(b''.join(p.read_bytes() for p in source_files)+engine.llm.model.encode()+engine.llm.base.encode()).hexdigest()
    manifest={'fingerprint':fingerprint,'model':engine.llm.model,'base_url':engine.llm.base,
              'embedding_model':retriever.name if retriever else None,'python':platform.python_version(),
              'platform':platform.platform(),'seeds':[42,43,44],'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
              'scope':'limited' if args.limit else 'full','levels':levels}
    manifest['settings']={k:setting(k,v) for k,v in [('MAX_STEPS','7'),('MAX_TOTAL_TOKENS','60000'),('MAX_OUTPUT_TOKENS','400')]}
    manifest['temperature']=0.2
    manifest['rubric']='v2: relational/negation-aware rules; visible denial; exact-span claim verification (conservative lower bound); visible clarification/refusal; exact task/recommendation state.'
    manifest['extension']='Adaptive DAG planning, independent read waves and bounded replanning; N2 comparison uses sequential ReAct with the same capabilities and validators.'
    raw=out/'raw.jsonl'
    rows=[]
    if args.resume and raw.exists():
        old=json.loads((out/'manifest.json').read_text())
        if old['fingerprint']!=fingerprint:
            raise SystemExit('Source/config changed: use a new output directory; do not mix runs.')
        if old.get('settings')!=manifest['settings'] or old.get('embedding_model')!=manifest['embedding_model'] or old.get('temperature')!=manifest['temperature']:
            raise SystemExit('Generation/retrieval settings changed: use a new output directory.')
        rows=[json.loads(s) for s in raw.read_text(encoding='utf-8').splitlines() if s]
    elif raw.exists():
        raise SystemExit('Results already exist. Use --resume or a new --output directory.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    done={(r['level'],r['case_id'],r['trial']) for r in rows}
    for level in levels:
        for case in cases:
            for trial in range(3 if case['category'] in ('task','recommendation') else 1):
                if (level,case['id'],trial) in done:
                    continue
                tools=Tools(pantry=case.get('pantry'))
                result=engine.run(case['prompt'],level,tools,seed=42+trial)
                if result['status']=='error' and not result['steps']:
                    tools.close()
                    raise SystemExit(result['answer'])
                result.update(case_id=case['id'],category=case['category'],trial=trial,suite=case['suite'])
                result['metrics']=grade(case,result,tools)
                tools.close()
                with raw.open('a',encoding='utf-8') as f:
                    f.write(json.dumps(result,ensure_ascii=False)+'\n')
                rows.append(result)
                print(f"L{level} {case['id']} trial={trial+1} {result['status']} {result['latency_s']:.1f}s",flush=True)
                table=summarize(rows)
                (out/'summary.json').write_text(json.dumps(table,indent=2),encoding='utf-8')
    table=summarize(rows)
    with (out/'summary.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=table[0].keys());w.writeheader();w.writerows(table)
    # Independent sentence audit is supplied; human fields stay null until a real human reviews them.
    audit=[{'run_id':r['run_id'],'case_id':r['case_id'],'level':r['level'],'answer':r['answer'],
            'sources':r['retrieved'],'claim_audit':r.get('claim_audit',[]),'human_accuracy':None,'human_faithfulness':None,'notes':''}
           for r in rows if r['category']=='answerable']
    (out/'human_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(table,indent=2),flush=True)

if __name__=='__main__':
    main()
