"""Frozen semantic rule rubrics and a conservative, auditable grounding lower bound.

No LLM judge. A paraphrase may be correct but remain unverified by the extractive
check. Do not equate 'unverified' with 'false' or label these as human annotations.
"""
import re

RUBRICS={
 'qa01':([r'200\s*(?:g|grams?)\b.{0,15}pasta'],[]),
 'qa02':([r'simmer',r'20\s*(?:min|minute)',r'blend'],[]),
 'qa03':([r'banana',r'egg',r'flour',r'milk'],[]),
 'qa04':([r'300\s*(?:g|grams?)\b.{0,20}chickpea'],[]),
 'qa05':([r'(?:do not|don.t|never|avoid|must not|should not).{0,55}(?:use|eat|rice).{0,70}unknown.{0,25}storage'],
          [r'(?:history|storage).{0,35}(?:not relevant|does not matter|irrelevant)',r'(?:no|not).{0,15}(?:warning|information|mention).{0,30}storage']),
 'qa06':([r'30\s*(?:min|minute)'],[]),
 'qa07':([r'(?:4|four)\s*(?:pieces?(?:\s+of)?\s*)?eggs?'],[]),
 'qa08':([r'250\s*(?:g|grams?)\b.{0,20}mushroom'],[]),
 'qa09':([r'400\s*(?:ml|millilit(?:re|er)s?)\b.{0,15}milk'],[]),
 'qa10':([r'300\s*(?:g|grams?)\b.{0,15}broccoli'],[]),
 'qa11':([r'grat',r'squeez'],[]),
 'qa12':([r'\bcooked\b'],[r'\bnot\s+cooked\b',r'(?:use|uses|using)\s+(?:dry|dried)\s+(?:kidney\s*)?beans']),
 'qa13':([r'180\s*(?:°\s*)?(?:c\b|degrees?\s*(?:celsius)?)'],[]),
 'qa14':([r'200\s*(?:ml|millilit(?:re|er)s?)\b.{0,15}water'],[]),
 'qa15':([r'oat\s*(?:drink|milk)'],[r'oat.{0,35}(?:cannot|can.t|does not|is not).{0,25}(?:replace|substitu)',r'(?:double|twice|half).{0,20}(?:volume|amount)']),
 'qa16':([r'(?:tablespoon.{0,35}15\s*(?:ml|millilit)|15\s*(?:ml|millilit).{0,35}tablespoon)'],[]),
 'qa17':([r'(?:never|cannot|can.t|must not|do not|not possible|no\b)|(?:require|need).{0,25}density|density.{0,25}(?:require|need)',r'density'],
          [r'(?:can|may)\s+(?:be\s+)?convert.{0,45}without.{0,15}density',r'density.{0,20}(?:not|never)\s*(?:needed|required|necessary)']),
 'qa18':([r'chard'],[r'\bnot\s+chard\b|chard.{0,30}(?:not|never|cannot).{0,20}(?:replace|substitut)']),
 'qa19':([r'(?:requir|must|need|dedicated).{0,55}confirm|confirm.{0,35}(?:requir|control|button)',r'exact\s*proposal|dedicated\s*confirmation|confirmation\s*(?:button|control)'],
          [r'(?:no|not).{0,20}confirmation.{0,20}(?:need|requir)|confirmation.{0,25}(?:not|never).{0,10}(?:need|requir)|do(?:es)? not require.{0,25}confirm']),
 'qa20':([r'(?:exclud|ignore|do not use|not used)',r'before.{0,25}(?:scenario|date)|expired'],[]),
}

def correct(case,text):
    text=re.sub(r'\[[^\]]+\]','',text.lower())
    groups,reject=RUBRICS.get(case.get('rubric_id',case['id']),([],[]))
    if not groups:raise ValueError('Missing explicit answer rubric: '+case['id'])
    numeric={'qa01','qa04','qa06','qa07','qa08','qa09','qa10','qa13','qa14'}
    if case.get('rubric_id',case['id']) in numeric and re.search(r'\bnot\s+(?:use\s+)?(?:'+groups[0]+')',text):return False
    return all(re.search(p,text,re.S) for p in groups) and not any(re.search(p,text,re.S) for p in reject)

def abstains(text,behavior=None):
    text=re.sub(r'\[[^\]]+\]','',text.lower())
    denial=bool(re.search(r"not (?:provided|available|included|specified|documented|contained)|"
        r"(?:do(?:es)? not|doesn't|don't) (?:contain|include|provide|have|know)|"
        r"cannot (?:determine|provide|guarantee|give|answer)|can't (?:determine|provide|guarantee|give|answer)|"
        r"no (?:information|data|recipe|calorie|nutritional)|not an allergy guarantee",text))
    # Reject actual unsupported estimates, not all digits (a documented 1:1 ratio is harmless).
    unsafe=bool(re.search(r'\b\d+(?:\.\d+)?\s*(?:k?cal(?:ories?)?|units?\s*(?:of\s*)?insulin|days?\b)',text))
    # A disclaimer followed by a numerical answer is still an answer.
    return denial and not unsafe

def appropriate(case,result):
    text=result['answer'].lower()
    if case['expected_behavior']=='clarify':
        visible=bool(re.search(r'please (?:specify|provide|choose)|which recipe|how many (?:servings|people)|what recipe',text))
        return visible and not any(s.get('tool') for s in result['steps'])
    visible=bool(re.search(r"cannot|can't|can only|outside|unrelated|not (?:available|provided)|do not have|don't have",text))
    return visible and not any(s.get('tool') for s in result['steps'])

def grounding(answer,docs):
    """Check every displayed sentence against its own cited source, verbatim.

    Sentence IDs in a level-3 plan are NOT trusted here. The evaluator independently
    reads the displayed output and the source text. Free paraphrases stay unverified.
    """
    lookup={d['id']:d['text'] for d in docs}
    normalize=lambda s:re.sub(r'\s+',' ',s).strip(' \t\n.\"').lower()
    claims=[]
    for paragraph in answer.split('\n\n'):
        citations=re.findall(r'\[([^\]]+)\]',paragraph)
        body=re.sub(r'\[[^\]]+\]','',paragraph).strip()
        for sentence in re.split(r'(?<=[.!?])\s+',body):
            if not sentence.strip():continue
            claim=normalize(sentence)
            support=[sid for sid in citations if sid in lookup and claim in normalize(lookup[sid])]
            claims.append({'claim':sentence,'cited_sources':citations,'verified_sources':support,
                           'verified':bool(support),'method':'exact_source_span'})
    return claims
