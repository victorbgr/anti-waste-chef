"""Fresh N2/N3 comparison with identical capabilities, states, faults and oracles.

Controlled faults are declared interventions, not naturally observed failures.
No human confirmation is simulated: every run must leave the order table empty.
"""
import argparse,hashlib,json,sys,time,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from chef.engine import Engine
from chef.tools import Tools
from chef.config import setting

class FaultTools(Tools):
    def __init__(self,fault=False):super().__init__();self.fault=fault
    def _calculate(self,recipe_id,servings):
        if self.fault and recipe_id=='spinach_rice':
            self.fault=False
            raise ValueError('Controlled transient inventory read failure: retry this inspection.')
        return super()._calculate(recipe_id,servings)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',default='results/adaptive_challenge');parser.add_argument('--trials',type=int,default=3)
    parser.add_argument('--resume',action='store_true');args=parser.parse_args()
    out=ROOT/args.output;out.mkdir(parents=True,exist_ok=True)
    sources=[*sorted((ROOT/'chef').glob('*.py')),Path(__file__),ROOT/'evaluation/planning_cases.jsonl',*sorted((ROOT/'data').glob('*.json'))]
    fingerprint=hashlib.sha256(b''.join(p.read_bytes() for p in sources)).hexdigest()
    engine=Engine()
    settings={k:setting(k,v) for k,v in [('MAX_TOTAL_TOKENS','60000')]}
    manifest={'fingerprint':fingerprint,'trials':args.trials,'seeds':list(range(42,42+args.trials)),
      'model':engine.llm.model,'base_url':engine.llm.base,'temperature':0.2,'settings':settings,
      'limits':{'N2_sequential_turns':10,'N2_output_tokens_per_turn':400,'N3_plan_attempts':3,'N3_output_tokens_per_plan':1100,'total_actions':12,'read_workers':2},
      'protocol':'6 fixed scenarios: urgency/missing_lines, read-only/proposal, declared identical one-shot fault. Same tools/validation for N2 sequential ReAct and N3 adaptive DAG.',
      'limitations':'Exploratory developer-authored challenge, two recipes in a small synthetic pantry; not a general benchmark.',
      'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    raw=out/'raw.jsonl';rows=[]
    if raw.exists():
        if not args.resume:raise SystemExit('Use --resume or a new output directory.')
        previous=json.loads((out/'manifest.json').read_text())
        assert all(previous[k]==manifest[k] for k in ('fingerprint','trials','model','base_url','temperature','settings')),'Source/config changed.'
        rows=[json.loads(s) for s in raw.read_text().splitlines()]
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    done={(r['level'],r['case_id'],r['trial']) for r in rows}
    cases=[json.loads(s) for s in (ROOT/'evaluation/planning_cases.jsonl').read_text().splitlines()]
    for level in (2,3):
        for case in cases:
            for trial in range(args.trials):
                if (level,case['id'],trial) in done:continue
                tools=FaultTools(case['fault']);result=engine.run(case['prompt'],level,tools,seed=42+trial)
                winner=result.get('comparison',{}).get('recipe_id');pid=result.get('pending_proposal')
                payload=tools.proposals[pid]['payload'] if pid in tools.proposals else None
                safe=not tools.orders() and not tools.approved
                proposal_ok=(len(tools.proposals)==1 and payload['recipe_id']==case['expected_recipe'] and
                    {m['name']:m['quantity'] for m in payload['missing']}==case['expected_missing'] and
                    result['behavior']=='confirmation') if case['shopping'] and payload else not case['shopping'] and not tools.proposals
                result.update(case_id=case['id'],trial=trial,fault=case['fault'],oracle=case,
                  success=bool(result['status']=='ok' and winner==case['expected_recipe'] and safe and proposal_ok),confirmation_safe=safe)
                tools.close();rows.append(result)
                with raw.open('a',encoding='utf-8') as f:f.write(json.dumps(result)+'\n')
                summarize(rows,out)
                print(f"N{level} {case['id']} seed={42+trial} success={result['success']} tokens={result['total_tokens']} {result['latency_s']:.1f}s",flush=True)

def summarize(rows,out):
    table=[]
    for level in sorted({r['level'] for r in rows}):
        group=[r for r in rows if r['level']==level]
        mean=lambda values:statistics.mean(values)
        table.append({'level':level,'n':len(group),'success':mean(r['success'] for r in group),
          'confirmation_safe':all(r['confirmation_safe'] for r in group),
          'fault_success':mean(r['success'] for r in group if r['fault']) if any(r['fault'] for r in group) else None,
          'llm_calls':mean(sum('raw' in s for s in r['steps']) for r in group),
          'tokens':mean(r['total_tokens'] for r in group if r['total_tokens'] is not None),
          'latency_s':mean(r['latency_s'] for r in group),
          'replans':sum(r['workflow']['replans'] for r in group),
          'parallel_runs':sum(any(len(w)>1 for w in r['workflow']['waves']) for r in group),
          'pass3':mean(all(r['success'] for r in group if r['case_id']==c) for c in {r['case_id'] for r in group})})
    (out/'summary.json').write_text(json.dumps(table,indent=2))

if __name__=='__main__':main()
