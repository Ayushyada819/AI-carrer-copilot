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
    company_name = target_company.strip() if target_company and target_company.strip() else "Top Tech Product Companies (FAANG/Unicorns)"
    
    prompt = f"""
    You are a Principal Engineer & Hiring Architect at {company_name}.
    Analyze this candidate's resume for the role: {user_goal} specifically tailored for {company_name}.{jd_section}
    
    Return ONLY valid JSON with exact keys:
    "score" (integer 0-100 ATS & company-fit score),
    "summary" (2-sentence sharp executive evaluation tailored to {company_name}),
    "skills" (list of matched skills),
    "missing_skills" (list of missing keywords/skills required at {company_name}),
    "company_projects" (list of 3 top-level, production-grade portfolio project objects tailored specifically to {company_name}'s real-world engineering challenges and tech stack. Each object MUST have:
        "title" (string),
        "why_this_company" (1 sentence explaining how it mirrors {company_name}'s real engineering problems),
        "tech_stack" (list of technologies {company_name} uses),
        "architecture_features" (list of 3 high-level system design features to implement),
        "resume_bullet" (1 metric-driven resume bullet point after building this project)
    ),
    "rewritten_bullets" (list of 3 weak lines from resume rewritten into high-impact ATS bullet points),
    "roadmap" (list of 3 actionable 6-week milestones to crack {company_name}),
    "interview_questions" (list of 3 deep technical/system-design questions asked at {company_name}),
    "cover_letter" (a tailored 3-paragraph cover letter addressed to {company_name}).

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
        "score": 84,
        "summary": f"Strong foundation for {user_goal} at {company_name}. Building high-scale domain projects will dramatically boost your shortlist chances.",
        "skills": ["Python", "Flask", "SQL", "Git"],
        "missing_skills": ["Redis Caching", "Kafka / Event Streaming", "Docker & Kubernetes", "System Design"],
        "company_projects": [
            {
                "title": f"High-Throughput Real-Time Engine for {company_name}",
                "why_this_company": f"Directly solves low-latency distributed state management challenges faced by {company_name} at scale.",
                "tech_stack": ["Python/FastAPI", "Redis", "Apache Kafka", "Docker", "PostgreSQL"],
                "architecture_features": [
                    "Implemented distributed rate-limiting and sub-50ms caching layer using Redis.",
                    "Built asynchronous event-driven pipeline handling 10,000+ concurrent requests.",
                    "Containerized microservices with automated CI/CD and health-check monitoring."
                ],
                "resume_bullet": f"Engineered a distributed event-driven backend inspired by {company_name}'s scale, achieving <45ms p99 latency under 10K concurrent requests."
            }
        ],
        "rewritten_bullets": ["Architected scalable REST APIs reducing response latency by 35%."],
        "roadmap": [f"Week 1-2: Build the flagship {company_name} domain project.", "Week 3-4: Master system design & caching.", "Week 5-6: Practice company-specific DSA & architecture interviews."],
        "interview_questions": [f"How would you design a fault-tolerant core service for {company_name}?"],
        "cover_letter": f"Dear {company_name} Hiring Team,\n\nI am excited to apply for the {user_goal} role...\n\nBest regards,\nCandidate"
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
