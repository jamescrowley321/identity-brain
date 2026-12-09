---
title: "Fresh-context review"
description: "Every change is reviewed by independent agents that never saw the implementation, each looking for a different class of defect."
status: current
last_verified: 2026-12-08
---

# Fresh-context review

**Reviewers that never saw the implementation.**

## What it is

An agent asked to review code it has just written, in the same conversation, tends to confirm
its own work. Fresh-context review gives the change to separate reviewer agents that start
with nothing but the diff (and, for some, the repository or the acceptance criteria). Each
reviewer has one lens: logic errors, unhandled edge cases, unmet acceptance criteria,
exploitable security holes. Findings are triaged by severity and the blocking ones are fixed
before a pull request is ready for a person.

## Why it exists

Reviews in the authoring context were shallow. In identity-stack#178–#181 they passed, and
an independent re-review then found dozens of real issues, including cross-tenant IDOR,
privilege-escalation paths and resource leaks. A reviewer with no stake in the
implementation reads the code cold.

## How identity-brain does it

- In a phase-router loop, the `review` phase spawns reviewer templates from
  [`ralph-prompts/review-agents/`](https://github.com/jamescrowley321/identity-brain/tree/main/_bmad-output/implementation-artifacts/ralph-prompts/review-agents),
  chosen by what the diff touches: Cold Read, Edge Cases and Acceptance Criteria for code,
  Security Review for routes and services, and Red Team as well for auth, middleware and
  infrastructure.
- In a hat collection, the Critic hat runs the `blind-peer-review:check` lenses and sends
  findings back to the Builder.
- On every non-draft pull request to the hub, identity-model, identity-stack and
  terraform-provider-descope, that repository's `claude.yml` workflow runs the same lenses
  (checked 2026-12-08).
- Findings are triaged P0 (always fixed), P1 (fixed where straightforward) and P2 (skipped
  unless trivial). P0 findings that survive three fix rounds block the task for a person.

## Where to look

- [Review process](../review-process.md): each lens, what it catches, and the triage table.
- [The human merge](human-merge.md): what happens after review.
