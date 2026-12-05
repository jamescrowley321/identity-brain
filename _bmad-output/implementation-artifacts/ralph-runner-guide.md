# Ralph Loop Runner Guide

Quick reference for running autonomous task execution with [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator). For full process docs, see [docs/ralph-loop-process.md](../../docs/ralph-loop-process.md). For token efficiency architecture, see [docs/ralph-loop-efficiency.md](../../docs/ralph-loop-efficiency.md).

## Architecture

All prompts use the **router + shared phase file** pattern:
- **Router** (`ralph-prompts/*.md`): task queue, routing logic, domain rules (396–2,332 words measured 2026-11-01)
- **Phase files** (`ralph-prompts/phases/*.md`): generic, shared across all loops (~75–650 words each)
- **Review agents** (`ralph-prompts/review-agents/*.md`): loaded only by subagents during review phase

## Running

```bash
# Creates /tmp/<loop>-ralph off origin/<base>, installs the prompt as PROMPT.md,
# loads hats/<loop>.yml if it exists, and runs ralph.
_bmad-output/implementation-artifacts/ralph-prompts/run.sh <loop-name> [repo] [base]
```

`repo` is the local directory under `~/repos/auth/` (default `py-identity-model`, the local
checkout of `identity-model`); `base` defaults to `main`. One loop per repo at a time.

Each iteration completes one phase, persists state to `.claude/task-state.md`, and exits.

## Available Prompts

| Prompt | Purpose | Target Repos |
|--------|---------|-------------|
| `run-next-task.md` | General task execution from queue | All repos |
| `ory-frontend-logout.md` | Ory SSO provider — Epic 4 (provider-agnostic frontend) + Epic 5 (provider-aware logout + E2E); worktree-based, RED/BLUE gate | identity-stack |
| `pim-fapi2-hardening.md` | FAPI2 RP gating items (private_key_jwt, RFC 9207) + jwks-cache LRU (worktree-run) | py-identity-model |
| `token-harness.md` | TH-1..TH-3: RS boot + correctness matrix + Locust load/soak + feature-proof (worktree-run) | py-identity-model |
| `pim-capacity-breakpoint.md` | TH-4: capacity & breakpoint — ramp-to-SLO-breach, worker scaling, nightly full sweep (worktree-run) | py-identity-model |
| `identity-model-go-rust-parity.md` | **Go/Rust catch-up** — Rust extended tier (revocation, token exchange, DPoP), Go advanced tier (client auth, PAR), cross-language correctness fixes. Supersedes `identity-model-rust-extended.md` (worktree-run) | identity-model |
| `pim-conformance-evidence.md` | **Finish OIDF conformance** — make the hosted suite the CI standard across all twelve plans, then evidence packages for the next certification round + FAPI 2.0 (worktree-run) | identity-model |
| `identity-model-stack.md` | Stacked-PR series off `main`, driven by the hat collection `hats/identity-model-stack.yml` (Stacker → Builder → Critic → Shipper); never merges | identity-model |
| `planning-reality-audit.md` | Read-first, one-shot audit: finds where the planning artifacts, the sibling repos' actual state and their open GitHub issues disagree. Not a fix loop | identity-brain (reads all repos) |
| `retro-review-sweep.md` | **Retrospective review audit** — run the blind-peer-review lenses against already-merged, unreviewed PRs and file issues for confirmed findings. One-shot, fresh session, files issues but fixes nothing | identity-model (any repo) |

> Completed one-shot loops (PRD 5 `canonical-identity`, PRD 2 `api-gateway`, `repository-base-refactor`, dated planning sessions) are listed in [`_archive/README.md`](../../_archive/README.md); the files live in git history.

> **One workstream per repo.** `identity-model-go-rust-parity.md` and `pim-conformance-evidence.md` both
> target `identity-model`. Run them sequentially — wait for one to write LOOP_COMPLETE before starting the
> other. The same applies to any other loop touching that repo.

## Phase Pipeline

Feature: `setup → analyze → implement → test → review → review-fix → pr → docs → ci → complete` (`run-next-task.md`: no `setup` or `docs`)
Fix: `(setup →) fix → test → review → review-fix → ci → complete`

Review phase spawns conditional subagents based on change scope (auth changes get all 5 reviewers; docs-only gets Acceptance only). Review-fix uses delta-only re-review (max 3 iterations).

## Monitoring

```bash
cat .claude/task-state.md       # Current phase and task
git worktree list               # Active worktrees
/ralph-status                   # Full dashboard
/ralph-audit                    # Token efficiency audit
```

## Adjusting the Queue

Reorder, skip or add work by editing the GitHub issues — close what is out of scope, and edit the epic body that orders its stories. A loop driven by a per-workstream prompt takes its order from that prompt's embedded queue instead. See [`status.md`](status.md).
