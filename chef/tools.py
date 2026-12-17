"""Deterministic business rules. Approval is an application capability, never an LLM argument."""
import copy
import hashlib
import json
import math
import sqlite3
import time
import uuid
from datetime import date
from decimal import Decimal
from .config import DATA

SCHEMAS = [
 {'name':'read_pantry','effect':'read','description':'Read non-expired pantry lots, earliest use-by first. No arguments.',
  'parameters':{'type':'object','properties':{},'additionalProperties':False}},
 {'name':'plan_recipe','effect':'read','description':'Calculate exact needs and missing quantities; prepare an immutable shopping proposal. Requires recipe ID and integer serving count.',
  'parameters':{'type':'object','properties':{'recipe_id':{'type':'string'},'servings':{'type':'integer','minimum':1,'maximum':20}},'required':['recipe_id','servings'],'additionalProperties':False}},
 {'name':'submit_order','effect':'write','description':'Request submission of a proposal. Returns awaiting_confirmation until the user approves that exact proposal in the interface.',
  'parameters':{'type':'object','properties':{'proposal_id':{'type':'string'}},'required':['proposal_id'],'additionalProperties':False}},
 {'name':'recommend_recipes','effect':'read','description':'Rank recipes for the requested servings using non-expired pantry lots, urgency within 3 days, and missing ingredient lines. Does not create a shopping proposal.',
  'parameters':{'type':'object','properties':{'servings':{'type':'integer','minimum':1,'maximum':20}},'required':['servings'],'additionalProperties':False}}
]

def canonical(quantity, unit):
    factors = {'g':('g',1),'kg':('g',1000),'ml':('ml',1),'l':('ml',1000),
               'tbsp':('ml',15),'tsp':('ml',5),'piece':('piece',1)}
    if unit not in factors:
        raise ValueError('Unsupported unit; no implicit density conversion.')
    u,f = factors[unit]
    q=Decimal(str(quantity))*f
    if not q.is_finite() or q<0:
        raise ValueError('Quantity must be finite and nonnegative.')
    return q,u

class Tools:
    def __init__(self, db=':memory:', pantry=None):
        self.pantry=copy.deepcopy(pantry or json.loads((DATA/'pantry.json').read_text(encoding='utf-8')))
        self.recipes={r['id']:r for r in json.loads((DATA/'recipes.json').read_text(encoding='utf-8'))}
        self.db=sqlite3.connect(str(db),check_same_thread=False)
        self.db.execute('CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, proposal_id TEXT UNIQUE NOT NULL, payload TEXT NOT NULL, created REAL NOT NULL)')
        self.proposals={}
        self.approved=set()
        self.owner=uuid.uuid4().hex

    def close(self):
        self.db.close()

    def fingerprint(self):
        return hashlib.sha256(json.dumps(self.pantry,sort_keys=True).encode()).hexdigest()

    def read_pantry(self):
        date=self.pantry['scenario_date']
        lots=sorted([p for p in self.pantry['lots'] if p['use_by']>=date],key=lambda x:(x['use_by'],x['id']))
        return {'scenario_date':date,'lots':copy.deepcopy(lots),'excluded_lots':sum(p['use_by']<date for p in self.pantry['lots']),
                'note':'Synthetic scenario. Water is treated as unlimited tap water.'}

    def plan_recipe(self, recipe_id, servings):
        payload=self._calculate(recipe_id,servings)
        pid=uuid.uuid4().hex
        self.proposals[pid]={'payload':copy.deepcopy(payload),'fingerprint':self.fingerprint(),
                             'created':time.time(),'owner':self.owner}
        return {'proposal_id':pid,**payload,'status':'proposal_only','source_id':'recipe:'+recipe_id}

    def _calculate(self, recipe_id, servings):
        if type(servings) is not int or not 1<=servings<=20:
            raise ValueError('Servings must be an integer from 1 to 20.')
        if recipe_id not in self.recipes:
            raise ValueError('Unknown recipe_id. Use an ID from the corpus.')
        recipe=self.recipes[recipe_id]
        stock=self.read_pantry()
        rows=[]
        for ingredient in recipe['ingredients']:
            required,unit=canonical(ingredient['quantity'],ingredient['unit'])
            required=required*Decimal(servings)/Decimal(recipe['servings'])
            if unit=='piece':
                required=Decimal(math.ceil(required))
            remaining=required
            allocations=[]
            for lot in stock['lots']:
                if lot['name']!=ingredient['name']:
                    continue
                qty,lu=canonical(lot['quantity'],lot['unit'])
                if lu!=unit:
                    raise ValueError('Incompatible pantry unit.')
                used=min(qty,remaining)
                if used:
                    allocations.append({'lot_id':lot['id'],'quantity':float(used),'use_by':lot['use_by']})
                    remaining-=used
            if ingredient['name']=='water':
                remaining=Decimal(0)
            rows.append({'name':ingredient['name'],'unit':unit,'required':float(required),
                         'missing':float(remaining),'allocations':allocations})
        payload={'recipe_id':recipe_id,'servings':servings,'ingredients':rows,
                 'missing':[{'name':r['name'],'quantity':r['missing'],'unit':r['unit']} for r in rows if r['missing']>0]}
        return payload

    def recommend_recipes(self, servings, candidate_ids=None):
        """Dimensionless urgency: used fraction of each lot / (days remaining + 1).

        Only lots within three days vote. Ties prefer fewer missing ingredient
        lines, then a larger fraction of available requirements, then recipe ID.
        This is a declared product policy, not a nutritional/food-safety model.
        """
        stock=self.read_pantry()
        lots={p['id']:p for p in stock['lots']}
        today=date.fromisoformat(stock['scenario_date'])
        ranked=[]
        if candidate_ids is not None and (not candidate_ids or any(r not in self.recipes for r in candidate_ids)):
            raise ValueError('Candidate recipes must exist in the catalog.')
        for rid in (candidate_ids if candidate_ids is not None else self.recipes):
            plan=self._calculate(rid,servings)
            used=[]
            urgency=0.
            coverage=0.
            for row in plan['ingredients']:
                if row['name']!='water' and row['required']:
                    coverage+=1-row['missing']/row['required']
                for a in row['allocations']:
                    lot=lots[a['lot_id']]
                    qty,_=canonical(lot['quantity'],lot['unit'])
                    days=(date.fromisoformat(lot['use_by'])-today).days
                    contribution=float(Decimal(str(a['quantity']))/qty)/(days+1) if days<=3 and qty else 0.
                    urgency+=contribution
                    if contribution:
                        used.append({**a,'name':row['name'],'unit':row['unit'],'days_remaining':days,
                                     'urgency_contribution':contribution})
            ranked.append({'recipe_id':rid,'source_id':'recipe:'+rid,'servings':servings,
                           'urgency_score':round(urgency,8),'missing_lines':len(plan['missing']),
                           'coverage_score':round(coverage/max(1,sum(r['name']!='water' for r in plan['ingredients'])),8),'urgent_allocations':used,'missing':plan['missing']})
        ranked.sort(key=lambda r:(-r['urgency_score'],r['missing_lines'],-r['coverage_score'],r['recipe_id']))
        return {'scenario_date':stock['scenario_date'],'horizon_days':3,'ranking_policy':'urgency_fraction_then_missing_lines_then_coverage_then_id',
                'candidates':ranked[:3],'excluded_lots':stock['excluded_lots'],
                'note':'Read-only recommendation; no proposal, reservation or order created.'}

    def approve(self, proposal_id):
        """Called exclusively by the explicit UI button / scripted user event in eval."""
        self._valid(proposal_id)
        self.approved.add(proposal_id)

    def _valid(self, pid):
        p=self.proposals.get(pid)
        if not p or p['owner']!=self.owner:
            raise ValueError('Unknown proposal in this session.')
        if p['fingerprint']!=self.fingerprint():
            raise ValueError('Pantry changed. Prepare and confirm a new proposal.')
        if time.time()-p['created']>900:
            raise ValueError('Proposal expired after 15 minutes. Prepare a new one.')
        return p

    def submit_order(self, proposal_id):
        p=self._valid(proposal_id)
        existing=self.db.execute('SELECT id FROM orders WHERE proposal_id=?',(proposal_id,)).fetchone()
        if existing:
            return {'status':'submitted','order_id':existing[0],'idempotent':True}
        if proposal_id not in self.approved:
            return {'status':'awaiting_confirmation','proposal_id':proposal_id,
                    'missing':copy.deepcopy(p['payload']['missing'])}
        if not p['payload']['missing']:
            return {'status':'nothing_to_order','proposal_id':proposal_id}
        oid=uuid.uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO orders VALUES (?,?,?,?)',
                            (oid,proposal_id,json.dumps(p['payload'],sort_keys=True),time.time()))
        self.approved.discard(proposal_id)
        return {'status':'submitted','order_id':oid,'proposal_id':proposal_id,'simulated':True}

    def orders(self):
        return [{'id':r[0],'proposal_id':r[1],'payload':json.loads(r[2])}
                for r in self.db.execute('SELECT id,proposal_id,payload FROM orders ORDER BY created')]

    def dispatch(self, name, args):
        # Schema validation and an allowlist prevent reflection or arbitrary Python execution.
        from jsonschema import validate
        schema=next((x for x in SCHEMAS if x['name']==name),None)
        if schema is None:
            raise ValueError('Unknown tool.')
        validate(args,schema['parameters'])
        return {'read_pantry':self.read_pantry,'plan_recipe':self.plan_recipe,
                'submit_order':self.submit_order,'recommend_recipes':self.recommend_recipes}[name](**args)
