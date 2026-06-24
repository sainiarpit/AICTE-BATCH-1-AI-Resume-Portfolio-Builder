"""
Builds a polished, ATS-friendly resume as a .docx file from a StudentProfile
and the matching GeneratedContent (AI-written summary & bullet points).
"""

from __future__ import annotations

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from .models import StudentProfile, GeneratedContent

ACCENT_COLOR = RGBColor(0x1E, 0x40, 0x6B)   # deep blue, professional & ATS-safe
TEXT_COLOR = RGBColor(0x22, 0x22, 0x22)


def _set_font(run, size=10.5, bold=False, color=TEXT_COLOR, name="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = name


def _add_section_heading(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text.upper())
    _set_font(run, size=11.5, bold=True, color=ACCENT_COLOR)
    # simple bottom border for the heading paragraph
    pPr = p._p.get_or_add_pPr()
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1E406B")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def _add_bullet(doc: Document, text: str, size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    _set_font(run, size=size)
    return p


def build_resume(profile: StudentProfile, content: GeneratedContent, output_path: str) -> str:
    doc = Document()

    # Page margins - tighter than default to fit more on one page
    section = doc.sections[0]
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    # --- Header: name, headline, contact info ---
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name_p.add_run(profile.full_name or "Your Name")
    _set_font(name_run, size=22, bold=True, color=ACCENT_COLOR)

    if content.headline:
        headline_p = doc.add_paragraph()
        headline_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        headline_p.paragraph_format.space_after = Pt(4)
        headline_run = headline_p.add_run(content.headline)
        _set_font(headline_run, size=11.5, bold=False, color=TEXT_COLOR)

    contact_bits = [
        profile.email, profile.phone, profile.location,
        profile.linkedin, profile.github,
    ]
    contact_line = "  |  ".join(b for b in contact_bits if b)
    if contact_line:
        contact_p = doc.add_paragraph()
        contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_p.paragraph_format.space_after = Pt(4)
        contact_run = contact_p.add_run(contact_line)
        _set_font(contact_run, size=9.5, color=RGBColor(0x55, 0x55, 0x55))

    # --- Summary ---
    if content.professional_summary:
        _add_section_heading(doc, "Professional Summary")
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(content.professional_summary)
        _set_font(run, size=10.5)

    # --- Skills ---
    if profile.skills:
        _add_section_heading(doc, "Skills")
        p = doc.add_paragraph()
        run = p.add_run(" • ".join(profile.skills))
        _set_font(run, size=10.5)

    # --- Education ---
    if profile.education:
        _add_section_heading(doc, "Education")
        for edu in profile.education:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(f"{edu.degree} — {edu.institution}")
            _set_font(run, size=10.5, bold=True)
            run2 = p.add_run(f"   {edu.year}" + (f"  |  {edu.score}" if edu.score else ""))
            _set_font(run2, size=10, color=RGBColor(0x55, 0x55, 0x55))

    # --- Projects ---
    if profile.projects:
        _add_section_heading(doc, "Projects")
        for project in profile.projects:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(1)
            title = project.title + (f" ({project.link})" if project.link else "")
            run = p.add_run(title)
            _set_font(run, size=10.5, bold=True)

            bullets = content.project_bullets.get(project.title)
            if bullets:
                for bullet in bullets:
                    _add_bullet(doc, bullet)
            elif project.description:
                _add_bullet(doc, project.description)

    # --- Experience ---
    if profile.experience:
        _add_section_heading(doc, "Experience")
        for exp in profile.experience:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(f"{exp.role} — {exp.organization}")
            _set_font(run, size=10.5, bold=True)
            run2 = p.add_run(f"   {exp.duration}")
            _set_font(run2, size=10, color=RGBColor(0x55, 0x55, 0x55))

            key = f"{exp.role} at {exp.organization}"
            bullets = content.experience_bullets.get(key)
            if bullets:
                for bullet in bullets:
                    _add_bullet(doc, bullet)
            elif exp.description:
                _add_bullet(doc, exp.description)

    # --- Certifications & Achievements ---
    if profile.certifications:
        _add_section_heading(doc, "Certifications")
        for cert in profile.certifications:
            _add_bullet(doc, cert)

    if profile.achievements:
        _add_section_heading(doc, "Achievements")
        for ach in profile.achievements:
            _add_bullet(doc, ach)

    doc.save(output_path)
    return output_path
