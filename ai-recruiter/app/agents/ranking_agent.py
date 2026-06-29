"""
Agent 5: Ranking Agent
Final Score = 40% Semantic + 25% Skills + 15% Experience + 10% Education + 10% Behavioral
"""

SCORE_WEIGHTS = {'semantic':0.40,'skills':0.25,'experience':0.15,'education':0.10,'behavioral':0.10}

EDUCATION_LEVELS = {
    'phd':100,'doctorate':100,"master's":85,'msc':85,'mba':85,
    "bachelor's":70,'bsc':70,'btech':70,'b.tech':70,'b.e':70,
    'associate':50,'diploma':40,'high school':20
}


def calculate_skills_score(candidate_skills, required_skills, preferred_skills=None):
    if not required_skills:
        return {'score':50.0,'matched':[],'missing':[],'preferred_matched':[],'required_coverage':'0/0'}
    cs_lower = [s.lower() for s in (candidate_skills or [])]
    req_lower = [s.lower() for s in (required_skills or [])]
    pref_lower = [s.lower() for s in (preferred_skills or [])]

    matched, missing = [], []
    for skill in req_lower:
        if any(skill in cs or cs in skill for cs in cs_lower):
            matched.append(skill)
        else:
            missing.append(skill)

    pref_matched = [s for s in pref_lower if any(s in cs or cs in s for cs in cs_lower)]
    req_score = (len(matched)/len(req_lower)*100) if req_lower else 50
    pref_bonus = (len(pref_matched)/len(pref_lower)*15) if pref_lower else 0
    return {
        'score': round(min(100, req_score+pref_bonus), 1),
        'matched': matched, 'missing': missing,
        'preferred_matched': pref_matched,
        'required_coverage': f"{len(matched)}/{len(req_lower)}"
    }


def calculate_experience_score(candidate_years, required_years, max_years=None):
    required_years = required_years or 0
    candidate_years = candidate_years or 0
    if required_years <= 0:
        return {'score':70.0,'candidate_years':candidate_years,'required_years':required_years,'note':'No requirement'}
    if candidate_years >= required_years:
        excess = candidate_years - required_years
        score = min(100.0, 75 + excess*5)
        note = 'Meets experience requirement'
    else:
        score = (candidate_years/required_years)*65
        note = f"Below required by {required_years-candidate_years:.1f} years"
    return {'score':round(score,1),'candidate_years':candidate_years,'required_years':required_years,'note':note}


def calculate_education_score(candidate_education, required_level):
    if not required_level or required_level.lower() in ['any','not specified','']:
        return {'score':70.0,'candidate_level':'Any','required_level':required_level,'note':'No specific requirement'}
    highest_score, highest_degree = 0, 'Unknown'
    for edu in (candidate_education or []):
        degree = (edu.get('degree','') if isinstance(edu,dict) else str(edu)).lower()
        for level, score in EDUCATION_LEVELS.items():
            if level in degree and score > highest_score:
                highest_score, highest_degree = score, degree
    req_score = next((s for l,s in EDUCATION_LEVELS.items() if l in required_level.lower()), 70)
    if highest_score == 0:
        highest_score = 40
    if highest_score >= req_score:
        return {'score':100.0,'candidate_level':highest_degree,'required_level':required_level,'note':'Meets education requirement'}
    return {'score':round((highest_score/req_score)*75,1),'candidate_level':highest_degree,'required_level':required_level,'note':f'Below required: {required_level}'}


def calculate_final_score(semantic, skills, experience, education, behavioral):
    return round(min(100.0, max(0.0,
        semantic*SCORE_WEIGHTS['semantic'] +
        skills*SCORE_WEIGHTS['skills'] +
        experience*SCORE_WEIGHTS['experience'] +
        education*SCORE_WEIGHTS['education'] +
        behavioral*SCORE_WEIGHTS['behavioral']
    )), 1)


def generate_explanation(candidate_name, job_title, skills_result, experience_result, education_result, behavioral_result, final_score):
    strengths, weaknesses = [], []
    if skills_result['score'] >= 70:
        strengths.append(f"Strong skills match: {skills_result['required_coverage']} required skills")
    else:
        missing = ', '.join(skills_result['missing'][:3])
        weaknesses.append(f"Skills gap: missing {missing}" if missing else "Low skills match")
    if experience_result['score'] >= 70:
        strengths.append(f"Good experience: {experience_result['candidate_years']:.1f} years")
    else:
        weaknesses.append(experience_result.get('note','Limited experience'))
    if education_result['score'] >= 80:
        strengths.append(f"Education meets requirement: {education_result['candidate_level']}")
    else:
        weaknesses.append(education_result.get('note','Education below requirement'))
    top_traits = sorted(behavioral_result['scores'].items(), key=lambda x: x[1], reverse=True)[:2]
    if top_traits and top_traits[0][1] >= 40:
        strengths.append("Strong behavioral signals: " + ", ".join(t[0].replace('_',' ').title() for t in top_traits))
    recommendation = (
        "Highly Recommended" if final_score >= 80 else
        "Recommended" if final_score >= 65 else
        "Consider" if final_score >= 50 else "Not Recommended"
    )
    return {
        'summary': f"{candidate_name} scores {final_score:.1f}/100 for {job_title}",
        'recommendation': recommendation,
        'strengths': strengths,
        'weaknesses': weaknesses,
        'score_breakdown': {
            'Semantic Similarity (40%)': f"{skills_result['score']:.1f}",
            'Skills Match (25%)': f"{skills_result['score']:.1f}",
            'Experience Match (15%)': f"{experience_result['score']:.1f}",
            'Education Match (10%)': f"{education_result['score']:.1f}",
            'Behavioral Match (10%)': f"{behavioral_result['overall_score']:.1f}"
        }
    }


def rank_candidates(scored_candidates):
    ranked = sorted(scored_candidates, key=lambda x: x['final_score'], reverse=True)
    for i, c in enumerate(ranked):
        c['rank'] = i+1
    return ranked
