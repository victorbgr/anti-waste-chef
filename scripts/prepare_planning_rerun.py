"""Freeze measured levels0-2 and rerun only a changed level3 branch, with proof.

The saved baseline executions are not replayed to the model. A fresh python eval.py
still executes all cases normally. This utility preserves experimental provenance.
"""
import ast
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from chef.config import setting
from eval import summarize
old=ROOT/'results/planning_prototype';target=ROOT/'results/benchmark'
if target.exists():raise SystemExit('Choose a fresh benchmark destination.')
manifest=json.loads((old/'manifest.json').read_text(encoding='utf-8'))
snapshot=json.loads((old/'generation_source_hashes.json').read_text(encoding='utf-8'))
changed=[name for name,digest in snapshot.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest]
assert changed==['chef/engine.py','chef/planning.py'],changed
class Baseline(ast.NodeTransformer):
    def visit_If(self,node):
        node=self.generic_visit(node)
        if (isinstance(node.test,ast.Compare) and isinstance(node.test.left,ast.Name) and node.test.left.id=='level'
            and len(node.test.ops)==1 and isinstance(node.test.ops[0],ast.Eq)
            and isinstance(node.test.comparators[0],ast.Constant) and node.test.comparators[0].value==3):
            node.body=[ast.Pass()]
        return node
before=ast.dump(Baseline().visit(ast.parse((old/'original_engine.py').read_text(encoding='utf-8'))),include_attributes=False)
after=ast.dump(Baseline().visit(ast.parse((ROOT/'chef/engine.py').read_text(encoding='utf-8'))),include_attributes=False)
assert before==after,'A baseline code path changed; rerun all levels instead.'
baseline_tree=Baseline().visit(ast.parse((ROOT/'chef/engine.py').read_text(encoding='utf-8')))
assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('plan_spec','execute_evidence') for n in ast.walk(baseline_tree))
class PlanningBodies(ast.NodeTransformer):
    def visit_FunctionDef(self,node):
        if node.name in ('plan_spec','execute_evidence'):node.body=[ast.Pass()]
        return node
old_planning=ast.dump(PlanningBodies().visit(ast.parse((old/'original_planning.py').read_text(encoding='utf-8'))),include_attributes=False)
new_planning=ast.dump(PlanningBodies().visit(ast.parse((ROOT/'chef/planning.py').read_text(encoding='utf-8'))),include_attributes=False)
assert old_planning==new_planning,'Planning module changed outside level3-only function bodies.'
proof={'verified':True,'method':'Engine AST identical after removing only if level==3; planning AST identical outside plan_spec/execute_evidence bodies; neither function is called by baseline code.',
       'changed_files':changed,'old_source_hashes':snapshot,
       'new_engine_sha256':hashlib.sha256((ROOT/'chef/engine.py').read_bytes()).hexdigest(),
       'new_planning_sha256':hashlib.sha256((ROOT/'chef/planning.py').read_bytes()).hexdigest(),'reused_baseline_runs':228}
(ROOT/'results/baseline_equivalence.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
assert setting('LLM_MODEL','anti-waste-local')==manifest['model']
assert setting('LLM_BASE_URL','http://127.0.0.1:8081/v1').rstrip('/')==manifest['base_url']
for key,default in [('MAX_STEPS','7'),('MAX_TOTAL_TOKENS','60000'),('MAX_OUTPUT_TOKENS','400')]:
    assert setting(key,default)==manifest['settings'][key]
assert setting('EMBED_MODEL','BAAI/bge-small-en-v1.5')==manifest['embedding_model']
lines=[line for line in (old/'raw.jsonl').read_bytes().splitlines(keepends=True) if json.loads(line)['level']<3]
rows=[json.loads(line) for line in lines]
assert len(rows)==228 and all(sum(r['level']==level for r in rows)==76 for level in [0,1,2])
files=[*sorted((ROOT/'chef').glob('*.py')),ROOT/'eval.py',ROOT/'tests.jsonl',ROOT/'supplemental.jsonl',*sorted((ROOT/'data').glob('*.json'))]
fingerprint=hashlib.sha256(b''.join(p.read_bytes() for p in files)+manifest['model'].encode()+manifest['base_url'].encode()).hexdigest()
provenance={'baseline_runs':228,'baseline_directory':'results/planning_prototype',
            'baseline_generation_fingerprint':manifest['fingerprint'],'level3_generation_fingerprint':fingerprint,
            'equivalence_proof':'results/baseline_equivalence.json',
            'note':'Only level3 system prompt and its planning-only function bodies changed: shared role restored and whole small source context retained. All baseline executable AST and other source/data/settings hashes are unchanged. Both partial level3 prototypes are preserved separately.'}
target.mkdir()
(target/'raw.jsonl').write_bytes(b''.join(lines))
manifest['fingerprint']=fingerprint
(target/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(target/'baseline_provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
(target/'generation_source_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2),encoding='utf-8')
(target/'original_evaluation.py').write_bytes((ROOT/'chef/evaluation.py').read_bytes())
(target/'summary.json').write_text(json.dumps(summarize(rows),indent=2),encoding='utf-8')
print('228 unchanged baseline executions preserved. python eval.py --resume will execute the76 new level3 cases only.')
