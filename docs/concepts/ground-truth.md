---
title: "Ground truth"
description: "Source and live systems outrank documents; every document carries the date it was last checked against them."
status: current
last_verified: 2026-12-08
---

# Ground truth

**Source and live systems outrank documents; documents carry the date they were checked.**

## What it is

A brain needs an order of authority for when two sources disagree. The code and the live
systems (package registries, the issue tracker, a provider's API) come first. Documents come
after, because they are the thing most likely to be wrong. When a document and the tree
disagree, the tree wins and the document gets fixed. Every claim that can age carries the
date it was last checked, so a reader can judge how far to trust it.

## Why it exists

Documents are written once and read for months. Agents read them with the same confidence as
code, so a stale sentence becomes a wrong action. A date on every page turns "is this still
true?" from a guess into something a reader can see.

## How identity-brain does it

- The order is stated in [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#ground-truth-in-priority-order): child
  source and live APIs; GitHub issues, for status; the [program map](../roadmap.md), for what
  the work is; then the rest of `docs/`. The machine-readable mirrors,
  [`llms.txt`](https://jamescrowley321.github.io/identity-brain/llms.txt) and
  [`workspace.yml`](https://jamescrowley321.github.io/identity-brain/workspace.yml), never
  outrank the prose.
- On 2026-09-15 the whole corpus, 152 files, was measured against source and live APIs; 86
  were retired, and the roadmap was found saying a consolidation had been deferred when it
  had already shipped ([re-grounding design](../reground-2026-09-15-design.md)).
- Every page in `docs/` carries `last_verified` in its front matter, shown at the top of the
  page. `uv run tools/check_hub.py` requires it and warns when it is more than 60 days old.
- The same tool's `children` check holds `workspace.yml` against the child clones: package
  names, dependency pins, the registry. CI runs it nightly against the public children
  (`.github/workflows/children.yml`).
- A claim about a child repository is checked against that repository before it is written,
  and the document says when.

## Where to look

- [`tools/check_hub.py`](https://github.com/jamescrowley321/identity-brain/blob/main/tools/check_hub.py): what is checked mechanically.
- [Re-grounding design (2026-09-15)](../reground-2026-09-15-design.md): the evidence that set
  the rule.
- [Retiring](retiring.md): what happens to a document that the tree has overtaken.
