import json
import os
from datetime import datetime

TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "..", "template", "resume_template.json")
TEMPLATE_PATH = os.path.abspath(TEMPLATE_PATH)


def load_template():
    if not os.path.exists(TEMPLATE_PATH):
        raise FileNotFoundError("Resume template JSON not found.")

    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def safe_get(data, key, default=""):
    value = data.get(key)
    return value if value else default


def format_experience(experience_list):
    formatted = []

    for item in experience_list:
        formatted.append({
            "role": "",
            "organization": "",
            "duration": "",
            "description": item
        })

    return formatted


def format_education(education_list):
    formatted = []

    for e in education_list:
        formatted.append({
            "degree": e,
            "institute": "",
            "year": ""
        })

    return formatted


def format_resume(parsed_data: dict) -> dict:
    """
    Convert raw parsed resume data into your company standard format.
    """

    template = load_template()

    # Top header
    template["header"]["full_name"] = safe_get(parsed_data, "name")
    template["header"]["email"] = safe_get(parsed_data, "email")
    template["header"]["phone"] = safe_get(parsed_data, "mobile_number")

    # Summary
    template["summary"] = safe_get(parsed_data, "summary")

    # Skills
    template["skills"] = parsed_data.get("skills", [])

    # Experience
    template["experience"] = format_experience(
        parsed_data.get("experience", []))

    # Education
    template["education"] = format_education(parsed_data.get("education", []))

    # Additional Sections — Optional for later extension
    template["additional_sections"]["projects"] = parsed_data.get(
        "projects", [])
    template["additional_sections"]["certifications"] = parsed_data.get(
        "certifications", [])
    template["additional_sections"]["languages"] = parsed_data.get(
        "languages", [])

    # Add metadata
    template["generated_at"] = datetime.now().isoformat()

    return template
