from chef.semantic import normalize_claims,SemanticJudge

def test_serialized_claim_normalization_keeps_units_portions_and_negations():
    assert normalize_claims('For 4 servings: 400 g pasta; 40 ml olive oil.')==[
        'For 4 servings the recipe requires 400 g pasta.','For 4 servings the recipe requires 40 ml olive oil.']
    assert normalize_claims('Method: Do not use expired rice.')==['Do not use expired rice.']
    assert normalize_claims('Recipe ID: rice.')==[]
    assert normalize_claims('Use 500 g, not 200 g.')==['Use 500 g, not 200 g.']

def test_unknown_citation_never_reaches_classifier():
    judge=object.__new__(SemanticJudge)
    judge.predict=lambda pairs: [] if not pairs else (_ for _ in ()).throw(AssertionError('Unknown source reached classifier'))
    claims=judge.audit('Use 200 g pasta. [recipe:invented]',[])
    assert claims[0]['label']=='unsupported' and claims[0]['reason']=='missing_or_unknown_citation'
