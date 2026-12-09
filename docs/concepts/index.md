---
title: "Concepts"
sidebar_label: "Overview"
description: "The ideas behind an AI brain, one short page each, in reading order: the hub, plan versus status, ground truth, tracks, idea to issue, worktrees, loops, review, the human merge, skills, resuming and retiring."
status: current
last_verified: 2026-12-08
---

# Concepts

A **brain** is one repository that holds the plan, the rules and the agents' tools for work
spread across many repositories, so a person and their agents think from the same place.
The code stays in the repositories that own it; the brain holds the reasoning and is where
agent sessions are opened.

Each page below is one idea, about one screen long, with the same four parts: what it is
(for any brain), why it exists, how identity-brain does it (with real paths), and where to
look. Read them in order; each page links to the next at the bottom.

| # | Concept | In one line |
|---|---|---|
| 1 | [The hub](the-hub.md) | One repository holds the plan; the code repositories are cloned inside it, so one agent session sees both |
| 2 | [Plan, not status](plan-not-status.md) | The hub holds the *why* and the decomposition; status lives only in the issue tracker |
| 3 | [Ground truth](ground-truth.md) | Source and live systems outrank documents; documents carry the date they were checked |
| 4 | [Tracks](tracks.md) | Independent streams of work that don't gate each other |
| 5 | [From idea to issue](idea-to-issue.md) | Decision, then epic, then issues in the repository that does the work, mapped once |
| 6 | [Worktrees](worktrees.md) | Every change happens on its own branch in its own folder; primary checkouts stay clean |
| 7 | [Loops](loops.md) | Autonomous agents work a queue of issues and open pull requests |
| 8 | [Fresh-context review](fresh-context-review.md) | Reviewers that never saw the implementation |
| 9 | [The human merge](human-merge.md) | Agents propose; a person merges |
| 10 | [Skills](skills.md) | Reusable, harness-neutral procedures the brain carries for every agent |
| 11 | [Resuming](resuming.md) | Rebuilding "where was I" from live state, not memory |
| 12 | [Retiring](retiring.md) | Old artifacts leave the tree but stay recoverable from history |

## Copying the pattern

The parts worth copying into your own brain, as they exist here on 2026-12-08:

- [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md): the tool-neutral rules every agent reads first.
- The layout: `repos/<owner>/<repo>/` for the child clones and `worktrees/<repo>/<branch>/`
  for every branch, both git-ignored. See [workspace layout](../workspace-layout.md).
- The skills in [`.agents/skills/`](https://github.com/jamescrowley321/identity-brain/tree/main/.agents/skills) and the
  [`tools/`](https://github.com/jamescrowley321/identity-brain/tree/main/tools) checks that keep their copies and the documents honest.

For how all of it fits together end to end, read [how the brain works](../how-the-brain-works.md).
