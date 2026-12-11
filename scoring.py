import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILLS = {
    "accounting": ("accounting", "bookkeeping", "accounts payable", "accounts receivable"),
    "agile": ("agile", "scrum", "kanban", "sprint planning"),
    "aws": ("aws", "amazon web services", "ec2", "s3", "lambda"),
    "azure": ("azure", "microsoft azure"),
    "c++": ("c++", "cpp"),
    "css": ("css", "css3", "tailwind", "bootstrap"),
    "cypress": ("cypress", "e2e testing"),
    "data analysis": ("data analysis", "data analytics", "exploratory data analysis"),
    "django": ("django",),
    "docker": ("docker", "containerization"),
    "excel": ("excel", "microsoft excel", "spreadsheets", "pivot tables"),
    "fastapi": ("fastapi",),
    "flask": ("flask",),
    "git": ("git", "github", "gitlab", "version control"),
    "go": ("golang", "go language"),
    "html": ("html", "html5"),
    "java": ("java", "java se", "java ee"),
    "javascript": ("javascript", "js"),
    "kubernetes": ("kubernetes", "k8s"),
    "machine learning": ("machine learning", "ml"),
    "mongodb": ("mongodb", "mongo db"),
    "mysql": ("mysql",),
    "node.js": ("node.js", "nodejs"),
    "numpy": ("numpy",),
    "pandas": ("pandas",),
    "postgresql": ("postgresql", "postgres"),
    "power bi": ("power bi", "powerbi"),
    "project management": ("project management", "project planning"),
    "python": ("python",),
    "pytorch": ("pytorch",),
    "react": ("react", "react.js", "reactjs"),
    "rest api": ("rest api", "restful api", "rest"),
    "sql": ("sql",),
    "tableau": ("tableau",),
    "tensorflow": ("tensorflow",),
    "terraform": ("terraform",),
    "typescript": ("typescript",),
    "ui/ux": ("ui/ux", "user experience", "user interface", "wireframes", "figma"),
    "communication": ("communication", "communication skills", "presentation"),
    "leadership": ("leadership", "team leadership", "people management"),
    "problem solving": ("problem solving", "troubleshooting", "analytical"),
}

STOP_WORDS = {
    "ability",
    "apis",
    "backend",
    "candidate",
    "company",
    "developer",
    "description",
    "experience",
    "job",
    "looking",
    "manage",
    "need",
    "role",
    "responsibilities",
    "required",
    "requirements",
    "rest",
    "skills",
    "team",
    "work",
    "with",
    "year",
    "years",
}

ROLE_PATTERNS = (
    ("software engineer", "Software Engineer"),
    ("data scientist", "Data Scientist"),
    ("data analyst", "Data Analyst"),
    ("machine learning engineer", "Machine Learning Engineer"),
    ("devops engineer", "DevOps Engineer"),
    ("cloud engineer", "Cloud Engineer"),
    ("project manager", "Project Manager"),
    ("product manager", "Product Manager"),
    ("frontend developer", "Frontend Developer"),
    ("full stack developer", "Full Stack Developer"),
    ("backend developer", "Backend Developer"),
    ("business analyst", "Business Analyst"),
    ("ux designer", "UX/UI Designer"),
)

ROLE_SKILLS = {
    "Software Engineer": {"python", "java", "javascript", "typescript", "git", "sql", "rest api", "problem solving"},
    "Data Analyst": {"data analysis", "sql", "excel", "tableau", "power bi", "python", "pandas"},
    "Data Scientist": {"python", "pandas", "numpy", "machine learning", "sql", "tensorflow", "pytorch"},
    "Machine Learning Engineer": {"python", "machine learning", "pandas", "numpy", "tensorflow", "pytorch", "docker"},
    "DevOps Engineer": {"aws", "azure", "docker", "kubernetes", "terraform", "git", "agile"},
    "Cloud Engineer": {"aws", "azure", "docker", "kubernetes", "terraform", "linux"},
    "Project Manager": {"project management", "agile", "leadership", "communication", "problem solving"},
    "Product Manager": {"project management", "agile", "communication", "leadership", "data analysis"},
    "Frontend Developer": {"html", "css", "javascript", "typescript", "react", "git", "ui/ux"},
    "Full Stack Developer": {"html", "css", "javascript", "typescript", "react", "node.js", "sql", "git", "rest api"},
    "Backend Developer": {"python", "java", "node.js", "sql", "rest api", "docker", "git"},
    "Business Analyst": {"data analysis", "excel", "sql", "tableau", "power bi", "communication", "project management"},
    "UX/UI Designer": {"ui/ux", "html", "css", "communication", "problem solving"},
}


def normalize_text(text: str) -> str:
    text = text.lower().replace("c#", "csharp").replace("c++", "cpp")
    text = re.sub(r"[^a-z0-9+#/.&\s-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_skills(text: str) -> set[str]:
    normalized = normalize_text(text)
    padded = f" {normalized} "
    found: set[str] = set()
    for skill, aliases in SKILLS.items():
        for alias in aliases:
            alias_normalized = normalize_text(alias)
            if re.search(rf"(?<![a-z0-9]){re.escape(alias_normalized)}(?![a-z0-9])", padded):
                found.add(skill)
                break
    return found


def extract_job_keywords(job_description: str, limit: int = 20) -> list[str]:
    normalized = normalize_text(job_description)
    words = re.findall(r"[a-z][a-z0-9+#/.&-]{2,}", normalized)
    candidates: list[str] = []
    seen: set[str] = set()

    for skill in sorted(extract_skills(normalized), key=str.lower):
        display = skill
        if display not in seen:
            seen.add(display)
            candidates.append(display)

    for word in words:
        word = re.sub(r"[^a-z0-9+#/-]", "", word.lower())
        if word not in STOP_WORDS and len(word) >= 3 and word not in seen:
            seen.add(word)
            candidates.append(word)
        if len(candidates) >= limit:
            break
    return candidates[:limit]


def tfidf_similarity(resume: str, job_description: str) -> float:
    if not resume.strip() or not job_description.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    matrix = vectorizer.fit_transform([normalize_text(resume), normalize_text(job_description)])
    return float(cosine_similarity(matrix[0], matrix[1])[0][0])


def infer_roles(job_description: str, resume_skills: set[str] | None = None) -> list[str]:
    normalized = normalize_text(job_description)
    role_matches = [label for pattern, label in ROLE_PATTERNS if pattern in normalized]
    if role_matches:
        return role_matches

    if resume_skills:
        ranked_roles = []
        for role, required_skills in ROLE_SKILLS.items():
            coverage = len(resume_skills & required_skills) / len(required_skills)
            if coverage > 0:
                ranked_roles.append((coverage, role))
        ranked_roles.sort(key=lambda item: (-item[0], item[1]))
        return [role for _, role in ranked_roles[:4]]
    return ["Role needs a job description"]


def build_role_improvements(
    role: str,
    resume_skills: set[str],
    missing_skills: set[str],
) -> list[str]:
    role_skills = ROLE_SKILLS.get(role, set())
    improvement_skills = sorted(role_skills - resume_skills)
    improvements = [
        f"Build or demonstrate {skill} for a stronger {role} profile."
        for skill in improvement_skills[:6]
    ]

    if missing_skills:
        improvements.extend(
            f"Add evidence of {skill} to match the role description."
            for skill in sorted(missing_skills)[:4]
        )

    if not improvements:
        improvements = [
            "Quantify recent achievements with measurable results.",
            "Tailor the summary to the role and add the exact experience title.",
        ]
    return improvements[:8]


def analyze_resume(resume: str, job_description: str = "") -> dict:
    resume_skills = extract_skills(resume)
    has_job_description = bool(job_description.strip())
    jd_skills = extract_skills(job_description) if has_job_description else set()

    if jd_skills:
        skill_matches = sorted(resume_skills & jd_skills)
        missing_skills = sorted(jd_skills - resume_skills)
        skill_coverage = len(skill_matches) / len(jd_skills)
    else:
        skill_matches = sorted(resume_skills)
        missing_skills = []
        skill_coverage = 0.0

    keywords = extract_job_keywords(job_description) if job_description.strip() else []
    normalized_resume = normalize_text(resume)
    matched_keywords = sorted(
        {keyword for keyword in keywords if re.search(rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])", normalized_resume)}
    )
    missing_keywords = [keyword for keyword in keywords if keyword not in matched_keywords]
    keyword_coverage = len(matched_keywords) / len(keywords) if keywords else 0.0

    similarity = tfidf_similarity(resume, job_description) if job_description.strip() else 0.0
    if has_job_description and jd_skills:
        score = round(skill_coverage * 65 + keyword_coverage * 20 + similarity * 15)
    elif has_job_description:
        score = round(keyword_coverage * 50 + similarity * 50)
        score = min(score, 85)
    else:
        score = round(min(75, 35 + len(resume_skills) * 3))

    strengths = skill_matches[:8]
    if not strengths:
        strengths = ["Clear resume text is available for local analysis"]

    weaknesses = missing_skills[:8]
    if not weaknesses:
        if has_job_description:
            weaknesses = ["No clear skill gaps detected from the extracted role skills"]
        else:
            weaknesses = ["Add a job description to identify role-specific gaps"]

    suitable_roles = infer_roles(job_description, resume_skills)
    role_for_improvement = suitable_roles[0]
    role_improvements = build_role_improvements(
        role_for_improvement,
        resume_skills,
        set(missing_skills),
    )
    suggestions = role_improvements

    similarity_label = "strong" if similarity >= 0.25 else "limited" if similarity >= 0.12 else "low"
    if has_job_description and jd_skills:
        summary = (
            f"Local ATS match: {len(skill_matches)} of {len(jd_skills)} required skills found, "
            f"{len(missing_skills)} missing, and {len(matched_keywords)} of {len(keywords)} "
            f"selected keywords matched. Overall text similarity is {similarity_label}. "
            f"Best-fit role: {role_for_improvement}."
        )
    elif has_job_description:
        summary = (
            f"No known skill list could be extracted from the job description, so this is a "
            f"keyword and text comparison rather than a skill coverage score. "
            f"{len(matched_keywords)} of {len(keywords)} selected keywords matched, with "
            f"{similarity_label} overall text similarity."
        )
    else:
        summary = (
            f"This is a profile review, not a job-specific ATS match: {len(resume_skills)} "
            f"skills were extracted. Add a job description for skill gaps and role-specific recommendations."
        )

    return {
        "ats_score": max(0, min(100, score)),
        "summary": summary,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "missing_keywords": missing_keywords[:10],
        "suggestions": suggestions,
        "suitable_roles": suitable_roles,
        "score_breakdown": {
            "skill_match": round(skill_coverage * 100),
            "keyword_match": round(keyword_coverage * 100),
            "text_similarity": round(similarity * 100),
        },
    }
