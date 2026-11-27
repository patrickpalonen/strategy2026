"""Load prompt templates from prompts/<name>.md, filling {placeholders}.

Keeping prompts in files lets us iterate on them without touching code
(and keeps prompt edits out of Python merge conflicts).
"""
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load(name: str, **variables) -> str:
    text = (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")
    return text.format(**variables) if variables else text
