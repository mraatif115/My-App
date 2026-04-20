# import streamlit as st
import pdfplumber
import docx2txt
import re
import json
import time
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ResumeAI — Smart Resume Screener",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

* { font-family: 'DM Mono', monospace; }

/* Dark background */
.stApp {
    background: #0A0A0F;
    color: #E8E8F0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0F0F1A !important;
    border-right: 1px solid #1E1E2E;
}

/* Main header */
.hero-header {
    background: linear-gradient(135deg, #0F0F1A 0%, #1A0A2E 50%, #0A1A2E 100%);
    border: 1px solid #2A2A4A;
    border-radius: 16px;
    padding: 40px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}

.hero-header::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle at 60% 40%, rgba(99,102,241,0.08) 0%, transparent 60%),
                radial-gradient(circle at 20% 80%, rgba(16,185,129,0.06) 0%, transparent 50%);
    pointer-events: none;
}

.hero-title {
    font-family: 'Syne', sans-serif !important;
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #A78BFA, #34D399, #60A5FA);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.1;
}

.hero-sub {
    color: #6B7280;
    font-size: 0.95rem;
    margin-top: 8px;
    letter-spacing: 1px;
}

.hero-badge {
    display: inline-block;
    background: rgba(99,102,241,0.15);
    border: 1px solid rgba(99,102,241,0.3);
    color: #A78BFA;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 16px;
}

/* Score card */
.score-card {
    background: linear-gradient(135deg, #0F0F1A, #1A1A2E);
    border: 1px solid #2A2A4A;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    transition: all 0.3s ease;
}

.score-card:hover { border-color: #6366F1; transform: translateY(-2px); }

.score-number {
    font-family: 'Syne', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    line-height: 1;
}

.score-label {
    color: #6B7280;
    font-size: 0.75rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 8px;
}

/* Skill tags */
.skill-tag-found {
    display: inline-block;
    background: rgba(16,185,129,0.15);
    border: 1px solid rgba(16,185,129,0.4);
    color: #34D399;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.78rem;
    margin: 3px;
}

.skill-tag-missing {
    display: inline-block;
    background: rgba(239,68,68,0.12);
    border: 1px solid rgba(239,68,68,0.3);
    color: #F87171;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.78rem;
    margin: 3px;
}

.skill-tag-neutral {
    display: inline-block;
    background: rgba(107,114,128,0.15);
    border: 1px solid rgba(107,114,128,0.3);
    color: #9CA3AF;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.78rem;
    margin: 3px;
}

/* Section headers */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #E8E8F0;
    letter-spacing: 1px;
    text-transform: uppercase;
    border-left: 3px solid #6366F1;
    padding-left: 12px;
    margin: 24px 0 16px;
}

/* Recommendation card */
.rec-card {
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 10px;
}

.rec-card.warning {
    background: rgba(245,158,11,0.08);
    border-color: rgba(245,158,11,0.25);
}

.rec-card.success {
    background: rgba(16,185,129,0.08);
    border-color: rgba(16,185,129,0.25);
}

/* Info boxes */
.info-box {
    background: #0F0F1A;
    border: 1px solid #1E1E2E;
    border-radius: 10px;
    padding: 20px;
    margin-bottom: 12px;
}

/* Verdict banner */
.verdict-hire {
    background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(16,185,129,0.05));
    border: 1px solid rgba(16,185,129,0.4);
    border-radius: 12px;
    padding: 20px 28px;
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #34D399;
    text-align: center;
}

.verdict-maybe {
    background: linear-gradient(135deg, rgba(245,158,11,0.15), rgba(245,158,11,0.05));
    border: 1px solid rgba(245,158,11,0.4);
    border-radius: 12px;
    padding: 20px 28px;
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #FCD34D;
    text-align: center;
}

.verdict-pass {
    background: linear-gradient(135deg, rgba(239,68,68,0.15), rgba(239,68,68,0.05));
    border: 1px solid rgba(239,68,68,0.4);
    border-radius: 12px;
    padding: 20px 28px;
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #F87171;
    text-align: center;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 28px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.85rem !important;
    letter-spacing: 1px !important;
    transition: all 0.3s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(99,102,241,0.35) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #0F0F1A !important;
    border: 2px dashed #2A2A4A !important;
    border-radius: 12px !important;
}

/* Text area */
.stTextArea textarea {
    background: #0F0F1A !important;
    border: 1px solid #2A2A4A !important;
    color: #E8E8F0 !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.85rem !important;
}

/* Metric */
[data-testid="stMetric"] {
    background: #0F0F1A;
    border: 1px solid #1E1E2E;
    border-radius: 10px;
    padding: 12px 16px;
}

/* Progress bar */
.stProgress > div > div {
    background: linear-gradient(90deg, #6366F1, #34D399) !important;
    border-radius: 10px !important;
}

/* Hide streamlit default elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0A0A0F; }
::-webkit-scrollbar-thumb { background: #2A2A4A; border-radius: 4px; }

/* Divider */
hr { border-color: #1E1E2E !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #0F0F1A;
    border-radius: 8px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #6B7280;
    border-radius: 6px;
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
    letter-spacing: 1px;
}
.stTabs [aria-selected="true"] {
    background: rgba(99,102,241,0.2) !important;
    color: #A78BFA !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SKILL CATEGORIES DATABASE
# ─────────────────────────────────────────────
SKILL_DB = {
    "Programming": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "kotlin", "swift", "ruby", "php", "scala", "r", "matlab", "dart", "perl"
    ],
    "AI / ML": [
        "machine learning", "deep learning", "neural network", "nlp", "computer vision",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "xgboost",
        "lightgbm", "huggingface", "transformers", "bert", "gpt", "llm",
        "reinforcement learning", "generative ai", "langchain", "opencv"
    ],
    "Data": [
        "pandas", "numpy", "matplotlib", "seaborn", "plotly", "tableau", "power bi",
        "excel", "sql", "mysql", "postgresql", "mongodb", "hadoop", "spark",
        "kafka", "airflow", "dbt", "data analysis", "data visualization",
        "feature engineering", "eda", "etl"
    ],
    "Web / Cloud": [
        "react", "next.js", "vue", "angular", "node.js", "express", "django",
        "flask", "fastapi", "html", "css", "rest api", "graphql", "docker",
        "kubernetes", "aws", "gcp", "azure", "ci/cd", "git", "github",
        "linux", "redis", "firebase", "vercel", "streamlit"
    ],
    "Soft Skills": [
        "leadership", "communication", "teamwork", "problem solving", "project management",
        "agile", "scrum", "analytical", "research", "presentation", "collaboration",
        "critical thinking", "time management"
    ]
}

ALL_SKILLS = [skill for category in SKILL_DB.values() for skill in category]

# ─────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def extract_text_from_docx(file):
    return docx2txt.process(file)

def extract_text(file):
    if file.name.endswith(".pdf"):
        return extract_text_from_pdf(file)
    elif file.name.endswith(".docx"):
        return extract_text_from_docx(file)
    elif file.name.endswith(".txt"):
        return str(file.read(), "utf-8")
    return ""

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s\+\#]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_email(text):
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    matches = re.findall(pattern, text)
    return matches[0] if matches else "Not Found"

def extract_phone(text):
    pattern = r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}'
    matches = re.findall(pattern, text)
    return matches[0] if matches else "Not Found"

def extract_name(text):
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        if len(line.split()) <= 4 and len(line) > 3 and not any(c in line for c in ['@', ':', '/']):
            if re.match(r'^[A-Za-z\s\.]+$', line):
                return line.title()
    return "Not Detected"

def extract_experience_years(text):
    patterns = [
        r'(\d+)\+?\s*years?\s+of\s+experience',
        r'(\d+)\+?\s*years?\s+experience',
        r'experience\s+of\s+(\d+)\+?\s*years?',
        r'(\d+)\+?\s*yrs?\s+of\s+experience',
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return int(match.group(1))
    
    # Count job entries as proxy
    job_patterns = len(re.findall(r'\b(20\d\d)\b', text))
    if job_patterns >= 4:
        return 3
    elif job_patterns >= 2:
        return 1
    return 0

def extract_education(text):
    degrees = {
        "PhD": ["phd", "ph.d", "doctorate", "doctoral"],
        "Masters": ["master", "m.tech", "m.sc", "mca", "mba", "m.e", "ms "],
        "Bachelors": ["bachelor", "b.tech", "b.sc", "bca", "b.e", "be ", "b.com", "bba"],
        "Diploma": ["diploma", "polytechnic"],
        "12th": ["12th", "hsc", "higher secondary", "intermediate"],
        "10th": ["10th", "ssc", "matriculation", "secondary school"]
    }
    text_lower = text.lower()
    found = []
    for degree, keywords in degrees.items():
        if any(kw in text_lower for kw in keywords):
            found.append(degree)
    return found if found else ["Not Detected"]

def find_skills_in_text(text, skill_list):
    text_lower = clean_text(text)
    found = []
    for skill in skill_list:
        if re.search(r'\b' + re.escape(skill.lower()) + r'\b', text_lower):
            found.append(skill)
    return found

def calculate_similarity(resume_text, jd_text):
    if not jd_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    try:
        tfidf_matrix = vectorizer.fit_transform([clean_text(resume_text), clean_text(jd_text)])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(float(similarity) * 100, 1)
    except:
        return 0.0

def get_jd_required_skills(jd_text):
    return find_skills_in_text(jd_text, ALL_SKILLS)

def compute_skill_match(resume_skills, jd_skills):
    if not jd_skills:
        return 0, [], []
    found = [s for s in jd_skills if s in resume_skills]
    missing = [s for s in jd_skills if s not in resume_skills]
    score = round(len(found) / len(jd_skills) * 100, 1)
    return score, found, missing

def generate_verdict(overall_score):
    if overall_score >= 75:
        return "STRONG HIRE ✅", "hire"
    elif overall_score >= 55:
        return "CONSIDER 🤔", "maybe"
    else:
        return "NOT RECOMMENDED ❌", "pass"

def generate_recommendations(resume_text, missing_skills, skill_score, sim_score, exp_years):
    recs = []
    text_lower = resume_text.lower()

    if missing_skills:
        top_missing = missing_skills[:5]
        recs.append(("warning", f"🔧 Add missing skills: {', '.join(top_missing)}"))

    if sim_score < 50:
        recs.append(("warning", "📝 Resume language doesn't closely match the job description. Use more keywords from JD."))

    if "github" not in text_lower and "gitlab" not in text_lower:
        recs.append(("info", "🔗 Add GitHub/GitLab profile link to showcase your work."))

    if "project" not in text_lower:
        recs.append(("warning", "📁 No projects section detected. Add 2-3 relevant projects."))

    if "internship" not in text_lower and "experience" not in text_lower and exp_years == 0:
        recs.append(("warning", "💼 No experience detected. Add internships, freelance, or project experience."))

    if len(resume_text) < 500:
        recs.append(("warning", "📄 Resume seems too short. Add more details about your experience and skills."))

    if skill_score >= 80:
        recs.append(("success", "🏆 Excellent skill match! Your skillset aligns very well with the JD."))

    if "certification" not in text_lower and "certified" not in text_lower:
        recs.append(("info", "🎓 Consider adding relevant certifications (Coursera, Google, AWS, etc.)"))

    if not recs:
        recs.append(("success", "✨ Resume looks great! Minor tweaks can make it even stronger."))

    return recs

def score_color(score):
    if score >= 75: return "#34D399"
    elif score >= 50: return "#FCD34D"
    else: return "#F87171"

# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:20px 0 10px'>
        <div style='font-family:Syne,sans-serif;font-size:1.6rem;font-weight:800;
        background:linear-gradient(135deg,#A78BFA,#34D399);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;
        background-clip:text;'>ResumeAI</div>
        <div style='color:#6B7280;font-size:0.7rem;letter-spacing:2px;margin-top:4px'>
        SMART SCREENING SYSTEM</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("<div style='color:#9CA3AF;font-size:0.75rem;letter-spacing:1px;text-transform:uppercase;margin-bottom:8px'>Navigation</div>", unsafe_allow_html=True)
    
    page = st.radio("", ["🎯  Screener", "📊  Batch Analysis", "📖  How It Works"], label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("""
    <div style='background:rgba(99,102,241,0.1);border:1px solid rgba(99,102,241,0.2);
    border-radius:8px;padding:14px;'>
        <div style='color:#A78BFA;font-size:0.75rem;letter-spacing:1px;
        text-transform:uppercase;margin-bottom:8px'>Scoring Logic</div>
        <div style='color:#9CA3AF;font-size:0.78rem;line-height:1.8'>
        🧠 TF-IDF Similarity: 40%<br>
        🔧 Skill Match: 40%<br>
        🎓 Education Bonus: 10%<br>
        💼 Experience Bonus: 10%
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("""
    <div style='color:#4B5563;font-size:0.72rem;text-align:center;line-height:1.8'>
    Built with Python · Streamlit<br>scikit-learn · pdfplumber<br>
    <span style='color:#6366F1'>Internship Portfolio Project</span>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  PAGE: SCREENER
# ─────────────────────────────────────────────
if "Screener" in page:
    
    # HERO
    st.markdown("""
    <div class='hero-header'>
        <div class='hero-badge'>✦ AI-Powered · NLP · ML</div>
        <div class='hero-title'>Resume Screener AI</div>
        <div class='hero-sub'>Upload resume → Paste job description → Get instant AI analysis</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("<div class='section-title'>Upload Resume</div>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Drop PDF, DOCX or TXT file",
            type=["pdf", "docx", "txt"],
            help="Supports PDF, Word Document, and plain text files"
        )

        st.markdown("<div class='section-title'>Job Description</div>", unsafe_allow_html=True)
        jd_text = st.text_area(
            "Paste the Job Description here",
            height=220,
            placeholder="Paste the complete job description here...\n\nExample:\nWe are looking for a Python developer with experience in Machine Learning, TensorFlow, and data analysis. The candidate should know scikit-learn, pandas, and have worked on real-world ML projects...",
            label_visibility="collapsed"
        )

        analyze_btn = st.button("⚡  ANALYZE RESUME", use_container_width=True)

    with col2:
        st.markdown("<div class='section-title'>Quick Stats</div>", unsafe_allow_html=True)

        if not uploaded_file:
            st.markdown("""
            <div style='background:#0F0F1A;border:1px dashed #2A2A4A;border-radius:12px;
            padding:48px;text-align:center;color:#4B5563'>
                <div style='font-size:3rem;margin-bottom:12px'>📄</div>
                <div style='font-family:Syne,sans-serif;font-size:1rem;color:#6B7280'>
                Upload a resume to see analysis</div>
                <div style='font-size:0.78rem;margin-top:8px'>Supports PDF · DOCX · TXT</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Quick preview stats
            try:
                resume_text = extract_text(uploaded_file)
                uploaded_file.seek(0)
                
                name = extract_name(resume_text)
                email = extract_email(resume_text)
                phone = extract_phone(resume_text)
                education = extract_education(resume_text)
                exp = extract_experience_years(resume_text)
                skills_found = find_skills_in_text(resume_text, ALL_SKILLS)
                word_count = len(resume_text.split())

                st.markdown(f"""
                <div class='info-box'>
                    <div style='color:#A78BFA;font-size:0.7rem;letter-spacing:2px;text-transform:uppercase;margin-bottom:14px'>
                    Candidate Info</div>
                    <div style='display:grid;gap:10px'>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Name</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{name}</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Email</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{email[:30]}...</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Phone</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{phone}</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Education</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{', '.join(education[:2])}</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Experience</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{exp}+ years</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Word Count</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{word_count:,} words</span>
                    </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Skills found preview
                st.markdown("<div style='color:#6B7280;font-size:0.75rem;letter-spacing:1px;margin:16px 0 8px'>DETECTED SKILLS PREVIEW</div>", unsafe_allow_html=True)
                if skills_found:
                    tags_html = " ".join([f"<span class='skill-tag-found'>{s}</span>" for s in skills_found[:12]])
                    if len(skills_found) > 12:
                        tags_html += f"<span class='skill-tag-neutral'>+{len(skills_found)-12} more</span>"
                    st.markdown(tags_html, unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#6B7280;font-size:0.82rem'>No standard skills detected. Check resume format.</span>", unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Error reading file: {e}")

    # ── ANALYSIS RESULTS ──────────────────────
    if analyze_btn and uploaded_file:
        uploaded_file.seek(0)
        
        with st.spinner("🧠 AI is analyzing the resume..."):
            progress = st.progress(0)
            for i in range(100):
                time.sleep(0.015)
                progress.progress(i + 1)
            
            resume_text = extract_text(uploaded_file)
            
            if not resume_text.strip():
                st.error("❌ Could not extract text from resume. Try a different format.")
                st.stop()

            # Extract all info
            name = extract_name(resume_text)
            email = extract_email(resume_text)
            phone = extract_phone(resume_text)
            education = extract_education(resume_text)
            exp_years = extract_experience_years(resume_text)
            resume_skills = find_skills_in_text(resume_text, ALL_SKILLS)
            
            # Scores
            sim_score = calculate_similarity(resume_text, jd_text) if jd_text.strip() else 0
            jd_skills = get_jd_required_skills(jd_text) if jd_text.strip() else []
            skill_score, matched_skills, missing_skills = compute_skill_match(resume_skills, jd_skills)

            # Education bonus
            edu_bonus = 0
            edu_str = " ".join(education).lower()
            if "phd" in edu_str: edu_bonus = 10
            elif "masters" in edu_str: edu_bonus = 8
            elif "bachelors" in edu_str: edu_bonus = 6
            elif "diploma" in edu_str: edu_bonus = 3

            # Exp bonus
            exp_bonus = min(10, exp_years * 2)

            # Overall score
            if jd_text.strip():
                overall = round(sim_score * 0.40 + skill_score * 0.40 + edu_bonus + exp_bonus, 1)
            else:
                overall = round(len(resume_skills) * 2.5 + edu_bonus + exp_bonus, 1)
            overall = min(100, overall)

            verdict_text, verdict_type = generate_verdict(overall)
            recommendations = generate_recommendations(resume_text, missing_skills, skill_score, sim_score, exp_years)

        progress.empty()
        st.success("✅ Analysis complete!")
        st.markdown("---")

        # ── VERDICT ─────────────────────────
        st.markdown(f"<div class='verdict-{verdict_type}'>{verdict_text}</div>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        # ── SCORE CARDS ─────────────────────
        sc1, sc2, sc3, sc4 = st.columns(4)
        
        with sc1:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:{score_color(overall)}'>{overall}%</div>
                <div class='score-label'>Overall Score</div>
            </div>""", unsafe_allow_html=True)
        
        with sc2:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:{score_color(sim_score)}'>{sim_score}%</div>
                <div class='score-label'>JD Match</div>
            </div>""", unsafe_allow_html=True)
        
        with sc3:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:{score_color(skill_score)}'>{skill_score}%</div>
                <div class='score-label'>Skill Match</div>
            </div>""", unsafe_allow_html=True)
        
        with sc4:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:#A78BFA'>{len(resume_skills)}</div>
                <div class='score-label'>Skills Found</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── TABS ────────────────────────────
        tab1, tab2, tab3, tab4 = st.tabs(["📊 SKILLS ANALYSIS", "🎯 JD MATCHING", "📈 CHARTS", "💡 RECOMMENDATIONS"])

        with tab1:
            # Skills by category
            st.markdown("<div class='section-title'>Skills by Category</div>", unsafe_allow_html=True)
            
            for cat_name, cat_skills in SKILL_DB.items():
                found_in_cat = [s for s in resume_skills if s in cat_skills]
                if found_in_cat:
                    st.markdown(f"<div style='color:#6B7280;font-size:0.72rem;letter-spacing:1px;text-transform:uppercase;margin:12px 0 6px'>{cat_name}</div>", unsafe_allow_html=True)
                    tags = " ".join([f"<span class='skill-tag-found'>{s}</span>" for s in found_in_cat])
                    st.markdown(tags, unsafe_allow_html=True)
            
            if jd_skills:
                st.markdown("<div class='section-title'>Missing JD Skills</div>", unsafe_allow_html=True)
                if missing_skills:
                    tags = " ".join([f"<span class='skill-tag-missing'>{s}</span>" for s in missing_skills])
                    st.markdown(tags, unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#34D399;font-size:0.9rem'>✅ All required skills found!</span>", unsafe_allow_html=True)

        with tab2:
            if not jd_text.strip():
                st.markdown("<div style='text-align:center;color:#4B5563;padding:40px'>Paste a Job Description to see JD matching analysis</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='section-title'>JD Required Skills</div>", unsafe_allow_html=True)
                if jd_skills:
                    for s in jd_skills:
                        cls = "skill-tag-found" if s in resume_skills else "skill-tag-missing"
                        label = "✓" if s in resume_skills else "✗"
                        st.markdown(f"<span class='{cls}'>{label} {s}</span>", unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#6B7280'>No standard skills detected in JD.</span>", unsafe_allow_html=True)
                
                st.markdown("<div class='section-title'>Matched Skills</div>", unsafe_allow_html=True)
                if matched_skills:
                    tags = " ".join([f"<span class='skill-tag-found'>{s}</span>" for s in matched_skills])
                    st.markdown(tags, unsafe_allow_html=True)

        with tab3:
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                # Radar chart
                categories_list = list(SKILL_DB.keys())
                values = []
                for cat_skills in SKILL_DB.values():
                    found_n = len([s for s in resume_skills if s in cat_skills])
                    total_n = len(cat_skills)
                    values.append(round(found_n / total_n * 100, 1))

                fig_radar = go.Figure()
                fig_radar.add_trace(go.Scatterpolar(
                    r=values + [values[0]],
                    theta=categories_list + [categories_list[0]],
                    fill='toself',
                    fillcolor='rgba(99,102,241,0.2)',
                    line=dict(color='#6366F1', width=2),
                    name='Skill Coverage'
                ))
                fig_radar.update_layout(
                    polar=dict(
                        radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(color='#6B7280', size=9), gridcolor='#1E1E2E'),
                        angularaxis=dict(tickfont=dict(color='#E8E8F0', size=10), gridcolor='#1E1E2E'),
                        bgcolor='rgba(0,0,0,0)'
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    showlegend=False,
                    title=dict(text="Skill Coverage Radar", font=dict(color='#E8E8F0', size=13), x=0.5),
                    height=320,
                    margin=dict(t=50, b=20, l=20, r=20)
                )
                st.plotly_chart(fig_radar, use_container_width=True)

            with chart_col2:
                # Score breakdown bar chart
                labels_bar = ['Overall', 'JD Match', 'Skill Match']
                scores_bar = [overall, sim_score, skill_score]
                colors_bar = [score_color(s) for s in scores_bar]

                fig_bar = go.Figure(go.Bar(
                    x=labels_bar,
                    y=scores_bar,
                    marker_color=colors_bar,
                    text=[f"{s}%" for s in scores_bar],
                    textposition='outside',
                    textfont=dict(color='#E8E8F0', size=11)
                ))
                fig_bar.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#E8E8F0'),
                    yaxis=dict(range=[0, 110], gridcolor='#1E1E2E', tickfont=dict(color='#6B7280')),
                    xaxis=dict(tickfont=dict(color='#E8E8F0', size=11)),
                    title=dict(text="Score Breakdown", font=dict(color='#E8E8F0', size=13), x=0.5),
                    height=320,
                    margin=dict(t=50, b=20, l=20, r=20),
                    showlegend=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)

            # Skills per category bar
            cat_counts = {cat: len([s for s in resume_skills if s in skills]) for cat, skills in SKILL_DB.items()}
            fig_cat = px.bar(
                x=list(cat_counts.keys()),
                y=list(cat_counts.values()),
                color=list(cat_counts.values()),
                color_continuous_scale=["#6366F1", "#34D399"],
                labels={"x": "Category", "y": "Skills Found", "color": "Count"}
            )
            fig_cat.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#E8E8F0'),
                xaxis=dict(tickfont=dict(color='#E8E8F0'), gridcolor='rgba(0,0,0,0)'),
                yaxis=dict(tickfont=dict(color='#6B7280'), gridcolor='#1E1E2E'),
                title=dict(text="Skills Found Per Category", font=dict(color='#E8E8F0', size=13), x=0.5),
                height=280,
                margin=dict(t=50, b=20, l=20, r=20),
                coloraxis_showscale=False
            )
            st.plotly_chart(fig_cat, use_container_width=True)

        with tab4:
            st.markdown("<div class='section-title'>AI Recommendations</div>", unsafe_allow_html=True)
            for rec_type, rec_text in recommendations:
                st.markdown(f"<div class='rec-card {rec_type}'><span style='font-size:0.88rem'>{rec_text}</span></div>", unsafe_allow_html=True)

            # Save report
            st.markdown("<div class='section-title'>Export Report</div>", unsafe_allow_html=True)
            report = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "candidate": {"name": name, "email": email, "phone": phone, "education": education, "experience_years": exp_years},
                "scores": {"overall": overall, "jd_match": sim_score, "skill_match": skill_score},
                "verdict": verdict_text,
                "skills_found": resume_skills,
                "missing_skills": missing_skills,
                "recommendations": [r[1] for r in recommendations]
            }
            st.download_button(
                "📥 Download JSON Report",
                data=json.dumps(report, indent=2),
                file_name=f"resume_analysis_{name.replace(' ','_')}.json",
                mime="application/json",
                use_container_width=True
            )

    elif analyze_btn and not uploaded_file:
        st.warning("⚠️ Please upload a resume first!")

# ─────────────────────────────────────────────
#  PAGE: BATCH ANALYSIS
# ─────────────────────────────────────────────
elif "Batch" in page:
    st.markdown("""
    <div class='hero-header'>
        <div class='hero-badge'>✦ Multi-Resume · Ranking</div>
        <div class='hero-title'>Batch Screener</div>
        <div class='hero-sub'>Upload multiple resumes and rank them against one job description</div>
    </div>
    """, unsafe_allow_html=True)

    batch_files = st.file_uploader("Upload Multiple Resumes", type=["pdf", "docx", "txt"], accept_multiple_files=True)
    batch_jd = st.text_area("Job Description", height=150, placeholder="Paste job description here...")

    if st.button("⚡ ANALYZE ALL RESUMES", use_container_width=True) and batch_files:
        results = []
        prog = st.progress(0)

        for i, f in enumerate(batch_files):
            try:
                text = extract_text(f)
                name = extract_name(text)
                email = extract_email(text)
                skills = find_skills_in_text(text, ALL_SKILLS)
                sim = calculate_similarity(text, batch_jd) if batch_jd.strip() else 0
                jd_skills = get_jd_required_skills(batch_jd) if batch_jd.strip() else []
                skill_score, _, _ = compute_skill_match(skills, jd_skills)
                overall = min(100, round(sim * 0.5 + skill_score * 0.5, 1))
                verdict, _ = generate_verdict(overall)
                results.append({
                    "Rank": 0,
                    "Name": name,
                    "Email": email,
                    "Overall Score": overall,
                    "JD Match": sim,
                    "Skills Found": len(skills),
                    "Verdict": verdict
                })
            except Exception as e:
                results.append({"Rank": 0, "Name": f.name, "Email": "Error", "Overall Score": 0, "JD Match": 0, "Skills Found": 0, "Verdict": "Error"})
            prog.progress((i + 1) / len(batch_files))

        prog.empty()
        results.sort(key=lambda x: x["Overall Score"], reverse=True)
        for i, r in enumerate(results):
            r["Rank"] = f"#{i+1}"

        df = pd.DataFrame(results)
        st.markdown("<div class='section-title'>Ranked Results</div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)

        csv = df.to_csv(index=False)
        st.download_button("📥 Download CSV Report", data=csv, file_name="batch_screening_results.csv", mime="text/csv", use_container_width=True)

# ─────────────────────────────────────────────
#  PAGE: HOW IT WORKS
# ─────────────────────────────────────────────
elif "How" in page:
    st.markdown("""
    <div class='hero-header'>
        <div class='hero-badge'>✦ Documentation</div>
        <div class='hero-title'>How It Works</div>
        <div class='hero-sub'>The AI/ML pipeline behind the screener</div>
    </div>
    """, unsafe_allow_html=True)

    steps = [
        ("01", "📄 Resume Parsing", "pdfplumber extracts text from PDF. docx2txt handles Word files. Regex cleans and normalizes the text."),
        ("02", "🔍 Information Extraction", "Regex patterns extract Name, Email, Phone. NLP heuristics detect Education level and Years of Experience."),
        ("03", "🧠 Skill Detection", "Pattern matching against a curated database of 100+ industry skills across 5 categories."),
        ("04", "📊 TF-IDF Similarity", "scikit-learn TF-IDF vectorizer converts resume & JD text to vectors. Cosine Similarity measures how closely they match."),
        ("05", "🎯 Score Calculation", "Weighted formula: 40% JD Match + 40% Skill Match + 10% Education + 10% Experience = Overall Score"),
        ("06", "💡 AI Recommendations", "Rule-based expert system generates personalized suggestions to improve the resume.")
    ]

    for step in steps:
        num, title, desc = step
        st.markdown(f"""
        <div class='info-box' style='display:flex;gap:20px;align-items:flex-start'>
            <div style='font-family:Syne,sans-serif;font-size:1.8rem;font-weight:800;
            color:rgba(99,102,241,0.3);line-height:1;flex-shrink:0'>{num}</div>
            <div>
                <div style='font-family:Syne,sans-serif;font-size:0.95rem;font-weight:700;
                color:#E8E8F0;margin-bottom:6px'>{title}</div>
                <div style='color:#6B7280;font-size:0.85rem;line-height:1.7'>{desc}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div class='section-title'>Tech Stack</div>", unsafe_allow_html=True)
    tech = [
        ("🐍 Python 3.10+", "Core language"),
        ("🎈 Streamlit", "Web UI framework"),
        ("🧬 scikit-learn", "TF-IDF + Cosine Similarity"),
        ("📄 pdfplumber", "PDF text extraction"),
        ("📝 docx2txt", "DOCX text extraction"),
        ("📊 Plotly", "Interactive charts"),
        ("🐼 Pandas + NumPy", "Data processing"),
        ("🔤 Regex", "Pattern matching & NLP")
    ]
    t1, t2 = st.columns(2)
    for i, (tech_name, tech_desc) in enumerate(tech):
        col = t1 if i % 2 == 0 else t2
        with col:
            st.markdown(f"""
            <div class='info-box' style='margin-bottom:8px'>
                <span style='color:#A78BFA;font-size:0.9rem'>{tech_name}</span>
                <span style='color:#4B5563;font-size:0.8rem;float:right'>{tech_desc}</span>
            </div>
            """, unsafe_allow_html=Trueimport streamlit as st
import pdfplumber
import docx2txt
import re
import json
import time
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ResumeAI — Smart Resume Screener",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>

* { font-family: 'DM Mono', monospace; }

/* Dark background */
.stApp {
    background: #0A0A0F;
    color: #E8E8F0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0F0F1A !important;
    border-right: 1px solid #1E1E2E;
}

/* Main header */
.hero-header {
    background: linear-gradient(135deg, #0F0F1A 0%, #1A0A2E 50%, #0A1A2E 100%);
    border: 1px solid #2A2A4A;
    border-radius: 16px;
    padding: 40px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}

.hero-header::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle at 60% 40%, rgba(99,102,241,0.08) 0%, transparent 60%),
                radial-gradient(circle at 20% 80%, rgba(16,185,129,0.06) 0%, transparent 50%);
    pointer-events: none;
}

.hero-title {
    font-family: 'Syne', sans-serif !important;
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #A78BFA, #34D399, #60A5FA);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.1;
}

.hero-sub {
    color: #6B7280;
    font-size: 0.95rem;
    margin-top: 8px;
    letter-spacing: 1px;
}

.hero-badge {
    display: inline-block;
    background: rgba(99,102,241,0.15);
    border: 1px solid rgba(99,102,241,0.3);
    color: #A78BFA;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 16px;
}

/* Score card */
.score-card {
    background: linear-gradient(135deg, #0F0F1A, #1A1A2E);
    border: 1px solid #2A2A4A;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    transition: all 0.3s ease;
}

.score-card:hover { border-color: #6366F1; transform: translateY(-2px); }

.score-number {
    font-family: 'Syne', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    line-height: 1;
}

.score-label {
    color: #6B7280;
    font-size: 0.75rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 8px;
}

/* Skill tags */
.skill-tag-found {
    display: inline-block;
    background: rgba(16,185,129,0.15);
    border: 1px solid rgba(16,185,129,0.4);
    color: #34D399;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.78rem;
    margin: 3px;
}

.skill-tag-missing {
    display: inline-block;
    background: rgba(239,68,68,0.12);
    border: 1px solid rgba(239,68,68,0.3);
    color: #F87171;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.78rem;
    margin: 3px;
}

.skill-tag-neutral {
    display: inline-block;
    background: rgba(107,114,128,0.15);
    border: 1px solid rgba(107,114,128,0.3);
    color: #9CA3AF;
    padding: 4px 12px;
    border-radius: 6px;
    font-size: 0.78rem;
    margin: 3px;
}

/* Section headers */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #E8E8F0;
    letter-spacing: 1px;
    text-transform: uppercase;
    border-left: 3px solid #6366F1;
    padding-left: 12px;
    margin: 24px 0 16px;
}

/* Recommendation card */
.rec-card {
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 10px;
}

.rec-card.warning {
    background: rgba(245,158,11,0.08);
    border-color: rgba(245,158,11,0.25);
}

.rec-card.success {
    background: rgba(16,185,129,0.08);
    border-color: rgba(16,185,129,0.25);
}

/* Info boxes */
.info-box {
    background: #0F0F1A;
    border: 1px solid #1E1E2E;
    border-radius: 10px;
    padding: 20px;
    margin-bottom: 12px;
}

/* Verdict banner */
.verdict-hire {
    background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(16,185,129,0.05));
    border: 1px solid rgba(16,185,129,0.4);
    border-radius: 12px;
    padding: 20px 28px;
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #34D399;
    text-align: center;
}

.verdict-maybe {
    background: linear-gradient(135deg, rgba(245,158,11,0.15), rgba(245,158,11,0.05));
    border: 1px solid rgba(245,158,11,0.4);
    border-radius: 12px;
    padding: 20px 28px;
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #FCD34D;
    text-align: center;
}

.verdict-pass {
    background: linear-gradient(135deg, rgba(239,68,68,0.15), rgba(239,68,68,0.05));
    border: 1px solid rgba(239,68,68,0.4);
    border-radius: 12px;
    padding: 20px 28px;
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #F87171;
    text-align: center;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 28px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.85rem !important;
    letter-spacing: 1px !important;
    transition: all 0.3s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(99,102,241,0.35) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #0F0F1A !important;
    border: 2px dashed #2A2A4A !important;
    border-radius: 12px !important;
}

/* Text area */
.stTextArea textarea {
    background: #0F0F1A !important;
    border: 1px solid #2A2A4A !important;
    color: #E8E8F0 !important;
    border-radius: 8px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.85rem !important;
}

/* Metric */
[data-testid="stMetric"] {
    background: #0F0F1A;
    border: 1px solid #1E1E2E;
    border-radius: 10px;
    padding: 12px 16px;
}

/* Progress bar */
.stProgress > div > div {
    background: linear-gradient(90deg, #6366F1, #34D399) !important;
    border-radius: 10px !important;
}

/* Hide streamlit default elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0A0A0F; }
::-webkit-scrollbar-thumb { background: #2A2A4A; border-radius: 4px; }

/* Divider */
hr { border-color: #1E1E2E !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #0F0F1A;
    border-radius: 8px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #6B7280;
    border-radius: 6px;
    font-family: 'DM Mono', monospace;
    font-size: 0.82rem;
    letter-spacing: 1px;
}
.stTabs [aria-selected="true"] {
    background: rgba(99,102,241,0.2) !important;
    color: #A78BFA !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SKILL CATEGORIES DATABASE
# ─────────────────────────────────────────────
SKILL_DB = {
    "Programming": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "kotlin", "swift", "ruby", "php", "scala", "r", "matlab", "dart", "perl"
    ],
    "AI / ML": [
        "machine learning", "deep learning", "neural network", "nlp", "computer vision",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "xgboost",
        "lightgbm", "huggingface", "transformers", "bert", "gpt", "llm",
        "reinforcement learning", "generative ai", "langchain", "opencv"
    ],
    "Data": [
        "pandas", "numpy", "matplotlib", "seaborn", "plotly", "tableau", "power bi",
        "excel", "sql", "mysql", "postgresql", "mongodb", "hadoop", "spark",
        "kafka", "airflow", "dbt", "data analysis", "data visualization",
        "feature engineering", "eda", "etl"
    ],
    "Web / Cloud": [
        "react", "next.js", "vue", "angular", "node.js", "express", "django",
        "flask", "fastapi", "html", "css", "rest api", "graphql", "docker",
        "kubernetes", "aws", "gcp", "azure", "ci/cd", "git", "github",
        "linux", "redis", "firebase", "vercel", "streamlit"
    ],
    "Soft Skills": [
        "leadership", "communication", "teamwork", "problem solving", "project management",
        "agile", "scrum", "analytical", "research", "presentation", "collaboration",
        "critical thinking", "time management"
    ]
}

ALL_SKILLS = [skill for category in SKILL_DB.values() for skill in category]

# ─────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def extract_text_from_docx(file):
    return docx2txt.process(file)

def extract_text(file):
    if file.name.endswith(".pdf"):
        return extract_text_from_pdf(file)
    elif file.name.endswith(".docx"):
        return extract_text_from_docx(file)
    elif file.name.endswith(".txt"):
        return str(file.read(), "utf-8")
    return ""

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s\+\#]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_email(text):
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    matches = re.findall(pattern, text)
    return matches[0] if matches else "Not Found"

def extract_phone(text):
    pattern = r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}'
    matches = re.findall(pattern, text)
    return matches[0] if matches else "Not Found"

def extract_name(text):
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        if len(line.split()) <= 4 and len(line) > 3 and not any(c in line for c in ['@', ':', '/']):
            if re.match(r'^[A-Za-z\s\.]+$', line):
                return line.title()
    return "Not Detected"

def extract_experience_years(text):
    patterns = [
        r'(\d+)\+?\s*years?\s+of\s+experience',
        r'(\d+)\+?\s*years?\s+experience',
        r'experience\s+of\s+(\d+)\+?\s*years?',
        r'(\d+)\+?\s*yrs?\s+of\s+experience',
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return int(match.group(1))
    
    # Count job entries as proxy
    job_patterns = len(re.findall(r'\b(20\d\d)\b', text))
    if job_patterns >= 4:
        return 3
    elif job_patterns >= 2:
        return 1
    return 0

def extract_education(text):
    degrees = {
        "PhD": ["phd", "ph.d", "doctorate", "doctoral"],
        "Masters": ["master", "m.tech", "m.sc", "mca", "mba", "m.e", "ms "],
        "Bachelors": ["bachelor", "b.tech", "b.sc", "bca", "b.e", "be ", "b.com", "bba"],
        "Diploma": ["diploma", "polytechnic"],
        "12th": ["12th", "hsc", "higher secondary", "intermediate"],
        "10th": ["10th", "ssc", "matriculation", "secondary school"]
    }
    text_lower = text.lower()
    found = []
    for degree, keywords in degrees.items():
        if any(kw in text_lower for kw in keywords):
            found.append(degree)
    return found if found else ["Not Detected"]

def find_skills_in_text(text, skill_list):
    text_lower = clean_text(text)
    found = []
    for skill in skill_list:
        if re.search(r'\b' + re.escape(skill.lower()) + r'\b', text_lower):
            found.append(skill)
    return found

def calculate_similarity(resume_text, jd_text):
    if not jd_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    try:
        tfidf_matrix = vectorizer.fit_transform([clean_text(resume_text), clean_text(jd_text)])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(float(similarity) * 100, 1)
    except:
        return 0.0

def get_jd_required_skills(jd_text):
    return find_skills_in_text(jd_text, ALL_SKILLS)

def compute_skill_match(resume_skills, jd_skills):
    if not jd_skills:
        return 0, [], []
    found = [s for s in jd_skills if s in resume_skills]
    missing = [s for s in jd_skills if s not in resume_skills]
    score = round(len(found) / len(jd_skills) * 100, 1)
    return score, found, missing

def generate_verdict(overall_score):
    if overall_score >= 75:
        return "STRONG HIRE ✅", "hire"
    elif overall_score >= 55:
        return "CONSIDER 🤔", "maybe"
    else:
        return "NOT RECOMMENDED ❌", "pass"

def generate_recommendations(resume_text, missing_skills, skill_score, sim_score, exp_years):
    recs = []
    text_lower = resume_text.lower()

    if missing_skills:
        top_missing = missing_skills[:5]
        recs.append(("warning", f"🔧 Add missing skills: {', '.join(top_missing)}"))

    if sim_score < 50:
        recs.append(("warning", "📝 Resume language doesn't closely match the job description. Use more keywords from JD."))

    if "github" not in text_lower and "gitlab" not in text_lower:
        recs.append(("info", "🔗 Add GitHub/GitLab profile link to showcase your work."))

    if "project" not in text_lower:
        recs.append(("warning", "📁 No projects section detected. Add 2-3 relevant projects."))

    if "internship" not in text_lower and "experience" not in text_lower and exp_years == 0:
        recs.append(("warning", "💼 No experience detected. Add internships, freelance, or project experience."))

    if len(resume_text) < 500:
        recs.append(("warning", "📄 Resume seems too short. Add more details about your experience and skills."))

    if skill_score >= 80:
        recs.append(("success", "🏆 Excellent skill match! Your skillset aligns very well with the JD."))

    if "certification" not in text_lower and "certified" not in text_lower:
        recs.append(("info", "🎓 Consider adding relevant certifications (Coursera, Google, AWS, etc.)"))

    if not recs:
        recs.append(("success", "✨ Resume looks great! Minor tweaks can make it even stronger."))

    return recs

def score_color(score):
    if score >= 75: return "#34D399"
    elif score >= 50: return "#FCD34D"
    else: return "#F87171"

# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:20px 0 10px'>
        <div style='font-family:Syne,sans-serif;font-size:1.6rem;font-weight:800;
        background:linear-gradient(135deg,#A78BFA,#34D399);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;
        background-clip:text;'>ResumeAI</div>
        <div style='color:#6B7280;font-size:0.7rem;letter-spacing:2px;margin-top:4px'>
        SMART SCREENING SYSTEM</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("<div style='color:#9CA3AF;font-size:0.75rem;letter-spacing:1px;text-transform:uppercase;margin-bottom:8px'>Navigation</div>", unsafe_allow_html=True)
    
    page = st.radio("", ["🎯  Screener", "📊  Batch Analysis", "📖  How It Works"], label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("""
    <div style='background:rgba(99,102,241,0.1);border:1px solid rgba(99,102,241,0.2);
    border-radius:8px;padding:14px;'>
        <div style='color:#A78BFA;font-size:0.75rem;letter-spacing:1px;
        text-transform:uppercase;margin-bottom:8px'>Scoring Logic</div>
        <div style='color:#9CA3AF;font-size:0.78rem;line-height:1.8'>
        🧠 TF-IDF Similarity: 40%<br>
        🔧 Skill Match: 40%<br>
        🎓 Education Bonus: 10%<br>
        💼 Experience Bonus: 10%
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("""
    <div style='color:#4B5563;font-size:0.72rem;text-align:center;line-height:1.8'>
    Built with Python · Streamlit<br>scikit-learn · pdfplumber<br>
    <span style='color:#6366F1'>Internship Portfolio Project</span>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  PAGE: SCREENER
# ─────────────────────────────────────────────
if "Screener" in page:
    
    # HERO
    st.markdown("""
    <div class='hero-header'>
        <div class='hero-badge'>✦ AI-Powered · NLP · ML</div>
        <div class='hero-title'>Resume Screener AI</div>
        <div class='hero-sub'>Upload resume → Paste job description → Get instant AI analysis</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("<div class='section-title'>Upload Resume</div>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Drop PDF, DOCX or TXT file",
            type=["pdf", "docx", "txt"],
            help="Supports PDF, Word Document, and plain text files"
        )

        st.markdown("<div class='section-title'>Job Description</div>", unsafe_allow_html=True)
        jd_text = st.text_area(
            "Paste the Job Description here",
            height=220,
            placeholder="Paste the complete job description here...\n\nExample:\nWe are looking for a Python developer with experience in Machine Learning, TensorFlow, and data analysis. The candidate should know scikit-learn, pandas, and have worked on real-world ML projects...",
            label_visibility="collapsed"
        )

        analyze_btn = st.button("⚡  ANALYZE RESUME", use_container_width=True)

    with col2:
        st.markdown("<div class='section-title'>Quick Stats</div>", unsafe_allow_html=True)

        if not uploaded_file:
            st.markdown("""
            <div style='background:#0F0F1A;border:1px dashed #2A2A4A;border-radius:12px;
            padding:48px;text-align:center;color:#4B5563'>
                <div style='font-size:3rem;margin-bottom:12px'>📄</div>
                <div style='font-family:Syne,sans-serif;font-size:1rem;color:#6B7280'>
                Upload a resume to see analysis</div>
                <div style='font-size:0.78rem;margin-top:8px'>Supports PDF · DOCX · TXT</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Quick preview stats
            try:
                resume_text = extract_text(uploaded_file)
                uploaded_file.seek(0)
                
                name = extract_name(resume_text)
                email = extract_email(resume_text)
                phone = extract_phone(resume_text)
                education = extract_education(resume_text)
                exp = extract_experience_years(resume_text)
                skills_found = find_skills_in_text(resume_text, ALL_SKILLS)
                word_count = len(resume_text.split())

                st.markdown(f"""
                <div class='info-box'>
                    <div style='color:#A78BFA;font-size:0.7rem;letter-spacing:2px;text-transform:uppercase;margin-bottom:14px'>
                    Candidate Info</div>
                    <div style='display:grid;gap:10px'>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Name</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{name}</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Email</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{email[:30]}...</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Phone</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{phone}</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Education</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{', '.join(education[:2])}</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Experience</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{exp}+ years</span>
                    </div>
                    <div style='display:flex;justify-content:space-between'>
                        <span style='color:#6B7280;font-size:0.82rem'>Word Count</span>
                        <span style='color:#E8E8F0;font-size:0.82rem'>{word_count:,} words</span>
                    </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Skills found preview
                st.markdown("<div style='color:#6B7280;font-size:0.75rem;letter-spacing:1px;margin:16px 0 8px'>DETECTED SKILLS PREVIEW</div>", unsafe_allow_html=True)
                if skills_found:
                    tags_html = " ".join([f"<span class='skill-tag-found'>{s}</span>" for s in skills_found[:12]])
                    if len(skills_found) > 12:
                        tags_html += f"<span class='skill-tag-neutral'>+{len(skills_found)-12} more</span>"
                    st.markdown(tags_html, unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#6B7280;font-size:0.82rem'>No standard skills detected. Check resume format.</span>", unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Error reading file: {e}")

    # ── ANALYSIS RESULTS ──────────────────────
    if analyze_btn and uploaded_file:
        uploaded_file.seek(0)
        
        with st.spinner("🧠 AI is analyzing the resume..."):
            progress = st.progress(0)
            for i in range(100):
                time.sleep(0.015)
                progress.progress(i + 1)
            
            resume_text = extract_text(uploaded_file)
            
            if not resume_text.strip():
                st.error("❌ Could not extract text from resume. Try a different format.")
                st.stop()

            # Extract all info
            name = extract_name(resume_text)
            email = extract_email(resume_text)
            phone = extract_phone(resume_text)
            education = extract_education(resume_text)
            exp_years = extract_experience_years(resume_text)
            resume_skills = find_skills_in_text(resume_text, ALL_SKILLS)
            
            # Scores
            sim_score = calculate_similarity(resume_text, jd_text) if jd_text.strip() else 0
            jd_skills = get_jd_required_skills(jd_text) if jd_text.strip() else []
            skill_score, matched_skills, missing_skills = compute_skill_match(resume_skills, jd_skills)

            # Education bonus
            edu_bonus = 0
            edu_str = " ".join(education).lower()
            if "phd" in edu_str: edu_bonus = 10
            elif "masters" in edu_str: edu_bonus = 8
            elif "bachelors" in edu_str: edu_bonus = 6
            elif "diploma" in edu_str: edu_bonus = 3

            # Exp bonus
            exp_bonus = min(10, exp_years * 2)

            # Overall score
            if jd_text.strip():
                overall = round(sim_score * 0.40 + skill_score * 0.40 + edu_bonus + exp_bonus, 1)
            else:
                overall = round(len(resume_skills) * 2.5 + edu_bonus + exp_bonus, 1)
            overall = min(100, overall)

            verdict_text, verdict_type = generate_verdict(overall)
            recommendations = generate_recommendations(resume_text, missing_skills, skill_score, sim_score, exp_years)

        progress.empty()
        st.success("✅ Analysis complete!")
        st.markdown("---")

        # ── VERDICT ─────────────────────────
        st.markdown(f"<div class='verdict-{verdict_type}'>{verdict_text}</div>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        # ── SCORE CARDS ─────────────────────
        sc1, sc2, sc3, sc4 = st.columns(4)
        
        with sc1:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:{score_color(overall)}'>{overall}%</div>
                <div class='score-label'>Overall Score</div>
            </div>""", unsafe_allow_html=True)
        
        with sc2:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:{score_color(sim_score)}'>{sim_score}%</div>
                <div class='score-label'>JD Match</div>
            </div>""", unsafe_allow_html=True)
        
        with sc3:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:{score_color(skill_score)}'>{skill_score}%</div>
                <div class='score-label'>Skill Match</div>
            </div>""", unsafe_allow_html=True)
        
        with sc4:
            st.markdown(f"""
            <div class='score-card'>
                <div class='score-number' style='color:#A78BFA'>{len(resume_skills)}</div>
                <div class='score-label'>Skills Found</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── TABS ────────────────────────────
        tab1, tab2, tab3, tab4 = st.tabs(["📊 SKILLS ANALYSIS", "🎯 JD MATCHING", "📈 CHARTS", "💡 RECOMMENDATIONS"])

        with tab1:
            # Skills by category
            st.markdown("<div class='section-title'>Skills by Category</div>", unsafe_allow_html=True)
            
            for cat_name, cat_skills in SKILL_DB.items():
                found_in_cat = [s for s in resume_skills if s in cat_skills]
                if found_in_cat:
                    st.markdown(f"<div style='color:#6B7280;font-size:0.72rem;letter-spacing:1px;text-transform:uppercase;margin:12px 0 6px'>{cat_name}</div>", unsafe_allow_html=True)
                    tags = " ".join([f"<span class='skill-tag-found'>{s}</span>" for s in found_in_cat])
                    st.markdown(tags, unsafe_allow_html=True)
            
            if jd_skills:
                st.markdown("<div class='section-title'>Missing JD Skills</div>", unsafe_allow_html=True)
                if missing_skills:
                    tags = " ".join([f"<span class='skill-tag-missing'>{s}</span>" for s in missing_skills])
                    st.markdown(tags, unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#34D399;font-size:0.9rem'>✅ All required skills found!</span>", unsafe_allow_html=True)

        with tab2:
            if not jd_text.strip():
                st.markdown("<div style='text-align:center;color:#4B5563;padding:40px'>Paste a Job Description to see JD matching analysis</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='section-title'>JD Required Skills</div>", unsafe_allow_html=True)
                if jd_skills:
                    for s in jd_skills:
                        cls = "skill-tag-found" if s in resume_skills else "skill-tag-missing"
                        label = "✓" if s in resume_skills else "✗"
                        st.markdown(f"<span class='{cls}'>{label} {s}</span>", unsafe_allow_html=True)
                else:
                    st.markdown("<span style='color:#6B7280'>No standard skills detected in JD.</span>", unsafe_allow_html=True)
                
                st.markdown("<div class='section-title'>Matched Skills</div>", unsafe_allow_html=True)
                if matched_skills:
                    tags = " ".join([f"<span class='skill-tag-found'>{s}</span>" for s in matched_skills])
                    st.markdown(tags, unsafe_allow_html=True)

        with tab3:
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                # Radar chart
                categories_list = list(SKILL_DB.keys())
                values = []
                for cat_skills in SKILL_DB.values():
                    found_n = len([s for s in resume_skills if s in cat_skills])
                    total_n = len(cat_skills)
                    values.append(round(found_n / total_n * 100, 1))

                fig_radar = go.Figure()
                fig_radar.add_trace(go.Scatterpolar(
                    r=values + [values[0]],
                    theta=categories_list + [categories_list[0]],
                    fill='toself',
                    fillcolor='rgba(99,102,241,0.2)',
                    line=dict(color='#6366F1', width=2),
                    name='Skill Coverage'
                ))
                fig_radar.update_layout(
                    polar=dict(
                        radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(color='#6B7280', size=9), gridcolor='#1E1E2E'),
                        angularaxis=dict(tickfont=dict(color='#E8E8F0', size=10), gridcolor='#1E1E2E'),
                        bgcolor='rgba(0,0,0,0)'
                    ),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    showlegend=False,
                    title=dict(text="Skill Coverage Radar", font=dict(color='#E8E8F0', size=13), x=0.5),
                    height=320,
                    margin=dict(t=50, b=20, l=20, r=20)
                )
                st.plotly_chart(fig_radar, use_container_width=True)

            with chart_col2:
                # Score breakdown bar chart
                labels_bar = ['Overall', 'JD Match', 'Skill Match']
                scores_bar = [overall, sim_score, skill_score]
                colors_bar = [score_color(s) for s in scores_bar]

                fig_bar = go.Figure(go.Bar(
                    x=labels_bar,
                    y=scores_bar,
                    marker_color=colors_bar,
                    text=[f"{s}%" for s in scores_bar],
                    textposition='outside',
                    textfont=dict(color='#E8E8F0', size=11)
                ))
                fig_bar.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#E8E8F0'),
                    yaxis=dict(range=[0, 110], gridcolor='#1E1E2E', tickfont=dict(color='#6B7280')),
                    xaxis=dict(tickfont=dict(color='#E8E8F0', size=11)),
                    title=dict(text="Score Breakdown", font=dict(color='#E8E8F0', size=13), x=0.5),
                    height=320,
                    margin=dict(t=50, b=20, l=20, r=20),
                    showlegend=False
                )
                st.plotly_chart(fig_bar, use_container_width=True)

            # Skills per category bar
            cat_counts = {cat: len([s for s in resume_skills if s in skills]) for cat, skills in SKILL_DB.items()}
            fig_cat = px.bar(
                x=list(cat_counts.keys()),
                y=list(cat_counts.values()),
                color=list(cat_counts.values()),
                color_continuous_scale=["#6366F1", "#34D399"],
                labels={"x": "Category", "y": "Skills Found", "color": "Count"}
            )
            fig_cat.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#E8E8F0'),
                xaxis=dict(tickfont=dict(color='#E8E8F0'), gridcolor='rgba(0,0,0,0)'),
                yaxis=dict(tickfont=dict(color='#6B7280'), gridcolor='#1E1E2E'),
                title=dict(text="Skills Found Per Category", font=dict(color='#E8E8F0', size=13), x=0.5),
                height=280,
                margin=dict(t=50, b=20, l=20, r=20),
                coloraxis_showscale=False
            )
            st.plotly_chart(fig_cat, use_container_width=True)

        with tab4:
            st.markdown("<div class='section-title'>AI Recommendations</div>", unsafe_allow_html=True)
            for rec_type, rec_text in recommendations:
                st.markdown(f"<div class='rec-card {rec_type}'><span style='font-size:0.88rem'>{rec_text}</span></div>", unsafe_allow_html=True)

            # Save report
            st.markdown("<div class='section-title'>Export Report</div>", unsafe_allow_html=True)
            report = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "candidate": {"name": name, "email": email, "phone": phone, "education": education, "experience_years": exp_years},
                "scores": {"overall": overall, "jd_match": sim_score, "skill_match": skill_score},
                "verdict": verdict_text,
                "skills_found": resume_skills,
                "missing_skills": missing_skills,
                "recommendations": [r[1] for r in recommendations]
            }
            st.download_button(
                "📥 Download JSON Report",
                data=json.dumps(report, indent=2),
                file_name=f"resume_analysis_{name.replace(' ','_')}.json",
                mime="application/json",
                use_container_width=True
            )

    elif analyze_btn and not uploaded_file:
        st.warning("⚠️ Please upload a resume first!")

# ─────────────────────────────────────────────
#  PAGE: BATCH ANALYSIS
# ─────────────────────────────────────────────
elif "Batch" in page:
    st.markdown("""
    <div class='hero-header'>
        <div class='hero-badge'>✦ Multi-Resume · Ranking</div>
        <div class='hero-title'>Batch Screener</div>
        <div class='hero-sub'>Upload multiple resumes and rank them against one job description</div>
    </div>
    """, unsafe_allow_html=True)

    batch_files = st.file_uploader("Upload Multiple Resumes", type=["pdf", "docx", "txt"], accept_multiple_files=True)
    batch_jd = st.text_area("Job Description", height=150, placeholder="Paste job description here...")

    if st.button("⚡ ANALYZE ALL RESUMES", use_container_width=True) and batch_files:
        results = []
        prog = st.progress(0)

        for i, f in enumerate(batch_files):
            try:
                text = extract_text(f)
                name = extract_name(text)
                email = extract_email(text)
                skills = find_skills_in_text(text, ALL_SKILLS)
                sim = calculate_similarity(text, batch_jd) if batch_jd.strip() else 0
                jd_skills = get_jd_required_skills(batch_jd) if batch_jd.strip() else []
                skill_score, _, _ = compute_skill_match(skills, jd_skills)
                overall = min(100, round(sim * 0.5 + skill_score * 0.5, 1))
                verdict, _ = generate_verdict(overall)
                results.append({
                    "Rank": 0,
                    "Name": name,
                    "Email": email,
                    "Overall Score": overall,
                    "JD Match": sim,
                    "Skills Found": len(skills),
                    "Verdict": verdict
                })
            except Exception as e:
                results.append({"Rank": 0, "Name": f.name, "Email": "Error", "Overall Score": 0, "JD Match": 0, "Skills Found": 0, "Verdict": "Error"})
            prog.progress((i + 1) / len(batch_files))

        prog.empty()
        results.sort(key=lambda x: x["Overall Score"], reverse=True)
        for i, r in enumerate(results):
            r["Rank"] = f"#{i+1}"

        df = pd.DataFrame(results)
        st.markdown("<div class='section-title'>Ranked Results</div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)

        csv = df.to_csv(index=False)
        st.download_button("📥 Download CSV Report", data=csv, file_name="batch_screening_results.csv", mime="text/csv", use_container_width=True)

# ─────────────────────────────────────────────
#  PAGE: HOW IT WORKS
# ─────────────────────────────────────────────
elif "How" in page:
    st.markdown("""
    <div class='hero-header'>
        <div class='hero-badge'>✦ Documentation</div>
        <div class='hero-title'>How It Works</div>
        <div class='hero-sub'>The AI/ML pipeline behind the screener</div>
    </div>
    """, unsafe_allow_html=True)

    steps = [
        ("01", "📄 Resume Parsing", "pdfplumber extracts text from PDF. docx2txt handles Word files. Regex cleans and normalizes the text."),
        ("02", "🔍 Information Extraction", "Regex patterns extract Name, Email, Phone. NLP heuristics detect Education level and Years of Experience."),
        ("03", "🧠 Skill Detection", "Pattern matching against a curated database of 100+ industry skills across 5 categories."),
        ("04", "📊 TF-IDF Similarity", "scikit-learn TF-IDF vectorizer converts resume & JD text to vectors. Cosine Similarity measures how closely they match."),
        ("05", "🎯 Score Calculation", "Weighted formula: 40% JD Match + 40% Skill Match + 10% Education + 10% Experience = Overall Score"),
        ("06", "💡 AI Recommendations", "Rule-based expert system generates personalized suggestions to improve the resume.")
    ]

    for step in steps:
        num, title, desc = step
        st.markdown(f"""
        <div class='info-box' style='display:flex;gap:20px;align-items:flex-start'>
            <div style='font-family:Syne,sans-serif;font-size:1.8rem;font-weight:800;
            color:rgba(99,102,241,0.3);line-height:1;flex-shrink:0'>{num}</div>
            <div>
                <div style='font-family:Syne,sans-serif;font-size:0.95rem;font-weight:700;
                color:#E8E8F0;margin-bottom:6px'>{title}</div>
                <div style='color:#6B7280;font-size:0.85rem;line-height:1.7'>{desc}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div class='section-title'>Tech Stack</div>", unsafe_allow_html=True)
    tech = [
        ("🐍 Python 3.10+", "Core language"),
        ("🎈 Streamlit", "Web UI framework"),
        ("🧬 scikit-learn", "TF-IDF + Cosine Similarity"),
        ("📄 pdfplumber", "PDF text extraction"),
        ("📝 docx2txt", "DOCX text extraction"),
        ("📊 Plotly", "Interactive charts"),
        ("🐼 Pandas + NumPy", "Data processing"),
        ("🔤 Regex", "Pattern matching & NLP")
    ]
    t1, t2 = st.columns(2)
    for i, (tech_name, tech_desc) in enumerate(tech):
        col = t1 if i % 2 == 0 else t2
        with col:
            st.markdown(f"""
            <div class='info-box' style='margin-bottom:8px'>
                <span style='color:#A78BFA;font-size:0.9rem'>{tech_name}</span>
                <span style='color:#4B5563;font-size:0.8rem;float:right'>{tech_desc}</span>
            </div>
            """, unsafe_allow_html=True)

