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

def analyze_resume(resume_text, user_goal, job_desc="", provider="gemini"):
    jd_section = f"\nTarget Job Description:\n{job_desc}" if job_desc else ""
    prompt = f"""
    You are an elite Technical Recruiter & AI Career Architect. Analyze this resume for the role: {user_goal}.{jd_section}
    Return ONLY valid JSON with exact keys:
    "score" (integer 0-100),
    "summary" (2-sentence sharp executive evaluation),
    "skills" (list of matched skills),
    "missing_skills" (list of missing keywords/skills),
    "rewritten_bullets" (list of 3 weak lines from resume rewritten into high-impact, metric-driven ATS bullet points),
    "roadmap" (list of 3 actionable 6-week milestones),
    "interview_questions" (list of 3 deep technical interview questions),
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
        "score": 82,
        "summary": f"Demo Mode: Add GEMINI_API_KEY in Render Environment for real-time AI evaluation for {user_goal}.",
        "skills": ["Python", "Flask", "SQL", "Git"],
        "missing_skills": ["Docker", "CI/CD", "Cloud Architecture"],
        "rewritten_bullets": ["Built scalable backend services reducing response latency by 35%."],
        "roadmap": [f"Week 1-2: Build production project for {user_goal}.", "Week 3-4: Learn Docker & Cloud.", "Week 5-6: Mock interviews."],
        "interview_questions": [f"How would you design a scalable system as a {user_goal}?"],
        "cover_letter": f"Dear Hiring Manager,\n\nI am excited to apply for the {user_goal} role.\n\nBest regards,\nCandidate"
    }

def chat_with_ai(resume_text, user_goal, user_message, provider="gemini"):
    system_prompt = f"You are an expert AI Career Coach. Target role: '{user_goal}'. Give concise, practical advice with bullet points based on this resume:\n{resume_text[:3000]}"
    
    if provider == "openai" and OPENAI_API_KEY and OPENAI_API_KEY != "YOUR_OPENAI_API_KEY":
        client = OpenAI(api_key=OPENAI_API_KEY)
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )
        return res.choices[0].message.content.strip()

    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
        return call_gemini_with_fallback(f"{system_prompt}\n\nUser Question: {user_message}")

    return "Please set GEMINI_API_KEY in Render Environment Variables to use Live Chat."
