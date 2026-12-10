---
title: "Loops"
description: "Autonomous agents work a queue of issues, one fresh context per step with state on disk, and open pull requests that a person merges."
status: current
last_verified: 2026-12-10
---

# Loops

**Autonomous agents work a queue of issues and open pull requests.**

## What it is

A loop runs an agent again and again against one prompt. The prompt names a queue of issues
and the rules for working them. Each iteration starts with a fresh context, does one step,
writes what it learned to disk, and exits; the next iteration reads that state and carries
on. A loop works in its own worktree, in one repository, and ends each story with a pull
request. It never merges.

## Why it exists

Long, well-specified queues of work do not need a person at the keyboard for every step. A
fresh context per step keeps the prompt small and stops early mistakes from compounding;
state on disk means a crashed loop can be restarted where it stopped and inspected between
steps; and nothing from implementation leaks into review.

## How identity-brain does it

- Loops run on [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator). The
  prompts live in
  [`_bmad-output/implementation-artifacts/ralph-prompts/`](https://github.com/jamescrowley321/identity-brain/tree/main/_bmad-output/implementation-artifacts/ralph-prompts).
  Prompts are never edited while a loop may be running against them.
- Two shapes. A *phase router* does one phase per iteration (analyze, implement, test,
  review, …) with state in `.claude/task-state.md`. A *hat collection* passes work between
  roles (Stacker, Builder, Critic, Shipper) by event, with state in `.ralph/stack-ledger.md`.
  On 2026-12-10, 10 of the 19 loop prompts were hat collections.
- `ralph-prompts/run.sh <loop> [repo] [base]` makes the loop's worktree at
  `worktrees/<repo>/ralph-<loop>` and starts it. One loop per repository at a time, unless it
  is launched with its own clone (`RALPH_CLONE=1`).
- The `ralph-status` skill shows what every loop is doing; `ralph-audit` checks the
  prompts for token waste.

## Where to look

- [Ralph loop process](../ralph-loop-process.md): both shapes, state on disk, worktree
  isolation, configuration.
- [Ralph runner guide](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/ralph-runner-guide.md): the
  available prompts and how to launch one.
- [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md): which issues each loop drives.
