# Ralph Loop Runner Guide

Quick reference for running autonomous task execution with [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator). For full process docs, see [docs/ralph-loop-process.md](../../docs/ralph-loop-process.md). For token efficiency architecture, see [docs/ralph-loop-efficiency.md](../../docs/ralph-loop-efficiency.md).

## Architecture

Two loop shapes; [docs/ralph-loop-process.md](../../docs/ralph-loop-process.md#two-loop-shapes) compares them.

- **Phase router.** The prompt (`ralph-prompts/*.md`) holds the queue, routing and rules; each iteration loads one shared phase file (`ralph-prompts/phases/*.md`). Review agents (`ralph-prompts/review-agents/*.md`) are loaded only by subagents during the review phase. State: `.claude/task-state.md`.
- **Hat collection.** The prompt holds the queue, rules and gates; `ralph-prompts/hats/<loop>.yml` defines the Stacker → Builder → Critic → Shipper roles. State: `.ralph/stack-ledger.md` and `.ralph/specs/`.

Loop prompts measured 412–3,774 words on 2026-12-08 (`wc -w`).

## Running

```bash
# From the hub: creates worktrees/<repo>/ralph-<loop> off origin/<base>, installs the prompt
# as PROMPT.md, loads hats/<loop>.yml if it exists, and runs ralph.
_bmad-output/implementation-artifacts/ralph-prompts/run.sh <loop-name> [repo] [base]

# Two loops in the same repo at once: give this one its own clone.
RALPH_CLONE=1 _bmad-output/implementation-artifacts/ralph-prompts/run.sh identity-model-cert-go identity-model main
```

`repo` is the child's GitHub name (default `identity-model`), read from `repos/jamescrowley321/<repo>/` and falling back to `~/repos/auth/<repo>/`; `base` defaults to `main`. One loop per repo at a time unless `RALPH_CLONE=1`. Relaunching reuses the existing worktree and its state. A hat file's header gives the launch command when it differs (`keycloak-zitadel` needs a worktree under `$HOME` and its own core config, so it does not use `run.sh`; `fastapi-identity-stack` and `identity-model-stack` take a base branch).

## Available Prompts

The directory is authoritative; this table was read from it on 2026-12-08. Which issues each loop drives is in [`status.md`](status.md).

| Prompt | Shape | Purpose | Target repo |
|--------|-------|---------|-------------|
| `run-next-task.md` | phases | General task execution: the next open issue of the epic being driven | any |
| `planning-reality-audit.md` | one-shot | Read-first audit of where planning artifacts, the children's actual state and their open issues disagree. Not a fix loop | identity-brain (reads all repos) |
| `retro-review-sweep.md` | one-shot | Run the blind-peer-review lenses against already-merged, unreviewed PRs and file issues for confirmed findings. Fixes nothing | any |
| `keycloak-zitadel.md` | hats | Keycloak and Zitadel providers, canonical authorization and sync; every story from `main`, waits for a person to merge each PR | identity-stack |
| `ory-frontend-logout.md` | phases | Ory: provider-agnostic frontend and provider-aware logout with E2E; RED/BLUE gate | identity-stack |
| `fastapi-identity-stack.md` | hats | Stacked PRs for the fastapi-identity-model gaps | identity-model |
| `identity-model-stack.md` | hats | Stacked-PR series off `main`; never merges | identity-model |
| `identity-model-contract.md` | hats | Re-base Go and Rust on the Python 5.0 contract | identity-model |
| `identity-model-cert-go.md`, `identity-model-cert-rust.md` | hats | OIDF RP certification for Go and Rust, continuing through every RP plan; run side by side with `RALPH_CLONE=1` | identity-model |
| `identity-model-parity-1.md`, `identity-model-parity-2.md` | hats | Cross-language parity: enforcement, Python and semantics; then Go and Rust | identity-model |
| `identity-model-v5-conformance.md` | hats | py 5.0, phase 1: conformance coverage. Runs first | identity-model |
| `identity-model-v5-layers.md` | hats | py 5.0, phase 2: incremental move to the protocol and flows layers. Its gate holds it until phase 1 is merged | identity-model |
| `identity-model-v5-fapi.md` | hats | py 5.0 FAPI completeness | identity-model |
| `identity-model-go-rust-parity.md` | phases | Go/Rust catch-up: Rust extended tier, Go advanced tier, cross-language fixes | identity-model |
| `pim-conformance-evidence.md` | phases | Make the hosted OIDF suite the CI standard, then evidence for the next certification round | identity-model |
| `pim-fapi2-hardening.md` | phases | FAPI 2.0 RP gating items (`private_key_jwt`, RFC 9207) and the JWKS cache | identity-model |
| `token-harness.md` | phases | Resource-server token harness: boot, correctness matrix, Locust load and soak | identity-model |
| `pim-capacity-breakpoint.md` | phases | Capacity and breakpoint: ramp to SLO breach, worker scaling, nightly sweep | identity-model |

`RED-BLUE-GATE.md` is a gate that other prompts include, not a loop.

> Completed one-shot loops (`canonical-identity`, `api-gateway`, `repository-base-refactor`, dated planning sessions) are listed in [`_archive/README.md`](../../_archive/README.md); the files live in git history.

## Phase Pipeline (phase routers)

Feature: `setup → analyze → implement → test → review → review-fix → pr → docs → ci → complete` (`run-next-task.md`: no `setup` or `docs`)
Fix: `(setup →) fix → test → review → review-fix → ci → complete`

Review phase spawns conditional subagents based on change scope (auth changes get all 5 reviewers; docs-only gets Acceptance only). Review-fix uses delta-only re-review (max 3 iterations).

## Monitoring

```bash
cat .claude/task-state.md       # Phase router: current phase and task
cat .ralph/stack-ledger.md      # Hat collection: current story and history
git worktree list               # Active worktrees
/ralph-status                   # Full dashboard (the ralph-status skill)
/ralph-audit                    # Token efficiency audit (the ralph-audit skill)
```

## Adjusting the Queue

Reorder, skip or add work by editing the GitHub issues — close what is out of scope, and edit the epic body that orders its stories. A loop driven by a per-workstream prompt takes its order from that prompt's embedded queue instead. See [`status.md`](status.md).
