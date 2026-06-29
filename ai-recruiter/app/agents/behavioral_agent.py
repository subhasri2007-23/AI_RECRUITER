"""
Agent 4: Behavioral Intelligence Agent
Detects behavioral traits from resume text and scores them.
"""
import re

BEHAVIORAL_KEYWORDS = {
    'leadership': [
        'led','managed','directed','supervised','mentored','coached','team lead',
        'head of','oversaw','spearheaded','founded','established','guided','trained',
        'built team','grew team','people manager','principal','director','vp'
    ],
    'teamwork': [
        'collaborated','partnered','worked with','cross-functional','team player',
        'coordinated','joint','together','alongside','contributed to team',
        'supported','assisted','participated','co-developed','cooperated'
    ],
    'communication': [
        'presented','communicated','reported','documented','wrote','published',
        'presented to stakeholders','briefed','articulated','negotiated',
        'liaised','proposal','pitch','conference','talk','authored','blogged'
    ],
    'ownership': [
        'owned','responsible for','accountable','took ownership','drove',
        'delivered','shipped','launched','deployed','maintained','operated',
        'end-to-end','single-handedly','independently','managed end-to-end'
    ],
    'initiative': [
        'initiated','proposed','introduced','created','developed','built',
        'designed','implemented','started','pioneered','innovated',
        'proactively','identified opportunity','self-started','introduced new'
    ],
    'problem_solving': [
        'solved','resolved','fixed','debugged','optimized','improved',
        'reduced','increased','enhanced','analyzed','diagnosed','investigated',
        'researched','root cause','troubleshot','mitigated','scaled','refactored'
    ]
}

IMPACT_PATTERNS = [
    r'(\d+)%\s*(increase|decrease|improvement|reduction|growth|faster)',
    r'\$[\d,]+[kmb]?\s*(saved|generated|revenue|raised)',
    r'(\d+)x\s*(faster|improvement|growth|performance)',
    r'(reduced|increased|improved|grew)\s+by\s+(\d+)',
    r'(\d+)\s*(users|customers|clients|employees|engineers)\s*(managed|served|trained|onboarded)',
    r'(saved|cut|reduced)\s+.*?(hours|days|weeks|costs)',
]


def analyze_behavioral_traits(resume_text: str, experience_list: list = None) -> dict:
    text_lower = resume_text.lower()
    trait_scores = {}
    trait_evidence = {}

    for trait, keywords in BEHAVIORAL_KEYWORDS.items():
        matches = [kw for kw in keywords if kw.lower() in text_lower]
        base_score = min(len(matches) * 12, 70)
        impact_bonus = sum(5 for p in IMPACT_PATTERNS if re.search(p, text_lower))
        trait_scores[trait] = round(min(base_score + impact_bonus, 100), 1)
        trait_evidence[trait] = matches[:5]

    weights = {
        'leadership': 0.20, 'teamwork': 0.15, 'communication': 0.20,
        'ownership': 0.20, 'initiative': 0.15, 'problem_solving': 0.10
    }
    overall = sum(trait_scores[t] * w for t, w in weights.items())

    return {
        'scores': trait_scores,
        'evidence': trait_evidence,
        'overall_score': round(overall, 1),
        'impact_statements': _extract_impact_statements(resume_text),
        'leadership_level': _assess_leadership_level(resume_text, trait_scores)
    }


def _extract_impact_statements(text: str) -> list:
    sentences = re.split(r'[.!\n]', text)
    results = []
    for sent in sentences:
        sent = sent.strip()
        if len(sent) < 20:
            continue
        for p in IMPACT_PATTERNS:
            if re.search(p, sent.lower()):
                results.append(sent[:200])
                break
    return results[:5]


def _assess_leadership_level(text: str, scores: dict) -> str:
    tl = text.lower()
    ls = scores.get('leadership', 0)
    if ls >= 60:
        if any(k in tl for k in ['vp','director','head of','chief','cto','ceo','president']):
            return 'Executive'
        elif any(k in tl for k in ['senior manager','manager','team lead','tech lead','engineering lead']):
            return 'Manager'
        return 'Team Lead'
    elif ls >= 30:
        return 'Contributor'
    return 'Individual Contributor'
