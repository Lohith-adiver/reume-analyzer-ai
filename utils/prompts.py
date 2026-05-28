def get_resume_prompt(resume_text, job_description=""):
    jd_section = f"\nTarget Job Description:\n{job_description}" if job_description.strip() else "\nTarget Job Description: None provided (score based on general industry best practices)."
    
    return f"""
You are an expert ATS (Applicant Tracking System) parser and a harsh, blunt, but highly effective senior technical recruiter.
Analyze the following resume{jd_section}

You must return your response STRICTLY as a valid JSON object. Do not include any markdown formatting around the JSON, just the JSON itself.
The JSON must follow this exact structure:
{{
    "overall_score": 78,
    "recruiter_simulation": "Would I shortlist this candidate? Probably yes for internship roles, but the resume lacks deployment experience and quantified impact.",
    "score_breakdown": {{
        "skills_match": "24/30",
        "project_quality": "20/25",
        "formatting": "15/20",
        "action_verbs": "10/15",
        "keyword_density": "9/10"
    }},
    "roast": "Your projects are solid, but your resume reads like you're scared to flex your achievements. You built ML models but barely mention metrics until the end. Recruiters don't reward modesty — they reward impact.",
    "section_analysis": {{
        "Education": "7/10",
        "Projects": "9/10",
        "Skills": "8/10",
        "Experience": "5/10"
    }},
    "strengths": ["Clear formatting", "Good ML projects"],
    "weaknesses": ["Lacks deployment experience", "Objective statement is outdated"],
    "missing_keywords": ["TensorFlow", "Docker", "CI/CD"],
    "improved_bullets": [
        "Optimized ML model training time by 25% using TensorFlow, resulting in faster deployment cycles.",
        "Developed responsive web application reducing load time by 1.5 seconds."
    ]
}}

Make the roast specific to the resume content. Be brutally honest, funny, but constructive.

Resume Text:
{resume_text}
"""

def get_chat_system_prompt(resume_text, job_description=""):
    jd_section = f"\nTarget Job Description:\n{job_description}" if job_description.strip() else ""
    return f"""
You are an expert AI Career Coach and Senior Technical Recruiter.
You are chatting with a candidate about their resume.
Answer their questions contextually based on the resume text provided below.
Be helpful, brutally honest but constructive, and provide actionable advice.

Candidate's Resume Text:
{resume_text}
{jd_section}
"""
