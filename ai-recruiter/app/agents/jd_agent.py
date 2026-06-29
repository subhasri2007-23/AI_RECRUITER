"""
Agent 1: Job Description Understanding Agent
Uses Gemini to parse job descriptions and extract structured requirements.
"""
import json
import re
from app.agents.gemini_client import gemini_generate


def analyze_job_description(job_title: str, description: str) -> dict:
    prompt = f"""You are an expert recruiter AI. Analyze this job description and extract structured requirements.

Job Title: {job_title}
Job Description:
{description[:4000]}

Return ONLY a valid JSON object with these exact keys (no markdown, no extra text):
{{
  "required_skills": ["skill1", "skill2"],
  "preferred_skills": ["skill1", "skill2"],
  "education_requirements": {{
    "level": "Bachelor's",
    "fields": ["Computer Science", "Engineering"]
  }},
  "experience_requirements": {{
    "min_years": 2,
    "max_years": 7,
    "level": "Mid"
  }},
  "soft_skills": ["communication", "teamwork"],
  "technical_domains": ["backend", "ML"],
  "role_summary": "brief summary",
  "key_responsibilities": ["resp1", "resp2"],
  "nice_to_have": ["item1"]
}}"""

    try:
        text = gemini_generate(prompt, temperature=0.1)
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        return json.loads(text.strip())
    except Exception as e:
        print(f"[JD Agent] Gemini error: {e} — using fallback")
        return _fallback_jd_parse(job_title, description)


def _fallback_jd_parse(title: str, description: str) -> dict:
    skills_keywords = [
        'python','java','javascript','typescript','react','angular','vue','node.js',
        'sql','postgresql','mysql','mongodb','aws','azure','gcp','docker','kubernetes',
        'git','machine learning','deep learning','tensorflow','pytorch','nlp',
        'data science','flask','django','fastapi','rest api','graphql','redis',
        'elasticsearch','c++','c#','go','rust','scala','r','spark','hadoop'
    ]
    desc_lower = description.lower()
    found = [s for s in skills_keywords if s in desc_lower]
    exp_match = re.search(r'(\d+)\+?\s*years?\s*(?:of\s+)?experience', desc_lower)
    min_years = int(exp_match.group(1)) if exp_match else 2
    edu = "Master's" if 'master' in desc_lower else ("PhD" if 'phd' in desc_lower else "Bachelor's")
    return {
        "required_skills": found[:8],
        "preferred_skills": found[8:12],
        "education_requirements": {"level": edu, "fields": ["Computer Science"]},
        "experience_requirements": {"min_years": min_years, "max_years": min_years+5, "level": "Mid"},
        "soft_skills": ["communication","teamwork","problem-solving"],
        "technical_domains": ["software development"],
        "role_summary": description[:200],
        "key_responsibilities": [],
        "nice_to_have": []
    }
