"""
Renders a clean, single-file HTML portfolio page from a StudentProfile and
its GeneratedContent, using the Jinja2 template in templates/portfolio_template.html.
"""

from __future__ import annotations

import datetime
import os

from jinja2 import Environment, FileSystemLoader

from .models import StudentProfile, GeneratedContent

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")


def build_portfolio(profile: StudentProfile, content: GeneratedContent, output_path: str) -> str:
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR), autoescape=True)
    template = env.get_template("portfolio_template.html")

    html = template.render(
        profile=profile,
        content=content,
        year=datetime.date.today().year,
    )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path
