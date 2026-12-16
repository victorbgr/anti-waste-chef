"""Ensure the supplied measurements refer to the current production source and corpus."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'results/reference/manifest.json').read_text(encoding='utf-8'))
files=[*sorted((ROOT/'chef').glob('*.py')),ROOT/'eval.py',ROOT/'tests.jsonl',ROOT/'supplemental.jsonl',*sorted((ROOT/'data').glob('*.json'))]
actual=hashlib.sha256(b''.join(p.read_bytes() for p in files)+manifest['model'].encode()+manifest['base_url'].encode()).hexdigest()
if actual!=manifest['fingerprint']:
    raise SystemExit('Measured source differs. Regenerate and review reference results before publishing this change.')
print('Reference source and corpus fingerprint: PASS')
