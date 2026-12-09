---
title: "The human merge"
description: "Agents propose changes as pull requests; a person reviews and merges every one."
status: current
last_verified: 2026-12-08
---

# The human merge

**Agents propose; a person merges.**

## What it is

In a brain, agents can plan, implement, test, review and open pull requests on their own. The
last step is reserved: merging is done by a person. The pull request is where agent work
meets human judgement, and merging it is the moment the work becomes real. The issue closes
when the pull request merges, and that is the only place the work is recorded as done.

## Why it exists

Everything before the merge can be undone cheaply; a merge to the default branch is what
ships, and what other work builds on. Keeping it human puts one accountable decision on every
change, and gives the person a natural point to read the reviewers' findings and the diff
before trusting either.

## How identity-brain does it

- [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#git): every change lands through a pull request, nothing is
  committed to `main` directly, and autonomous loops never merge their own pull requests.
- The phase routers' `complete` phase says it outright: the owner reviews and merges every
  pull request manually, and loops never call `gh pr merge`, `--auto` or a merge queue
  (`ralph-prompts/phases/complete.md`, read 2026-12-08).
- Some loops wait on the merge: `keycloak-zitadel` does not pick its next story until the
  previous story's pull request has been merged by a person.
- Agents opened by hand follow the same rule: they push the branch and open the pull request,
  and stop there.

## Where to look

- [Fresh-context review](fresh-context-review.md): what a pull request has been through by
  the time a person sees it.
- [Planning desk](/desk): open pull requests across the repositories.
