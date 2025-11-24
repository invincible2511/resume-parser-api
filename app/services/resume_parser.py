import re
import spacy
from nltk.corpus import stopwords

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

STOPWORDS = set(stopwords.words("english"))

# Example skill database
SKILL_DB = {
    "python", "java", "fastapi", "mongodb", "spring", "docker",
    "kafka", "celery", "aws", "azure", "react", "angular", "sql",
    "machine learning", "nlp", "javascript", "typescript"
}

# Regex patterns for email and phone
EMAIL_PATTERN = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
PHONE_PATTERN = r"(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{6,10}"


def extract_clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_email(text: str):
    matches = re.findall(EMAIL_PATTERN, text)
    return matches[0] if matches else None


def extract_phone(text: str):
    matches = re.findall(PHONE_PATTERN, text)
    return matches[0] if matches else None


def extract_skills(text: str):
    text_lower = text.lower()
    found = set()
    for skill in SKILL_DB:
        if skill in text_lower:
            found.add(skill.capitalize())
    doc = nlp(text)
    for token in doc:
        if token.text.lower() in SKILL_DB:
            found.add(token.text.capitalize())
    return sorted(list(found))


def extract_experience(text: str):
    patterns = [
        r"(\d+)\+?\s+years?",
        r"experience\s*[:\-]?\s*(.*?)(?=\n|$)",
        r"worked\s+as\s+(.*?)(?=\n|$)"
    ]
    experience_texts = []
    for pat in patterns:
        matches = re.findall(pat, text, re.IGNORECASE)
        experience_texts.extend(matches)
    cleaned = [extract_clean_text(e) for e in experience_texts if len(e) > 3]
    return cleaned


def extract_education(text: str):
    # Simple regex for degrees/universities
    patterns = [
        r"(Bachelor|Master|B\.Sc|M\.Sc|B\.Tech|M\.Tech|MBA|Ph\.D)[^,\n]*",
        r"(University|College|Institute)[^,\n]*"
    ]
    edu_texts = []
    for pat in patterns:
        matches = re.findall(pat, text, re.IGNORECASE)
        edu_texts.extend(matches)
    cleaned = [extract_clean_text(e) for e in edu_texts if len(e) > 2]
    return list(set(cleaned))


def parse_resume(text: str) -> dict:
    if not text:
        return {}

    clean_text = extract_clean_text(text)

    result = {
        "name": None,  # Optional: use NLP named entity recognition for PERSON
        "email": extract_email(clean_text),
        "mobile_number": extract_phone(clean_text),
        "skills": extract_skills(clean_text),
        "experience": extract_experience(clean_text),
        "education": extract_education(clean_text),
        "summary": clean_text[:500],
        "raw_text": clean_text
    }
    return result