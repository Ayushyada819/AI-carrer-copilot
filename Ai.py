import os
import time
import json
from google import genai
from openai import OpenAI

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")

GEMINI_MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"]

def call_gemini_with_fallback(prompt):
    client = genai.Client(api_key=GEMINI_API_KEY)
    last_err = None
    for model_name in GEMINI_MODELS:
        try:
            res = client.models.generate_content(model=model_name, contents=prompt)
            return res.text.strip()
        except Exception as e:
            last_err = e
            time.sleep(0.5)
    raise last_err

def analyze_resume(resume_text, user_goal, job_desc="", provider="gemini", target_company=""):
    jd_section = f"\nJob Description:\n{job_desc}" if job_desc else ""
    has_company = bool(target_company and target_company.strip())
    
    company_rule = (
        f"Evaluate fit for '{target_company.strip()}' in the role of '{user_goal}', and also suggest 2 top companies known for hiring '{user_goal}'."
        if has_company else
        f"Predict the top 3 real-world companies actively hiring for '{user_goal}' in its core industry."
    )

    prompt = f"""
    You are a strict Domain Specialist & Hiring Manager for the target role: "{user_goal}".
    {company_rule}{jd_section}

    CRITICAL DOMAIN-LOCK RULES (MUST FOLLOW):
    1. Determine the TRUE core industry of "{user_goal}" FIRST (e.g., if "{user_goal}" is "Electrical Engineer", the domain is Core Electrical & Power Engineering; if "ESD and 7S", it is Electronics Manufacturing & Quality Control; if "Accountant", it is Finance).
    2. IGNORE unrelated skills in the resume! If the candidate's resume is from Software/IT (e.g., Python, SQL, Docker) but they applied for "Electrical Engineer", do NOT list Python/SQL/Docker as matched electrical skills and do NOT recommend Docker/Kafka/Microservices in missing skills or projects!
    3. "skills": List ONLY skills from the resume that are genuinely relevant or transferable to "{user_goal}" (if none match directly, list ["Analytical Problem Solving", "Technical Documentation"]).
    4. "missing_skills": List 6 to 8 REAL, core industry-standard skills, hardware/software tools, and standards strictly required for "{user_goal}" (e.g., for Electrical Engineer: AutoCAD Electrical, PLC & SCADA, PCB Design, Power Distribution, MATLAB/Simulink, IEC/NEC Standards, Circuit Testing).
    5. "company_projects": Suggest 3 real-world core engineering/domain projects strictly for "{user_goal}" (NO software web apps unless "{user_goal}" is a software role).

    Return ONLY valid JSON with exact keys:
    "detected_domain" (exact industry name of "{user_goal}"),
    "score" (integer 0-100 honest match score—give a low score like 25-45 if the resume is from a completely different field than "{user_goal}"),
    "predicted_companies" (list of 3 company strings),
    "job_opportunities" (list of 3 objects with keys: "company", "role_title", "salary_range", "key_focus"),
    "summary" (2-sentence honest evaluation explaining how well the resume matches "{user_goal}" and what domain transition is needed),
    "skills" (list of strings),
    "missing_skills" (list of strings),
    "company_projects" (list of 3 objects with keys: "title", "why_this_company", "tech_stack", "architecture_features", "resume_bullet"),
    "rewritten_bullets" (list of 3 resume bullet points reframed toward "{user_goal}"),
    "roadmap" (list of 3 actionable 6-week milestones to become job-ready for "{user_goal}"),
    "interview_questions" (list of 3 core technical interview questions strictly for "{user_goal}"),
    "cover_letter" (a 3-paragraph cover letter for "{user_goal}").

    Candidate Resume:
    {resume_text[:4500]}
    """

    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            messages=[
                {"role": "system", "content": "Strict domain-locked recruiter. Never mix IT tools into non-IT core roles. Output valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )
        content = res.choices[0].message.content.strip()
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        content = call_gemini_with_fallback(prompt)
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    return {
        "detected_domain": f"Core {user_goal}",
        "score": 40,
        "predicted_companies": ["Siemens", "ABB", "Schneider Electric"],
        "job_opportunities": [],
        "summary": "Set GEMINI_API_KEY in Render Environment for real-time domain-locked analysis.",
        "skills": ["Problem Solving"],
        "missing_skills": ["Core Domain Tools", "Industry Standards"],
        "company_projects": [],
        "rewritten_bullets": [],
        "roadmap": ["Week 1-6: Master core domain fundamentals."],
        "interview_questions": [f"Explain core concepts of {user_goal}."],
        "cover_letter": f"Dear Hiring Manager,\n\nI am applying for the {user_goal} position..."
    }

def chat_with_ai(resume_text, user_goal, user_message, provider="gemini"):
    system_prompt = f"You are a strict Domain Specialist Career Coach for '{user_goal}'. Answer strictly within the '{user_goal}' industry (do not suggest software tools unless '{user_goal}' is a software role). Resume context:\n{resume_text[:3000]}"
    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_message}]
        )
        return res.choices[0].message.content.strip()
    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        return call_gemini_with_fallback(f"{system_prompt}\n\nUser Question: {user_message}")
    return "Please set GEMINI_API_KEY in Render Environment Variables to use Live Chat."
