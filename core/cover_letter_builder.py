"""
Builds a clean, business-letter-formatted cover letter as a .docx file,
reusing the same StudentProfile + GeneratedContent objects as the resume.
"""

from __future__ import annotations

import datetime

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from .models import StudentProfile, GeneratedContent

ACCENT_COLOR = RGBColor(0x1E, 0x40, 0x6B)
TEXT_COLOR = RGBColor(0x22, 0x22, 0x22)


def _set_font(run, size=11, bold=False, color=TEXT_COLOR, name="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = name


def build_cover_letter(profile: StudentProfile, content: GeneratedContent, output_path: str) -> str:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

    # Header block
    name_p = doc.add_paragraph()
    run = name_p.add_run(profile.full_name or "Your Name")
    _set_font(run, size=16, bold=True, color=ACCENT_COLOR)

    contact_bits = [profile.email, profile.phone, profile.location, profile.linkedin]
    contact_line = "  |  ".join(b for b in contact_bits if b)
    if contact_line:
        contact_p = doc.add_paragraph()
        contact_p.paragraph_format.space_after = Pt(12)
        run = contact_p.add_run(contact_line)
        _set_font(run, size=9.5, color=RGBColor(0x55, 0x55, 0x55))

    date_p = doc.add_paragraph()
    date_p.paragraph_format.space_after = Pt(12)
    run = date_p.add_run(datetime.date.today().strftime("%B %d, %Y"))
    _set_font(run, size=10.5)

    greeting_p = doc.add_paragraph()
    greeting_p.paragraph_format.space_after = Pt(10)
    role_text = f" for the {profile.target_role} position" if profile.target_role else ""
    run = greeting_p.add_run("Dear Hiring Manager,")
    _set_font(run, size=11)

    body = content.cover_letter_body or (
        f"I am writing to express my interest in the {profile.target_role or 'open'} position. "
        f"I believe my background and project experience make me a strong fit for this role."
    )

    for para_text in body.split("\n\n"):
        para_text = para_text.strip()
        if not para_text:
            continue
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(para_text)
        _set_font(run, size=11)

    closing_p = doc.add_paragraph()
    closing_p.paragraph_format.space_before = Pt(8)
    run = closing_p.add_run("Sincerely,")
    _set_font(run, size=11)

    sign_p = doc.add_paragraph()
    run = sign_p.add_run(profile.full_name or "Your Name")
    _set_font(run, size=11, bold=True)

    doc.save(output_path)
    return output_path
