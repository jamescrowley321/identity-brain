#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Snapshot every ralph loop for the ralph-status skill. Read-only.

Ralph loops run in isolated worktrees (the hub's worktrees/, or /tmp for loops launched
before the hub layout), and a loop's `.claude/task-state*.md` lives in THAT worktree, not in
a primary checkout. So discovery is worktree-driven: every worktree of every checkout (the
hub, its child clones, and the legacy ~/repos/auth checkouts) is searched.

Sections: processes, loops (task-state files and hat-loop ledgers), worktrees, open PRs,
open issue counts.

Usage: uv run ralph_state.py [--no-github]
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

OWNER = "jamescrowley321"
REPOS = ["identity-model", "identity-stack", "terraform-provider-descope", "identity-brain"]
# Legacy checkout directory -> GitHub name, for the ~/repos/auth layout.
LEGACY = {"identity-stack": "identity-stack", "identity-model": "identity-model",
          "terraform-provider-descope": "terraform-provider-descope", "identity-stack-planning": "identity-brain"}
FIELDS = ("task_id", "story", "issue", "repo", "branch", "base_branch", "worktree", "phase")
ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}


def run(*args: str, timeout: float = 60) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(args, env=ENV, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", f"timeout after {timeout}s")
    except FileNotFoundError as e:
        return subprocess.CompletedProcess(args, 127, "", str(e))


def git(path: Path | str, *args: str) -> str:
    return run("git", "-C", str(path), *args).stdout.strip()


def find_hub() -> Path:
    if env := os.environ.get("HUB"):
        return Path(env)
    common = git(Path(__file__).parent, "rev-parse", "--path-format=absolute", "--git-common-dir")
    hub = Path(common).parent if common else None
    # An empty or relative answer (git failed) must not become ".", which is whatever cwd is.
    if hub and hub.is_absolute() and (hub / ".git").exists():
        return hub
    return Path.home() / "repos/identity-brain"


HUB = find_hub()
WS = Path(os.environ.get("WS", Path.home() / "repos/auth"))


def hr(title: str) -> None:
    print(f"\n##### {title}")


def checkouts() -> list[tuple[str, Path]]:
    """(GitHub repo name, path) for the hub, its children and the legacy checkouts."""
    found = [("identity-brain", HUB)] if (HUB / ".git").exists() else []
    found += [(p.name, p) for p in sorted((HUB / "repos").glob("*/*")) if (p / ".git").exists()]
    found += [(gh, WS / d) for d, gh in LEGACY.items() if (WS / d / ".git").exists()]
    return found


def worktrees(cos: list[tuple[str, Path]]) -> dict[str, tuple[str, str]]:
    """Resolved worktree path -> (repo, branch), primary checkouts included."""
    seen: dict[str, tuple[str, str]] = {}
    for repo, path in cos:
        wt, br = None, ""
        for line in git(path, "worktree", "list", "--porcelain").splitlines() + [""]:
            if line.startswith("worktree "):
                wt = line[9:]
            elif line.startswith("branch "):
                br = line[7:].removeprefix("refs/heads/")
            elif line == "detached":
                br = "(detached)"
            elif not line and wt:
                seen.setdefault(str(Path(wt).resolve()), (repo, br))
                wt, br = None, ""
    return seen


def parse_state(f: Path) -> dict[str, str]:
    meta = {}
    for line in f.read_text(errors="replace").splitlines()[:60]:
        key, sep, val = line.strip().lstrip("-* ").partition(":")
        if sep and key.strip() in FIELDS and key.strip() not in meta:
            meta[key.strip()] = val.strip().strip("`")
    return meta


def age(p: Path) -> str:
    mins = int((time.time() - p.stat().st_mtime) / 60)
    return f"{mins}m" if mins < 120 else f"{mins // 60}h" if mins < 2880 else f"{mins // 1440}d"


def processes() -> None:
    hr("RALPH PROCESSES (pid, elapsed, cwd, command)")
    rows = []
    for line in run("ps", "-eo", "pid=,etime=,args=").stdout.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 3 or not os.path.basename(parts[2].split()[0]).startswith("ralph"):
            continue
        try:
            cwd = os.readlink(f"/proc/{parts[0]}/cwd")
        except OSError:
            cwd = "?"
        rows.append(f"{parts[0]:<7} {parts[1]:<11} {cwd:<55} {parts[2][:70]}")
    print("\n".join(rows) or "none")


def loops(wts: dict[str, tuple[str, str]]) -> set[str]:
    """Print every task-state and hat-loop ledger; return the worktrees that hold one."""
    hr("LOOPS (task-state files and hat-loop ledgers, in every worktree)")
    holders, rows = set(), []
    for wt, (repo, br) in sorted(wts.items()):
        root = Path(wt)
        states = sorted({*root.glob(".claude/task-state*.md"), *root.glob(".claude/*/task-state*.md")})
        for f in states:
            m = parse_state(f)
            target = m.get("worktree", "")
            stale = " STALE(worktree: path missing)" if target and not Path(target).expanduser().exists() else ""
            fields = " ".join(f"{k}={m[k]}" for k in FIELDS if k in m)
            rows.append(f"{repo:<16} {f}  age={age(f)}  {fields}{stale}")
            holders.add(wt)
        ledger = root / ".ralph" / "stack-ledger.md"
        if ledger.exists():
            specs = sorted(p.name for p in (root / ".ralph" / "specs").glob("*") if p.is_dir())
            rows.append(f"{repo:<16} {ledger}  age={age(ledger)}  hat-loop branch={br} specs={','.join(specs[-5:]) or '-'}")
            holders.add(wt)
    print("\n".join(rows) or "No active ralph loops detected.")
    return holders


def worktree_section(wts: dict[str, tuple[str, str]], holders: set[str]) -> None:
    hr("WORKTREES (ORPHANED = loop-style worktree with no task-state or ledger)")
    primaries = {str(p.resolve()) for _, p in checkouts()}
    rows = []
    for wt, (repo, br) in sorted(wts.items()):
        if wt in primaries:
            continue
        loopish = wt.startswith("/tmp/") or wt.endswith("-ralph")
        flag = "loop" if wt in holders else ("ORPHANED" if loopish else "")
        missing = "" if Path(wt).is_dir() else " MISSING(prunable)"
        rows.append(f"{repo:<16} {wt:<62} {br:<42} {flag}{missing}")
    print("\n".join(rows) or "none")


# A CheckRun carries status + conclusion; a legacy commit status (StatusContext) carries state.
FAILED = {"FAILURE", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE", "ERROR"}
PENDING = {"IN_PROGRESS", "QUEUED", "PENDING", "WAITING", "REQUESTED", "EXPECTED"}


def check_failed(c: dict) -> bool:
    return (c.get("conclusion") or "") in FAILED or (c.get("state") or "") in FAILED


def check_pending(c: dict) -> bool:
    if c.get("__typename") == "StatusContext" or "state" in c:
        return (c.get("state") or "") in PENDING
    return (c.get("status") or "") in PENDING


def gh_json(*args: str):
    r = run("gh", *args, timeout=90)
    return (json.loads(r.stdout or "[]"), "") if r.returncode == 0 else (None, (r.stderr or r.stdout).strip()[:120])


def github() -> None:
    hr("OPEN PRs (number, merge state, draft, branch, failing checks, title)")
    for r in REPOS:
        data, err = gh_json("pr", "list", "-R", f"{OWNER}/{r}", "--state", "open", "--limit", "50", "--json",
                            "number,title,headRefName,isDraft,mergeStateStatus,statusCheckRollup")
        print(f"== {r}")
        if data is None:
            print(f"ERROR: {err}")
            continue
        for p in data:
            checks = p.get("statusCheckRollup") or []
            fail = sorted({c.get("name") or c.get("context", "") for c in checks if check_failed(c)})
            pending = any(check_pending(c) for c in checks)
            ci = f"fail={','.join(fail)}" if fail else ("pending" if pending else "pass" if checks else "no-checks")
            print(f"#{p['number']}\t{p['mergeStateStatus']}\t{'DRAFT' if p['isDraft'] else ''}\t"
                  f"{p['headRefName']}\t{ci}\t{' '.join(p['title'].split())[:70]!r}")
    hr("OPEN ISSUES (the work queue lives on GitHub)")
    for r in REPOS:
        data, err = gh_json("issue", "list", "-R", f"{OWNER}/{r}", "--state", "open", "--limit", "500",
                            "--json", "number")
        print(f"{r}: {len(data)} open" if data is not None else f"{r}: ERROR: {err}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-github", action="store_true", help="skip the gh calls (PRs, issues)")
    a = ap.parse_args()
    cos = checkouts()
    print(f"hub: {HUB}   legacy: {WS}{'' if WS.is_dir() else ' (absent)'}")
    wts = worktrees(cos)
    processes()
    holders = loops(wts)
    worktree_section(wts, holders)
    if not a.no_github:
        github()


if __name__ == "__main__":
    main()
