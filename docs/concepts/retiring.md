---
title: "Retiring"
description: "Spent artifacts leave the working tree, with an index row that says what each was, what replaced it and how to print it back from git history."
status: current
last_verified: 2026-12-08
---

# Retiring

**Old artifacts leave the tree but stay recoverable from history.**

## What it is

A brain accumulates artifacts that were right when written and are now spent: loop prompts
for merged epics, drafts of issues that now exist, snapshots of a product that has changed.
Retiring removes them from the working tree and records, in one index, what each was, what
replaced it and the command that prints it back from git history. Nothing is lost; it just
stops being read as current.

## Why it exists

Agents read a brain with finite context, and they read everything in it as if it were true.
A spent artifact costs context on every read and, worse, contradicts the live state. Deleting
it with no record loses the reasoning; keeping it in the tree keeps misleading. An index
does both jobs.

## How identity-brain does it

- [`_archive/README.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_archive/README.md) is the index. Only the index is tracked;
  the files live in git history, and each row names the `git show` that prints one back.
- The rule it states: an artifact stays in the tree while it is the current statement of
  intent, or a decision record nothing else captures. Once its content lives somewhere
  authoritative (an issue, a live document, shipped code), it moves to the index.
- *Retiring an artifact* in [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#common-tasks): delete the file and
  add the index row. Retired files are never restored into the tree.
- The largest retirement was on 2026-09-15: 86 of 152 files, after the corpus was measured
  against source ([re-grounding design](../reground-2026-09-15-design.md)).
- Older material that is still worth reading but not current stays in `docs/` under
  *Record* in the sidebar, rather than being retired.

## Where to look

- [`_archive/README.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_archive/README.md): every retirement, grouped by date.
- [Ground truth](ground-truth.md): why spent documents are a hazard, not just clutter.
