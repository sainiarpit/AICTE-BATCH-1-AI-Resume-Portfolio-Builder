#!/usr/bin/env python3
"""
main.py — Command-line entry point for the AI Resume & Portfolio Builder.

Usage examples:
  # Use the built-in sample profile (no API key needed — offline mode)
  python main.py --demo

  # Use your own profile JSON
  python main.py --profile my_profile.json

  # Use your own profile JSON with a real Anthropic API key
  ANTHROPIC_API_KEY=sk-... python main.py --profile my_profile.json

All outputs (resume .docx, cover letter .docx, portfolio .html) are saved
to the ./outputs/ folder beside this file.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

# Allow running from inside the project folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.models import StudentProfile
from core.ai_engine import AIEngine
from core.resume_builder import build_resume
from core.cover_letter_builder import build_cover_letter
from core.portfolio_builder import build_portfolio

SAMPLE_PROFILE_PATH = os.path.join(
    os.path.dirname(__file__), "sample_data", "sample_profile.json"
)
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")


def _banner(text: str):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}")


def _step(msg: str):
    print(f"  ▶  {msg}")


def _ok(msg: str):
    print(f"  ✔  {msg}")


def load_profile(path: str) -> StudentProfile:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return StudentProfile.from_dict(data)


def run(profile: StudentProfile):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    safe_name = (profile.full_name or "student").replace(" ", "_")

    _banner("AI Resume & Portfolio Builder")
    mode = "online (Claude API)" if os.environ.get("ANTHROPIC_API_KEY") else "offline (rule-based)"
    print(f"\n  Mode        : {mode}")
    print(f"  Student     : {profile.full_name}")
    print(f"  Target role : {profile.target_role or 'Not specified'}")
    print(f"  Skills      : {', '.join(profile.skills[:4])}{'...' if len(profile.skills) > 4 else ''}")

    # Step 1 — AI generation
    _step("Generating AI content...")
    engine = AIEngine()
    content = engine.generate(profile)
    _ok(f"Headline  : {content.headline}")
    _ok(f"Summary   : {content.professional_summary[:80]}...")

    # Step 2 — Resume
    resume_path = os.path.join(OUTPUT_DIR, f"{safe_name}_Resume.docx")
    _step("Building resume (.docx)...")
    build_resume(profile, content, resume_path)
    _ok(f"Saved → {resume_path}")

    # Step 3 — Cover letter
    cl_path = os.path.join(OUTPUT_DIR, f"{safe_name}_Cover_Letter.docx")
    _step("Building cover letter (.docx)...")
    build_cover_letter(profile, content, cl_path)
    _ok(f"Saved → {cl_path}")

    # Step 4 — Portfolio
    portfolio_path = os.path.join(OUTPUT_DIR, f"{safe_name}_Portfolio.html")
    _step("Building portfolio page (.html)...")
    build_portfolio(profile, content, portfolio_path)
    _ok(f"Saved → {portfolio_path}")

    _banner("Done!  All three files are ready in ./outputs/")
    print(f"""
  Resume       : {os.path.basename(resume_path)}
  Cover letter : {os.path.basename(cl_path)}
  Portfolio    : {os.path.basename(portfolio_path)}

  Tip: Open the .html file in your browser to preview the portfolio page.
  Tip: Set ANTHROPIC_API_KEY in your environment to switch to AI-powered mode.
""")

    return {
        "resume": resume_path,
        "cover_letter": cl_path,
        "portfolio": portfolio_path,
        "content": content,
    }


def main():
    parser = argparse.ArgumentParser(
        description="AI Resume & Portfolio Builder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--demo",
        action="store_true",
        help="Run with the built-in sample profile (no setup needed).",
    )
    group.add_argument(
        "--profile",
        metavar="PATH",
        help="Path to a student profile JSON file.",
    )
    args = parser.parse_args()

    if args.demo:
        profile_path = SAMPLE_PROFILE_PATH
    elif args.profile:
        profile_path = args.profile
    else:
        # Default: use the sample profile so a bare `python main.py` always works
        profile_path = SAMPLE_PROFILE_PATH
        print("No profile specified — using built-in demo profile.")
        print("Run with --help to see available options.\n")

    if not os.path.isfile(profile_path):
        print(f"Error: Profile file not found: {profile_path}", file=sys.stderr)
        sys.exit(1)

    profile = load_profile(profile_path)
    run(profile)


if __name__ == "__main__":
    main()
