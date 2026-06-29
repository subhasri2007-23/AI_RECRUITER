"""
Agent 7: Recruiter Chat Agent
Uses Gemini to parse natural language queries and generate responses.
"""
import json
import re
from app.agents.gemini_client import gemini_generate


def parse_recruiter_query(query: str) -> dict:
    prompt = f"""You are a recruiter AI assistant. Parse this natural language query into structured search filters.

Query: "{query}"

Return ONLY valid JSON (no markdown, no extra text):
{{
  "intent": "filter_candidates",
  "skills": ["Python", "Machine Learning"],
  "min_experience": 0,
  "max_experience": null,
  "job_title_keyword": "",
  "min_score": 0,
  "education_level": null,
  "location": null,
  "limit": 10,
  "sort_by": "final_score",
  "keywords": ["NLP"]
}}

Rules:
- skills: extract any technical skills or tools mentioned
- min_experience: extract minimum years if mentioned (e.g. "5+ years" -> 5), else 0
- limit: if "top 5" mentioned -> 5, "top 10" -> 10, default 10
- Return only the JSON object, nothing else"""

    try:
        text = gemini_generate(prompt, temperature=0.1)
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        return json.loads(text.strip())
    except Exception as e:
        print(f"[Chat Agent] Gemini parse error: {e} — using fallback")
        return _fallback_parse(query)


def _fallback_parse(query: str) -> dict:
    q = query.lower()
    common_skills = [
        'python','java','javascript','typescript','react','node.js','sql','aws',
        'machine learning','nlp','docker','kubernetes','data science','tensorflow',
        'pytorch','flask','django','go','rust','c++','angular','vue','mongodb',
        'postgresql','redis','elasticsearch','spark','hadoop','tableau','power bi'
    ]
    skills = [s.title() for s in common_skills if s in q]
    exp_match = re.search(r'(\d+)\+?\s*years?', q)
    min_exp = int(exp_match.group(1)) if exp_match else 0
    limit_match = re.search(r'top\s+(\d+)', q)
    limit = int(limit_match.group(1)) if limit_match else 10
    return {
        "intent": "filter_candidates",
        "skills": skills,
        "min_experience": min_exp,
        "max_experience": None,
        "job_title_keyword": "",
        "min_score": 0,
        "education_level": None,
        "location": None,
        "limit": limit,
        "sort_by": "final_score",
        "keywords": skills
    }


def generate_chat_response(query: str, results: list, filters: dict) -> str:
    count = len(results)
    if count == 0:
        return f"I couldn't find any candidates matching **\"{query}\"**. Try broader search terms or upload more resumes."
    top = results[0]
    top_name = top.get('candidate_name', 'N/A')
    top_score = top.get('final_score', 0)
    skills_str = ", ".join(filters.get("skills", [])[:3]) or "your criteria"
    response = f"Found **{count} candidate(s)** matching \"{query}\".\n\n"
    response += f"🏆 **Top match:** {top_name} — **{top_score:.1f}/100**\n\n"
    if count > 1:
        response += "**Top candidates:**\n"
        for i, r in enumerate(results[:5], 1):
            response += f"{i}. {r.get('candidate_name','N/A')} — {r.get('final_score',0):.1f}/100\n"
    return response
