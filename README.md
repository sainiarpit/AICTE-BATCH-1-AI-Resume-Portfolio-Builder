# 📄 AI Resume & Portfolio Builder

A Python application that takes a student's raw profile data and automatically generates three polished, tailored career documents:

- **Resume** — ATS-friendly `.docx` with AI-written bullet points
- **Cover Letter** — personalised `.docx` referencing the target role and skills
- **Portfolio Page** — single-file `.html` site ready to open in any web browser

Two modes:

| Mode | Requirement | Description |
|------|------------|-------------|
| **Online** | `ANTHROPIC_API_KEY` | Uses Claude to write all content — highly tailored to the target job |
| **Offline** | Nothing | Rule-based generator, runs fully offline, great for demos and testing |

---

## 🗂 Project Structure

```
ai_resume_builder/
├── app.py                    # Streamlit web interface
├── main.py                   # Command-line entry point
├── requirements.txt
├── core/
│   ├── models.py             # StudentProfile, Project, Experience, etc.
│   ├── ai_engine.py          # Online (Claude) + offline (rule-based) generation
│   ├── resume_builder.py     # Generates .docx resume
│   ├── cover_letter_builder.py   # Generates .docx cover letter
│   └── portfolio_builder.py  # Renders .html portfolio with Jinja2
├── templates/
│   └── portfolio_template.html   # Dark-theme, modern portfolio template
├── sample_data/
│   └── sample_profile.json   # Built-in demo student profile
└── outputs/                  # All generated files go here
```

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit web app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.  
Click **Load Sample Profile** in the sidebar for an instant demo.

### 3. Or use the command line

```bash
# Demo mode — uses the built-in sample profile (no API key needed)
python main.py --demo

# Your own profile
python main.py --profile my_profile.json

# With Claude AI for better content
ANTHROPIC_API_KEY=sk-ant-... python main.py --profile my_profile.json
```

All outputs are saved to `./outputs/`.

---

## 📋 Profile JSON Format

```json
{
  "full_name": "Your Name",
  "email": "you@email.com",
  "phone": "+91 99999 00000",
  "location": "City, Country",
  "linkedin": "linkedin.com/in/yourprofile",
  "github": "github.com/yourusername",
  "summary_seed": "Write casually about yourself — AI will polish this.",
  "target_role": "Software Development Intern",
  "target_job_description": "(optional) paste the JD here",
  "education": [
    {
      "degree": "B.Tech, Computer Science",
      "institution": "Your College",
      "year": "2022–2026",
      "score": "8.5 CGPA"
    }
  ],
  "skills": ["Python", "React", "SQL", "Git"],
  "projects": [
    {
      "title": "My Project",
      "description": "what you built, in plain English",
      "tech_stack": ["Python", "FastAPI"],
      "link": "github.com/..."
    }
  ],
  "experience": [
    {
      "role": "Web Dev Intern",
      "organization": "Company Name",
      "duration": "Jun 2025 – Aug 2025",
      "description": "what you worked on"
    }
  ],
  "certifications": ["Course Name — Platform"],
  "achievements": ["Award or recognition"]
}
```

---

## 🛠 Technology Stack

| Layer | Tool |
|-------|------|
| UI / Web app | Streamlit |
| AI content generation | Anthropic Claude (`claude-sonnet-4-6`) |
| Resume & Cover letter export | python-docx |
| Portfolio rendering | Jinja2 |
| Offline fallback | Custom rule-based Python engine |

---

## 🔮 Future Scope

- ATS score checker — show match % against a job description
- LinkedIn / GitHub auto-import
- Multi-language resume generation
- Smart job/internship recommendations
- Voice-based profile input

---

## 📜 License

MIT — free to use, modify, and distribute.
