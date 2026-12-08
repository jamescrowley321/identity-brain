---
title: "Ralph Loop Process"
description: "How a story becomes a merged pull request: the phase pipeline, task-state persistence, and worktree isolation."
status: current
last_verified: 2026-09-07
---

# Ralph Loop Process

This document describes how autonomous task execution works in the auth workspace using Ralph Orchestrator, from story planning through merged PR.

## Overview

A ralph loop is an autonomous execution cycle that takes a task from the queue, implements it through a multi-phase pipeline, reviews it with independent agents, and delivers a PR. Each iteration completes one phase, persists state to disk, and exits — allowing crash recovery, manual inspection, and fresh context on every phase.

```mermaid
flowchart LR
    PRD[PRD] --> EPIC[Epic breakdown<br/>with stories] --> QUEUE[GitHub issues<br/>the work queue] --> RALPH[Ralph Loop<br/>ralph run] --> PR[Merged PR]
```

## From Planning to Execution

### 1. PRD defines the initiative

A Product Requirements Document specifies functional requirements, non-functional requirements, user journeys, and success criteria. Created via `/bmad-prd` or `/bmad-agent-pm`.

### 2. Architecture documents the design

Architecture decisions (ADRs), component diagrams, data models, and interface contracts. Created via `/bmad-architecture` or `/bmad-agent-architect`.

### 3. Epics break work into stories

Each story has a title, acceptance criteria, and dependency information. Created via `/bmad-create-epics-and-stories`.

### 4. Stories enter the task queue

GitHub issues are the single source of truth for all work across all repos. A per-workstream ralph prompt may carry its own embedded queue for the stories it is driving, but that queue is scoped to one loop and dies with it. Each tracked unit of work has:

| Field | Description |
|-------|-------------|
| ID | Unique task identifier (T1, T2, ...) |
| Issue | GitHub issue number |
| Status | `pending` / `in_progress` / `done` / `blocked` / `wontfix` |
| Description | What the task implements |
| Branch | Git branch name |
| Iterations | Effort size estimate |
| Depends On | Task IDs that must complete first |

### 5. Ralph loop picks up the task

A ralph prompt file reads the queue, finds the next `pending` task whose dependencies are all `done`, and begins execution.

## The Phase Pipeline

Each ralph iteration completes exactly one phase, then exits. The next iteration reads the task-state file and continues from where it left off.

### Feature Task Phases

```mermaid
flowchart TD
    A[analyze] --> I[implement]
    I --> T[test]

    subgraph review["review phase (subagents chosen by diff)"]
        RB[blind]
        RE[edge-case]
        RA[acceptance]
        RS[sentinel]
        RV[viper]
    end

    T --> review
    review --> RF[review-fix]
    RF --> PR[pr]
    PR --> D[docs]
    D --> CI[ci]
    CI --> DONE[complete]

    style RB fill:#e76f51,color:#fff
    style RE fill:#e76f51,color:#fff
    style RA fill:#e76f51,color:#fff
    style RS fill:#e76f51,color:#fff
    style RV fill:#e76f51,color:#fff
    style review fill:none,stroke:#e76f51,stroke-width:2px
```

| Phase | What Happens | Agent/Persona |
|-------|-------------|---------------|
| **analyze** | Read story spec, acceptance criteria, and related code. Identify scope, plan implementation approach, and verify codebase state. | Winston (Architect) |
| **implement** | Write the code according to the plan. Follow existing patterns, conventions, and CLAUDE.md instructions. | Amelia (Developer) |
| **test** | Write and run tests. Unit tests for all new code, integration tests where applicable. All tests must pass with 80%+ coverage. | Quinn (QA) |
| **review** | One phase that spawns independent reviewer subagents in fresh contexts. Which ones run depends on the diff (`phases/review.md` Step 2): Cold Read, Edge Cases and Acceptance for code; Sentinel (security) for routes and services; Viper (red team) as well for auth, middleware and infra. | Reviewer subagents |
| **review-fix** | Triage findings P0/P1/P2. Fix blocking issues. Delta-only re-review of the reviewers that had P0/P1 findings. | Amelia (Developer) |
| **pr** | Push branch, create PR. | Automated |
| **docs** | Update documentation if the story requires it. The worktree loop prompts include it; `run-next-task.md` skips it. | Paige (Tech Writer) |
| **ci** | Wait for CI checks. If CI fails: diagnose, fix, re-push. | Amelia (Developer) |
| **complete** | Mark task done in queue, delete task-state file, clean up worktree. | Automated |

### Fix Task Phases

Fix tasks (review finding fixes for existing PRs) use a shorter pipeline:

```
setup → fix → test → review → review-fix → ci → complete
```

No analyze phases — the fix scope is already defined by the review findings.

### Story Loop Phases

Story-based loops (e.g., canonical identity, design system) add worktree management:

```
setup → analyze → implement → test → review → review-fix → pr → docs → ci → complete
```

The `setup` phase creates an isolated git worktree. The `complete` phase cleans it up.

## Task-State Persistence

Every phase writes its output to `.claude/task-state.md` in the target repo. This file is the loop's memory between iterations.

**Example task-state file:**

```yaml
story: 1.3
issue: 140
branch: canonical/story-1.3-error-model-result-types
base_branch: canonical/story-1.2-alembic-schema
worktree: /tmp/sss-canonical-story-1.3
phase: implement
```

Below the metadata header, the file accumulates section content as phases complete:

```markdown
## Plan
### Files to Create
1. backend/app/errors/identity.py — IdentityError hierarchy
2. backend/app/errors/problem_detail.py — RFC 9457 response model
...

## Review: Cold Read
### MUST FIX
- [backend/app/errors/problem_detail.py:45] ...

## Review: Security (Security Review)
### BLOCK
(none)
### WARN
- [UNLIKELY] ...
```

**Key properties:**
- One task-state file per active loop (multiple files = parallel loops)
- Named variants for parallel loops: `task-state.md`, `task-state-gateway.md`, `task-state-secrets.md`
- File is deleted on successful completion
- If the file exists but ralph isn't running, the loop is paused/crashed — restart with `ralph run` to resume

## Worktree Isolation

Story-based loops create isolated git worktrees so multiple stories can execute in parallel without filesystem conflicts.

```mermaid
flowchart TD
    MAIN["identity-stack<br/>(main repo)"]

    subgraph worktrees["Active Worktrees"]
        WT1["Story 1.1<br/>/tmp/is-gateway-story-1.1"]
        WT2["Story 1.3<br/>/tmp/sss-canonical-story-1.3"]
        WT3["Gateway<br/>/tmp/identity-stack-gateway"]
    end

    MAIN --> worktrees

    style worktrees fill:none,stroke:#888,stroke-dasharray:5
```

**Lifecycle:**
1. **Setup:** `git worktree add /tmp/<name> -b <branch> origin/<base-branch>`
2. **All phases** execute in the worktree directory (not the main repo)
3. **Complete:** `git worktree remove /tmp/<name>`

**Benefits:**
- Multiple stories run in parallel without conflict
- Clean branch state (no stale files from other work)
- Easy recovery if a loop crashes (worktree is self-contained)
- Main repo stays on its own branch undisturbed

## Running a Ralph Loop

### Prerequisites

- [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator) installed
- `ralph.yml` in the target repo (present in identity-stack and identity-model)
- A clone of the target repo under `~/repos/auth/`

### Starting a loop

```bash
# From the planning repo: creates /tmp/<loop>-ralph off origin/<base>,
# installs the prompt as PROMPT.md, loads hats/<loop>.yml if present, runs ralph
_bmad-output/implementation-artifacts/ralph-prompts/run.sh <loop-name> [repo] [base]

# e.g.
_bmad-output/implementation-artifacts/ralph-prompts/run.sh ory-frontend-logout identity-stack
```

`repo` is the local directory name under `~/repos/auth/` and defaults to `identity-model`; `base` defaults to `main`.

### Monitoring

```bash
# Current phase and task
cat .claude/task-state.md | head -10

# Full task state with review findings
cat .claude/task-state.md

# List active worktrees
git worktree list

# Every loop across the hub, its children and ~/repos/auth (the ralph-status skill's helper)
uv run .agents/skills/ralph-status/scripts/ralph_state.py
```

### Available Prompts

The prompt set is the source of truth — see [`_bmad-output/implementation-artifacts/ralph-prompts/`](https://github.com/jamescrowley321/identity-brain/tree/main/_bmad-output/implementation-artifacts/ralph-prompts/) (plus `phases/`, `review-agents/` and `hats/`). The directory listing is authoritative; this list drifts. On 2026-11-01 it held:

- **General:** `run-next-task.md`, `planning-reality-audit.md`, `retro-review-sweep.md`
- **identity-stack:** `ory-frontend-logout.md`
- **identity-model:** `identity-model-stack.md` (with `hats/identity-model-stack.yml`), `identity-model-go-rust-parity.md`, `pim-fapi2-hardening.md`, `pim-conformance-evidence.md`, `pim-capacity-breakpoint.md`, `token-harness.md`, `RED-BLUE-GATE.md`

### Stopping a loop

Ralph loops can be stopped between iterations (each iteration is a clean exit point). Cancel the ralph process — the task-state file persists so the loop can resume.

### Adjusting the queue

Adjust the queue on GitHub (close, reprioritise, relabel, or edit the epic body that orders the stories) to:
- Reorder tasks (ralph picks the first pending task with met dependencies)
- Skip tasks (change status to `wontfix`)
- Add new tasks
- Change dependencies

## Cross-Repo Dependencies

The task queue tracks dependencies across repos:

```mermaid
flowchart LR
    subgraph tfp["terraform-provider-descope"]
        T4["T4: permission/role resources"]
        T5["T5: SSO resource"]
        T12["T12: FGA resources"]
    end
    subgraph is["identity-stack"]
        T16["T16: RBAC"]
        T18["T18: SSO config"]
        T72["T72: FGA/ReBAC"]
    end
    subgraph pim["identity-model"]
        T34["T34: token validation"]
    end

    T4 --> T16
    T5 --> T18
    T12 --> T72
    T34 -.->|"runtime dep"| is
```

Ralph loops running in different repos respect these dependencies — a task won't be picked up if its cross-repo dependency is still pending.

## Iteration Model

Each ralph invocation runs **one phase per iteration**, then exits cleanly:

```
Iteration 1:  Read queue → Pick task → setup phase → write state → exit
Iteration 2:  Read state → analyze phase → update state → exit
Iteration 3:  Read state → implement phase → update state → exit
Iteration 4:  Read state → test phase → update state → exit
...
Iteration N:  Read state → ci passes → mark done → delete state → exit
Next task:    No state file → Read queue → Pick next task → repeat
```

**Why this design:**
- **Fresh context** each iteration prevents prompt bloat and hallucination drift
- **State on disk** enables crash recovery (just restart `ralph run`)
- **Manual inspection** between phases — read task-state to see what happened
- **Phase isolation** — implementation context doesn't leak into review context

## Configuration

Each application repo has a `ralph.yml`:

```yaml
cli:
  backend: "claude"
  timeout: 900          # 15 minutes per iteration
event_loop:
  prompt_file: "PROMPT.md"
  completion_promise: "LOOP_COMPLETE"
  max_iterations: 100
  max_consecutive_failures: 5
```

(As in `identity-stack/ralph.yml` and `identity-model/ralph.yml`, checked 2026-11-01.)

| Field | Description |
|-------|-------------|
| `backend` | AI backend (always `claude` for this workspace) |
| `timeout` | Maximum seconds per iteration |
| `prompt_file` | Entry point prompt (copied from ralph-prompts/) |
| `completion_promise` | String that signals the loop is done |
| `max_iterations` | Safety limit on total iterations |
| `max_consecutive_failures` | Stop if this many iterations fail in a row |
