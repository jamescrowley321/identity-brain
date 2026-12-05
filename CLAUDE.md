# Claude Code Instructions — identity-stack-planning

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

This repository's own skills — `ralph-audit` and `ralph-status` — are tracked. The `bmad-*`
ones are not.

## Worktrees and child repositories

The rules are tool-neutral and live in `AGENTS.md` (*Child repositories*, *Worktrees*): every
worktree goes in `.worktrees/<repo>/<branch-slug>/`, and changes to a child are made in its
worktree and land through its own pull request. Claude Code reads a child's `AGENTS.md` (and
any `CLAUDE.md`) when it works in that child's files.
