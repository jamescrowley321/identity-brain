#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Measure the ralph loop infrastructure for the ralph-audit skill. Read-only.

Prints word counts and pattern hits; the skill turns them into findings. Every section
prints its threshold, and a line starting with WARN is over it.

Sections: loop prompts, phase files, review agents, agent instruction files loaded every
iteration, ralph.yml limits, review and review-fix phase checks, the retired anchor phase.

Usage: uv run measure.py
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

ONE_SHOT = ("planning-reality-audit.md", "retro-review-sweep.md", "RED-BLUE-GATE.md")
INLINE_PHASE = re.compile(r"^###\s+(review-blind|review-edge|execute)\b", re.M)
PERSONA_READ = re.compile(r"Read.*_bmad.*agents")


def find_hub() -> Path:
    if env := os.environ.get("HUB"):
        return Path(env)
    r = subprocess.run(["git", "-C", str(Path(__file__).parent), "rev-parse", "--path-format=absolute",
                        "--git-common-dir"], capture_output=True, text=True)
    hub = Path(r.stdout.strip()).parent if r.returncode == 0 else Path()
    return hub if (hub / ".git").exists() else Path.home() / "repos/identity-brain"


HUB = find_hub()
WS = Path(os.environ.get("WS", Path.home() / "repos/auth"))
PROMPTS = HUB / "_bmad-output/implementation-artifacts/ralph-prompts"
CHILDREN = ("identity-model", "identity-stack", "terraform-provider-descope")


def words(p: Path) -> int:
    return len(p.read_text(errors="replace").split())


def hr(title: str) -> None:
    print(f"\n##### {title}")


def sized(files: list[Path], limit: int, skip: tuple[str, ...] = ()) -> int:
    total = 0
    for f in sorted(files, key=words, reverse=True):
        n = words(f)
        total += n
        over = n > limit and f.name not in skip
        print(f"{'WARN ' if over else '     '}{n:>6} words  {f.relative_to(HUB) if f.is_relative_to(HUB) else f}")
    print(f"      {total:>6} words total" if files else "none")
    return total


def main() -> None:
    print(f"hub: {HUB}   prompts: {PROMPTS}")

    hr("LOOP PROMPTS (WARN > 800 words, one-shot prompts exempt; INLINE = phases that belong in phases/)")
    prompts = sorted(PROMPTS.glob("*.md"))
    sized(prompts, 800, ONE_SHOT)
    for f in prompts:
        if words(f) > 800 and INLINE_PHASE.search(f.read_text(errors="replace")):
            print(f"INLINE  {f.name}: has inline phase sections")

    hr("PHASE FILES (WARN > 300 words; PERSONA = reads a BMAD persona file)")
    phases = sorted((PROMPTS / "phases").glob("*.md"))
    sized(phases, 300)
    for f in phases:
        if PERSONA_READ.search(f.read_text(errors="replace")):
            print(f"PERSONA {f.name}")

    hr("REVIEW AGENTS (WARN > 700 words; loaded by review subagents)")
    sized(sorted((PROMPTS / "review-agents").glob("*.md")), 700)

    hr("AGENT INSTRUCTION FILES loaded every iteration (WARN: workspace > 800, repo > 1500 words)")
    files = [(f, 800) for f in (WS / "CLAUDE.md", WS / "AGENTS.md") if f.exists()]
    for root in [HUB, *(HUB / "repos/jamescrowley321" / c for c in CHILDREN), *(WS / c for c in CHILDREN)]:
        files += [(root / n, 1500) for n in ("AGENTS.md", "CLAUDE.md") if (root / n).exists()]
    for f, limit in files:
        text = f.read_text(errors="replace")
        n = len(text.split())
        blocks = sum(1 for b in re.findall(r"```.*?```", text, re.S) if b.count("\n") > 10)
        bloat = [f"mermaid={text.count('```mermaid')}" if "```mermaid" in text else "",
                 f"code-blocks>10-lines={blocks}" if blocks else ""]
        print(f"{'WARN ' if n > limit else '     '}{n:>6} words  {f}  {' '.join(b for b in bloat if b)}")

    hr("RALPH.YML (WARN: max_consecutive_failures > 5 or missing; timeout > 1200 or missing)")
    ymls = [p / "ralph.yml" for p in [*(HUB / "repos/jamescrowley321").glob("*"), *(WS / c for c in CHILDREN)]]
    for y in [y for y in ymls if y.exists()]:
        text = y.read_text(errors="replace")
        for key, limit in (("max_consecutive_failures", 5), ("timeout", 1200)):
            m = re.search(rf"^\s*{key}:\s*(\d+)", text, re.M)
            val = int(m.group(1)) if m else None
            bad = val is None or val > limit
            print(f"{'WARN ' if bad else '     '}{y}  {key}={val if val is not None else 'missing'}")

    hr("REVIEW PHASE (expect conditional reviewers, diff-stat scope, red team only on auth changes)")
    review = PROMPTS / "phases/review.md"
    if review.exists():
        t = review.read_text(errors="replace").lower()
        for label, pat in (("conditional reviewer selection", r"\bif\b.*(reviewer|lens|agent)|skip"),
                           ("diff-stat scope detection", r"diff --stat|diff-stat|--stat"),
                           ("red team conditional on auth", r"red.?team.*(auth|token|crypto)|(auth|token|crypto).*red.?team")):
            print(f"{'     ' if re.search(pat, t) else 'WARN '}{label}")
    else:
        print("missing: phases/review.md")

    hr("REVIEW-FIX PHASE (expect delta re-review, max 3 iterations, Pre-Review SHA)")
    fix = PROMPTS / "phases/review-fix.md"
    if fix.exists():
        t = fix.read_text(errors="replace")
        m = re.findall(r"max(?:imum)?\D{0,20}(\d+)\s*(?:iterations|rounds|times)", t, re.I)
        print(f"{'     ' if re.search(r'delta|fix commits only|since.*SHA', t, re.I) else 'WARN '}delta re-review")
        print(f"{'WARN ' if not m or max(map(int, m)) > 3 else '     '}max iterations: {','.join(m) or 'not stated'}")
        print(f"{'     ' if 'Pre-Review SHA' in t else 'WARN '}Pre-Review SHA tracking")
    else:
        print("missing: phases/review-fix.md")

    hr("RETIRED ANCHOR PHASE")
    print("WARN phases/anchor.md still exists; delete it (replaced by the SHA check in implement)"
          if (PROMPTS / "phases/anchor.md").exists() else "absent (good)")


if __name__ == "__main__":
    main()
