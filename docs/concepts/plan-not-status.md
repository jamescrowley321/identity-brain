---
title: "Plan, not status"
description: "The hub holds the why and the decomposition; whether work is open, in progress or done lives only in the issue tracker."
status: current
last_verified: 2026-12-10
---

# Plan, not status

**The hub holds the *why* and the decomposition; status lives only in the issue tracker.**

## What it is

A brain's documents say what the work is and why: the decision, the rationale, the
acceptance criteria, how an epic breaks into stories. They never say whether a piece of work
is open, in progress or done. That lives in the issue tracker, which updates itself when a
pull request merges. Work is named by its issue number, and nothing else.

## Why it exists

A status table kept by hand beside an issue tracker is a second copy of the truth, and the
copy loses. Every merged pull request makes it a little more wrong, and nobody notices until
someone acts on it.

## How identity-brain does it

- `task-queue.md` and `sprint-plan.md` were retired on 2026-09-05. At retirement, 16 rows in
  the task queue were marked `pending` against closed issues, and the sprint plan carried
  18 more. [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#never-reintroduce-a-markdown-status-tracker) forbids
  bringing such a tracker back.
- Status lives in GitHub issues in the repository that does the work.
- [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md) maps each planning
  artifact to its issues. It deliberately contains no status words, so it goes stale only
  when a new epic is written, never because work progressed.
- Work is written `repo#N`, such as `identity-model#573`, never a bare `#N` and never
  an invented code like `TH-1.5`. The [glossary](../glossary.md) decodes the old ones.
- A document that wants to say "this is done" says which issue tracks it instead. This site
  follows the same rule: the [planning desk](/desk) is links to the
  tracker, never counts.

## Where to look

- [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md): artifact → issue.
- [Program map](../roadmap.md): what each track's work is, with issues named, not scored.
- *Naming* in [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#naming): why issue numbers are the only identifier.
