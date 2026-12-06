#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mirror the hub's harness-neutral skills into the folder Claude Code reads.

Skills are authored in `.agents/skills/<name>/`, which Codex and pi read directly. Claude
Code only discovers skills under `.claude/skills/`, and does not list symlinked skill
folders there, so each skill is copied as a real directory. Every mirrored folder carries a
`.mirror` marker; a marked folder whose source is gone is removed. Folders without the marker
(the installer-generated `bmad-*` skills, and any skill not yet moved) are never touched.

Usage: uv run tools/sync_claude_skills.py [--check]
  --check   change nothing; exit 1 if the mirror differs from the source
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / ".agents" / "skills"
DST = ROOT / ".claude" / "skills"
MARKER = ".mirror"
MARKER_TEXT = (
    "Generated from .agents/skills/{name}/ by tools/sync_claude_skills.py.\n"
    "Do not edit here: edit the source, then run the tool.\n"
)
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def differs(a: Path, b: Path) -> bool:
    """True if directory b is not an exact copy of a (ignoring the marker and IGNORE)."""
    skip = {"__pycache__", ".DS_Store", MARKER}
    cmp = filecmp.dircmp(a, b, ignore=list(skip))
    if cmp.left_only or cmp.right_only or cmp.funny_files:
        return True
    _, mismatch, errors = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    if mismatch or errors:
        return True
    return any(differs(a / d, b / d) for d in cmp.common_dirs)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 on drift instead of fixing it")
    a = ap.parse_args()

    sources = {p.name: p for p in sorted(SRC.iterdir()) if (p / "SKILL.md").is_file()} if SRC.is_dir() else {}
    drift: list[str] = []

    for name, src in sources.items():
        dst = DST / name
        if dst.exists() and not (dst / MARKER).exists():
            print(f"refusing: .claude/skills/{name} exists and is not a mirror; move or delete it first",
                  file=sys.stderr)
            return 2
        if dst.is_dir() and not differs(src, dst):
            continue
        drift.append(f"{'update' if dst.exists() else 'create'} .claude/skills/{name}")
        if not a.check:
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=IGNORE)
            (dst / MARKER).write_text(MARKER_TEXT.format(name=name))

    for dst in sorted(DST.glob(f"*/{MARKER}")) if DST.is_dir() else []:
        if dst.parent.name not in sources:
            drift.append(f"remove .claude/skills/{dst.parent.name} (source deleted)")
            if not a.check:
                shutil.rmtree(dst.parent)

    for line in drift:
        print(line)
    if a.check and drift:
        print("mirror is stale: run `uv run tools/sync_claude_skills.py`", file=sys.stderr)
        return 1
    if not drift:
        print(f"in sync ({len(sources)} skill(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
