import os
import json
from google import genai
from openai import OpenAI

# अपनी API Keys यहाँ डालें या Render के Environment Variables में सेट करें
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")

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
        client = genai.Client(api_key=GEMINI_API_KEY)
        res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        content = res.text.strip()
        return json.loads(content[content.find("{"):content.rfind("}")+1])

    # Fallback Smart Mode (जब तक API Key सेट न हो)
    return {
        "score": 82,
        "summary": f"⚠️ Demo Mode Active: Add your free GEMINI_API_KEY to unlock real-time deep AI analysis for {user_goal}.",
        "skills": ["Python", "Flask", "SQL", "Git", "REST APIs"],
        "missing_skills": ["Docker", "CI/CD", "Cloud Deployment", "System Design"],
        "rewritten_bullets": [
            "Before: Worked on backend APIs -> After: Engineered scalable REST APIs in Flask, reducing average response latency by 35%.",
            "Before: Used SQL database -> After: Architected normalized cloud SQL schemas handling 10K+ records with indexed queries."
        ],
        "roadmap": [
            f"Week 1-2: Master core production architecture for {user_goal}.",
            "Week 3-4: Containerize apps with Docker and set up automated CI/CD.",
            "Week 5-6: Practice system design and role-specific mock interviews."
        ],
        "interview_questions": [
            f"How would you design a fault-tolerant backend architecture as a {user_goal}?",
            "Explain how you optimize slow database queries under heavy concurrent load.",
            "How do you secure user authentication and API endpoints in production?"
        ],
        "cover_letter": f"Dear Hiring Manager,\n\nI am excited to apply for the {user_goal} role. With strong hands-on experience in full-stack development and cloud databases, I thrive on building scalable, high-performance software.\n\nI look forward to discussing how I can contribute to your engineering team.\n\nBest regards,\nCandidate"
    }

def chat_with_ai(resume_text, user_goal, user_message, provider="gemini"):
    system_prompt = f"You are an expert AI Career Coach (like ChatGPT/Gemini). The user is targeting the role '{user_goal}'. Answer concisely, practically, and use bullet points where helpful based on their resume:\n{resume_text[:3000]}"
    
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
        client = genai.Client(api_key=GEMINI_API_KEY)
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"{system_prompt}\n\nUser Question: {user_message}"
        )
        return res.text.strip()

    return "🔑 Real-Time AI Chat is ready! Please add your free GEMINI_API_KEY in Render Environment Variables to chat live with Gemini 3.5."
