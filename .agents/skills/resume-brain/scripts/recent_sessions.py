#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Summarise recent Claude Code, Codex and pi sessions for the identity-brain hub.

Sources:
  ~/.claude/projects/<dir matching the hub, its worktrees, legacy repos-auth or /tmp loop worktrees>/*.jsonl
  ~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl, kept when the session's cwd is under one of those
    paths; titles come from ~/.codex/session_index.jsonl
  ~/.pi/agent/sessions/<dir matching the same>/*.jsonl

Per session: harness, title, cwd, last activity, last user prompt, PRs mentioned,
and the tail of the final assistant message. Sessions written in the last
15 minutes are flagged POSSIBLY-LIVE. Untitled one-shot sessions (ralph
iterations, subagents) are skipped unless --all.

Usage: uv run recent_sessions.py [--days 7] [--limit 12] [--exclude <id>] [--all]
"""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

HOME = Path.home()
CLAUDE = HOME / ".claude" / "projects"
PI = HOME / ".pi" / "agent" / "sessions"
CODEX = HOME / ".codex" / "sessions"
CODEX_INDEX = HOME / ".codex" / "session_index.jsonl"
# The hub (and every worktree under it: worktrees/<repo>/<slug> shares the prefix), then the
# legacy workspace and its /tmp loop worktrees, which keep running until they drain.


def find_hub():
    """The hub's primary checkout: the git common dir of this script, so it holds from any
    hub worktree and wherever the hub is cloned. HUB in the environment overrides it."""
    if env := os.environ.get("HUB"):
        return Path(env)
    r = subprocess.run(["git", "-C", str(Path(__file__).parent), "rev-parse", "--path-format=absolute",
                        "--git-common-dir"], capture_output=True, text=True)
    hub = Path(r.stdout.strip()).parent if r.returncode == 0 and r.stdout.strip() else None
    # An empty or relative answer (git failed) must not become ".", which encodes to "" and
    # would match every session folder.
    if hub and hub.is_absolute() and (hub / ".git").exists():
        return hub
    return HOME / "repos/identity-brain"


def encode(path):
    """A path as Claude Code and pi spell it in a session-folder name (every non-alphanumeric
    character becomes '-'), without the leading dash."""
    return "".join(c if c.isalnum() else "-" for c in str(path)).strip("-")


HUB = find_hub()
WS = Path(os.environ.get("WS", HOME / "repos/auth"))
# Empty patterns are dropped: "" is a substring of every folder name.
CLAUDE_MATCH = tuple(m for m in (encode(HUB), encode(WS), "-tmp-im-", "-tmp-identity", "-tmp-pim",
                                 "-tmp-is-", "-tmp-oss", "-tmp-tpd") if m)
PI_MATCH = tuple(m for m in (encode(HUB), encode(WS)) if m)
CWD_PREFIXES = (str(HUB), str(WS), "/tmp/im-", "/tmp/identity",
                "/tmp/pim", "/tmp/is-", "/tmp/oss", "/tmp/tpd")
# Codex injects these as user-role messages; they are not prompts James typed.
CODEX_INJECTED = ("# AGENTS.md instructions", "<environment_context>", "<user_instructions>", "<INSTRUCTIONS>")
PR_RE = re.compile(r"https://github\.com/jamescrowley321/[\w.-]+/pull/\d+")


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def claude_summary(path):
    s = {"harness": "claude", "title": None, "cwd": None, "prompt": None, "prs": [], "last": None, "turns": 0}
    for line in path.open(errors="replace"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = d.get("type")
        if t == "ai-title":
            s["title"] = d.get("aiTitle") or d.get("title") or s["title"]
        elif t == "last-prompt":
            s["prompt"] = d.get("lastPrompt") or s["prompt"]
        elif t == "pr-link":
            u = d.get("prUrl") or d.get("url")
            if u and u not in s["prs"]:
                s["prs"].append(u)
        elif t == "user" and not d.get("isSidechain") and not d.get("isMeta"):
            if text_of(d.get("message", {}).get("content")).strip():  # a prompt, not a tool result
                s["turns"] += 1
        elif t == "assistant" and not d.get("isSidechain"):
            s["cwd"] = d.get("cwd") or s["cwd"]
            txt = text_of(d.get("message", {}).get("content")).strip()
            if txt:
                s["last"] = txt
    return s


def pi_summary(path):
    s = {"harness": "pi", "title": None, "cwd": None, "prompt": None, "prs": [], "last": None, "turns": 0}
    for line in path.open(errors="replace"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "session":
            s["cwd"] = d.get("cwd")
        if d.get("type") != "message":
            continue
        m = d.get("message", {})
        txt = text_of(m.get("content")).strip()
        if not txt:
            continue
        for u in PR_RE.findall(txt):
            if u not in s["prs"]:
                s["prs"].append(u)
        if m.get("role") == "user":
            s["turns"] += 1
            s["prompt"] = txt
            if s["title"] is None:
                s["title"] = " ".join(txt.split())[:80]
        elif m.get("role") == "assistant":
            s["last"] = txt
    return s


def in_workspace(cwd):
    """True for a cwd inside the hub, the legacy workspace, or a /tmp loop worktree."""
    cwd = cwd or ""
    return any(cwd == p or cwd.startswith(p + "/") if not p.startswith("/tmp/") else cwd.startswith(p)
               for p in CWD_PREFIXES)


def codex_titles():
    titles = {}
    if CODEX_INDEX.is_file():
        for line in CODEX_INDEX.open(errors="replace"):
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("id") and d.get("thread_name"):
                titles[d["id"]] = d["thread_name"]
    return titles


def codex_cwd(path):
    """The session's cwd, from its first line (session_meta), without reading the whole file."""
    try:
        with path.open(errors="replace") as f:
            d = json.loads(f.readline())
        return (d.get("payload") or {}).get("cwd") if d.get("type") == "session_meta" else None
    except (OSError, json.JSONDecodeError):
        return None


def codex_summary(path, titles):
    s = {"harness": "codex", "title": None, "cwd": None, "prompt": None, "prs": [], "last": None, "turns": 0}
    for line in path.open(errors="replace"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        p = d.get("payload") or {}
        if d.get("type") == "session_meta":
            s["cwd"] = p.get("cwd")
            s["title"] = titles.get(p.get("id") or p.get("session_id"))
            continue
        if d.get("type") != "response_item" or p.get("type") != "message":
            continue
        txt = "\n".join(b.get("text", "") for b in p.get("content") or [] if isinstance(b, dict)).strip()
        if not txt:
            continue
        for u in PR_RE.findall(txt):
            if u not in s["prs"]:
                s["prs"].append(u)
        if p.get("role") == "user" and not txt.startswith(CODEX_INJECTED):
            s["turns"] += 1
            s["prompt"] = txt
        elif p.get("role") == "assistant":
            s["last"] = txt
    return s


def candidates(cutoff, exclude):
    out = []
    if CLAUDE.is_dir():
        for d in CLAUDE.iterdir():
            if d.is_dir() and any(m in d.name for m in CLAUDE_MATCH):
                out += [(f, claude_summary) for f in d.glob("*.jsonl")]
    if PI.is_dir():
        for d in PI.iterdir():
            if d.is_dir() and any(m in d.name for m in PI_MATCH):
                out += [(f, pi_summary) for f in d.glob("*.jsonl")]
    if CODEX.is_dir():
        titles = codex_titles()
        for f in CODEX.glob("*/*/*/rollout-*.jsonl"):
            if f.stat().st_mtime >= cutoff and in_workspace(codex_cwd(f)):
                out.append((f, lambda p, t=titles: codex_summary(p, t)))
    out = [(f, fn) for f, fn in out if f.stat().st_mtime >= cutoff and not any(x in f.stem for x in exclude)]
    out.sort(key=lambda p: p[0].stat().st_mtime, reverse=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--all", action="store_true", help="include untitled one-shot sessions")
    a = ap.parse_args()
    now = time.time()
    shown = skipped = 0
    for f, fn in candidates(now - a.days * 86400, a.exclude):
        if shown >= a.limit:
            break
        s = fn(f)
        # ralph iterations / headless subagents: no title and a single prompt
        loop = "ralph" in Path(s["cwd"] or "").name
        if not a.all and s["harness"] in ("claude", "codex") and not s["title"] and (s["turns"] <= 1 or loop):
            skipped += 1
            continue
        shown += 1
        mt = f.stat().st_mtime
        live = "  [POSSIBLY-LIVE]" if (now - mt) < 900 else ""
        print(f"=== [{s['harness']}] {f.stem}  {time.strftime('%Y-%m-%d %H:%M', time.localtime(mt))}{live}")
        print(f"title: {s['title'] or '-'}")
        print(f"cwd:   {s['cwd'] or '-'}")
        if s["prompt"]:
            print(f"last prompt: {' '.join(s['prompt'].split())[:300]}")
        if s["prs"]:
            print("PRs:   " + " ".join(s["prs"][-8:]))
        if s["last"]:
            print("final message (tail):\n  " + "\n  ".join(s["last"][-900:].splitlines()))
        print()
    if skipped:
        print(f"({skipped} untitled one-shot sessions skipped; --all to include)")


if __name__ == "__main__":
    main()
