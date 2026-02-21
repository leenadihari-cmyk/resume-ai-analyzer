import re
import math
from collections import Counter

# ─────────────────────────────────────────────
# SKILL TAXONOMY
# ─────────────────────────────────────────────
SKILL_CATEGORIES = {
    "Programming Languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "ruby",
        "go", "rust", "swift", "kotlin", "php", "scala", "r", "matlab"
    ],
    "Machine Learning & AI": [
        "machine learning", "deep learning", "neural network", "nlp",
        "natural language processing", "computer vision", "tensorflow",
        "pytorch", "keras", "scikit-learn", "transformers", "bert", "gpt",
        "huggingface", "xgboost", "lightgbm", "random forest", "svm"
    ],
    "Data & Analytics": [
        "pandas", "numpy", "sql", "mysql", "postgresql", "mongodb",
        "spark", "hadoop", "tableau", "power bi", "excel", "data analysis",
        "data visualization", "etl", "data pipeline", "bigquery"
    ],
    "Cloud & DevOps": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
        "ci/cd", "jenkins", "git", "github", "linux", "terraform",
        "ansible", "mlops", "airflow"
    ],
    "Web & Frameworks": [
        "flask", "django", "fastapi", "react", "angular", "vue",
        "node.js", "rest api", "graphql", "html", "css", "bootstrap"
    ],
    "Soft Skills": [
        "communication", "leadership", "teamwork", "problem solving",
        "critical thinking", "collaboration", "project management",
        "agile", "scrum", "time management"
    ]
}

# ─────────────────────────────────────────────
# EXPANDED SKILL ALIASES
# Maps resume terms → standard skill names
# ─────────────────────────────────────────────
SKILL_ALIASES = {
    "angularjs": "angular",
    "angular.js": "angular",
    "angular js": "angular",
    "nodejs": "node.js",
    "node js": "node.js",
    "restful": "rest api",
    "rest": "rest api",
    "restful web services": "rest api",
    "j2ee": "java",
    "java/j2ee": "java",
    "spring": "flask",       # map spring loosely to web framework
    "jquery": "javascript",
    "jsx": "javascript",
    "es6": "javascript",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "mongo db": "mongodb",
    "gcp": "google cloud",
    "google cloud platform": "google cloud",
    "amazon web services": "aws",
    "svn": "git",
    "cvs": "git",
    "continuous integration": "ci/cd",
    "continuous deployment": "ci/cd",
    "pl/sql": "sql",
    "plsql": "sql",
    "unix shell": "linux",
    "shell scripting": "linux",
    "unix": "linux",
    "hibernate": "sql",
    "jdbc": "sql",
}

COURSE_RECOMMENDATIONS = {
    "python": {"platform": "Coursera", "course": "Python for Everybody", "url": "https://coursera.org/specializations/python"},
    "machine learning": {"platform": "Coursera", "course": "Machine Learning Specialization", "url": "https://coursera.org/specializations/machine-learning-introduction"},
    "deep learning": {"platform": "Coursera", "course": "Deep Learning Specialization", "url": "https://coursera.org/specializations/deep-learning"},
    "tensorflow": {"platform": "Udemy", "course": "TensorFlow Developer Certificate", "url": "https://udemy.com/course/tensorflow-developer-certificate-machine-learning"},
    "pytorch": {"platform": "fast.ai", "course": "Practical Deep Learning", "url": "https://course.fast.ai"},
    "sql": {"platform": "Coursera", "course": "SQL for Data Science", "url": "https://coursera.org/learn/sql-for-data-science"},
    "aws": {"platform": "AWS", "course": "AWS Cloud Practitioner", "url": "https://aws.amazon.com/training"},
    "docker": {"platform": "Udemy", "course": "Docker & Kubernetes: The Complete Guide", "url": "https://udemy.com/course/docker-and-kubernetes-the-complete-guide"},
    "nlp": {"platform": "Hugging Face", "course": "NLP Course", "url": "https://huggingface.co/course"},
    "bert": {"platform": "Hugging Face", "course": "NLP Course", "url": "https://huggingface.co/course"},
    "react": {"platform": "Udemy", "course": "React - The Complete Guide", "url": "https://udemy.com/course/react-the-complete-guide-incl-redux"},
    "git": {"platform": "GitHub", "course": "Git & GitHub Crash Course", "url": "https://docs.github.com/en/get-started"},
    "data analysis": {"platform": "Coursera", "course": "Google Data Analytics", "url": "https://coursera.org/professional-certificates/google-data-analytics"},
    "tableau": {"platform": "Tableau", "course": "Tableau Training", "url": "https://www.tableau.com/learn/training"},
    "kubernetes": {"platform": "Udemy", "course": "Kubernetes for Beginners", "url": "https://udemy.com/course/learn-kubernetes"},
    "docker": {"platform": "Udemy", "course": "Docker Mastery", "url": "https://udemy.com/course/docker-mastery"},
    "typescript": {"platform": "Udemy", "course": "TypeScript: The Complete Developer's Guide", "url": "https://udemy.com/course/typescript-the-complete-developers-guide"},
}

# ─────────────────────────────────────────────
# TEXT UTILITIES
# ─────────────────────────────────────────────
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s\+#\./]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def normalize_skills(text):
    """Apply alias normalization so resume variants map to standard skill names"""
    text_lower = text.lower()
    for alias, standard in SKILL_ALIASES.items():
        text_lower = re.sub(r'\b' + re.escape(alias) + r'\b', standard, text_lower)
    return text_lower

def extract_skills(text, skill_list):
    # Normalize aliases first
    text = normalize_skills(text)
    text = clean_text(text)
    found = []
    for skill in skill_list:
        # Strict word boundary match
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text):
            found.append(skill)
        # Fallback: partial match for longer compound skills
        elif len(skill) > 5 and skill.lower() in text:
            found.append(skill)
    return list(set(found))  # deduplicate

def get_words(text):
    text = clean_text(text)
    words = text.split()
    stop_words = {
        'and', 'or', 'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'is', 'are', 'was', 'be', 'been', 'have', 'has',
        'will', 'would', 'should', 'could', 'may', 'can', 'this', 'that',
        'we', 'you', 'they', 'our', 'your', 'their', 'us', 'it', 'its',
        'as', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
        'also', 'all', 'any', 'both', 'each', 'few', 'more', 'most',
        'other', 'some', 'such', 'than', 'too', 'very', 'just', 'not'
    }
    return [w for w in words if w not in stop_words and len(w) > 2]

# ─────────────────────────────────────────────
# TF-IDF SIMILARITY  (FIXED IDF formula)
# ─────────────────────────────────────────────
def tfidf_similarity(text1, text2):
    words1 = get_words(text1)
    words2 = get_words(text2)

    if not words1 or not words2:
        return 0

    all_words = list(set(words1 + words2))

    def tf(words, word):
        return words.count(word) / len(words) if words else 0

    # FIXED: smoother IDF that doesn't over-penalize common words
    def idf(word):
        doc_count = sum(1 for doc in [words1, words2] if word in doc)
        return math.log((2 + 1) / (doc_count + 1)) + 1

    vec1 = [tf(words1, w) * idf(w) for w in all_words]
    vec2 = [tf(words2, w) * idf(w) for w in all_words]

    dot  = sum(a * b for a, b in zip(vec1, vec2))
    mag1 = math.sqrt(sum(a ** 2 for a in vec1))
    mag2 = math.sqrt(sum(b ** 2 for b in vec2))

    if mag1 == 0 or mag2 == 0:
        return 0
    return dot / (mag1 * mag2)

# ─────────────────────────────────────────────
# SECTION EXTRACTION
# ─────────────────────────────────────────────
def extract_section(text, keywords):
    lines = text.split('\n')
    section_text = []
    in_section = False

    all_section_headers = [
        'education', 'experience', 'skills', 'projects', 'certifications',
        'summary', 'objective', 'awards', 'publications', 'references',
        'technical skills', 'professional experience', 'work experience'
    ]

    for line in lines:
        line_lower = line.lower().strip()
        if any(kw in line_lower for kw in keywords):
            in_section = True
            continue
        elif in_section:
            is_new_section = any(
                kw in line_lower for kw in all_section_headers
                if kw not in keywords
            )
            if is_new_section and len(line_lower) < 50:
                in_section = False
        if in_section and line.strip():
            section_text.append(line)

    return ' '.join(section_text)

# ─────────────────────────────────────────────
# ATS SIMULATION
# ─────────────────────────────────────────────
def ats_check(resume_text):
    score = 100
    ats_scores = []

    contact_checks = [
        (r'[\w\.-]+@[\w\.-]+\.\w+',      "Contact: Email address detected",   5),
        (r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', "Contact: Phone number detected", 3),
        (r'linkedin\.com',                "Contact: LinkedIn profile detected", 2),
        (r'github\.com',                  "Portfolio: GitHub profile detected", 2),
    ]

    for pattern, msg, pts in contact_checks:
        if re.search(pattern, resume_text, re.IGNORECASE):
            ats_scores.append({"check": msg, "status": "pass"})
        else:
            ats_scores.append({"check": msg.replace("detected", "missing"), "status": "fail"})
            score -= pts

    # Section checks
    sections = ['experience', 'education', 'skills']
    for sec in sections:
        if sec in resume_text.lower():
            ats_scores.append({"check": f"Section: '{sec.capitalize()}' section found", "status": "pass"})
        else:
            ats_scores.append({"check": f"Section: '{sec.capitalize()}' section missing", "status": "fail"})
            score -= 10

    # Word count check — adjusted range for detailed resumes
    word_count = len(resume_text.split())
    if 200 <= word_count <= 1200:
        ats_scores.append({"check": f"Length: Good length ({word_count} words)", "status": "pass"})
    elif word_count < 200:
        ats_scores.append({"check": f"Length: Too short ({word_count} words)", "status": "warn"})
        score -= 5
    else:
        ats_scores.append({"check": f"Length: Very detailed resume ({word_count} words) — consider a 2-page limit", "status": "warn"})
        score -= 3

    # Action verbs
    action_verbs = [
        'developed', 'built', 'designed', 'implemented', 'led', 'managed',
        'created', 'improved', 'achieved', 'delivered', 'analyzed', 'optimized',
        'configured', 'deployed', 'maintained', 'integrated', 'collaborated'
    ]
    found_verbs = [v for v in action_verbs if v in resume_text.lower()]
    if len(found_verbs) >= 3:
        ats_scores.append({"check": f"Action Verbs: Strong verbs found ({', '.join(found_verbs[:4])}...)", "status": "pass"})
    else:
        ats_scores.append({"check": "Action Verbs: Add strong action verbs (developed, built, led...)", "status": "warn"})
        score -= 5

    return max(0, min(100, score)), ats_scores

# ─────────────────────────────────────────────
# KEYWORD DENSITY BONUS
# Extra score if resume has high density of JD keywords
# ─────────────────────────────────────────────
def keyword_density_score(resume_text, job_description):
    jd_words   = set(get_words(job_description))
    res_words  = get_words(resume_text)
    if not res_words or not jd_words:
        return 0
    hits = sum(1 for w in res_words if w in jd_words)
    density = hits / len(res_words)
    # Scale: 0.10 density → ~50 score, 0.20 → ~100
    return min(100, density * 500)

# ─────────────────────────────────────────────
# MAIN ANALYZER  (FIXED scoring formula)
# ─────────────────────────────────────────────
def analyze_resume(resume_text, job_description):
    all_skills = [s for skills in SKILL_CATEGORIES.values() for s in skills]

    # Extract skills (with alias normalization)
    resume_skills  = extract_skills(resume_text, all_skills)
    jd_skills      = extract_skills(job_description, all_skills)

    matched_skills = list(set(resume_skills) & set(jd_skills))
    missing_skills = list(set(jd_skills) - set(resume_skills))

    # Scores
    overall_sim   = tfidf_similarity(resume_text, job_description)
    skill_score   = (len(matched_skills) / len(jd_skills) * 100) if jd_skills else 0
    keyword_score = keyword_density_score(resume_text, job_description)

    # Section-wise scoring
    section_defs = {
        "skills":     ['skills', 'technical skills', 'competencies', 'technologies'],
        "experience": ['experience', 'work experience', 'employment', 'professional experience'],
        "education":  ['education', 'academic', 'degree', 'university', 'college'],
        "projects":   ['projects', 'project', 'portfolio', 'work samples'],
    }

    section_scores = {}
    for sec_name, keywords in section_defs.items():
        resume_sec = extract_section(resume_text, keywords)
        if resume_sec:
            sim = tfidf_similarity(resume_sec, job_description)
            # Boost section similarity — short sections score low without boost
            section_scores[sec_name] = round(min(100, sim * 100 * 1.8), 1)
        else:
            section_scores[sec_name] = 0

    # ── FIXED WEIGHTED FINAL SCORE ──────────────
    # TF-IDF alone underscores long detailed resumes, so we boost + blend
    boosted_sim = min(100, overall_sim * 100 * 2.2)

    final_score = (
        skill_score   * 0.50 +   # skills are most important
        boosted_sim   * 0.25 +   # overall text similarity (boosted)
        keyword_score * 0.15 +   # keyword density bonus
        section_scores.get('experience', 0) * 0.07 +
        section_scores.get('education',  0) * 0.03
    )
    final_score = round(min(100, max(0, final_score)), 1)

    # ATS check
    ats_score, ats_checks = ats_check(resume_text)

    # Skills by category
    skills_by_category = {}
    for cat, skills in SKILL_CATEGORIES.items():
        cat_jd      = [s for s in skills if s in jd_skills]
        cat_matched = [s for s in skills if s in matched_skills]
        if cat_jd:
            skills_by_category[cat] = {
                "required":  cat_jd,
                "you_have":  cat_matched,
                "missing":   [s for s in cat_jd if s not in matched_skills],
            }

    # Course recommendations for missing skills
    courses = []
    for skill in missing_skills[:6]:
        if skill in COURSE_RECOMMENDATIONS:
            courses.append({"skill": skill, **COURSE_RECOMMENDATIONS[skill]})
        else:
            courses.append({
                "skill":    skill,
                "platform": "Coursera",
                "course":   f"Learn {skill.title()}",
                "url":      f"https://coursera.org/search?query={skill.replace(' ', '+')}",
            })

    suggestions     = generate_suggestions(resume_text, missing_skills, section_scores)
    role_predictions = predict_roles(resume_skills)

    return {
        "overall_score":        final_score,
        "skill_match_score":    round(skill_score, 1),
        "ats_score":            ats_score,
        "section_scores":       section_scores,
        "matched_skills":       matched_skills,
        "missing_skills":       missing_skills,
        "skills_by_category":   skills_by_category,
        "ats_checks":           ats_checks,
        "course_recommendations": courses,
        "suggestions":          suggestions,
        "role_predictions":     role_predictions,
        "total_jd_skills":      len(jd_skills),
        "total_matched":        len(matched_skills),
    }

# ─────────────────────────────────────────────
# SUGGESTIONS
# ─────────────────────────────────────────────
def generate_suggestions(resume_text, missing_skills, section_scores):
    suggestions = []

    if missing_skills:
        suggestions.append({
            "type":     "skills",
            "priority": "high",
            "message":  f"Add these {len(missing_skills)} missing skills to your Skills section",
            "detail":   f"Include: {', '.join(missing_skills[:5])}",
        })

    if section_scores.get('projects', 0) < 30:
        suggestions.append({
            "type":     "projects",
            "priority": "high",
            "message":  "Strengthen your Projects section",
            "detail":   "Add quantifiable results: 'Built X achieving Y% improvement in Z'",
        })

    if section_scores.get('experience', 0) < 40:
        suggestions.append({
            "type":     "experience",
            "priority": "medium",
            "message":  "Align experience descriptions with job keywords",
            "detail":   "Mirror the exact terms used in the job description",
        })

    if 'linkedin' not in resume_text.lower():
        suggestions.append({
            "type":     "contact",
            "priority": "medium",
            "message":  "Add your LinkedIn profile URL",
            "detail":   "Many ATS systems and recruiters check LinkedIn profiles",
        })

    if 'github' not in resume_text.lower():
        suggestions.append({
            "type":     "portfolio",
            "priority": "medium",
            "message":  "Add your GitHub profile link",
            "detail":   "Essential for tech roles — shows real code and projects",
        })

    suggestions.append({
        "type":     "format",
        "priority": "low",
        "message":  "Use bullet points starting with action verbs",
        "detail":   "Start each bullet with: Developed, Built, Implemented, Led, Optimized...",
    })

    return suggestions

# ─────────────────────────────────────────────
# ROLE PREDICTION  (expanded for Java profiles)
# ─────────────────────────────────────────────
def predict_roles(resume_skills):
    role_skills = {
        "Full Stack Java Developer": [
            "java", "javascript", "html", "css", "sql", "rest api",
            "git", "aws", "agile", "angular"
        ],
        "Backend Developer": [
            "java", "python", "sql", "rest api", "git",
            "aws", "jenkins", "linux"
        ],
        "Data Scientist": [
            "python", "machine learning", "deep learning", "pandas",
            "numpy", "sql", "scikit-learn"
        ],
        "ML Engineer": [
            "python", "tensorflow", "pytorch", "mlops",
            "docker", "aws", "kubernetes"
        ],
        "Data Analyst": [
            "sql", "python", "tableau", "power bi",
            "excel", "data analysis", "data visualization"
        ],
        "Cloud Engineer": [
            "aws", "azure", "gcp", "docker",
            "kubernetes", "terraform", "ci/cd", "jenkins"
        ],
        "Full Stack Developer": [
            "javascript", "react", "node.js", "sql",
            "rest api", "html", "css", "git"
        ],
        "DevOps Engineer": [
            "docker", "kubernetes", "jenkins", "git",
            "ci/cd", "aws", "linux", "ansible"
        ],
    }

    predictions = []
    for role, skills in role_skills.items():
        matched = [s for s in skills if s in resume_skills]
        score   = (len(matched) / len(skills)) * 100
        if score > 0:
            predictions.append({
                "role":           role,
                "match":          round(score, 1),
                "matched_skills": matched,
            })

    predictions.sort(key=lambda x: x['match'], reverse=True)
    return predictions[:4]
