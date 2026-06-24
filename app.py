"""
app.py — Streamlit web interface for the AI Resume & Portfolio Builder.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.models import StudentProfile, Education, Project, Experience
from core.ai_engine import AIEngine
from core.resume_builder import build_resume
from core.cover_letter_builder import build_cover_letter
from core.portfolio_builder import build_portfolio

# ────────────────────────────────────────────
#  Page config
# ────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume & Portfolio Builder",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  .main .block-container { max-width: 900px; padding-top: 2rem; }
  h1 { font-size: 2rem !important; }
  .stTabs [data-baseweb="tab"] { font-size: 0.95rem; font-weight: 600; }
  .success-box {
    background: #e8f5e9; border-left: 4px solid #4caf50;
    padding: 14px 16px; border-radius: 6px; margin-top: 12px;
  }
  .stDownloadButton > button {
    background: #1e406b; color: white; border: none;
    padding: 10px 22px; font-weight: 600;
  }
  .stDownloadButton > button:hover { background: #2a5490; }
  
  /* Hide only the 'Deploy' button and the hamburger menu, keep the header for the sidebar toggle */
  div[data-testid="stAppDeployButton"] { display: none; }
  #MainMenu { visibility: hidden; }
  footer { visibility: hidden; }
  header { background-color: rgba(0,0,0,0); } /* Make header transparent but keep functional */

  /* Hide the dark/light mode toggle in the sidebar */
  div[data-testid="stSidebarNavItems"] { display: none; }
  button[data-testid="stBaseButton-headerNoPadding"] ~ div[data-testid="stThemeToggle"] { display: none; }
  div[data-testid="stThemeToggle"] { display: none; }
  [data-testid="stSidebarNavSeparator"] { display: none; }
</style>
""", unsafe_allow_html=True)


# ────────────────────────────────────────────
#  Sidebar — API key + Load sample
# ────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")
    st.divider()
    load_demo = st.button("📂 Load Sample Profile", use_container_width=True)
    st.caption("Loads a demo student profile so you can try the builder instantly.")


# ────────────────────────────────────────────
#  Helper: load sample profile
# ────────────────────────────────────────────
SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "sample_data", "sample_profile.json")

def _load_sample() -> dict:
    if os.path.isfile(SAMPLE_PATH):
        with open(SAMPLE_PATH) as f:
            return json.load(f)
    return {}

if "sample" not in st.session_state:
    st.session_state.sample = {}

if load_demo:
    st.session_state.sample = _load_sample()
    st.session_state.pop("results", None)

s = st.session_state.sample   # shorthand


# ────────────────────────────────────────────
#  Header
# ────────────────────────────────────────────
st.title("📄 AI Resume & Portfolio Builder")
st.caption("Fill in your details once — get a tailored resume, cover letter, and portfolio page.")
st.divider()


# ────────────────────────────────────────────
#  Tabs: Build → Results
# ────────────────────────────────────────────
tab_build, tab_results = st.tabs(["📝 Build Your Profile", "🚀 Download Results"])


# ══════════════════════════════════════════════
#  TAB 1: Profile Builder
# ══════════════════════════════════════════════
with tab_build:

    # ── Personal details ──────────────────────
    st.subheader("👤 Personal Details")
    col1, col2 = st.columns(2)
    with col1:
        full_name   = st.text_input("Full Name *", value=s.get("full_name", ""))
        email       = st.text_input("Email *",     value=s.get("email", ""))
        phone       = st.text_input("Phone",       value=s.get("phone", ""))
    with col2:
        location    = st.text_input("Location",    value=s.get("location", ""))
        linkedin    = st.text_input("LinkedIn URL", value=s.get("linkedin", ""))
        github      = st.text_input("GitHub URL",   value=s.get("github", ""))

    st.divider()

    # ── Target role ───────────────────────────
    st.subheader("🎯 Target Role")
    col1, col2 = st.columns([1, 2])
    with col1:
        target_role = st.text_input("Role you're applying for", value=s.get("target_role", ""))
    with col2:
        job_desc = st.text_area(
            "Paste the job description (optional — boosts AI accuracy)",
            value=s.get("target_job_description", ""),
            height=100,
        )

    st.divider()

    # ── Summary seed ──────────────────────────
    st.subheader("🗣️ About You (in your own words)")
    summary_seed = st.text_area(
        "Write a rough, informal description of yourself — the AI will polish it into a professional summary.",
        value=s.get("summary_seed", ""),
        height=90,
        placeholder="e.g. I love building web apps and experimenting with ML models. I'm good at Python and React and enjoy hackathons.",
    )

    st.divider()

    # ── Skills ────────────────────────────────
    st.subheader("🛠️ Skills")
    skills_raw = st.text_input(
        "Comma-separated list",
        value=", ".join(s.get("skills", [])),
        placeholder="Python, React, SQL, Git, Machine Learning...",
    )
    skills = [x.strip() for x in skills_raw.split(",") if x.strip()]

    st.divider()

    # ── Education ─────────────────────────────
    st.subheader("🎓 Education")
    edu_count = st.number_input("How many entries?", min_value=0, max_value=4, value=max(1, len(s.get("education", []))), step=1)
    educations = []
    sample_edus = s.get("education", [])
    for i in range(int(edu_count)):
        d = sample_edus[i] if i < len(sample_edus) else {}
        with st.expander(f"Education #{i+1}", expanded=(i == 0)):
            c1, c2 = st.columns(2)
            deg  = c1.text_input("Degree",       value=d.get("degree", ""),      key=f"edu_deg_{i}")
            inst = c2.text_input("Institution",  value=d.get("institution", ""), key=f"edu_inst_{i}")
            c3, c4 = st.columns(2)
            year = c3.text_input("Year / Period", value=d.get("year", ""),        key=f"edu_year_{i}")
            score= c4.text_input("Score / GPA",  value=d.get("score", ""),       key=f"edu_score_{i}")
            if deg and inst:
                educations.append(Education(degree=deg, institution=inst, year=year, score=score))

    st.divider()

    # ── Projects ──────────────────────────────
    st.subheader("💡 Projects")
    proj_count = st.number_input("How many projects?", min_value=0, max_value=6, value=max(1, len(s.get("projects", []))), step=1)
    projects = []
    sample_projs = s.get("projects", [])
    for i in range(int(proj_count)):
        d = sample_projs[i] if i < len(sample_projs) else {}
        with st.expander(f"Project #{i+1}", expanded=(i == 0)):
            title = st.text_input("Title",        value=d.get("title", ""),       key=f"proj_title_{i}")
            desc  = st.text_area("Description (what you actually did — plain English)", value=d.get("description", ""), height=80, key=f"proj_desc_{i}")
            tech_raw = st.text_input("Tech stack (comma-separated)", value=", ".join(d.get("tech_stack", [])), key=f"proj_tech_{i}")
            link  = st.text_input("GitHub / demo link (optional)",   value=d.get("link", ""),  key=f"proj_link_{i}")
            if title and desc:
                projects.append(Project(
                    title=title, description=desc,
                    tech_stack=[x.strip() for x in tech_raw.split(",") if x.strip()],
                    link=link,
                ))

    st.divider()

    # ── Experience ────────────────────────────
    st.subheader("💼 Experience / Internships")
    exp_count = st.number_input("How many entries?", min_value=0, max_value=5, value=len(s.get("experience", [])), step=1, key="exp_count")
    experiences = []
    sample_exps = s.get("experience", [])
    for i in range(int(exp_count)):
        d = sample_exps[i] if i < len(sample_exps) else {}
        with st.expander(f"Experience #{i+1}", expanded=(i == 0)):
            c1, c2 = st.columns(2)
            role  = c1.text_input("Role / Title",   value=d.get("role", ""),         key=f"exp_role_{i}")
            org   = c2.text_input("Organisation",   value=d.get("organization", ""), key=f"exp_org_{i}")
            c3, c4 = st.columns(2)
            dur   = c3.text_input("Duration",       value=d.get("duration", ""),     key=f"exp_dur_{i}")
            desc  = c4.text_input("What you did",   value=d.get("description", ""),  key=f"exp_desc_{i}")
            if role and org:
                experiences.append(Experience(role=role, organization=org, duration=dur, description=desc))

    st.divider()

    # ── Certifications & Achievements ────────
    st.subheader("🏆 Certifications & Achievements")
    c1, c2 = st.columns(2)
    certs_raw = c1.text_area(
        "Certifications (one per line)",
        value="\n".join(s.get("certifications", [])),
        height=110,
    )
    achs_raw = c2.text_area(
        "Achievements (one per line)",
        value="\n".join(s.get("achievements", [])),
        height=110,
    )
    certifications = [x.strip() for x in certs_raw.splitlines() if x.strip()]
    achievements   = [x.strip() for x in achs_raw.splitlines() if x.strip()]

    st.divider()

    # ── Generate ──────────────────────────────
    generate_btn = st.button("✨ Generate Resume, Cover Letter & Portfolio", type="primary", use_container_width=True)

    if generate_btn:
        if not full_name or not email:
            st.error("Please fill in at least your Full Name and Email before generating.")
        else:
            profile = StudentProfile(
                full_name=full_name, email=email, phone=phone,
                location=location, linkedin=linkedin, github=github,
                summary_seed=summary_seed,
                education=educations, skills=skills,
                projects=projects, experience=experiences,
                certifications=certifications, achievements=achievements,
                target_role=target_role, target_job_description=job_desc,
            )

            with st.spinner("AI is writing your resume content..."):
                engine = AIEngine()
                content = engine.generate(profile)

            with st.spinner("Building documents..."):
                with tempfile.TemporaryDirectory() as tmpdir:
                    safe = full_name.replace(" ", "_")
                    resume_path    = os.path.join(tmpdir, f"{safe}_Resume.docx")
                    cl_path        = os.path.join(tmpdir, f"{safe}_Cover_Letter.docx")
                    portfolio_path = os.path.join(tmpdir, f"{safe}_Portfolio.html")

                    build_resume(profile, content, resume_path)
                    build_cover_letter(profile, content, cl_path)
                    build_portfolio(profile, content, portfolio_path)

                    with open(resume_path, "rb") as f:
                        resume_bytes = f.read()
                    with open(cl_path, "rb") as f:
                        cl_bytes = f.read()
                    with open(portfolio_path, "r", encoding="utf-8") as f:
                        portfolio_html = f.read()

            st.session_state.results = {
                "profile": profile,
                "content": content,
                "safe_name": safe,
                "resume_bytes": resume_bytes,
                "cl_bytes": cl_bytes,
                "portfolio_html": portfolio_html.encode("utf-8"),
            }
            st.success("✅ All three documents are ready! Head to the **Download Results** tab.")


# ══════════════════════════════════════════════
#  TAB 2: Download Results
# ══════════════════════════════════════════════
with tab_results:
    if "results" not in st.session_state:
        st.info("👈 Fill in your profile in the **Build Your Profile** tab, then click **Generate**.")
    else:
        r = st.session_state.results
        content = r["content"]
        profile = r["profile"]
        safe    = r["safe_name"]

        st.success("Your documents are ready to download!")
        st.divider()

        # ── AI-generated preview ───────────────
        st.subheader("🤖 AI-Generated Content Preview")
        with st.expander("Professional Headline", expanded=True):
            st.markdown(f"**{content.headline}**")
        with st.expander("Professional Summary", expanded=True):
            st.write(content.professional_summary)
        with st.expander("Cover Letter (body)"):
            st.write(content.cover_letter_body)
        with st.expander("Portfolio Tagline"):
            st.markdown(f"_{content.portfolio_tagline}_")

        if content.project_bullets:
            with st.expander("Project Bullet Points"):
                for title, bullets in content.project_bullets.items():
                    st.markdown(f"**{title}**")
                    for b in bullets:
                        st.markdown(f"- {b}")

        st.divider()

        # ── Downloads ─────────────────────────
        st.subheader("📥 Download Your Files")
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("#### 📄 Resume")
            st.caption("ATS-friendly .docx file, ready to send.")
            st.download_button(
                label="⬇ Download Resume (.docx)",
                data=r["resume_bytes"],
                file_name=f"{safe}_Resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

        with col2:
            st.markdown("#### ✉️ Cover Letter")
            st.caption("Personalised cover letter .docx.")
            st.download_button(
                label="⬇ Download Cover Letter (.docx)",
                data=r["cl_bytes"],
                file_name=f"{safe}_Cover_Letter.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

        with col3:
            st.markdown("#### 🌐 Portfolio Page")
            st.caption("Open the generated .html file in any web browser.")
            st.download_button(
                label="⬇ Download Portfolio (.html)",
                data=r["portfolio_html"],
                file_name=f"{safe}_Portfolio.html",
                mime="text/html",
                use_container_width=True,
            )

        st.divider()
        st.subheader("🌐 Portfolio Preview")
        st.caption("Live preview of your generated portfolio page.")
        st.components.v1.html(r["portfolio_html"].decode("utf-8"), height=700, scrolling=True)
