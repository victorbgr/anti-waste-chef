"""One level-3 extension: an explicit evidence/action plan, then a code executor.

Dense retrieval and the model are unchanged. The executor quotes selected source
sentences instead of generating an unchecked paraphrase. Selection can still be
irrelevant/incomplete; answer correctness is evaluated separately from grounding.
"""
import re

def evidence_sentences(docs):
    return [{'id':d['id']+'#'+str(i),'source_id':d['id'],'quote':s.strip()}
            for d in docs for i,s in enumerate(re.split(r'(?<=[.!?])\s+',d['text'])) if s.strip()]

def plan_spec(request,docs):
    evidence=evidence_sentences(docs)
    if request.intent=='question':
        schema={'type':'object','properties':{'type':{'const':'plan'},
            'decision':{'enum':['answer','abstain']},
            'evidence_ids':{'type':'array','items':{'type':'string','enum':[e['id'] for e in evidence]},'maxItems':3,'uniqueItems':True}},
            'required':['type','decision','evidence_ids'],'additionalProperties':False}
        instruction=('PLAN FIRST. Select the smallest set of exact evidence sentences that ANSWERS the user question. '
            'Do not select a sentence merely because its recipe name matches. '
            'If the requested fact is absent (including calories, medical doses, allergy guarantees or storage durations), '
            'choose decision abstain and an empty evidence_ids array. '
            'An executor will quote the complete small source chunks around the selected sentences, preserving conditions and method steps; you cannot add facts. '
            'A recipe ingredient sentence answers quantity/ingredient questions; a method sentence answers cooking questions. '
            'For a rule question select the rule, not a recipe. Usually ONE sentence suffices: never fill the array with unrelated sentences. '
            'Match the evidence ID to the sentence text carefully. Return the plan JSON.')
    else:
        chain={'shopping':['read_pantry','plan_recipe','submit_order'],
               'recommendation':['read_pantry','recommend_recipes'],'inventory':['read_pantry']}[request.intent]
        schema={'type':'object','properties':{'type':{'const':'plan'},
                 'steps':{'type':'array','items':{'enum':chain},'minItems':len(chain),'maxItems':len(chain)}},
                 'required':['type','steps'],'additionalProperties':False}
        instruction='PLAN FIRST. Return an ordered steps array with exactly this dependency chain: '+', '.join(chain)+'. Never approve an order. The executor binds the recipe and servings to the explicit user request.'
    return evidence,schema,instruction

def execute_evidence(plan,evidence):
    ids=plan['evidence_ids']
    if plan['decision']=='abstain':
        if ids:raise ValueError('An abstention plan must have no evidence.')
        return {'behavior':'abstain','answer':'The supplied project documents do not provide the requested information. I cannot determine it from these sources.',
                'selected_sources':[],'evidence':[]}
    if not ids:raise ValueError('An answer plan needs supporting evidence.')
    lookup={e['id']:e for e in evidence}
    selected=[lookup[i] for i in ids]
    sources=list(dict.fromkeys(e['source_id'] for e in selected))
    # Each corpus chunk is already small (maximum75 BGE tokens). Retain its full
    # context instead of dropping a later method step, negation or condition.
    # Only model-selected sources are expanded, never all top5 retrieval hits.
    context=[e for sid in sources for e in evidence if e['source_id']==sid]
    return {'behavior':'answer','answer':'\n\n'.join(e['quote']+' ['+e['source_id']+']' for e in context),
            'selected_sources':sources,'selected_sentence_ids':ids,'evidence':context,'context_expanded':True}
