# 🎯 ResumeAI — Smart Resume Screener
> AI-powered resume screening tool built with Python, Streamlit & scikit-learn

## ✨ Features

| Feature | Description |
|---|---|
| 📄 Resume Parser | PDF, DOCX, TXT support via pdfplumber & docx2txt |
| 🧠 TF-IDF Matching | Cosine similarity between resume & job description |
| 🔧 Skill Detection | 100+ skills across 5 categories |
| 📊 Visual Charts | Radar chart, bar graphs via Plotly |
| 📦 Batch Screening | Rank multiple resumes at once |
| 💡 AI Recommendations | Personalized improvement suggestions |
| 📥 Export Reports | JSON & CSV download |

## 🧠 AI/ML Pipeline

```
Resume (PDF/DOCX) ──► Text Extraction ──► NLP Cleaning
                                               │
Job Description ──► TF-IDF Vectorizer ◄────────┤
                         │                     │
                    Cosine Similarity      Skill Match
                         │                     │
                    ─────▼─────────────────────▼─────
                         WEIGHTED SCORE FORMULA
                    40% JD Match + 40% Skills + 20% Bonus
                         │
                    ─────▼──────
                    VERDICT + RECOMMENDATIONS
```

## 🚀 Run Locally

```bash
# 1. Clone / download the folder
cd resume-screener

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```
Opens at: http://localhost:8501

## ☁️ Deploy on Streamlit Cloud (FREE)

1. Push this folder to **GitHub**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **"New app"**
4. Select your GitHub repo
5. Set **Main file path:** `app.py`
6. Click **"Deploy!"** ✅

Your app goes live at: `https://yourname-resumeai.streamlit.app`

## 📁 File Structure

```
resume-screener/
├── app.py              # Main Streamlit app (all logic + UI)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## 🎯 Scoring Formula

```python
Overall Score = (
    TF-IDF Cosine Similarity  × 0.40  +   # JD match
    Skill Match Score          × 0.40  +   # Skills overlap
    Education Bonus            × 0.10  +   # PhD=10, Masters=8, Bachelors=6
    Experience Bonus           × 0.10       # 2pts per year, max 10
)
```

## 💡 Key Tech Used

- **scikit-learn** — TF-IDF Vectorizer + Cosine Similarity
- **pdfplumber** — PDF text extraction
- **docx2txt** — Word document parsing  
- **Plotly** — Interactive radar + bar charts
- **Streamlit** — Web UI (zero HTML/CSS needed)
- **Regex** — Email, phone, name extraction

## 📸 Pages

1. **Screener** — Single resume analysis with full breakdown
2. **Batch Analysis** — Multi-resume ranking + CSV export
3. **How It Works** — Documentation of the ML pipeline

---
Built for **Internship Portfolio** | Python + AI/ML + Streamlit
