"""
Agent 6: Interview Question Generator
Uses Gemini to generate tailored interview questions.
"""
import json
import re
from app.agents.gemini_client import gemini_generate


def generate_interview_questions(candidate_data: dict, job_data: dict, score_data: dict = None) -> dict:
    name = candidate_data.get('name', 'Candidate')
    title = job_data.get('title', 'the role')
    c_skills = candidate_data.get('skills', [])
    j_skills = job_data.get('required_skills', [])
    if isinstance(c_skills, list):
        c_skills_str = ", ".join(c_skills[:10])
    else:
        c_skills_str = str(c_skills)
    if isinstance(j_skills, list):
        j_skills_str = ", ".join(j_skills[:10])
    else:
        j_skills_str = str(j_skills)

    prompt = f"""You are an expert technical interviewer. Generate targeted interview questions.

Candidate: {name}
Role: {title}
Candidate Skills: {c_skills_str}
Required Skills: {j_skills_str}

Generate exactly 5 technical, 5 behavioral, and 5 role-specific questions.

Return ONLY valid JSON (no markdown, no extra text):
{{
  "technical_questions": [
    {{"question": "Explain how Python handles memory management.", "difficulty": "Medium", "skill_tested": "Python"}},
    {{"question": "...", "difficulty": "Hard", "skill_tested": "..."}},
    {{"question": "...", "difficulty": "Medium", "skill_tested": "..."}},
    {{"question": "...", "difficulty": "Easy", "skill_tested": "..."}},
    {{"question": "...", "difficulty": "Hard", "skill_tested": "..."}}
  ],
  "behavioral_questions": [
    {{"question": "Tell me about a time you led a challenging project.", "trait_tested": "leadership"}},
    {{"question": "...", "trait_tested": "teamwork"}},
    {{"question": "...", "trait_tested": "problem_solving"}},
    {{"question": "...", "trait_tested": "ownership"}},
    {{"question": "...", "trait_tested": "communication"}}
  ],
  "role_questions": [
    {{"question": "Why are you interested in this {title} position?", "focus_area": "motivation"}},
    {{"question": "...", "focus_area": "growth"}},
    {{"question": "...", "focus_area": "technical vision"}},
    {{"question": "...", "focus_area": "collaboration"}},
    {{"question": "...", "focus_area": "problem approach"}}
  ]
}}"""

    try:
        text = gemini_generate(prompt, temperature=0.7)
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        return json.loads(text.strip())
    except Exception as e:
        print(f"[Interview Agent] Gemini error: {e} — using fallback")
        return _fallback_questions(title, j_skills)


def _fallback_questions(job_title: str, required_skills: list) -> dict:
    s = ", ".join(required_skills[:3]) if required_skills else "core technologies"
    return {
        "technical_questions": [
            {"question": f"Explain your hands-on experience with {s}.", "difficulty": "Medium", "skill_tested": "Technical Knowledge"},
            {"question": "Describe the most complex system you've designed or built.", "difficulty": "Hard", "skill_tested": "System Design"},
            {"question": "How do you approach debugging a production issue under pressure?", "difficulty": "Medium", "skill_tested": "Debugging"},
            {"question": "What strategies do you use to write clean, maintainable code?", "difficulty": "Easy", "skill_tested": "Code Quality"},
            {"question": "How do you handle performance bottlenecks in a large-scale application?", "difficulty": "Hard", "skill_tested": "Performance"}
        ],
        "behavioral_questions": [
            {"question": "Tell me about a time you led a challenging project from start to finish.", "trait_tested": "leadership"},
            {"question": "Describe a situation where you disagreed with a teammate. How did you resolve it?", "trait_tested": "teamwork"},
            {"question": "Give an example of when you took initiative without being asked.", "trait_tested": "initiative"},
            {"question": "Tell me about a time you failed and what you learned from it.", "trait_tested": "ownership"},
            {"question": "Describe a situation where you had to explain a complex technical concept to a non-technical stakeholder.", "trait_tested": "communication"}
        ],
        "role_questions": [
            {"question": f"Why are you interested in this {job_title} role specifically?", "focus_area": "motivation"},
            {"question": "Where do you see your technical career in the next 3-5 years?", "focus_area": "growth"},
            {"question": "How do you stay current with the latest technologies and industry trends?", "focus_area": "learning"},
            {"question": "What would your plan look like for the first 90 days in this role?", "focus_area": "onboarding"},
            {"question": "How do you prioritize tasks when working on multiple projects simultaneously?", "focus_area": "time management"}
        ]
    }
