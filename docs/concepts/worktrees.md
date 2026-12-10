---
title: "Worktrees"
description: "Every change happens on its own branch in its own folder, so primary checkouts stay clean and concurrent sessions never collide."
status: current
last_verified: 2026-12-10
---

# Worktrees

**Every change happens on its own branch in its own folder; primary checkouts stay clean.**

## What it is

A git worktree is a second working folder for the same repository, checked out on a
different branch. In a brain, every piece of branch work, by a person, a session or a loop,
gets its own worktree. The primary clone of each repository never leaves its default branch;
it only moves forward when merged work is pulled.

## Why it exists

Several agent sessions and loops work in the same repositories at once. If they share one
checkout, they switch branches underneath each other and one session's half-finished change
lands in another's commit. A folder per branch makes concurrent work safe, keeps on-disk
state across a crash or a reboot, and makes all parked work visible in one listing.

## How identity-brain does it

- Every worktree, the hub's own and each child's, goes in `worktrees/<repo>/<branch-slug>/`
  at the hub root, git-ignored. Inside the hub, an agent opened there can write to it.
- Branches are named `<type>/<short-description>`, with conventional-commit types.
- The folder is deliberately not hidden. On 2026-12-05, identity-model's lint failed with
  "No Python files matched" in a worktree under a hidden folder: pyrefly skips any path with a
  hidden component. Under plain `worktrees/`, pyrefly, ruff and ripgrep saw every file.
- Searches from the hub root skip `repos/` and `worktrees/` because both are ignored; point
  the search at the folder instead.
- Agents never check out an outside contributor's branch: it carries its own agent
  instructions and configuration. A person reviews those paths first; the command is under
  *Worktrees* in [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#worktrees).
- After a pull request merges, its branch is deleted and its worktree removed.

## Where to look

- [Workspace layout](../workspace-layout.md#how-this-repository-applies-it): the
  `git worktree add` commands for the hub and for a child.
- [Loops](loops.md): how a loop gets its own worktree.
