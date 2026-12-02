#!/usr/bin/env python3
"""Static sanity and leak-check script for the model-orchestra bundle."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "docs/installation.md",
    "examples/delegation.md",
    "skills/model-orchestra/SKILL.md",
    "skills/model-orchestra/references/task-template.md",
    "skills/model-orchestra/references/review-checklist.md",
    "skills/opus-orchestrator/SKILL.md",
    "skills/codex-orchestrator/SKILL.md",
]

REQUIRED_SKILLS = [
    ("skills/model-orchestra/SKILL.md", "model-orchestra"),
    ("skills/opus-orchestrator/SKILL.md", "opus-orchestrator"),
    ("skills/codex-orchestrator/SKILL.md", "codex-orchestrator"),
]

FORBIDDEN_PATTERNS = [
    (r"/Users/[A-Za-z0-9_.-]+", "local macOS home path"),
    (r"C:\\Users\\[A-Za-z0-9_.-]+", "local Windows home path"),
    (r"\b(cht|sk|gho|ghp|github_pat)_[A-Za-z0-9_.-]{10,}\b", "possible credential/token"),
    (r"\b192\.168\.\d+\.\d+\b", "private LAN IP"),
    (r"\b10\.\d+\.\d+\.\d+\b", "private LAN IP"),
    (r"https?://(?:127\.0\.0\.1|localhost):\d+", "local loopback endpoint"),
]


def main() -> int:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    for rel, expected_name in REQUIRED_SKILLS:
        path = ROOT / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            if not text.startswith("---\n") or f"name: {expected_name}" not in text[:300]:
                errors.append(f"{rel} missing valid frontmatter name: {expected_name}")

    orchestra_md = ROOT / "skills/model-orchestra/SKILL.md"
    if orchestra_md.is_file():
        text = orchestra_md.read_text(encoding="utf-8")
        for ref in ("references/task-template.md", "references/review-checklist.md"):
            if ref not in text:
                errors.append(f"skills/model-orchestra/SKILL.md should reference {ref}")

    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        rel = path.relative_to(ROOT)
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern, label in FORBIDDEN_PATTERNS:
            for match in re.finditer(pattern, content, re.IGNORECASE):
                errors.append(f"Forbidden {label} in {rel}: {match.group(0)!r}")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("check_bundle.py: OK (all 3 skills & docs verified, no forbidden leaks found)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
