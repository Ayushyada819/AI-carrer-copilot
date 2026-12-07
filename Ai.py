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
    """Stage 1: Fast Mathematical Prediction using TF-IDF Cosine Similarity & Domain Matrix"""
    clean_resume = re.sub(r'\s+', ' ', resume_text.lower()).strip()
    target_corpus = f"{user_goal} {job_desc}".lower().strip()
    
    # 1. TF-IDF Cosine Similarity Score
    try:
        vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([clean_resume, target_corpus])
        cos_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    except Exception:
        cos_sim = 0.15

    # 2. Quantifiable Impact & Structure Density Score
    metrics_found = len(re.findall(r'\b\d+%|\b\d+\+|\$\d+|₹\d+|\b\d+\s*(years|yrs|projects|users|records)\b', clean_resume))
    impact_bonus = min(18, metrics_found * 3)

    # 3. Direct Role Token Overlap
    role_tokens = [w for w in re.findall(r'\b[a-z0-9]{2,}\b', user_goal.lower()) if w not in {'and', 'the', 'for', 'engineer', 'manager', 'executive'}]
    matched_tokens = sum(1 for t in role_tokens if t in clean_resume)
    token_ratio = (matched_tokens / len(role_tokens)) if role_tokens else 0.5

    # Weighted Hybrid Base Score (0-100)
    raw_score = (cos_sim * 55) + (token_ratio * 30) + impact_bonus
    calibrated_score = int(min(96, max(22, round(raw_score + 18))))

    if calibrated_score >= 75:
        tier = "High Shortlist Probability (Strong Domain Fit)"
    elif calibrated_score >= 50:
        tier = "Moderate Fit (Skill-Gap Optimization Needed)"
    else:
        tier = "Career Transition / Low Direct Match (Core Upskilling Required)"

    return {
        "math_score": calibrated_score,
        "cosine_similarity_pct": round(cos_sim * 100, 1),
        "impact_metrics_count": metrics_found,
        "selection_tier": tier
    }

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
    # Step 1: Run Instant Mathematical Prediction Algorithm
    algo_metrics = compute_hybrid_metrics(resume_text, user_goal, job_desc)
    
    jd_section = f"\nJob Description:\n{job_desc}" if job_desc else ""
    has_company = bool(target_company and target_company.strip())
    
    company_rule = (
        f"Evaluate fit for '{target_company.strip()}' in the role of '{user_goal}', and predict 2 other top companies hiring for '{user_goal}'."
        if has_company else
        f"Predict the top 3 real-world companies actively hiring for '{user_goal}' in its core industry."
    )

    prompt = f"""
    You are a Principal AI Prediction Architect & Domain Hiring Specialist for "{user_goal}".
    Our local TF-IDF Cosine Similarity & Feature Matrix algorithm computed:
    - Calibrated Baseline Score: {algo_metrics['math_score']}/100
    - Semantic Similarity: {algo_metrics['cosine_similarity_pct']}%
    - Quantified Resume Metrics Found: {algo_metrics['impact_metrics_count']}
    - Selection Tier: {algo_metrics['selection_tier']}

    {company_rule}{jd_section}

    STRICT DOMAIN-LOCK RULES:
    1. Lock 100% onto the true core industry of "{user_goal}" (e.g., Electrical Engineering, ESD/7S Manufacturing, Finance, Healthcare, Operations, or IT).
    2. NEVER suggest software/IT tools (Docker, Kafka, Python) unless "{user_goal}" is genuinely a software/IT role.
    3. Keep "score" within +/- 5 points of the algorithmic baseline ({algo_metrics['math_score']}) so mathematical accuracy is preserved.

    Return ONLY valid JSON with exact keys:
    "detected_domain" (string),
    "score" (integer 0-100),
    "predicted_companies" (list of 3 company strings),
    "job_opportunities" (list of 3 objects with keys: "company", "role_title", "salary_range", "key_focus"),
    "summary" (2-sentence sharp evaluation mentioning the Selection Tier "{algo_metrics['selection_tier']}" and Semantic Match "{algo_metrics['cosine_similarity_pct']}%"),
    "skills" (list of matched/transferable skills),
    "missing_skills" (list of 6-8 core domain skills/standards missing for "{user_goal}"),
    "company_projects" (list of 3 flagship domain projects with keys: "title", "why_this_company", "tech_stack", "architecture_features", "resume_bullet"),
    "rewritten_bullets" (list of 3 improved metric-driven resume bullet points),
    "roadmap" (list of 3 actionable 6-week milestones),
    "interview_questions" (list of 3 core domain interview questions),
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
                {"role": "system", "content": "Hybrid ML+LLM Career Predictor. Output valid JSON only."},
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
        "score": algo_metrics["math_score"],
        "predicted_companies": ["Industry Leader 1", "Industry Leader 2", "Industry Leader 3"],
        "job_opportunities": [],
        "summary": f"Algorithmic Prediction: {algo_metrics['selection_tier']} (Semantic Similarity: {algo_metrics['cosine_similarity_pct']}%). Add GEMINI_API_KEY for full AI insights.",
        "skills": ["Analytical Skills"],
        "missing_skills": ["Core Domain Standards"],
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
