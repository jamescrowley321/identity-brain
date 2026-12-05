---
title: "Workspace layout"
description: "The planning-hub pattern — one repository that holds the reasoning and hosts the code repositories as child clones — and how this repository applies it."
status: current
last_verified: 2026-12-04
---

# Workspace layout

This repository is a **planning hub**: it holds the reasoning for a family of code
repositories, and it is also where those repositories are checked out. A session started here
has the plan and the code in one tree, with no paths into anyone's home directory.

## The pattern

Five rules. None of them depends on a particular tool.

1. **The hub holds planning, never application code.** A code change lands in the repository
   that owns the code, on that repository's branch, checks and pull request.
2. **Child repositories live in `repos/<owner>/<repo>/`.** Each is an ordinary, independent
   clone with its own history and remote. The hub ignores the folder; only
   `repos/README.md` is tracked. Because the path is the GitHub name, a local directory can
   never disagree with its remote.
3. **One tracked registry names the children** — each repository's name and role, and
   whether it is archived. It carries no machine paths, because the path follows from the
   name. Every other place that lists repositories links to the registry rather than
   copying it; the clone commands live in one place only.
4. **Child worktrees live in `.worktrees/<repo>/<branch-slug>/`**, also ignored. They survive
   a reboot, so a long-running loop keeps its on-disk state, and one listing shows every piece
   of parked work. The hub's own worktrees stay outside the hub.
5. **The hub root carries no toolchain.** Anything with a dependency tree, such as a docs
   site, lives in a subfolder. Module resolvers walk up parent folders: a `node_modules/` at
   the hub root would be visible from inside every child clone and would hide a dependency
   that child forgot to declare.

Nesting does not leak the hub's ignore rules into a child. Checked on 2026-12-04 with
ripgrep and ruff against a scratch hub that ignores `/repos/` and `/.worktrees/`: both
tools saw every file in a nested child clone and in a nested child worktree, because the
child's own `.git` ends the search for ignore files. Other linters were not checked.

### Where a reader finds things

| What | Where | Never |
|---|---|---|
| Rules for agents | `AGENTS.md` (tool-neutral; harness files import it) | Restated per harness |
| What the work is, and why | [Program map](roadmap.md) | Status |
| Status | GitHub issues in the repository doing the work | A markdown table |
| Artifact → issue map | `_bmad-output/implementation-artifacts/status.md` | Status words |
| Knowledge | `docs/`, published as the site | Facts owned by a child repository — link to them |
| Epics, architecture notes, reports | `_bmad-output/planning-artifacts/` | Status |
| Execution prompts | `_bmad-output/implementation-artifacts/ralph-prompts/` | Edits while a loop runs |
| Retired material | `_archive/README.md` index; files in git history | Restored copies |
| Child repositories | Registry, plus `repos/<owner>/<repo>/` on disk | Committed into the hub |
| Machine-readable mirrors | `site/static/llms.txt`, `site/static/workspace.yml` | Authority over the prose |
| Site toolchain | `site/` | Anything at the hub root |

## How this repository applies it

**The registry** is the repository table under *Where to ground* in
[`AGENTS.md`](https://github.com/jamescrowley321/identity-stack-planning/blob/main/AGENTS.md).
[`workspace.yml`](https://github.com/jamescrowley321/identity-stack-planning/blob/main/site/static/workspace.yml)
mirrors it as data at the site root; when the two disagree, the table wins and the YAML gets
fixed.

**Cloning the children:** the commands are in
[`repos/README.md`](https://github.com/jamescrowley321/identity-stack-planning/blob/main/repos/README.md).
`identity-model-legacy` is archived and deliberately not cloned. `oss-admin` is private and
needs access to clone.

**A child's instruction files** — its own `AGENTS.md` and `CLAUDE.md` — govern work inside
that child. To a session working in the hub they are reference material, not instructions.

**Implementation in a child** happens in a session started in a worktree of that child, never
in a hub session. Create the worktree with, from the hub root:

```bash
git -C repos/jamescrowley321/identity-model fetch origin
git -C repos/jamescrowley321/identity-model worktree add \
  ../../../.worktrees/identity-model/<branch-slug> -b <type>/<short-description> origin/main
```

**Older checkouts.** Repositories cloned elsewhere before this layout keep working, along
with any worktrees and loops running from them. The loop tooling — the `run.sh` launcher, the
runner guide, and the `ralph-status` and `ralph-audit` skills — still looks for checkouts
under `~/repos/auth/` and has not moved to this layout yet. Do not move a checkout that has worktrees or a
running loop; clone fresh into `repos/` and let the old one drain. Wherever a repository is
checked out, confirm it with `git remote -v` before writing its name into a document.
