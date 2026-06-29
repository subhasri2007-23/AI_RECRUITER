"""
Agent 2: Resume Analysis Agent
Parses PDF/DOCX and uses Gemini to extract structured candidate profiles.
"""
import os
import json
import re
from app.agents.gemini_client import gemini_generate


def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
        if text.strip():
            return text
    except Exception as e:
        print(f"[Resume] pdfplumber error: {e}")
    try:
        import PyPDF2
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += (page.extract_text() or "") + "\n"
    except Exception as e:
        print(f"[Resume] PyPDF2 error: {e}")
    return text


def extract_text_from_docx(file_path: str) -> str:
    try:
        from docx import Document
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except Exception as e:
        print(f"[Resume] DOCX error: {e}")
        return ""


def extract_resume_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext in ['.docx', '.doc']:
        return extract_text_from_docx(file_path)
    return ""


def analyze_resume(resume_text: str) -> dict:
    truncated = resume_text[:5000]
    prompt = f"""You are an expert resume parser. Extract all information from this resume text.

Resume:
{truncated}

Return ONLY a valid JSON object (no markdown, no extra text):
{{
  "name": "Full Name",
  "email": "email@example.com",
  "phone": "+1234567890",
  "location": "City, Country",
  "summary": "professional summary in 2-3 sentences",
  "skills": ["Python", "Machine Learning", "SQL"],
  "education": [
    {{
      "degree": "Bachelor of Science",
      "field": "Computer Science",
      "institution": "University Name",
      "year": "2020",
      "gpa": ""
    }}
  ],
  "experience": [
    {{
      "title": "Software Engineer",
      "company": "Company Name",
      "duration": "2021-2023",
      "years": 2.0,
      "responsibilities": ["built REST APIs", "led team of 3"],
      "technologies": ["Python", "AWS"]
    }}
  ],
  "projects": [
    {{
      "name": "Project Name",
      "description": "what it does",
      "technologies": ["React", "Node.js"],
      "impact": "outcome or result"
    }}
  ],
  "certifications": ["AWS Certified Developer"],
  "achievements": ["Won hackathon 2023"],
  "total_years_experience": 3.5,
  "highest_education": "Bachelor's"
}}"""

    try:
        text = gemini_generate(prompt, temperature=0.1)
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        return json.loads(text.strip())
    except Exception as e:
        print(f"[Resume Agent] Gemini error: {e} — using fallback")
        return _fallback_resume_parse(resume_text)


def _fallback_resume_parse(text: str) -> dict:
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text)
    phone_match = re.search(r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}', text)
    skills_list = [
        'Python','Java','JavaScript','TypeScript','React','Angular','Vue','Node.js',
        'SQL','PostgreSQL','MySQL','MongoDB','AWS','Azure','GCP','Docker','Kubernetes',
        'Git','Machine Learning','Deep Learning','TensorFlow','PyTorch','NLP',
        'Data Science','Flask','Django','FastAPI','REST API','GraphQL','Redis',
        'Elasticsearch','C++','C#','Go','Rust','Scala','R','Spark','Hadoop',
        'Tableau','Power BI','Excel','Linux','Bash','Spring Boot','Laravel','PHP'
    ]
    found = [s for s in skills_list if s.lower() in text.lower()]
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    name = lines[0] if lines else "Unknown Candidate"
    exp_matches = re.findall(r'(\d{4})\s*[-–]\s*(\d{4}|present|current)', text.lower())
    total_years = sum(
        max(0, (2024 if e in ('present','current') else int(e)) - int(s))
        for s, e in exp_matches
    )
    return {
        "name": name[:60],
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0) if phone_match else "",
        "location": "",
        "summary": text[:300],
        "skills": found[:18],
        "education": [],
        "experience": [],
        "projects": [],
        "certifications": [],
        "achievements": [],
        "total_years_experience": min(total_years, 30),
        "highest_education": "Bachelor's"
    }
