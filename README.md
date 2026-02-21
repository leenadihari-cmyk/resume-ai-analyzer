# ResumeAI — Intelligent Resume Analyzer

> A professional AI-powered Resume vs Job Description matcher with ATS simulation, skill gap analysis, section scoring, course recommendations, and role prediction.

---

## 📁 Project Structure

```
resume_matcher/
│
├── app.py                        # Flask backend (main server)
├── requirements.txt              # Python dependencies
│
├── utils/
│   ├── __init__.py
│   └── analyzer.py               # Core NLP analysis engine
│
├── templates/
│   └── index.html                # Main UI (dark themed)
│
└── static/
    ├── css/
    │   └── style.css             # Dark professional design
    └── js/
        └── main.js               # Frontend logic + API calls
```

---

## ⚡ Features

| Feature | Description |
|---|---|
| **ATS Simulation** | Mimics Applicant Tracking System scoring |
| **Section-wise Score** | Skills, Experience, Education, Projects each scored |
| **Skill Gap Detector** | Identifies missing skills by category |
| **Course Recommender** | Direct links to courses for missing skills |
| **Resume Suggestions** | Actionable tips with priority labels |
| **Role Predictor** | Predicts best-fit roles from your skill set |
| **PDF Upload** | Upload PDF or paste plain text |

---

## 🚀 How to Run

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run the Flask server
```bash
python app.py
```

### Step 3 — Open browser
```
http://localhost:5000
```

---

## 🔧 Tech Stack

- **Backend**: Python, Flask
- **NLP Engine**: TF-IDF Cosine Similarity (no external API needed)
- **PDF Parsing**: PyPDF2
- **Frontend**: HTML5, CSS3 (dark theme), Vanilla JS
- **Fonts**: Syne + DM Mono + DM Sans (Google Fonts)

---

## 💡 How It Works

1. User uploads/pastes their resume + job description
2. `analyzer.py` extracts skills using pattern matching against a curated skill taxonomy
3. TF-IDF similarity is computed for overall and section-wise matching
4. ATS checks are run (email, phone, sections, word count, action verbs)
5. Missing skills are mapped to course recommendations
6. Role prediction compares resume skills against role-specific skill sets
7. Results rendered with animated score ring, progress bars, and color-coded skill chips

---

## 🎨 Design

- **Color Theme**: Deep navy dark with cyan + purple accents
- **Typography**: Syne (display) + DM Mono (code/labels) + DM Sans (body)
- **Animations**: Floating hero cards, animated score ring, progress bars
- **Layout**: Grid-based responsive design

---

## 📈 What Makes This Unique vs Other Projects

| Typical Project | This Project |
|---|---|
| Just keyword matching | TF-IDF + section-wise NLP scoring |
| One overall score | 5 separate scores (overall, ATS, skills, experience, education) |
| No course links | Direct course recommendations with URLs |
| No role prediction | Predicts top 4 matching roles |
| Basic UI | Professional dark-themed animated UI |
| No ATS simulation | Full ATS checklist with pass/fail/warn |

---

## 🔮 Future Enhancements

- Integrate BERT/Sentence Transformers for deeper semantic similarity
- Add Gemini/OpenAI API for resume rewrite suggestions
- Multi-JD comparison (upload one resume vs multiple JDs)
- Resume export with suggested changes highlighted
- User accounts + history tracking
