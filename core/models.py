"""
Data models for the AI Resume & Portfolio Builder.

These dataclasses describe the information a student provides about
themselves. Every other module (AI engine, resume builder, cover letter
builder, portfolio builder) works off these same objects, so the student
only ever has to type their details once.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Education:
    degree: str                 # e.g. "B.Tech, Computer Science"
    institution: str            # e.g. "XYZ Institute of Technology"
    year: str                   # e.g. "2022 - 2026"
    score: str = ""             # e.g. "8.7 CGPA" or "84%"


@dataclass
class Project:
    title: str
    description: str            # short, plain-language description from the student
    tech_stack: List[str] = field(default_factory=list)
    link: str = ""               # GitHub / live demo link, optional


@dataclass
class Experience:
    role: str                   # e.g. "Web Development Intern"
    organization: str
    duration: str                # e.g. "Jun 2025 - Aug 2025"
    description: str = ""        # plain description from the student


@dataclass
class StudentProfile:
    """Everything the student enters, once, into the builder."""

    full_name: str
    email: str
    phone: str = ""
    location: str = ""
    linkedin: str = ""
    github: str = ""

    summary_seed: str = ""        # a rough, informal self-description (AI will polish this)
    education: List[Education] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    projects: List[Project] = field(default_factory=list)
    experience: List[Experience] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)
    achievements: List[str] = field(default_factory=list)

    target_role: str = ""         # e.g. "Frontend Developer Intern"
    target_job_description: str = ""   # optional, pasted by the student

    def to_dict(self) -> dict:
        return {
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "location": self.location,
            "linkedin": self.linkedin,
            "github": self.github,
            "summary_seed": self.summary_seed,
            "education": [vars(e) for e in self.education],
            "skills": self.skills,
            "projects": [vars(p) for p in self.projects],
            "experience": [vars(e) for e in self.experience],
            "certifications": self.certifications,
            "achievements": self.achievements,
            "target_role": self.target_role,
            "target_job_description": self.target_job_description,
        }

    @staticmethod
    def from_dict(data: dict) -> "StudentProfile":
        return StudentProfile(
            full_name=data.get("full_name", ""),
            email=data.get("email", ""),
            phone=data.get("phone", ""),
            location=data.get("location", ""),
            linkedin=data.get("linkedin", ""),
            github=data.get("github", ""),
            summary_seed=data.get("summary_seed", ""),
            education=[Education(**e) for e in data.get("education", [])],
            skills=data.get("skills", []),
            projects=[Project(**p) for p in data.get("projects", [])],
            experience=[Experience(**e) for e in data.get("experience", [])],
            certifications=data.get("certifications", []),
            achievements=data.get("achievements", []),
            target_role=data.get("target_role", ""),
            target_job_description=data.get("target_job_description", ""),
        )


@dataclass
class GeneratedContent:
    """Everything the AI engine produces for one profile."""

    headline: str = ""                       # e.g. "Aspiring Frontend Developer | React & UI Enthusiast"
    professional_summary: str = ""           # 2-3 sentence resume summary
    project_bullets: dict = field(default_factory=dict)   # project title -> list[str] of polished bullets
    experience_bullets: dict = field(default_factory=dict)  # role+org -> list[str] of polished bullets
    cover_letter_body: str = ""
    portfolio_tagline: str = ""
