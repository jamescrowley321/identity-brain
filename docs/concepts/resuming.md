---
title: "Resuming"
description: "Rebuilding 'where was I' from live state (sessions, worktrees, pull requests) rather than from memory or handoff notes."
status: current
last_verified: 2026-12-10
---

# Resuming

**Rebuilding "where was I" from live state, not memory.**

## What it is

Many sessions work in a brain and then close: a person's, several agents', loops that ran
overnight. Each leaves residue: handoff notes, half-finished worktrees, pull requests that
fell behind or went red, branches that merged but were never deleted. Resuming is a
procedure that gathers all of it, checks it against live state, cleans up what is safe, and
starts the next piece of work. Notes and memory are leads to verify, never facts to act on.

## Why it exists

Acting on stale information fails in two directions. Trusting an old handoff can mean redoing
or reverting work that already merged. Treating an unfamiliar worktree as abandoned can mean
destroying another session's work while it is still running. Rebuilding the picture from
live state, and working out who owns what before touching anything, guards against both.

## How identity-brain does it

The [`resume-brain`](https://github.com/jamescrowley321/identity-brain/blob/main/.agents/skills/resume-brain/SKILL.md) skill, in five phases:

1. **Gather**, read-only: worktrees, branches and pull requests across the hub and its
   children, recent sessions, and the previous run's task list (uv-run Python scripts).
2. **Find out who owns what**: live processes, sessions active in the last 15 minutes,
   recently edited worktrees. Anything a live session owns is reported, never modified.
3. **Reconcile and classify**: one list of items, where live state wins over any note,
   sorted into buckets such as *Done, clean up*, *Needs James*, *Unblock mechanically* and
   *Real work pending*.
4. **Housekeeping**: safe, reversible steps without asking (pruning, fast-forwarding primary
   checkouts, removing provably merged worktrees); anything riskier in one confirmation.
5. **Report, then start** the top item that needs no decision from a person.

The task list is a local page served by the skill's `taskdb.py` at
`http://127.0.0.1:8765/`, on the local machine only. Merging stays out of its hands: a
pull request that is ready to merge goes on a list for James.

## Where to look

- [`resume-brain/SKILL.md`](https://github.com/jamescrowley321/identity-brain/blob/main/.agents/skills/resume-brain/SKILL.md): the full procedure.
- [Skills](skills.md): how skills are written for every harness.
