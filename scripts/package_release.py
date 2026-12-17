"""Package source, measured evidence and deliverables; exclude models, keys and runtime."""
import hashlib
import json
import zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'output';OUT.mkdir(exist_ok=True)
result_source='benchmark' if (ROOT/'results/benchmark/summary.csv').is_file() else 'reference'
required=['deliverables/Rapport_Anti_Waste_Chef.pdf','deliverables/Demonstration_Anti_Waste_Chef.mp4',f'results/{result_source}/summary.csv','results/unit_tests.txt']
for name in required:
    if not (ROOT/name).is_file():raise SystemExit('Missing final deliverable: '+name)
skip={'.git','.venv','.cache','.pytest_cache','__pycache__','runtime','models','tmp','live','release-assets'}
files=[p for p in ROOT.rglob('*') if p.is_file() and not (set(p.relative_to(ROOT).parts)&skip)
       and p.name!='.env' and not p.name.endswith(('.sqlite','.sqlite-shm','.sqlite-wal','.pyc'))]
files=[p for p in files if not (p.relative_to(ROOT).parts[:2] in [('results','benchmark'),('results','reference')]
                               and p.relative_to(ROOT).parts[1]!=result_source)]
def archive_name(path):
    relative=str(path.relative_to(ROOT)).replace('\\','/')
    # Keep the supplied evidence separate so a fresh ZIP supports plain python eval.py.
    if relative.startswith('results/benchmark/'):
        relative=relative.replace('results/benchmark/','results/reference/',1)
    return relative
checksums={archive_name(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.name!='release_checksums.json'}
manifest=ROOT/'deliverables/release_checksums.json'
manifest.write_text(json.dumps(checksums,indent=2),encoding='utf-8')
if manifest not in files:files.append(manifest)
target=OUT/'Anti_Waste_Chef_Projet_Complet.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for path in files:z.write(path,'anti-waste-chef/'+archive_name(path))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    assert not any('/.env'==n[-5:] or '/models/' in n or '/.venv/' in n for n in z.namelist())
    for name,digest in checksums.items():
        assert hashlib.sha256(z.read('anti-waste-chef/'+name)).hexdigest()==digest,name
print(f'{target} ({target.stat().st_size/1024/1024:.1f} MiB, {len(files)} files)')
