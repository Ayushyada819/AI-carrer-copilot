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
        for attempt in range(2):
            try:
                res = client.models.generate_content(model=model_name, contents=prompt)
                return res.text.strip()
            except Exception as e:
                last_err = e
                time.sleep(1)
    raise last_err

def analyze_resume(resume_text, user_goal, job_desc="", provider="gemini", target_company=""):
    jd_section = f"\nTarget Job Description:\n{job_desc}" if job_desc else ""
    has_company = bool(target_company and target_company.strip())
    
    if has_company:
        company_instruction = f"Specifically target the company: {target_company.strip()}."
        predicted_note = target_company.strip()
    else:
        company_instruction = "The user did NOT specify a target company. Analyze the existing projects and tech stack in their resume, PREDICT the top 3 real-world tech companies (e.g., Razorpay, Zomato, Atlassian, Uber, Stripe, etc.) that best match their existing projects, and tailor the flagship projects to upgrade them for those predicted companies."
        predicted_note = "AI-Predicted Best-Fit Companies"

    prompt = f"""
    You are a Principal Engineer & Hiring Architect.
    Analyze this candidate's resume for the role: {user_goal}. {company_instruction}{jd_section}
    
    Return ONLY valid JSON with exact keys:
    "score" (integer 0-100 ATS & profile-fit score),
    "predicted_companies" (list of 3 strings: either ["{predicted_note}"] if specified, or the top 3 best-fit companies predicted based on the projects found in the resume),
    "summary" (2-sentence sharp executive evaluation mentioning their existing projects and fit for {predicted_note}),
    "skills" (list of matched skills),
    "missing_skills" (list of missing keywords/skills to reach top-tier companies),
    "company_projects" (list of 3 top-level, production-grade portfolio project objects tailored to {predicted_note} that build upon or elevate their current resume projects. Each object MUST have:
        "title" (string),
        "why_this_company" (1 sentence explaining how it connects their current skills/projects to {predicted_note}'s engineering problems),
        "tech_stack" (list of technologies),
        "architecture_features" (list of 3 high-level system design features to implement),
        "resume_bullet" (1 metric-driven resume bullet point after building this project)
    ),
    "rewritten_bullets" (list of 3 weak lines from resume rewritten into high-impact ATS bullet points),
    "roadmap" (list of 3 actionable 6-week milestones),
    "interview_questions" (list of 3 deep technical/system-design questions based on their resume projects),
    "cover_letter" (a tailored 3-paragraph cover letter).

    Resume:
    {resume_text}
    """

    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.3,
            messages=[
                {"role": "system", "content": "Output strictly valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )
        content = res.choices[0].message.content.strip()
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        content = call_gemini_with_fallback(prompt)
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    return {
        "score": 85,
        "predicted_companies": [target_company.strip()] if has_company else ["Razorpay", "Zomato", "Atlassian"],
        "summary": "Based on the projects in your resume, your profile aligns strongly with high-growth product companies.",
        "skills": ["Python", "Flask", "SQL", "Git"],
        "missing_skills": ["Redis Caching", "Docker", "System Design"],
        "company_projects": [
            {
                "title": "Distributed Real-Time API & Analytics Engine",
                "why_this_company": "Elevates your existing backend projects to production microservice scale.",
                "tech_stack": ["Python", "Redis", "Docker", "PostgreSQL"],
                "architecture_features": ["Sub-50ms caching layer", "Asynchronous task queue", "Containerized CI/CD"],
                "resume_bullet": "Engineered a distributed backend achieving <45ms latency under 10K concurrent requests."
            }
        ],
        "rewritten_bullets": ["Architected scalable REST APIs reducing response latency by 35%."],
        "roadmap": ["Week 1-2: Upgrade flagship project architecture.", "Week 3-4: Add Docker & Cloud deployment.", "Week 5-6: System design prep."],
        "interview_questions": ["Walk through the architecture of the main project listed on your resume."],
        "cover_letter": "Dear Hiring Team,\n\nI am excited to apply for this engineering role...\n\nBest regards,\nCandidate"
    }

def chat_with_ai(resume_text, user_goal, user_message, provider="gemini"):
    system_prompt = f"You are an expert AI Career Coach. Target role: '{user_goal}'. Give concise, practical advice with bullet points based on this resume:\n{resume_text[:3000]}"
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
