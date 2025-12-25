import os
import json
import logging
import random
import time
try:
    import google.generativeai as genai
except ImportError:
    genai = None

from .config import GEMINI_API_KEY

if GEMINI_API_KEY and genai:
    genai.configure(api_key=GEMINI_API_KEY)

PERSONA_TYPES = ["Mentor Material", "Needs Guidance", "Passive", "Learner", "Professional"]

def clean_json_response(text):
    """Attempt to extract JSON from markdown code blocks or raw text."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def enrich_member_data(member_data):
    """
    Enriches member data using LLM or Mock.
    Expects member_data dict with 'name', 'bio'.
    """
    bio = member_data.get('bio', '')
    if not bio or len(bio) < 5:
        return {
            "skills": [],
            "persona": "Passive",
            "confidence_score": 0.5
        }

    if not GEMINI_API_KEY or not genai:
        logging.info("No API Key found or library missing. Using Mock Enrichment.")
        return mock_enrich(bio)

    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        prompt = f"""
        Analyze the following user bio from a community of finance/trading enthusiasts.
        Bio: "{bio}"

        Extract the following in strictly valid JSON format:
        1. "skills": list of technical or domain skills (e.g. Python, Options, Technical Analysis).
        2. "persona": One of {PERSONA_TYPES}.
        3. "confidence_score": A float between 0.0 and 1.0 indicating how confident you are in this classification.

        Return ONLY the JSON.
        """
        response = model.generate_content(prompt)
        text = clean_json_response(response.text)
        return json.loads(text)
    except Exception as e:
        logging.error(f"Enrichment failed for {member_data.get('name')}: {e}")
        return {
            "skills": [],
            "persona": "Unknown",
            "confidence_score": 0.0
        }

def mock_enrich(bio):
    """Mock enrichment for testing/no-api scenarios."""
    bio_lower = bio.lower()
    skills = []
    if "python" in bio_lower: skills.append("Python")
    if "finance" in bio_lower: skills.append("Finance")
    if "trading" in bio_lower: skills.append("Trading")
    if "mentor" in bio_lower: skills.append("Mentoring")
    
    persona = "Passive"
    if "mentor" in bio_lower: persona = "Mentor Material"
    elif "learn" in bio_lower or "guide" in bio_lower: persona = "Needs Guidance"
    
    return {
        "skills": skills,
        "persona": persona,
        "confidence_score": round(random.uniform(0.7, 0.99), 2)
    }
