import os
import re
import time
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from google import genai
from openai import OpenAI

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")

def compute_hybrid_metrics(resume_text, user_goal, job_desc=""):
    clean_resume = re.sub(r'\s+', ' ', resume_text.lower()).strip()
    target_corpus = f"{user_goal} {job_desc}".lower().strip()
    try:
        vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([clean_resume, target_corpus])
        cos_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    except Exception:
        cos_sim = 0.12

    metrics_found = len(re.findall(r'\b\d+%|\b\d+\+|\$\d+|₹\d+', clean_resume))
    impact_bonus = min(15, metrics_found * 3)
    role_tokens = [w for w in re.findall(r'\b[a-z0-9]{2,}\b', user_goal.lower()) if w not in {'and', 'the', 'for', 'engineer', 'manager'}]
    matched_tokens = sum(1 for t in role_tokens if t in clean_resume)
    token_ratio = (matched_tokens / len(role_tokens)) if role_tokens else 0.4

    raw_score = (cos_sim * 55) + (token_ratio * 30) + impact_bonus
    calibrated_score = int(min(96, max(18, round(raw_score + 15))))

    if calibrated_score >= 75:
        tier = "High Shortlist Probability"
    elif calibrated_score >= 50:
        tier = "Moderate Fit (Upskilling Needed)"
    else:
        tier = "Low Direct Match (Career Transition)"

    return {"math_score": calibrated_score, "cos_pct": round(cos_sim * 100, 1), "tier": tier}

def call_gemini_safe(prompt):
    client = genai.Client(api_key=GEMINI_API_KEY)
    last_err = None
    for attempt in range(3):
        try:
            res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            return res.text.strip()
        except Exception as e:
            last_err = e
            time.sleep(1.2)
    raise last_err

def analyze_resume(resume_text, user_goal, job_desc="", provider="gemini", target_company=""):
    algo = compute_hybrid_metrics(resume_text, user_goal, job_desc)
    jd_section = f"\nJob Description:\n{job_desc}" if job_desc else ""
    has_company = bool(target_company and target_company.strip())
    
    company_note = f"The user entered target company '{target_company.strip()}'. Check if '{target_company.strip()}' actually hires for '{user_goal}'; if not, explicitly state the mismatch in summary and recommend the top 3 REAL companies in the '{user_goal}' industry." if has_company else f"Predict the top 3 REAL industry-leading companies actively hiring for '{user_goal}'."

    prompt = f"""
    You are an uncompromising Domain Specialist & Technical Hiring Director strictly for the role: "{user_goal}".
    Mathematical Baseline: Score={algo['math_score']}/100, Semantic Similarity={algo['cos_pct']}%, Tier={algo['tier']}.
    {company_note}{jd_section}

    ABSOLUTE DOMAIN LOCK (DO NOT VIOLATE):
    1. Identify the EXACT engineering/business field of "{user_goal}" (e.g., if "{user_goal}" is "Aerospace Engineer", the field is Aerospace & Avionics Engineering; if "Electrical Engineer", Power & Electrical Systems; if "ESD and 7S", Electronics Manufacturing Quality).
    2. COMPLETELY IGNORE unrelated IT/Software skills in the resume (like Blinkit, Python web apps, Docker, OpenCV) unless "{user_goal}" is a software role! NEVER generate software/e-commerce projects for Aerospace, Electrical, Mechanical, or Core roles!
    3. "company_projects": Generate 3 authentic, hardcore domain projects strictly for "{user_goal}" (e.g., for Aerospace Engineer: CFD Aerodynamic Wing Simulation, Satellite Attitude Control System, Supersonic Nozzle Thermal Analysis using ANSYS/MATLAB/CAD).
    4. "missing_skills": List 6-8 real core tools, simulations, and standards strictly for "{user_goal}".

    Return ONLY valid JSON with exact keys:
    "detected_domain" (exact name of "{user_goal}" industry, NEVER write "Universal Domain"),
    "score" (integer within +/-5 of {algo['math_score']}),
    "predicted_companies" (list of 3 real companies in "{user_goal}" industry),
    "job_opportunities" (list of 3 objects with keys: "company", "role_title", "salary_range", "key_focus"),
    "summary" (2-sentence honest evaluation mentioning {algo['tier']} and {algo['cos_pct']}% match),
    "skills" (list of relevant/transferable skills only),
    "missing_skills" (list of core domain skills for "{user_goal}"),
    "company_projects" (list of 3 objects with keys: "title", "why_this_company", "tech_stack", "architecture_features", "resume_bullet"),
    "rewritten_bullets" (list of 3 improved bullets),
    "roadmap" (list of 3 6-week milestones for "{user_goal}"),
    "interview_questions" (list of 3 core technical questions strictly for "{user_goal}"),
    "cover_letter" (a 3-paragraph cover letter for "{user_goal}").

    Resume:
    {resume_text[:4500]}
    """

    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.1,
            messages=[
                {"role": "system", "content": "Strict domain-locked specialist. Never output IT/e-commerce projects for non-IT roles. Valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )
        content = res.choices[0].message.content.strip()
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        content = call_gemini_safe(prompt)
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    return {
        "detected_domain": f"Core {user_goal} Engineering",
        "score": algo["math_score"],
        "predicted_companies": ["ISRO", "HAL", "Airbus"],
        "job_opportunities": [],
        "summary": "Set GEMINI_API_KEY in Render Environment.",
        "skills": ["Analytical Math"],
        "missing_skills": ["MATLAB", "ANSYS", "CAD"],
        "company_projects": [],
        "rewritten_bullets": [],
        "roadmap": ["Week 1-6: Master core domain tools."],
        "interview_questions": [f"Explain core principles of {user_goal}."],
        "cover_letter": f"Dear Hiring Manager,\n\nI am applying for {user_goal}..."
    }

def chat_with_ai(resume_text, user_goal, user_message, provider="gemini"):
    system_prompt = f"You are a strict Domain Specialist for '{user_goal}'. Never suggest unrelated software tools. Resume:\n{resume_text[:3000]}"
    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_message}]
        )
        return res.choices[0].message.content.strip()
    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        return call_gemini_safe(f"{system_prompt}\n\nUser Question: {user_message}")
    return "Please set GEMINI_API_KEY in Render Environment."