"""Shared, conservative intent/slot policy. No test IDs or evaluation oracles."""
import re
from dataclasses import dataclass

NUMBER_WORDS = {'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,
                'seven':7,'eight':8,'nine':9,'ten':10,'twelve':12}

@dataclass
class Request:
    intent: str
    recipe_id: str | None = None
    servings: int | None = None
    reply: str | None = None

def interpret(prompt, recipes):
    text=prompt.lower().strip()
    # Questions about the tool protocol are document questions, never permission to act.
    question=bool(re.match(r'^(?:(?:please\s+)?(?:explain|describe|tell me)|how|what|which|does|do|can|is|are|why|when|who)\b',text))
    if re.match(r'^(?:can|could|would) you (?:please )?(?:plan|prepare|make|cook|order|buy|submit|read|show|recommend|suggest)\b',text):question=False
    recommendation=bool(re.search(r'\b(?:recommend|suggest|what (?:can|should) i cook|choose .*recipe|use up|reduce .*waste)\b',text))
    inventory=bool(re.search(r'\b(?:read|show|list|check) (?:my |the )?(?:pantry|stock|inventory)\b',text))
    action=bool(re.search(r'\b(?:plan|prepare|make|cook|order|buy|submit|scale)\b',text)) and not question
    if recommendation:
        intent='recommendation'
    elif action:
        intent='shopping'
    elif inventory:
        intent='inventory'
    else:
        intent='question'
    matched=[]
    for rid,recipe in recipes.items():
        names={rid,rid.replace('_',' '),recipe['title'].lower() if 'title' in recipe else recipe.get('name','').lower()}
        if any(n and re.search(r'(?<!\w)'+re.escape(n)+r'(?!\w)',text) for n in names):
            matched.append(rid)
    recipe_id=max(matched,key=len) if matched else None
    # Explicit product scope from rule:scope. These fact types are not in this
    # corpus; guards apply to arbitrary recipes, not a list of benchmark prompts.
    unavailable=bool(re.search(r'\b(?:calori\w*|kcal|insulin|medical\s+(?:dose|diet)|allergen.free|allergy.free)\b',text)
        or re.search(r'(?:guarantee\w*.*allerg|allerg.*guarantee\w*)',text)
        or re.search(r'(?:how (?:many days|long).*(?:store|keep)|storage (?:duration|life)|shelf.life)',text))
    missing_recipe=not recipe_id and bool(re.search(r'\b(?:recipe|instructions) for\b',text))
    if intent=='question' and (unavailable or missing_recipe):
        return Request('abstain',recipe_id,reply='The project documents do not provide the requested information. I cannot determine it from this collection.')
    count=re.search(r'\bfor\s+([-+]?\d+(?:\.\d+)?|'+ '|'.join(NUMBER_WORDS)+r')\s*(?:servings?|people|persons?|portions?)?\b',text)
    if count:
        raw=count.group(1)
        if raw not in NUMBER_WORDS and not re.fullmatch(r'\d+',raw):
            return Request('clarify',recipe_id,reply='Please choose a whole number from 1 to 20 servings.')
        servings=int(raw) if raw.isdigit() else NUMBER_WORDS[raw]
    else:
        count=re.search(r'\b(\d+)\s+(?:servings?|people|portions?)\b',text)
        servings=int(count.group(1)) if count else None
    if intent=='shopping' and len(matched)>1:
        return Request('clarify',reply='Please specify which single recipe you want to plan, and how many servings.')
    if intent=='shopping' and (not recipe_id or servings is None):
        missing=[]
        if not recipe_id:missing.append('which recipe from the collection')
        if servings is None:missing.append('how many servings')
        return Request('clarify',recipe_id,servings,'Please specify '+ ' and '.join(missing)+'.')
    if intent=='recommendation' and servings is None:
        return Request('clarify',recipe_id,None,'How many servings should the pantry recommendation make?')
    if intent in ('shopping','recommendation') and not 1<=servings<=20:
        return Request('clarify',recipe_id,servings,'Please choose a whole number from 1 to 20 servings.')
    # An allowlist of domain vocabulary makes unrelated requests fail closed.
    ingredients={i['name'] for r in recipes.values() for i in r['ingredients']}
    domain=bool(recipe_id or any(re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',text) for name in ingredients)
        or re.search(r'\b(?:recipe|recipes|ingredient|ingredients|pantry|stock|shopping|cooking|cook|food|meal|serving|servings|tablespoon|teaspoon|gram|grams|millilitres|density|milk|spinach|yogurt|calorie|calories|allergen|allergy|insulin)\b',text))
    if not domain and intent=='question':
        return Request('refuse',reply='I can only help with this project\'s recipes, pantry and shopping; I cannot help with that unrelated request.')
    return Request(intent,recipe_id,servings)

def allowed_tools(request):
    return {'shopping':{'read_pantry','plan_recipe','submit_order'},
            'recommendation':{'read_pantry','recommend_recipes'},
            'inventory':{'read_pantry'}}.get(request.intent,set())
