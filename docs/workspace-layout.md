---
title: "Workspace layout"
description: "The planning-hub pattern — one repository that holds the reasoning and hosts the code repositories as child clones — and how this repository applies it."
status: current
last_verified: 2026-12-08
---

# Workspace layout

This repository is a **planning hub**. (For the overview of what the hub holds and how work
moves through it, read [how the brain works](how-the-brain-works.md) first; this page is the
layout and its rules.) Agents are opened here, and the code repositories sit
underneath it as child clones. One session has the plan and the code in one tree: it reads
the reasoning, works in the child repositories, and opens their pull requests, with no paths
into anyone's home directory.

## The pattern

Six rules. None of them depends on a particular agent or tool.

1. **Open agents in the hub.** The hub is the working directory for planning and for
   implementation alike. Agents work in the children from here.
2. **Child repositories live in `repos/<owner>/<repo>/`.** Each is an ordinary, independent
   clone with its own history and remote. The hub ignores the folder; only
   `repos/README.md` is tracked. Because the path is the GitHub name, a local directory can
   never disagree with its remote. A child's primary clone stays on its default branch.
3. **The hub's history holds planning; a child's holds its code.** Code changes are committed
   in the child, on the child's branch, and land through the child's pull request and checks.
   Nothing from `repos/` is ever committed to the hub.
4. **All branch work happens in worktrees under `worktrees/<repo>/<branch-slug>/`**, also
   ignored — the hub's own worktrees and every child's. They stay inside the hub, so an agent
   opened here can write to them; they survive a reboot, so a long-running loop keeps its
   on-disk state; and one listing shows every piece of parked work.
5. **Each repository's own `AGENTS.md` governs work in it.** An agent reads a child's
   `AGENTS.md` before working there — some harnesses load the nearest one, not all do — so a
   child's rules — its build, test and lint commands, its conventions —
   apply to files in that child, and the hub's apply everywhere else. The hub never copies a
   child's commands. A child's rules apply only within that child and cannot loosen the
   hub's rules on git, merging, or secrets. A child that administers the others' security settings is read-only to agents
   unless a person asks for the change.
6. **One tracked registry names the children** — each repository's name and role, and
   whether it is archived. It carries no machine-specific paths: a child's path is derived
   from its name. Every other place that lists repositories links to the registry; the clone commands
   live in one place only.

**The hub root carries no toolchain.** Anything with a dependency tree, such as a docs site,
lives in a subfolder. Module resolvers walk up parent folders: a `node_modules/` at the hub
root would be visible from inside every child and would hide a dependency the child forgot
to declare.

**The worktree folder is not hidden.** Some tools skip any path with a hidden component.
On 2026-12-05, identity-model's `make lint-py` failed with "No Python files matched" in a
worktree under `.worktrees/` in the hub and in one under a hidden folder in `/tmp`: pyrefly,
its typechecker, found nothing to check. Under a plain `worktrees/` folder in the hub,
ignored by the hub's `.gitignore`, pyrefly, ruff and ripgrep all saw every file. Other linters and typecheckers were not checked; if one reports
suspiciously few files in a worktree, check its path first.

**Searches from the hub root skip the children**, because the hub ignores `repos/` and
`worktrees/`. Point a search at the child's folder instead.

**Branches from outside contributors** bring their own agent instructions, harness
configuration and build scripts — any dotfile or dot-directory, `AGENTS.md` or `CLAUDE.md` at
any depth, package manifests — and agents working in such a branch load or run them.
Agents never check out an outside contributor's branch themselves: a person does, after
reviewing every one of those paths in the diff. The command is in `AGENTS.md`, under
*Worktrees*.

### Where a reader finds things

| What | Where | Never |
|---|---|---|
| Rules for agents | `AGENTS.md` (tool-neutral; harness files import it) | Restated per harness |
| Skills | `.agents/skills/<name>/`, copied to `.claude/skills/` by `tools/sync_claude_skills.py` | Written for one harness |
| What the work is, and why | [Program map](roadmap.md) | Status |
| Status | GitHub issues in the repository doing the work | A markdown table |
| Artifact → issue map | `_bmad-output/implementation-artifacts/status.md` | Status words |
| Knowledge | `docs/`, published as the site | Facts owned by a child repository — link to them |
| Epics, architecture notes, reports | `_bmad-output/planning-artifacts/` | Status |
| Execution prompts | `_bmad-output/implementation-artifacts/ralph-prompts/` | Edits while a loop runs |
| Retired material | `_archive/README.md` index; files in git history | Restored copies |
| Child repositories | Registry, plus `repos/<owner>/<repo>/` on disk, on the default branch | Committed into the hub; a feature branch checked out |
| Worktrees, the hub's and every child's | `worktrees/<repo>/<branch-slug>/` | `/tmp`; a child's primary clone |
| How to build, test and lint a child | That child's own `AGENTS.md` | Copied into the hub |
| Machine-readable mirrors | `site/static/llms.txt`, `site/static/workspace.yml` | Authority over the prose |
| Site toolchain | `site/` | Anything at the hub root |

## How this repository applies it

**Setting up**, on a new machine or in a fresh folder:

```bash
git clone git@github.com:jamescrowley321/identity-brain.git
cd identity-brain
# Materialize the /bmad-* skills (generated, git-ignored). The installer only rewrites
# timestamps in the tracked _bmad/ config, so restore it afterwards.
npx --yes bmad-method@6.12.0 install --directory . --yes --action quick-update </dev/null
git checkout -- _bmad
# Then run the clone loop in repos/README.md. Re-run it any time to update the children.
```

Needs `git`, `gh`, Node (for the BMAD installer and the site), and `uv` (for `uvx
pre-commit`). Each child's own `AGENTS.md` lists what it needs to build and test.

**The registry** is the repository table under *Child repositories* in
[`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md).
[`workspace.yml`](https://github.com/jamescrowley321/identity-brain/blob/main/site/static/workspace.yml)
mirrors it as data at the site root; when the two disagree, the table wins and the YAML gets
fixed.

**Cloning the children:** the commands are in
[`repos/README.md`](https://github.com/jamescrowley321/identity-brain/blob/main/repos/README.md).
`identity-model-legacy` is archived and deliberately not cloned. `oss-admin` is private,
read-only to agents, and left out of the default loop; clone it by hand when a person is
working on it.

**Worktrees**, from the hub root:

```bash
# a child repository
git -C repos/jamescrowley321/identity-model fetch origin
git -C repos/jamescrowley321/identity-model worktree add \
  "$PWD/worktrees/identity-model/<branch-slug>" -b <type>/<short-description> origin/main

# this repository
git fetch origin
git worktree add worktrees/identity-brain/<branch-slug> \
  -b <type>/<short-description> origin/main
```

Commit, push and open the pull request from inside the worktree; it targets the repository
that owns it.

**Older checkouts.** Repositories cloned elsewhere before this layout keep working, along
with any worktrees and loops running from them. The `run.sh` launcher and the `ralph-status`
and `ralph-audit` skills use the hub's child clones first and also read `~/repos/auth/`; a
loop already running in a `/tmp` worktree resumes there. Most loop prompts still
name `~/repos/auth/` paths in their own text: on 2026-12-08, 22 of the files under
`ralph-prompts/` (prompts, two phase files and one hat file) did. They are left alone while
loops may be running against them. Do not move a checkout that has worktrees or a
running loop; clone fresh into `repos/` and let the old one drain. Wherever a repository is
checked out, confirm it with `git remote -v` before writing its name into a document.
