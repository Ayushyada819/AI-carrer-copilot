import os
import time
import json
from google import genai
from openai import OpenAI

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")

def call_gemini_safe(prompt):
    client = genai.Client(api_key=GEMINI_API_KEY)
    last_err = None
    for attempt in range(3):
        try:
            res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            return res.text.strip()
        except Exception as e:
            last_err = e
            time.sleep(1.5)
    raise last_err

def analyze_resume(resume_text, user_goal, job_desc="", provider="gemini", target_company=""):
    jd_section = f"\nJob Description:\n{job_desc}" if job_desc else ""
    has_company = bool(target_company and target_company.strip())
    
    company_rule = (
        f"Evaluate fit for '{target_company.strip()}' in the role of '{user_goal}', and suggest 2 other top companies hiring for '{user_goal}'."
        if has_company else
        f"Predict the top 3 real-world companies actively hiring for '{user_goal}' in its core industry."
    )

    prompt = f"""
    You are a strict Domain Specialist & Hiring Manager for the target role: "{user_goal}".
    {company_rule}{jd_section}

    STRICT DOMAIN RULES:
    1. Identify the TRUE core industry of "{user_goal}" first (e.g., Core Electrical Engineering, Electronics Manufacturing/ESD/7S, Finance, Healthcare, or Software).
    2. Do NOT suggest software/IT tools (like Docker, Kafka, Python) unless "{user_goal}" is actually a software/IT role.
    3. List ONLY relevant/transferable skills in "skills", and list real core industry skills/standards in "missing_skills" and "company_projects".

    Return ONLY valid JSON with exact keys:
    "detected_domain" (string),
    "score" (integer 0-100 realistic match score),
    "predicted_companies" (list of 3 company strings),
    "job_opportunities" (list of 3 objects with keys: "company", "role_title", "salary_range", "key_focus"),
    "summary" (2-sentence honest evaluation),
    "skills" (list of strings),
    "missing_skills" (list of strings),
    "company_projects" (list of 3 objects with keys: "title", "why_this_company", "tech_stack", "architecture_features", "resume_bullet"),
    "rewritten_bullets" (list of 3 improved resume bullet points),
    "roadmap" (list of 3 actionable 6-week milestones),
    "interview_questions" (list of 3 domain-specific interview questions),
    "cover_letter" (a 3-paragraph cover letter).

    Resume:
    {resume_text[:4500]}
    """

    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            messages=[
                {"role": "system", "content": "Strict domain-locked recruiter. Output valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )
        content = res.choices[0].message.content.strip()
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        content = call_gemini_safe(prompt)
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    return {
        "detected_domain": f"Core {user_goal}",
        "score": 50,
        "predicted_companies": ["Industry Leader 1", "Industry Leader 2", "Industry Leader 3"],
        "job_opportunities": [],
        "summary": "Set GEMINI_API_KEY in Render Environment for real-time AI analysis.",
        "skills": ["Analytical Skills"],
        "missing_skills": ["Domain Standards"],
        "company_projects": [],
        "rewritten_bullets": [],
        "roadmap": ["Week 1-6: Master core domain tools."],
        "interview_questions": [f"Explain core concepts of {user_goal}."],
        "cover_letter": f"Dear Hiring Manager,\n\nI am applying for the {user_goal} role..."
    }

def chat_with_ai(resume_text, user_goal, user_message, provider="gemini"):
    system_prompt = f"You are a strict Domain Specialist Career Coach for '{user_goal}'. Stay strictly within the '{user_goal}' industry. Resume:\n{resume_text[:3000]}"
    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_message}]
        )
        return res.choices[0].message.content.strip()
    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        return call_gemini_safe(f"{system_prompt}\n\nUser Question: {user_message}")
    return "Please set GEMINI_API_KEY in Render Environment Variables to use Live Chat."
