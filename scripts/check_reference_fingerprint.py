"""Check fresh production evidence and the identity of archived baselines."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'results/reference/manifest.json').read_text(encoding='utf-8'))
files=[*sorted((ROOT/'chef').glob('*.py')),ROOT/'eval.py',ROOT/'tests.jsonl',ROOT/'supplemental.jsonl',*sorted((ROOT/'data').glob('*.json'))]
actual=hashlib.sha256(b''.join(p.read_bytes() for p in files)+manifest['model'].encode()+manifest['base_url'].encode()).hexdigest()
assert actual==manifest['fingerprint'],'Fresh N3 measured source differs from production.'
provenance=manifest['provenance']
for key in ('N0_N1_N2','N3'):
    record=provenance[key]
    assert hashlib.sha256((ROOT/record['raw']).read_bytes()).hexdigest()==record['sha256']
baseline=[line for line in (ROOT/provenance['N0_N1_N2']['raw']).read_bytes().splitlines(keepends=True) if json.loads(line)['level']<3]
new=(ROOT/provenance['N3']['raw']).read_bytes().splitlines(keepends=True)
assert (ROOT/'results/reference/raw.jsonl').read_bytes()==b''.join(baseline+new)
assert len(baseline)==228 and len(new)==76
challenge=ROOT/'results/adaptive_challenge'
challenge_files=[*sorted((ROOT/'chef').glob('*.py')),ROOT/'scripts/eval_planning.py',ROOT/'evaluation/planning_cases.jsonl',*sorted((ROOT/'data').glob('*.json'))]
assert hashlib.sha256(b''.join(p.read_bytes() for p in challenge_files)).hexdigest()==json.loads((challenge/'manifest.json').read_text())['fingerprint']
assert len((challenge/'raw.jsonl').read_text().splitlines())==36
rows=[json.loads(line) for line in (challenge/'raw.jsonl').read_text().splitlines()]
assert {(r['level'],r['case_id'],r['trial']) for r in rows}=={(l,'cmp'+str(c).zfill(2),t) for l in (2,3) for c in range(1,7) for t in range(3)}
print('Fresh N3/challenge source, archived baseline identity and 340 supplied executions: PASS')
