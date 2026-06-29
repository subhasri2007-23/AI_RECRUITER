"""
Centralized Gemini AI client used by all agents.
All AI calls in this project use only Google Gemini.
"""
import os
import google.generativeai as genai

GEMINI_API_KEY = "AIzaSyBINeGnj1tS8hn3xoUQzcXWarASuPGBmuE"

_model = None

def get_gemini_model():
    global _model
    if _model is None:
        api_key = os.getenv("GEMINI_API_KEY", GEMINI_API_KEY)
        genai.configure(api_key=api_key)
        _model = genai.GenerativeModel("gemini-1.5-flash")
    return _model

def gemini_generate(prompt: str, temperature: float = 0.1) -> str:
    """Call Gemini and return text. Raises on failure."""
    model = get_gemini_model()
    generation_config = genai.types.GenerationConfig(temperature=temperature)
    response = model.generate_content(prompt, generation_config=generation_config)
    return response.text.strip()
