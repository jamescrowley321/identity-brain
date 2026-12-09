---
title: "Ralph Loop Process"
description: "How a story becomes a pull request: the two loop shapes (phase router and hat collection), state on disk, and worktree isolation."
status: current
last_verified: 2026-12-08
---

# Ralph Loop Process

This document describes how autonomous task execution works across the hub and its child
repositories using [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator), from
story planning to a pull request a person can merge. Loops never merge their own pull requests.

Facts about the prompt set below were read from
`_bmad-output/implementation-artifacts/ralph-prompts/` on 2026-12-08; that directory is the
source of truth and this page drifts from it.

## Overview

A ralph loop is an autonomous execution cycle that takes a story from a queue of GitHub issues,
implements it, reviews it with independent agents, and delivers a PR. Each iteration starts
with a fresh context and persists what it learned to disk, which allows crash recovery, manual
inspection between steps, and no context carried from implementation into review.

## Two loop shapes

The prompt set holds two kinds of loop. On 2026-12-08, 11 of the 20 loop prompts were hat
collections (`zitadel.md` reuses `hats/keycloak-zitadel.yml`); the rest were phase routers or
one-shot audits. `RED-BLUE-GATE.md` is a gate other prompts include, not a loop.

| | Phase router | Hat collection |
|---|---|---|
| Unit of an iteration | One phase of one task (`analyze`, `implement`, …) | One hat's turn, triggered by an event |
| Instructions | Router prompt + one shared file from `phases/` | Prompt (queue, rules, gates) + `hats/<loop>.yml` |
| State on disk | `.claude/task-state.md` | `.ralph/stack-ledger.md` (and `.ralph/specs/`) |
| Review | `review` phase spawns the reviewers in `review-agents/` | Critic hat runs the `blind-peer-review:check` lenses |
| Examples | `run-next-task`, `pim-conformance-evidence`, `token-harness`, `ory-frontend-logout` | `identity-model-stack`, `identity-model-cert-go`, `keycloak-zitadel`, `fastapi-identity-stack` |

**Hat collections** are the newer shape, modelled on ralph's built-in `code-assist`
collection. Roles hand work to each other by publishing events:

```mermaid
flowchart LR
    S["Stacker<br/>picks the next story,<br/>cuts its branch"] -->|tasks.ready| B["Builder<br/>implements"]
    B -->|review.ready| C["Critic<br/>fresh-eyes review<br/>+ mechanical gates"]
    C -->|review.rejected| B
    C -->|review.passed| SH["Shipper<br/>opens the PR,<br/>drives CI"]
    SH -->|ci.failed| B
    SH -->|queue.advance| S
```

`identity-model-stack` stacks each story's branch on the previous one; `keycloak-zitadel`
branches every story from `main`, has two Builders on different models chosen by a tier
column in the queue, and waits for a person to merge each PR before the queue advances. The
specifics are in each `hats/<loop>.yml` header.

The rest of this page describes the phase router in detail, because its phase files are
shared by every loop of that shape.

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

### 4. Stories become GitHub issues

GitHub issues are the single source of truth for all work across all repos. A loop prompt
carries a *Queue* section that lists, in order, the issue numbers it will drive; that queue is
scoped to one loop and dies with it. There is no shared markdown task queue: `task-queue.md`
was retired on 2026-09-05.

### 5. Ralph loop picks up the task

A ralph prompt reads its queue, finds the next open issue in order, and begins execution. `run-next-task.md`, which has no queue of its own, takes the first open issue of the epic it is driving, in the order the epic body lists them.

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
| **complete** | Close the issue (or let the merged PR close it), delete the task-state file, clean up the worktree. | Automated |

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
issue: 140
repo: identity-stack
branch: canonical/error-model-result-types
base_branch: canonical/alembic-schema
worktree: <hub>/worktrees/identity-stack/ralph-<loop>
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

Every loop runs in its own git worktree, so the child's primary clone in `repos/` stays on its
default branch and several loops can run at once without touching each other's files.

```mermaid
flowchart TD
    MAIN["repos/jamescrowley321/identity-model<br/>(primary clone, on main)"]

    subgraph worktrees["worktrees/identity-model/"]
        WT1["ralph-identity-model-stack"]
        WT2["identity-model-cert-go-clone<br/>(RALPH_CLONE=1)"]
        WT3["fix-some-bug<br/>(a person's session)"]
    end

    MAIN --> worktrees

    style worktrees fill:none,stroke:#888,stroke-dasharray:5
```

**Lifecycle** (as `run.sh` does it, read 2026-12-08):
1. **Setup:** `git worktree add <hub>/worktrees/<repo>/ralph-<loop> -b ralph/<loop> origin/<base>`, then the prompt is copied in as `PROMPT.md`
2. **All iterations** execute in that worktree, never in the primary clone
3. **Relaunch** reuses the existing worktree and its `.ralph/` state; a legacy `/tmp/<loop>-ralph` worktree is reused if one exists

**One loop per repository at a time**, because loops sharing a repository share its git
directory. `RALPH_CLONE=1` lifts that: the loop gets its own clone at
`worktrees/<repo>/<loop>-clone` and its worktree is cut from there (used for the Go and Rust
certification loops, which run side by side in identity-model).

The worktree folder is deliberately not hidden; see
[Workspace layout](workspace-layout.md) for why.

## Running a Ralph Loop

### Prerequisites

- [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator) installed
- `ralph.yml` in the target repo (present in identity-stack and identity-model), unless the loop ships its own core config (`keycloak-zitadel.ralph.yml`)
- The target repo cloned at `repos/jamescrowley321/<repo>/` (see [`repos/README.md`](https://github.com/jamescrowley321/identity-brain/blob/main/repos/README.md)); `run.sh` falls back to `~/repos/auth/<repo>/` for older setups

### Starting a loop

```bash
# From the hub: creates worktrees/<repo>/ralph-<loop> off origin/<base>,
# installs the prompt as PROMPT.md, loads hats/<loop>.yml if present, runs ralph
_bmad-output/implementation-artifacts/ralph-prompts/run.sh <loop-name> [repo] [base]

# e.g.
_bmad-output/implementation-artifacts/ralph-prompts/run.sh ory-frontend-logout identity-stack
RALPH_CLONE=1 _bmad-output/implementation-artifacts/ralph-prompts/run.sh identity-model-cert-go identity-model main
```

`repo` is the child's GitHub name and defaults to `identity-model`; `base` defaults to `main`.
Some loops cannot use `run.sh` and say so in their hat file's header: `keycloak-zitadel` needs a
worktree under `$HOME` for Docker bind mounts and its own core config.

### Monitoring

```bash
# Current phase and task (phase router)
cat .claude/task-state.md | head -10

# Current story and history (hat collection)
cat .ralph/stack-ledger.md

# Full task state with review findings
cat .claude/task-state.md

# List active worktrees
git worktree list

# Every loop across the hub, its children and ~/repos/auth (the ralph-status skill's helper)
uv run .agents/skills/ralph-status/scripts/ralph_state.py
```

### Available Prompts

The prompt set is the source of truth — see [`_bmad-output/implementation-artifacts/ralph-prompts/`](https://github.com/jamescrowley321/identity-brain/tree/main/_bmad-output/implementation-artifacts/ralph-prompts/) (plus `phases/`, `review-agents/` and `hats/`). The directory listing is authoritative; this list drifts. On 2026-12-08 it held:

- **General:** `run-next-task.md`, `planning-reality-audit.md`, `retro-review-sweep.md`, and `RED-BLUE-GATE.md` (a gate other prompts include, not a loop)
- **identity-stack:** `keycloak-zitadel.md`, `zitadel.md`, `fastapi-identity-stack.md`, `ory-frontend-logout.md`
- **identity-model:** `identity-model-stack.md`, `identity-model-contract.md`, `identity-model-cert-go.md`, `identity-model-cert-rust.md`, `identity-model-parity-1.md`, `identity-model-parity-2.md`, `identity-model-v5-conformance.md`, `identity-model-v5-fapi.md`, `identity-model-go-rust-parity.md`, `pim-fapi2-hardening.md`, `pim-conformance-evidence.md`, `pim-capacity-breakpoint.md`, `token-harness.md`

Which issues each loop drives is in [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md); whether a loop is running is what the `ralph-status` skill reports.

### Stopping a loop

Ralph loops can be stopped between iterations (each iteration is a clean exit point). Cancel the ralph process — the task-state file persists so the loop can resume.

### Adjusting the queue

Close, relabel or reprioritise issues on GitHub, or edit the epic body that orders the stories. A loop's own *Queue* section is part of its prompt: do not edit it while the loop is running, because the next iteration reads the changed file.

## Cross-Repo Dependencies

A loop works in one repository and never modifies another (a rule in every prompt). The one
runtime coupling between repositories is that `identity-stack`'s backend depends on
`py-identity-model`; when a story needs a library change first, that change is its own issue in
`identity-model`, and the identity-stack story waits for the released version. Loops do not
track cross-repo dependencies for you: the epic body says what blocks what.

## Iteration Model

Each ralph invocation runs **one phase per iteration**, then exits cleanly:

```
Iteration 1:  Read queue → Pick issue → setup phase → write state → exit
Iteration 2:  Read state → analyze phase → update state → exit
Iteration 3:  Read state → implement phase → update state → exit
Iteration 4:  Read state → test phase → update state → exit
...
Iteration N:  Read state → ci passes → mark done → delete state → exit
Next issue:   No state file → Read queue → Pick next issue → repeat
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

(As in `identity-stack/ralph.yml`, checked 2026-12-08. Hat collections override `event_loop` in their own file: `max_iterations: 400` and `max_runtime_seconds: 604800`, because a long stack takes days.)

| Field | Description |
|-------|-------------|
| `backend` | AI backend (always `claude` for this workspace) |
| `timeout` | Maximum seconds per iteration |
| `prompt_file` | Entry point prompt (copied from ralph-prompts/) |
| `completion_promise` | String that signals the loop is done |
| `max_iterations` | Safety limit on total iterations |
| `max_consecutive_failures` | Stop if this many iterations fail in a row |
