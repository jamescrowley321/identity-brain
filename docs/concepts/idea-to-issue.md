---
title: "From idea to issue"
description: "A decision becomes an epic, the epic becomes issues in the repository that does the work, and the mapping is written down once."
status: current
last_verified: 2026-12-10
---

# From idea to issue

**Decision, then epic, then issues in the repository that does the work, mapped once.**

## What it is

Work enters a brain as an idea or a finding and leaves it as issues someone can pick up. In
between, the brain records the reasoning: a decision or a piece of research, then an epic
with the rationale, the decomposition into stories and their acceptance criteria. The
stories become issues in the repository that will change, not in the brain. One line in a
map links the epic to its issues, and from then on the issue tracker owns progress.

## Why it exists

The reasoning behind work is worth keeping, but status is not (see
[Plan, not status](plan-not-status.md)). Separating the two keeps the epic true for as long as
the decision stands, and puts each issue next to the code and the pull request that closes it.

## How identity-brain does it

1. **Decide.** A decision or research is written in `docs/`, or in
   [`docs/roadmap.md`](../roadmap.md) if it affects the program. A design worth keeping in
   full gets a dated document, such as the [re-grounding design](../reground-2026-09-15-design.md).
2. **Decompose.** An epic is written under
   [`_bmad-output/planning-artifacts/epics/`](https://github.com/jamescrowley321/identity-brain/tree/main/_bmad-output/planning-artifacts/epics)
   with rationale, decomposition and acceptance criteria, and no status. The BMAD-METHOD
   skills (`/bmad-create-epics-and-stories` and the others) help draft it.
3. **File.** Each story becomes a GitHub issue in the child that will do the work, written
   `repo#N` everywhere it is referred to.
4. **Map.** One row in [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md)
   maps the artifact to its issues.

These steps are the *Adding an epic* and *Recording a decision* tasks in
[`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#common-tasks).

## Where to look

- [`epics/`](https://github.com/jamescrowley321/identity-brain/tree/main/_bmad-output/planning-artifacts/epics): the epics, each linked to its issues.
- [How the brain works](../how-the-brain-works.md#how-a-piece-of-work-moves): the whole path,
  from idea to merge.
