#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""PreToolUse hook: refuse `git push` to oss-admin from a Claude Code session.

AGENTS.md: oss-admin is read-only to agents unless a person asks for the change in that
session. The Edit deny rules in .claude/settings.json stop file edits; a Bash permission
rule cannot see the directory a command runs in, so this hook covers the push. It denies
when the command contains `git ... push` and either the session's cwd is an oss-admin
checkout (its origin remote names oss-admin) or the command names an oss-admin path.

A person who has asked for the change runs the push themselves (in Claude Code, `!` runs a
command as the user, without this hook). Anything else, and any failure here, lets the
command through: this is a guard rail, not a sandbox.
"""

import json
import os
import re
import subprocess
import sys

PUSH = re.compile(r"\bgit\b[^;&|\n]*\bpush\b")
OSS_PATH = re.compile(r"(?:repos/jamescrowley321|worktrees|repos/auth)/oss-admin\b")
# Directories the command moves into: `cd X` and `git -C X`. Each is checked by its origin too.
TARGETS = re.compile(r"""(?:\bcd\s+|\bgit\s+-C\s+)(["']?)([^\s"';&|]+)\1""")


def origin_is_oss_admin(cwd: str) -> bool:
    try:
        r = subprocess.run(["git", "-C", cwd, "remote", "get-url", "origin"],
                           capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0 and re.search(r"[/:]oss-admin(\.git)?/?$", r.stdout.strip()) is not None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    cmd = (event.get("tool_input") or {}).get("command") or ""
    if event.get("tool_name") != "Bash" or not PUSH.search(cmd):
        return 0
    cwd = event.get("cwd") or "."
    dirs = [cwd] + [os.path.join(cwd, os.path.expanduser(m[1])) for m in TARGETS.findall(cmd)]
    if OSS_PATH.search(cmd) or any(origin_is_oss_admin(d) for d in dirs):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                "oss-admin is read-only to agents (AGENTS.md). If the person asked for this change "
                "in this session, ask them to run the push themselves."),
        }}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
