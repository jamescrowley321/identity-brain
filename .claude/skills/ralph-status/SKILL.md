---
name: ralph-status
description: Monitor active ralph loops across the auth workspace. Shows task-state, worktrees, phase progress, task queue summary, and open PRs for each repo. Use when the user says "ralph status", "check ralph", "loop status", or "what's ralph doing".
allowed-tools: Bash, Read, Glob, Grep
---

# Ralph Loop Status Dashboard

Show the current state of all ralph loops running across the auth workspace (`~/repos/auth/`).

The workspace's active local checkouts are `identity-stack`, `identity-model`,
`terraform-provider-descope` and `identity-stack-planning`. One local directory name does not
match GitHub: `~/repos/auth/identity-stack-planning/` is the GitHub repository
**`identity-brain`**. So the local loops below iterate directory names, and the `gh` loops
iterate GitHub names.

## Step 1: Enumerate every worktree across all repos

Find every checkout first: the hub's child clones, the hub itself, and the legacy
checkouts under `~/repos/auth/` (both layouts can be in use at once):

```bash
HUB="$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"
CHECKOUTS="$(ls -d "$HUB" "$HUB"/repos/*/*/ ~/repos/auth/identity-stack ~/repos/auth/identity-model \
  ~/repos/auth/terraform-provider-descope ~/repos/auth/identity-stack-planning 2>/dev/null)"
```

Ralph loops almost always run in an isolated worktree — under the hub's `worktrees/`, or
under `/tmp/` for loops launched before the hub layout — and the
loop's `task-state*.md` lives in **that worktree's** `.claude/` — NOT in the
primary checkout. So discovery must be worktree-driven: searching only the
primary checkouts' `.claude/` misses every `/tmp` loop and reports a false
"no active loop".

List all worktrees (primary checkout + `/tmp/` isolation worktrees) for every repo:

```bash
for d in $CHECKOUTS; do
  git -C "$d" worktree list --porcelain 2>/dev/null | awk '/^worktree /{print $2}'
done | sort -u
```

## Step 2: Discover active task-state files (in EVERY worktree)

For each worktree path from Step 1, search its `.claude/` for task-state files.
This is the step that catches loops running in `/tmp`:

```bash
for d in $CHECKOUTS; do
  git -C "$d" worktree list --porcelain 2>/dev/null | awk '/^worktree /{print $2}'
done | sort -u | while read -r wt; do
  find "$wt/.claude" -maxdepth 2 -name 'task-state*.md' 2>/dev/null
done
```

For each file found, read it and extract the metadata header fields:
- `task_id` or `story` (identifier)
- `issue` (GitHub issue number)
- `branch` (working branch)
- `base_branch` (parent branch)
- `worktree` (filesystem path, if using worktree isolation)
- `phase` (current execution phase)

Match each task-state to the worktree it was found in **and** to its `worktree:`
field — a loop's home worktree (which holds the task-state) may differ from the
per-task code worktree it points at (e.g. loop home `/tmp/pim-fapi2-ralph`
tracks the current task while the code lives in `/tmp/pim-T252`). Flag:
- **orphaned** worktree — a `/tmp/` worktree with no task-state (an orchestrator
  base between stories, or a manual/abandoned worktree);
- **stale** task-state — its `worktree:` path no longer exists (a completed or
  abandoned loop; often also `phase: complete`).

## Step 3: Check open PRs

For each repo, check for open PRs:

```bash
for repo in identity-stack identity-model terraform-provider-descope identity-brain; do
  echo "== $repo =="
  gh pr list --repo jamescrowley321/$repo --state open \
    --json number,title,headRefName,isDraft,mergeStateStatus,statusCheckRollup --limit 20 2>/dev/null
done
```

Cross-reference PR branches with active task-state branches to identify which PRs are associated with active loops.

## Step 4: Summarise the work queue

The queue is GitHub issues (the markdown `task-queue.md` was retired 2026-09-05 — see
`_bmad-output/implementation-artifacts/status.md`). For each repo, count what is open:

```bash
for r in identity-model identity-stack terraform-provider-descope identity-brain; do
  echo "$r: $(gh issue list -R jamescrowley321/$r --state open --limit 200 --json number | jq length) open"
done
```

Where a loop is driving a specific epic, expand that epic to show which stories remain:

```bash
gh issue view <epic> -R jamescrowley321/<repo>
```

## Step 5: Display the dashboard

Format the output as a structured dashboard. Use this template:

```
## Ralph Loop Status

### Active Loops

For each active task-state file found:

**{repo}** — `{task_id or story}` (issue #{issue})
- Phase: `{phase}`
- Branch: `{branch}` (base: `{base_branch}`)
- Worktree: `{worktree path}` {or "in-repo" if no worktree}
- PR: #{pr_number} {title} {check_status} {or "no PR yet" if phase < ci}

If no active loops found, display: "No active ralph loops detected."

### Worktree Summary

| Repo | Path | Branch | Linked Task |
|------|------|--------|-------------|
| ... | ... | ... | ... |

Flag orphaned worktrees (no task-state) or stale references (task-state points to missing worktree).

### Task Queue Progress

| Repo | Open issues |
|------|-------------|
| identity-model | ... |
| identity-stack | ... |
| terraform-provider-descope | ... |
| identity-brain | ... |

Step 4 counts open issues only; expand an epic when a loop is driving it.

### Open PRs

For each repo with open PRs, list them with CI status:

**{repo}** ({count} open)
- #{number} {title} — `{branch}` — CI: {pass/fail/pending}
```

## Phase Reference

Valid phases in order of execution:

**Feature/Story loops:** setup > analyze > implement > test > review > review-fix > pr > docs > ci > complete (`run-next-task.md` has no setup or docs)

**Fix loops:** (setup >) fix > test > review > review-fix > ci > complete

**Legacy phases** (may appear in old task-state files): analysis, plan, anchor, execute, review-blind, review-edge, review-acceptance, review-security, ci-fix, checkout

## Notes

- Task-state files are the primary indicator of an active loop — but they live in
  the worktree that is running the loop, so search **every worktree's** `.claude/`
  (Steps 1–2), not just the primary checkouts, or you will miss every `/tmp` loop.
- Multiple task-state files (in different worktrees, or `task-state.md` +
  `task-state-gateway.md`) indicate parallel loops.
- Loops run in `/tmp/` worktrees for filesystem isolation; an orchestrator loop
  may hold the task-state in its home worktree while spawning a separate per-task
  code worktree.
- The `phase` field tells you exactly where the loop is in its workflow cycle.
- Hat-based loops (those with a `ralph-prompts/hats/<loop>.yml`, such as
  `identity-model-stack`) keep no task-state file. Their state is `.ralph/stack-ledger.md`
  and `.ralph/specs/<issue>/` in the loop worktree (`/tmp/<loop>-ralph`).
- If a task-state exists but the ralph process is not running, the loop is
  paused/crashed — the state file allows resumption.
