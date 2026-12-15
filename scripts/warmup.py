import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from chef.retrieval import Retriever
r=Retriever()
print([(d['id'],round(d['dense_score'],3)) for d in r.search('tomato pasta for two servings')])
