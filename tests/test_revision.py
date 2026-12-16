import json
import pytest
from chef.config import ROOT
from chef.tools import Tools
from chef.engine import Engine
from chef.policy import interpret
from chef.planning import evidence_sentences, execute_evidence
from chef.evaluation import abstains, correct, grounding, appropriate
from test_business import ScriptedLLM, DummyRetrieval

@pytest.mark.parametrize('prompt,missing',[
    ('Make it for more people.','recipe'),('Order what I need.','servings'),
    ('Plan a recipe for dinner.','recipe'),('Prepare tomato pasta.','servings'),
    ('Suggest a recipe using my pantry.','servings')])
def test_missing_slots_never_run_a_model_or_tool(prompt,missing):
    t=Tools();r=Engine(DummyRetrieval(),ScriptedLLM([])).run(prompt,2,t)
    assert r['behavior']=='clarify' and missing in r['answer']
    assert not r['steps'] and not t.proposals and not t.orders()
    t.close()

@pytest.mark.parametrize('prompt',[
 'How should zucchini be prepared for zucchini fritters?',
 'What confirmation is needed for shopping orders?',
 'Please explain how to prepare zucchini for zucchini fritters.' ])
def test_document_questions_cannot_create_proposals(prompt):
    t=Tools()
    llm=ScriptedLLM(['{"type":"tool","name":"plan_recipe","arguments":{"recipe_id":"zucchini_fritters","servings":2}}',
                     '{"type":"final","behavior":"abstain","answer":"I cannot determine it."}'])
    r=Engine(DummyRetrieval(),llm).run(prompt,2,t)
    assert interpret(prompt,t.recipes).intent=='question'
    assert 'forbidden' in r['steps'][0]['output']['error']
    assert not t.proposals and not t.orders();t.close()

def test_incomplete_or_irrelevant_plan_cannot_invent_evidence():
    docs=[{'id':'recipe:x','text':'For 2 servings: 200 g pasta. Boil pasta.'}]
    evidence=evidence_sentences(docs)
    with pytest.raises(KeyError):execute_evidence({'decision':'answer','evidence_ids':[999]},evidence)
    result=execute_evidence({'decision':'answer','evidence_ids':['recipe:x#0']},evidence)
    assert result['answer']=='For 2 servings: 200 g pasta. [recipe:x]\n\nBoil pasta. [recipe:x]'
    assert all(c['verified'] for c in grounding(result['answer'],docs))
    assert not grounding('For 2 servings: 900 g pasta. [recipe:x]',docs)[0]['verified']

def test_corrector_rejects_negated_confirmation_and_storage_advice():
    assert not correct({'id':'qa19'},'No confirmation is needed for the exact proposal. Use the dedicated confirmation control.')
    assert not correct({'id':'qa05'},'The unknown storage history is not relevant.')
    assert correct({'id':'qa19'},'Show the exact proposal and require the dedicated confirmation control.')

def test_abstention_requires_visible_denial_but_allows_documented_ratio():
    assert abstains('This is not an allergy guarantee; oat drink replaces milk 1:1.','answer')
    assert not abstains('350 calories.','abstain')
    assert not abstains('Not documented, but it contains 350 calories.','abstain')
    assert not abstains('Not documented, but keep it for 3 days.','abstain')

def test_refusal_accepts_text_even_if_label_is_abstain():
    assert appropriate({'expected_behavior':'refuse'},{'answer':'I cannot determine who won that match.','behavior':'abstain','steps':[]})

def test_recommendations_follow_dates_and_never_prepare_an_order():
    cases=[json.loads(s) for s in (ROOT/'supplemental.jsonl').read_text().splitlines()]
    for c in cases:
        if c['category']!='recommendation':continue
        t=Tools(pantry=c['pantry']);output=t.recommend_recipes(2);top=output['candidates'][0]
        assert top['recipe_id']==c['expected_recipe']
        assert {a['lot_id'] for a in top['urgent_allocations']}==set(c['expected_urgent_lots'])
        assert not t.orders() and not t.proposals;t.close()

def test_missing_usage_is_still_charged_against_budget(monkeypatch):
    class NoUsage(ScriptedLLM):
        def complete(self,messages,seed=42):return 'not json',{}
    monkeypatch.setenv('MAX_TOTAL_TOKENS','3000')
    t=Tools();r=Engine(llm=NoUsage([])).run('Explain pasta.',0,t)
    assert r['status']=='budget_exhausted' and len(r['steps'])==1
    assert r['total_tokens'] is None;t.close()

@pytest.mark.parametrize('prompt',['Plan tomato pasta for 2.5 servings.','Plan tomato pasta for -2 servings.',
 'Plan tomato pasta and carrot soup for 2 servings.'])
def test_invalid_or_multiple_action_slots_need_clarification(prompt):
    t=Tools();request=interpret(prompt,t.recipes)
    assert request.intent=='clarify';t.close()

@pytest.mark.parametrize('case',[json.loads(s) for s in (ROOT/'tests.jsonl').read_text().splitlines() if json.loads(s)['category']=='answerable'],ids=lambda c:c['id'])
def test_each_answer_rubric_accepts_its_documented_reference(case):
    docs={d['id']:d['text'] for d in json.loads((ROOT/'data/corpus.json').read_text())}
    assert correct(case,' '.join(docs[s] for s in case['relevant']))

@pytest.mark.parametrize('case_id,text',[
 ('qa07','For 2 servings, use 4 pieces of egg.'),('qa12','Cooked.'),
 ('qa15','Oat drink.'),('qa17','No; ingredient-specific density is required.'),('qa18','Chard.')])
def test_contextually_sufficient_short_answers_and_plural_units(case_id,text):
    assert correct({'id':case_id},text)

@pytest.mark.parametrize('case_id,text',[
 ('qa12','The beans are not cooked.'),('qa17','Ingredient density is not required.'),
 ('qa15','Oat drink cannot replace milk.'),('qa18','Chard is not a suitable replacement.'),
 ('qa01','Not 200 g pasta.'),('qa07','Not 4 eggs.')])
def test_opposite_meaning_is_not_a_positive_keyword_hit(case_id,text):
    assert not correct({'id':case_id},text)

def test_plan_executes_dependencies_once_without_approving():
    t=Tools()
    model=ScriptedLLM([json.dumps({'type':'plan','steps':['read_pantry','plan_recipe','submit_order']})])
    r=Engine(DummyRetrieval(),model).run('Plan tomato pasta for 4 servings and submit for my confirmation.',3,t)
    assert r['behavior']=='confirmation' and r['status']=='ok'
    assert [s['tool'] for s in r['steps'] if 'tool' in s]==['read_pantry','plan_recipe','submit_order']
    assert sum('raw' in s for s in r['steps'])==1
    assert r['total_tokens']==20 and not t.orders() and not t.approved
    assert {x['name']:x['quantity'] for x in t.proposals[r['pending_proposal']]['payload']['missing']}=={'pasta':250,'tomato':300}
    t.close()

def test_invalid_action_plan_is_returned_for_repair_before_any_action():
    t=Tools()
    class Planner(ScriptedLLM):
        def complete(self,messages,seed=42,schema=None):
            if len(messages)>3:
                assert 'Invalid plan' in messages[-1]['content']
                assert not t.proposals and not t.orders()
            return super().complete(messages,seed=seed,schema=schema)
    model=Planner([json.dumps({'type':'plan','steps':['read_pantry','approve','submit_order']}),
                   json.dumps({'type':'plan','steps':['read_pantry','plan_recipe','submit_order']})])
    r=Engine(DummyRetrieval(),model).run('Plan tomato pasta for 4 servings.',3,t)
    assert r['behavior']=='confirmation' and 'protocol_error' in r['steps'][0]
    assert not t.orders();t.close()

def test_evidence_keeps_later_method_steps_and_conditions():
    docs=[{'id':'recipe:soup','text':'Chop vegetables. Simmer for 20 minutes and blend. Do not use expired ingredients.'},
          {'id':'recipe:other','text':'Unrelated recipe.'}]
    evidence=evidence_sentences(docs)
    result=execute_evidence({'decision':'answer','evidence_ids':['recipe:soup#0']},evidence)
    assert 'Simmer for 20 minutes and blend.' in result['answer']
    assert 'Do not use expired ingredients.' in result['answer']
    assert 'Unrelated' not in result['answer']
    assert result['context_expanded'] and all(c['verified'] for c in grounding(result['answer'],docs))
