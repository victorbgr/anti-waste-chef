"""Dense retrieval, handwritten BM25, reciprocal-rank fusion, disk cache."""
import hashlib
import json
import math
import re
from collections import Counter
import numpy as np
from .config import DATA, CACHE, setting

def tokens(text):
    return re.findall(r'[a-z0-9]+', text.lower())

def documents():
    return json.loads((DATA / 'corpus.json').read_text(encoding='utf-8'))

class Retriever:
    def __init__(self):
        from fastembed import TextEmbedding
        self.docs = documents()
        self.name = setting('EMBED_MODEL', 'BAAI/bge-small-en-v1.5')
        # A warmed cache needs no network. Use scripts/warmup.py once on a new machine.
        warmed = (CACHE / 'embeddings').exists() and any((CACHE / 'embeddings').rglob('*.onnx'))
        self.model = TextEmbedding(model_name=self.name, cache_dir=str(CACHE / 'embeddings'), threads=4,
                                   local_files_only=bool(warmed))
        texts = [d['title'] + '\n' + d['text'] for d in self.docs]
        self.fingerprint = hashlib.sha256((self.name + json.dumps(texts)).encode()).hexdigest()
        path = CACHE / (self.fingerprint + '.npy')
        if path.exists():
            self.matrix = np.load(path)
        else:
            self.matrix = np.array(list(self.model.embed(texts)))
            np.save(path, self.matrix)
        self.matrix = self.matrix / np.maximum(np.linalg.norm(self.matrix, axis=1, keepdims=True), 1e-12)
        self.bags = [Counter(tokens(t)) for t in texts]
        self.avg_len = sum(sum(b.values()) for b in self.bags) / len(self.bags)
        self.df = Counter(t for b in self.bags for t in b)

    def search(self, query, hybrid=False, k=5):
        vec = np.array(list(self.model.query_embed(query))[0])
        vec = vec / max(np.linalg.norm(vec), 1e-12)
        dense = self.matrix @ vec
        dense_order = np.argsort(-dense)
        score = dense.copy()
        if hybrid:
            bm25 = np.zeros(len(self.docs))
            for i, bag in enumerate(self.bags):
                for word in set(tokens(query)):
                    tf = bag[word]
                    idf = math.log(1 + (len(self.docs) - self.df[word] + .5) / (self.df[word] + .5))
                    bm25[i] += idf * tf * 2.5 / (tf + 1.5 * (.25 + .75 * sum(bag.values()) / self.avg_len))
            lexical = np.argsort(-bm25)
            score = np.zeros(len(self.docs))
            # Only positive BM25 matches vote; zero-score ties must not introduce bias.
            for rank, i in enumerate(dense_order):
                score[i] += 1 / (60 + rank + 1)
            for rank, i in enumerate(lexical):
                if bm25[i] > 0:
                    score[i] += 1 / (60 + rank + 1)
        order = np.argsort(-score)[:k]
        return [{**self.docs[i], 'score': float(score[i]), 'dense_score': float(dense[i])} for i in order]
