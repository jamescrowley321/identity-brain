# Claude Code Instructions — identity-brain

The rules for working in this repository are tool-neutral and live in `AGENTS.md`. They are
imported here, so everything in that file applies:

@AGENTS.md

What follows is Claude Code specific.

## Skills

BMAD-METHOD v6.12.0 is installed at `_bmad/`, which is tracked. The `/bmad-*` skills under
`.claude/skills/` are **generated from it and not tracked** — in a fresh clone, run
`npx bmad-method install` once to materialize them.

| Skill | Use |
|---|---|
| `/bmad-help` | Contextual guidance on what to do next |
| `/bmad-product-brief` | Kick off a new initiative |
| `/bmad-prd` | Create a product requirements document |
| `/bmad-architecture` | Design system architecture |
| `/bmad-create-epics-and-stories` | Break work into implementable units |
| `/bmad-agent-pm`, `/bmad-agent-architect` | Engage a specific BMAD persona |
| `/ralph-status` | Real-time summary of active ralph loops across the workspace |
| `/ralph-audit` | Token-efficiency audit of the ralph loop prompts, phase files and configs |
| `/resume-brain` | Where was I? Reconciles sessions, worktrees and PRs across the hub and its children, cleans up what is safe, starts the next item |

This repository's own skills — `ralph-audit`, `ralph-status` and `resume-brain` — are tracked.
The `bmad-*` ones are not. Each is written once in `.agents/skills/` for every harness, and
its `.claude/skills/<name>/` folder is a generated copy: see *Skills* in `AGENTS.md`.

## Worktrees and child repositories

The rules are tool-neutral and live in `AGENTS.md` (*Child repositories*, *Worktrees*): every
worktree goes in `worktrees/<repo>/<branch-slug>/`, and changes to a child are made in its
worktree and land through its own pull request. Before working in a child, read
its `AGENTS.md` explicitly; do not assume it was loaded.
