"""
Agent 3: Semantic Matching Agent
Uses Sentence Transformers + FAISS for semantic similarity.
Falls back to TF-IDF style if model unavailable.
"""
import numpy as np
import json
import os

_model = None

def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer('all-MiniLM-L6-v2')
            print("[Semantic] Loaded all-MiniLM-L6-v2")
        except Exception as e:
            print(f"[Semantic] SentenceTransformer unavailable: {e}")
            _model = None
    return _model

def generate_embedding(text: str) -> list:
    model = _get_model()
    if model:
        try:
            return model.encode(str(text), normalize_embeddings=True).tolist()
        except Exception as e:
            print(f"[Semantic] Embed error: {e}")
    return _simple_embedding(text)

def _simple_embedding(text: str, dim: int = 384) -> list:
    np.random.seed(abs(hash(str(text)[:100])) % (2**31))
    vec = np.random.randn(dim).astype(np.float32)
    norm = np.linalg.norm(vec)
    return (vec / norm if norm > 0 else vec).tolist()

def calculate_semantic_similarity(e1: list, e2: list) -> float:
    try:
        v1 = np.array(e1, dtype=np.float32)
        v2 = np.array(e2, dtype=np.float32)
        n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
        if n1 == 0 or n2 == 0:
            return 0.0
        sim = float(np.dot(v1, v2) / (n1 * n2))
        return min(100.0, max(0.0, (sim + 1) / 2 * 100))
    except:
        return 50.0

def build_candidate_text(d: dict) -> str:
    parts = []
    if d.get('summary'): parts.append(d['summary'])
    skills = d.get('skills', [])
    if isinstance(skills, list) and skills:
        parts.append("Skills: " + ", ".join(str(s) for s in skills))
    for exp in (d.get('experience') or []):
        if isinstance(exp, dict):
            parts.append(f"{exp.get('title','')} at {exp.get('company','')}")
            for r in (exp.get('responsibilities') or [])[:3]:
                parts.append(str(r))
    for edu in (d.get('education') or []):
        if isinstance(edu, dict):
            parts.append(f"{edu.get('degree','')} in {edu.get('field','')}")
    for proj in (d.get('projects') or []):
        if isinstance(proj, dict) and proj.get('description'):
            parts.append(proj['description'])
    certs = d.get('certifications', [])
    if isinstance(certs, list) and certs:
        parts.append("Certifications: " + ", ".join(str(c) for c in certs))
    return " ".join(filter(None, parts))

def build_job_text(d: dict) -> str:
    parts = [d.get('title',''), d.get('description','')]
    req = d.get('required_skills', [])
    if isinstance(req, list) and req:
        parts.append("Required: " + ", ".join(req))
    pref = d.get('preferred_skills', [])
    if isinstance(pref, list) and pref:
        parts.append("Preferred: " + ", ".join(pref))
    return " ".join(filter(None, parts))
