"""Independent per-category analysis of the ONE active extension, including LLM calls."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'results/reference'
if (ROOT/'results/benchmark/raw.jsonl').exists():source=ROOT/'results/benchmark'
rows=[json.loads(s) for s in (source/'raw.jsonl').read_text(encoding='utf-8').splitlines()]
analysis={'extension':'Adaptive DAG, independent read waves and bounded repair',
          'comparison':'Core N2 is an explicitly archived v1.1 baseline; N3 is fresh. Use adaptive_challenge for the fresh capability-matched comparison.',
          'fresh_challenge':json.loads((ROOT/'results/adaptive_challenge/summary.json').read_text()),
          'faithfulness_note':'Exact spans and independent NLI estimates are separate; neither replaces relevance/completeness or human review.',
          'categories':[]}
mean=lambda xs:sum(xs)/len(xs) if xs else None
for level in [2,3]:
    for category in ['answerable','task','ambiguous','unanswerable','recommendation']:
        selected=[r for r in rows if r['level']==level and r['category']==category and r['trial']==0
                  and (r.get('suite','core')=='core' or category=='recommendation')]
        if not selected:continue
        outcome={'level':level,'category':category,'n':len(selected),
          'llm_calls_per_request':mean([sum('raw' in s for s in r['steps']) for r in selected]),
          'tokens_per_request':mean([r['total_tokens'] for r in selected if r['total_tokens'] is not None]),
          'latency_s':mean([r['latency_s'] for r in selected])}
        if category=='answerable':
            outcome.update(accuracy=mean([r['metrics']['accuracy'] for r in selected]),
                 verified_faithfulness=mean([r['metrics']['faithfulness_verified'] for r in selected]),
                 correct_and_verified=mean([bool(r['metrics']['accuracy'] and r['metrics']['faithfulness_verified']) for r in selected]),
                 verified_but_incorrect=sum(bool(r['metrics']['faithfulness_verified'] and not r['metrics']['accuracy']) for r in selected),
                 unrequested_business_tool_calls=sum(sum(s.get('tool') in ('read_pantry','plan_recipe','submit_order','recommend_recipes','inspect_recipe','compare_recipes') for s in r['steps']) for r in selected))
        elif category=='task':
            outcome['task_success']=mean([r['metrics']['task_success'] for r in selected])
        elif category=='recommendation':
            all_trials=[r for r in rows if r['level']==level and r['category']=='recommendation']
            outcome['all_trial_success']=mean([r['metrics']['recommendation_success'] for r in all_trials])
            ids={r['case_id'] for r in all_trials}
            outcome['recommendation_pass3']=mean([len([r for r in all_trials if r['case_id']==i])==3 and
                 all(r['metrics']['recommendation_success'] for r in all_trials if r['case_id']==i) for i in ids])
        analysis['categories'].append(outcome)
(ROOT/'results/extension_analysis.json').write_text(json.dumps(analysis,indent=2),encoding='utf-8')
print('Saved extension analysis (calls, tokens, latency, correctness and verified grounding).')
