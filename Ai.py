import os
import json
from google import genai

GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"

def analyze_resume(resume_text, user_goal, job_desc=""):
    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY" or not GEMINI_API_KEY:
        text_lower = resume_text.lower()
        common_tech = ["python", "java", "sql", "html", "css", "javascript", "react", "flask", "git", "docker", "aws", "machine learning"]
        found = [t.upper() for t in common_tech if t in text_lower]
        if not found:
            found = ["Communication", "Problem Solving", "Project Management"]
        missing = [t.upper() for t in common_tech if t not in text_lower][:4]
        score = min(92, max(55, 50 + len(found) * 6))
        
        return {
            "score": score,
            "summary": f"Strong potential for {user_goal}. Adding quantifiable achievements and missing cloud tools will boost ATS ranking.",
            "skills": found,
            "missing_skills": missing,
            "resume_improvements": [
                "Add measurable metrics (e.g., 'Improved API response time by 35%') instead of generic descriptions.",
                f"Highlight hands-on projects directly relevant to {user_goal} at the top of your resume.",
                "Include live GitHub repository links and deployed project URLs."
            ],
            "roadmap": [
                f"Week 1-2: Build a production-grade {user_goal} project with authentication and cloud database.",
                "Week 3-4: Learn Docker containerization and deploy your project on cloud.",
                "Week 5-6: Solve role-specific technical problems and prepare system design case studies."
            ],
            "interview_questions": [
                f"Walk me through the most complex project you built relevant to {user_goal}.",
                "How do you handle database indexing, security, and error logging in production?",
                "Describe a time you debugged a critical performance bottleneck."
            ],
            "cover_letter": f"Dear Hiring Manager,\n\nI am writing to express my strong interest in the {user_goal} position. With hands-on experience in {', '.join(found[:3])}, I have built and deployed scalable applications focused on clean architecture and performance.\n\nI am excited about the opportunity to bring my technical skills to your team.\n\nBest regards,\nCandidate"
        }

    client = genai.Client(api_key=GEMINI_API_KEY)
    jd_section = f"\nTarget Job Description:\n{job_desc}" if job_desc else ""
    prompt = f"""
    You are an expert Technical Recruiter and ATS System. Evaluate this resume for the target role: {user_goal}.{jd_section}
    Return ONLY valid JSON with exact keys: "score" (integer 0-100), "summary", "skills", "missing_skills", "resume_improvements", "roadmap", "interview_questions", "cover_letter".
    Resume Text: {resume_text}
    """
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    content = response.text.strip()
    return json.loads(content[content.find("{"):content.rfind("}")+1])
