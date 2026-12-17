"""Download a pinned, separate NLI judge for CPU evaluation; never execute remote code."""
import hashlib,json,urllib.request
from pathlib import Path
import truststore
truststore.inject_into_ssl()
ROOT=Path(__file__).resolve().parents[1]
MODEL='cross-encoder/nli-deberta-v3-small'
REVISION='fa2804872c3b4bd748f38c0185cc85775361e735'
FILES=['config.json','tokenizer.json','tokenizer_config.json','onnx/model_quint8_avx2.onnx']
target=ROOT/'models/semantic_judge';target.mkdir(parents=True,exist_ok=True)
meta=json.load(urllib.request.urlopen('https://huggingface.co/api/models/'+MODEL+'/revision/'+REVISION+'?blobs=true'))
entries={f['rfilename']:f for f in meta['siblings']}
manifest={'model':MODEL,'revision':REVISION,'backend':'ONNX Runtime CPU, AVX2 uint8','license':'Apache-2.0','files':[]}
for name in FILES:
    dest=target/Path(name).name
    expected=entries[name].get('lfs',{}).get('sha256')
    if not dest.exists() or (expected and hashlib.sha256(dest.read_bytes()).hexdigest()!=expected):
        print('Downloading '+name,flush=True)
        with urllib.request.urlopen(f'https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}',timeout=180) as src,dest.open('wb') as out:
            while block:=src.read(1024*1024):out.write(block)
    digest=hashlib.sha256(dest.read_bytes()).hexdigest()
    if expected:assert digest==expected
    manifest['files'].append({'path':dest.name,'size':dest.stat().st_size,'sha256':digest})
(ROOT/'docs/semantic_model.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Semantic judge weights and hashes verified.',flush=True)
