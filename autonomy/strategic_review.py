"""Opt-in structural gate for evidence-linked strategic assessments.

Literal claim validation must run before validate_result; this module does not
verify evidence or the semantic quality of an assessment.
"""

CRITIC_PROMPT = (
    "For strategic_review, critically assess the decision question and all stated "
    "alternatives, evidence sufficiency, feasibility, uncertainties, and a minimal "
    "falsifiable next experiment. Do not require novelty or authorize roadmap changes. "
    "Missing or malformed strategic assessment must not pass; lack of evidence is "
    "an explicit insufficient_evidence outcome, not a factual conclusion."
)
RESULT_PROMPT = (
    " decision.strategic_assessment is mandatory even for partial results: "
    "{recommendation:continue|narrow|propose_change|insufficient_evidence, rationale:string, "
    "alternatives:[{option:exact contract alternative, assessment:string, claim_ids:[supported IDs]}], "
    "candidate_contributions:[{contribution:string,value:string,claim_ids:[supported IDs],"
    "uncertainty:string,minimal_test:string,stop_condition:string}], "
    "next_experiment:{question:string,protocol:string,success_condition:string,stop_condition:string}, "
    "revisit_when:string}. Cover each alternative exactly once; 0–3 contributions. "
    "All text fields nonempty, at most 2000 characters. Cite supported claims; zero "
    "references only for insufficient_evidence with rationale explicitly stating insufficient "
    "or no evidence. Treat plans as plans, not facts. propose_change requires "
    "roadmap_change=true and existing RC conditions; no automatic change."
)


def _text(value, name, limit=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f'{name}: expected nonempty string <= {limit}')
    return value.strip()


def _object(value, keys, name):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f'{name}: invalid fields')
    return value


def validate_contract(value):
    _object(value, ('decision_question', 'alternatives', 'revisit_when'), 'strategic_review')
    question = _text(value['decision_question'], 'decision_question', 1500)
    alternatives = value['alternatives']
    if not isinstance(alternatives, list) or not 2 <= len(alternatives) <= 4:
        raise ValueError('alternatives: expected 2–4 options')
    alternatives = [_text(x, 'alternative', 500) for x in alternatives]
    if len(set(alternatives)) != len(alternatives):
        raise ValueError('alternatives: duplicate options')
    return {'decision_question': question, 'alternatives': alternatives,
            'revisit_when': _text(value['revisit_when'], 'revisit_when', 1000)}


def validate_result(spec, claims, decision):
    if 'strategic_review' not in spec:
        return
    contract = validate_contract(spec['strategic_review'])
    if not isinstance(decision, dict):
        raise ValueError('decision: expected object')
    assessment = _object(decision.get('strategic_assessment'),
                         ('recommendation', 'rationale', 'alternatives', 'candidate_contributions',
                          'next_experiment', 'revisit_when'), 'strategic_assessment')
    recommendation = assessment['recommendation']
    if not isinstance(recommendation, str) or recommendation not in (
            'continue', 'narrow', 'propose_change', 'insufficient_evidence'):
        raise ValueError('invalid recommendation')
    _text(assessment['rationale'], 'rationale')
    _text(assessment['revisit_when'], 'revisit_when')
    if recommendation == 'propose_change' and decision.get('roadmap_change') is not True:
        raise ValueError('propose_change requires roadmap_change=true')
    if not isinstance(claims, list):
        raise ValueError('claims: expected list')
    supported = {c['id'].strip() for c in claims if isinstance(c, dict)
                 and isinstance(c.get('id'), str) and c.get('status') == 'supported'}
    refs = []

    def references(value):
        if not isinstance(value, list):
            raise ValueError('claim_ids: expected list')
        for ref in value:
            if not isinstance(ref, str) or not ref.strip() or ref != ref.strip() or ref not in supported:
                raise ValueError('claim_ids: unknown or unsupported claim')
            refs.append(ref)

    alternatives = assessment['alternatives']
    if not isinstance(alternatives, list) or len(alternatives) != len(contract['alternatives']):
        raise ValueError('incorrect alternatives count')
    options = []
    for item in alternatives:
        _object(item, ('option', 'assessment', 'claim_ids'), 'alternative assessment')
        option = _text(item['option'], 'option')
        if option != item['option']:
            raise ValueError('option must match exactly')
        options.append(option)
        _text(item['assessment'], 'assessment')
        references(item['claim_ids'])
    if len(set(options)) != len(options) or set(options) != set(contract['alternatives']):
        raise ValueError('alternatives must match contract exactly')
    candidates = assessment['candidate_contributions']
    if not isinstance(candidates, list) or len(candidates) > 3:
        raise ValueError('candidate_contributions: expected 0–3 items')
    for item in candidates:
        fields = ('contribution', 'value', 'claim_ids', 'uncertainty', 'minimal_test', 'stop_condition')
        _object(item, fields, 'candidate contribution')
        for field in fields:
            if field != 'claim_ids':
                _text(item[field], field)
        references(item['claim_ids'])
    experiment = _object(assessment['next_experiment'],
                         ('question', 'protocol', 'success_condition', 'stop_condition'), 'next_experiment')
    for field, value in experiment.items():
        _text(value, field)
    if not refs:
        if recommendation != 'insufficient_evidence':
            raise ValueError('recommendation requires supported claim reference')
        # The enum makes the gap explicit. Meaning of the rationale is reviewed
        # semantically, not accepted/rejected by a language-specific keyword list.
