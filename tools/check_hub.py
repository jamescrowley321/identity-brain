#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Structural checks for the hub, run in CI on every pull request.

Each check guards a rule in AGENTS.md that otherwise holds only if someone remembers it:

  skills     every .agents/skills/<name> has an up-to-date .claude/skills copy
  docs       every docs/**/*.md has the four front-matter keys and is in site/sidebars.ts
  workspace  site/static/workspace.yml parses and has its top-level keys
  llms       every link in site/static/llms.txt points at a file that exists in this tree

Usage: uv run tools/check_hub.py [check ...]   (default: all). Exit 1 on any failure.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FRONT_MATTER = ("title", "description", "status", "last_verified")
SITE = "https://jamescrowley321.github.io/identity-brain/"
BLOB = "https://github.com/jamescrowley321/identity-brain/blob/main/"


def check_skills() -> list[str]:
    r = subprocess.run([sys.executable, str(ROOT / "tools/sync_claude_skills.py"), "--check"],
                       capture_output=True, text=True)
    return [] if r.returncode == 0 else [f"skills: {(r.stdout + r.stderr).strip()}"]


def front_matter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    return yaml.safe_load(text[4:end]) or {} if end > 0 else {}


def doc_id(rel: Path) -> str:
    """Docusaurus's id: the path without .md, with a numeric `NN-` prefix stripped per segment."""
    return "/".join(re.sub(r"^\d+-", "", part) for part in rel.with_suffix("").parts)


def check_docs() -> list[str]:
    sidebar = (ROOT / "site/sidebars.ts").read_text()
    ids = set(re.findall(r"'([\w./-]+)'", sidebar))
    errors = []
    for f in sorted((ROOT / "docs").rglob("*.md")):
        rel = f.relative_to(ROOT / "docs")
        fm = front_matter(f.read_text())
        missing = [k for k in FRONT_MATTER if not fm.get(k)]
        if missing:
            errors.append(f"docs/{rel}: front matter missing {', '.join(missing)}")
        if doc_id(rel) not in ids:
            errors.append(f"docs/{rel}: not in site/sidebars.ts (id '{doc_id(rel)}')")
    return errors


def check_workspace() -> list[str]:
    try:
        data = yaml.safe_load((ROOT / "site/static/workspace.yml").read_text())
    except yaml.YAMLError as e:
        return [f"workspace.yml: does not parse: {e}"]
    if not isinstance(data, dict):
        return ["workspace.yml: top level is not a mapping"]
    return [f"workspace.yml: missing key '{k}'" for k in ("verified", "repositories", "do_not_touch")
            if k not in data]


def check_llms() -> list[str]:
    sidebar_ids = {doc_id(f.relative_to(ROOT / "docs")) for f in (ROOT / "docs").rglob("*.md")}
    errors = []
    for url in re.findall(r"\]\((https://[^)\s]+)\)", (ROOT / "site/static/llms.txt").read_text()):
        url = url.split("#", 1)[0]
        if url.startswith(SITE + "docs/"):
            if url.removeprefix(SITE + "docs/").rstrip("/") not in sidebar_ids:
                errors.append(f"llms.txt: no doc for {url}")
        elif url.startswith(BLOB):
            if not (ROOT / url.removeprefix(BLOB)).exists():
                errors.append(f"llms.txt: no file for {url}")
    return errors


CHECKS = {"skills": check_skills, "docs": check_docs, "workspace": check_workspace, "llms": check_llms}


def main() -> int:
    names = sys.argv[1:] or list(CHECKS)
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        sys.exit(f"unknown check(s): {unknown}; choose from {list(CHECKS)}")
    failed = 0
    for n in names:
        errors = CHECKS[n]()
        print(f"{'FAIL' if errors else 'ok  '} {n}")
        for e in errors:
            print(f"     {e}")
        failed += bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
