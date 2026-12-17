import json
import pytest
from chef.workflow import validate_graph,resolve,comparison_request,run_workflow
from chef.tools import Tools
from test_business import ScriptedLLM,DummyRetrieval

def node(id,op,args=None,needs=None):return {'id':id,'op':op,'args':args or {},'needs':needs or []}

def comparison_plan(shopping=True):
    plan=[node('stock','read_pantry'),
      node('a','inspect_recipe',{'recipe_id':'spinach_omelette','servings':2},['stock']),
      node('b','inspect_recipe',{'recipe_id':'spinach_rice','servings':2},['stock']),
      node('pick','compare_recipes',{'recipe_ids':['spinach_omelette','spinach_rice'],'servings':2,'criterion':'urgency'},['a','b'])]
    if shopping:plan += [node('p','plan_recipe',{'recipe_id':'$pick.recipe_id','servings':2},['pick']),node('s','submit_order',{'proposal_id':'$p.proposal_id'},['p'])]
    return {'nodes':plan}

def test_parallel_comparison_then_bound_confirmation():
    t=Tools();request=comparison_request('Compare spinach omelette and spinach rice for 2 servings; prioritize expiry and submit shopping proposal.',t.recipes)
    r=run_workflow('compare',3,t,DummyRetrieval(),ScriptedLLM([json.dumps(comparison_plan())]),request)
    assert r['status']=='ok' and r['behavior']=='confirmation'
    assert ['a','b'] in r['workflow']['waves']
    assert r['comparison']['recipe_id']=='spinach_omelette'
    assert len(t.proposals)==1 and not t.orders() and not t.approved
    t.close()

def test_read_only_request_cannot_gain_write_capability():
    t=Tools();request=comparison_request('Compare spinach omelette and spinach rice for 2 servings, prioritize expiry. Do not order.',t.recipes)
    llm=ScriptedLLM([json.dumps(comparison_plan()),json.dumps(comparison_plan()),json.dumps(comparison_plan())])
    r=run_workflow('compare',3,t,DummyRetrieval(),llm,request)
    assert r['status']=='workflow_error' and not t.proposals and not t.orders()
    t.close()

def test_failure_replans_pending_nodes_without_repeating_completed_work():
    t=Tools();request=comparison_request('Compare spinach omelette and spinach rice for 2 servings; prioritize expiry. Do not order.',t.recipes)
    wrong={'nodes':[node('stock','read_pantry'),node('bad','inspect_recipe',{'recipe_id':'invented','servings':2},['stock'])]}
    corrected=comparison_plan(False);corrected['nodes']=corrected['nodes'][1:]
    r=run_workflow('compare',3,t,DummyRetrieval(),ScriptedLLM([json.dumps(wrong),json.dumps(corrected)]),request)
    assert r['status']=='ok' and r['workflow']['replans']==1
    assert sum(s.get('tool')=='read_pantry' for s in r['steps'])==1
    assert not t.orders();t.close()

def test_cycles_and_arbitrary_object_references_are_rejected():
    with pytest.raises(ValueError):validate_graph([node('a','read_pantry',needs=['b']),node('b','read_pantry',needs=['a'])],{}, {'read_pantry'})
    with pytest.raises(ValueError):resolve('$a.__class__',{'a':{'output':{}}},{'a'})
    with pytest.raises(ValueError):resolve('$a.recipe_id',{'a':{'output':{'recipe_id':'x'}}},set())

def test_repair_reuses_identical_completed_nodes_but_cannot_edit_them():
    stock=node('stock','read_pantry')
    completed={'stock':{'op':'read_pantry','needs':[],'arguments':{},'output':{'lots':[]}}}
    later=node('a','inspect_recipe',{'recipe_id':'spinach_rice','servings':2},['stock'])
    assert validate_graph([stock,later],completed,{'read_pantry','inspect_recipe'})==[later]
    with pytest.raises(ValueError):validate_graph([node('stock','inspect_recipe',{'recipe_id':'spinach_rice','servings':2})],completed,{'inspect_recipe'})

def test_incomplete_shopping_plan_can_be_repaired_by_echoing_the_full_graph():
    from chef.engine import Engine
    partial=[node('stock','read_pantry'),node('p','plan_recipe',{'recipe_id':'spinach_omelette','servings':2},['stock'])]
    repaired=partial+[node('send','submit_order',{'proposal_id':'$p.proposal_id'},['p'])]
    t=Tools();model=ScriptedLLM([json.dumps({'nodes':partial}),json.dumps({'nodes':repaired})])
    result=Engine(DummyRetrieval(),model).run('Plan spinach omelette for 2 servings and submit a shopping proposal for my confirmation.',3,t)
    assert result['status']=='ok' and result['behavior']=='confirmation'
    assert result['workflow']['replans']==1 and len(t.proposals)==1
    assert sum(s.get('tool')=='read_pantry' for s in result['steps'])==1
    assert sum(s.get('tool')=='plan_recipe' for s in result['steps'])==1
    assert not t.orders() and not t.approved;t.close()

def test_semantic_pair_data_has_disjoint_splits_and_no_fake_human_labels():
    from chef.config import ROOT
    rows=[json.loads(s) for s in (ROOT/'evaluation/semantic_cases.jsonl').read_text().splitlines()]
    assert sum(r['split']=='calibration' for r in rows)==20
    assert sum(r['split']=='validation' for r in rows)==20
    assert all(r['human_label'] is None for r in rows)
    assert len({(r['premise'],r['claim']) for r in rows})==40

def test_document_question_uses_plain_policy_request_without_shopping_fields():
    from chef.engine import Engine
    class Reference:
        def search(self,*args,**kwargs):
            return [{'id':'recipe:tomato_pasta','title':'Tomato pasta','text':'For 2 servings: 200 g pasta.','score':1.,'dense_score':1.}]
    t=Tools()
    plan={'nodes':[node('reply','answer',{'source_ids':['recipe:tomato_pasta']})]}
    result=Engine(Reference(),ScriptedLLM([json.dumps(plan)])).run('How much pasta in tomato pasta?',3,t)
    assert result['status']=='ok' and result['behavior']=='answer'
    assert result['answer']=='For 2 servings: 200 g pasta. [recipe:tomato_pasta]'
    assert not t.proposals and not t.orders();t.close()
