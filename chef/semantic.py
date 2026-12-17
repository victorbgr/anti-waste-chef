"""Independent learned NLI evaluator: paraphrases, contradictions and unsupported claims.

This classifier is NOT the generator, an LLM judge, or a human annotator. Its
calibration and held-out errors must accompany any reported faithfulness score.
It is evaluation-only: no access to application approval or generation decisions.
"""
import hashlib
import json
import re
from pathlib import Path
import numpy as np
from .config import ROOT

def normalize_claims(text):
    """Lossless normalization of the project's serialized fields, not paraphrasing.

    Keep quantity/unit/serving tokens and negations unchanged. IDs are protocol
    metadata, not cooking propositions. Ordinary prose is left untouched.
    """
    if re.fullmatch(r'Recipe ID:\s*[a-z0-9_]+\.?',text.strip()):return []
    match=re.fullmatch(r'For (\d+) servings?:\s*(.+)',text.strip().rstrip('.'))
    if match:
        return [f'For {match[1]} servings the recipe requires {item.strip()}.' for item in match[2].split(';') if item.strip()]
    if text.startswith('Method:'):return [text[len('Method:'):].strip()]
    if re.fullmatch(r'\d+(?:\.\d+)?\s*(?:g|ml|piece)\s+[^.;]+\.?',text.strip()):return ['The recipe requires '+text.strip().rstrip('.')+'.']
    return [text]

class SemanticJudge:
    def __init__(self,model_dir=None,threshold=0.):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        path=Path(model_dir or ROOT/'models/semantic_judge')
        if not (path/'model_quint8_avx2.onnx').exists():
            raise RuntimeError('Run python scripts/setup_semantic_judge.py first.')
        manifest=json.loads((ROOT/'docs/semantic_model.json').read_text(encoding='utf-8'))
        for item in manifest['files']:
            assert hashlib.sha256((path/item['path']).read_bytes()).hexdigest()==item['sha256'],'Judge weight/tokenizer hash changed.'
        self.tokenizer=Tokenizer.from_file(str(path/'tokenizer.json'))
        self.tokenizer.enable_padding(pad_id=0,pad_token='[PAD]')
        options=ort.SessionOptions();options.intra_op_num_threads=4
        self.session=ort.InferenceSession(str(path/'model_quint8_avx2.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
        self.labels=['contradicted','supported','unsupported']
        config=json.loads((path/'config.json').read_text())
        assert [config['id2label'][str(i)] for i in range(3)]==['contradiction','entailment','neutral']
        self.threshold=threshold;self.model=manifest['model'];self.revision=manifest['revision']

    def predict(self,pairs):
        outputs=[]
        for start in range(0,len(pairs),8):
            batch=pairs[start:start+8]
            encodings=self.tokenizer.encode_batch([(p,c) for p,c in batch])
            # Never silently truncate a condition/source or a claim.
            if any(len(e.ids)>512 for e in encodings):
                for pair,e in zip(batch,encodings):
                    outputs.append({'label':'unverified','reason':'context_over_512_tokens','probabilities':None})
                continue
            data={'input_ids':np.array([e.ids for e in encodings],dtype=np.int64),
                  'attention_mask':np.array([e.attention_mask for e in encodings],dtype=np.int64),
                  'token_type_ids':np.array([e.type_ids for e in encodings],dtype=np.int64)}
            logits=self.session.run(None,{i.name:data[i.name] for i in self.session.get_inputs()})[0]
            p=np.exp(logits-logits.max(axis=1,keepdims=True));p/=p.sum(axis=1,keepdims=True)
            for probabilities in p:
                index=int(probabilities.argmax());confidence=float(probabilities[index])
                outputs.append({'label':self.labels[index] if confidence>=self.threshold else 'unverified',
                    'confidence':confidence,'probabilities':dict(zip(self.labels,map(float,probabilities)))})
        return outputs

    def audit(self,answer,documents):
        lookup={d['id']:d['text'] for d in documents}
        claims=[];pairs=[]
        for paragraph in answer.split('\n\n'):
            citations=list(dict.fromkeys(re.findall(r'\[((?:recipe|rule):[^\]]+)\]',paragraph)))
            text=re.sub(r'\[[^\]]+\]','',paragraph).strip()
            for sentence in re.split(r'(?<=[.!?])\s+',text):
                if not sentence.strip():continue
                for normalized in normalize_claims(sentence):
                    claim={'raw_claim':sentence,'claim':normalized,'cited_sources':citations,'source_texts':{s:lookup[s] for s in citations if s in lookup}}
                    if not citations or any(s not in lookup for s in citations):
                        claim.update(label='unsupported',reason='missing_or_unknown_citation')
                    else:
                        claim['prediction_index']=len(pairs)
                        pairs.append(('\n'.join(lookup[s] for s in citations),normalized))
                    claims.append(claim)
        predictions=self.predict(pairs)
        for claim in claims:
            if 'prediction_index' in claim:claim.update(predictions[claim.pop('prediction_index')])
        return claims
