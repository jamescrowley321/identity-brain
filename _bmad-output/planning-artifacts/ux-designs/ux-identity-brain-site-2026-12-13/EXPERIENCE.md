---
name: identity-brain site
status: draft
updated: 2026-12-13
supersedes: ../ux-identity-brain-site-2026-12-08/
sources:
  - site/src/pages/index.tsx
  - site/sidebars.ts
  - docs/index.md
  - docs/how-the-brain-works.md
  - docs/concepts/
  - AGENTS.md
design: ./DESIGN.md
---

# identity-brain site: the brain as a cycle

How the published site explains the brain, rebuilt around how James actually uses it.
Supersedes [the 2026-12-08 design](../ux-identity-brain-site-2026-12-08/EXPERIENCE.md), which
shipped as identity-brain#178. Visual detail for the diagram is in [DESIGN.md](DESIGN.md);
where the two disagree, this file wins.

## Why

James's verdict on identity-brain#178 (2026-12-12): *"The brain as a system doesn't make sense."* Asked
what was wrong, he named two things (2026-12-13):

1. **The diagram doesn't make sense.** The concept map draws twelve boxes of different kinds
   (places like the hub and the tracker, rules like ground truth, activities like loops and
   review, procedures like skills and resuming) the same way, joined in its top row by lines
   that mean nothing. Only part of it shows a flow, and no actor appears in it.
2. **How he uses it isn't covered.** The only account of use is a pointer table at the
   bottom of `how-the-brain-works.md`. Nothing puts his routine together, and the agent
   that supervises his loops is not described anywhere in the tree.

## How the brain is used (James, 2026-12-13)

This is the system the site must show. Three roles, three cycles.

```
  YOU (hub session)     resume → go through PRs → replan ⇄ planning cycle → launch loops
                           ▲                                     │ issue queue, launch
                           │ pull requests                       ▼
  LOOPS (while away)    take issue → worktree → build → cold review → open PR
                                       ▲                    │
                     restart / fix /   │                    │ status, stalls, red CI
                     re-scope          │                    ▼
  SUPERVISING AGENT     watches the loops · restarts · fixes CI · re-scopes
```

Pull requests, the queue and the launch go straight between James and the loops; the
supervising agent relays none of them. The drawn version is in [DESIGN.md](DESIGN.md).

- **James's cycle.** Resume (`/resume-brain`), go through the pull requests the loops opened
  (merge, send back, close), replan, launch loops (`run.sh`). Then he leaves, and later
  "rinse and repeat".
- **The planning cycle.** Replan is a cycle of its own, entered from his when needed: idea →
  decision or research in `docs/` → epic → issues in the child that does the work → the
  loops' queue.
- **The supervising agent.** An agent James leaves running over the loops. Its authority
  (James, 2026-12-13):

  | It may | Left to James |
  |---|---|
  | Restart a stuck loop | Launch new loops |
  | Fix red CI, rebase a conflicted pull request | Merge |
  | Edit a loop's prompt, re-scope an issue | Replan: the direction itself |

- **The loops.** Take the next issue, work it in a worktree, build, review in a fresh
  context, open a pull request. They never merge.

## Claims on the current landing page, checked 2026-12-14

James (2026-12-14): the site "is making claims that aren't true"; verify every claim on the
landing page. Each was checked against the tree, GitHub or the workflow files. The new home
page must not repeat a claim in the *Overstated* or *False* rows.

| Claim on `/` (identity-brain#178) | Checked against | Verdict | What the new page says instead |
|---|---|---|---|
| Code repos are cloned inside the hub | `repos/jamescrowley321/` holds 4 clones | True | Keep |
| Status lives in issues "and nowhere else" | AGENTS.md; `status.md` has no status words; all 26 epics are mapped | True | Keep |
| Every document carries the date it was checked | Every `docs/` page has `last_verified`; `check_hub.py` passes, 8 pages over 60 days | True | Keep, with "and a check warns when it goes stale" |
| Primary checkouts stay clean | Hub and 4 child primaries on `main`, clean | True | Keep |
| Sessions and loops work in worktrees | `run.sh` always makes `worktrees/<repo>/ralph-<loop>`; `run-next-task.md` still says "no worktree" (stale prompt text) | True in practice | Keep; prompt text is not edited here (loop prompt) |
| Merged work's worktrees are removed | 6 child worktrees left behind | Oversight, not a false rule (James, 2026-12-14) | Keep the rule |
| Handoff notes are leads to check | `resume-brain` SKILL.md | True | Keep |
| Old artifacts stay recoverable | 42 of 45 `_archive` rows found in history; 3 are listed by bare file name | True | Keep |
| Each idea is mapped once, epic → issues | 26 of 26 epics have a `status.md` row | True | Keep |
| Tracks "don't gate each other" | `roadmap.md`: one real coupling, the identity-stack pin on py-identity-model | Overstated | "Independent, apart from one dependency pin" |
| "Four independent tracks behind an open-source identity library" (door) | Track 3 includes private `oss-admin`; Track 4 is agent-memory research, not the library | False | "Four tracks: the library, its proving ground, provider expertise, and a research track" |
| "Reviewers read them cold" | `claude.yml`: lenses are subagents of one session, same model family, run only on `opened`/`ready_for_review`; the file itself says "not a merge gate … advice" | Overstated | "Every pull request gets a clean-context Claude review when it is opened; it is advice, from the same model family that writes most of the code. A second opinion from another model, in Codex or pi, happens sometimes and is meant to become routine (identity-brain#180)." Same correction on `concepts/fresh-context-review` (James, 2026-12-14) |
| "Agents propose; a person merges" | All merges are made by James's account; identity-brain#178 was merged by an agent at his explicit request | Overstated | "Agents propose; a person decides every merge" |
| Map: a merge → "the issue closes" | Of the last 20 merged PRs, 3 in identity-model and 6 in identity-stack closed an issue; keycloak-zitadel uses `Part of`, never `Closes` | False as drawn | Drop the edge; say issues are closed by the merge or by hand |
| The concept map as "the brain as a system" | James (2026-12-13) | Doesn't make sense | Replaced by the cycle diagram |
| (Omission) nothing supervises the loops | James (2026-12-13) | Missing | The supervising agent |

## Goals, non-goals, anti-goals

- **Goal.** A first-time visitor, after the home page, can explain to a colleague: one
  person sets direction and decides every merge; an agent supervises the loops for them; the loops do the work;
  and here is what moves between them.
- **Goal.** James's actual routine is written down, step by step, with the command used at
  each step.
- **Non-goal.** New visual identity. Colours, type and layout from the 2026-12-08
  [DESIGN.md](../ux-identity-brain-site-2026-12-08/DESIGN.md) stand.
- **Non-goal.** Rewriting the domain, program, governed-brain or record sections, or `/desk`.
- **Anti-goal.** Live status anywhere on the site (unchanged rule: it would recreate the
  retired tracker). The diagram shows *kinds* of things that flow, never counts.
- **Anti-goal.** A diagram whose boxes are of mixed kinds. Every box in the main picture is
  a step someone (or something) takes.

## Approaches considered

| Approach | Trade-off | |
|---|---|---|
| **A. Lead with the cycle, regroup everything under it** | About the size of identity-brain#178; tells one story and keeps the per-concept pages someone copying the pattern needs | **Chosen (James, 2026-12-13)** |
| B. Replace only the diagram, add a "how I use it" page | Cheapest, but the twelve-concept sidebar keeps telling the checklist story louder | Rejected |
| C. One narrative home page, "a day in the brain" | Strongest story; demotes the concepts to a glossary and loses what each part is for | Rejected |

## Information architecture

### Home (`/`)

Top to bottom:

1. **Title and definition, rewritten as a system.** Proposed lede: *"A brain is one
   repository where a person plans work across many repositories, and agents carry it out:
   loops do the work, a supervising agent keeps them running, and the person reviews what
   comes back and decides every merge."* Sub-line unchanged: this one plans a multi-repo identity
   platform.
2. **The cycle diagram** (replaces the concept map). Three horizontal bands, one per role,
   plus the planning cycle hanging off *Replan*. Every step box links to the page that
   explains it. Arrows between bands are labelled with what moves (pull requests, the issue
   queue, restart / fix / re-scope, status and stalls). Caption reads the cycle in one
   sentence. Detail in [DESIGN.md](DESIGN.md).
3. **"A session in the brain"**: James's four steps as a numbered list, each with one
   sentence of what he does, the command or skill he uses, and a link:

   | Step | What happens | Used |
   |---|---|---|
   | Resume | Rebuild where things stand from live state, not memory | `/resume-brain` |
   | Go through PRs | Read the reviews, merge, send back or close; the issue is closed by the merge or by hand | GitHub, review bots |
   | Replan | Adjust the plan to what came back; enter the planning cycle when needed | BMAD skills, `docs/`, issues |
   | Launch loops | Start loops on the queue, then open a session (Claude Code, Codex or pi) to supervise them | `run.sh`, an agent session |

   Followed by one line: *"Then step away. Come back, and start again at Resume."*
4. **Two doors**, unchanged: run the program (`/desk`, program map) / learn the pattern
   (concepts).

**Removed from home:** the six-principle grid. Each principle moves to the step it guards
(builder's call, see below), so the home page has one picture and one routine, nothing else.

### Concept pages, regrouped by role

URLs do not change (every existing `docs/concepts/<id>` stays), so no inbound link breaks.
Only the sidebar grouping, the reading order, each page's opening line and the
next/previous chain change. One page is new.

| Sidebar group | Pages, in order |
|---|---|
| Start here | What a brain is (`index`), A session in the brain (`how-the-brain-works`, retitled) |
| Your cycle | Resuming, Ground truth, The human merge |
| The planning cycle | Plan, not status, Tracks, From idea to issue |
| The supervising agent | **The supervising agent** (new: `concepts/supervisor`) |
| The loops | Loops, Worktrees, Fresh-context review |
| What it runs on | The hub, Skills, Retiring |

`concepts/index.md` keeps its table but grouped the same way, with the diagram's text
equivalent at the top.

### The new page: the supervising agent

Same four parts as every concept page (what it is, why it exists, how identity-brain does
it, where to look). Must state its authority table above, and that it never launches new
loops and never merges.

**How identity-brain does it, today (James, 2026-12-14):** James opens an ordinary agent
session (Claude Code, Codex or pi) in the hub after launching loops, and leaves it watching
them within the authority table. There is no saved prompt or skill yet. The page says so
plainly and names identity-brain#179, the planned `supervise-loops` skill, under "where to
look". It must not describe the skill as existing. When identity-brain#179 lands, its pull request points
the page at the skill.

### `how-the-brain-works.md` → "A session in the brain"

Keeps its id (URL unchanged). Becomes the full walk-through of the session: each of the
four steps in detail, then the planning cycle, then what the supervising agent and loops do
while James is away, then what he finds when he comes back. The layout tree, the children
table and "What keeps it honest" stay, moved below the walk-through. The mermaid flowchart
is removed (the home diagram replaces it).

### `docs/index.md` ("What a brain is")

Definition updated to match the new lede; the problem list gains the missing one: *loops
left alone stall, go red, or drift, and nobody notices until the next session* (answered by
the supervising agent). The "holds / never holds" table stays.

## Rule change for the implementation pull request

`AGENTS.md` *Do not touch* currently forbids editing anything under `ralph-prompts/`
because a running loop reads it. The supervising agent edits prompts. New rule
(Claude's proposal, not objected to by James, 2026-12-13; details are Claude's call):

- **Stop, edit, restart.** Whoever edits a loop's prompt (James or the supervising agent)
  stops that loop first, edits the hub copy under `ralph-prompts/`, re-copies it into the
  loop's worktree as `PROMPT.md` where that loop uses a copy, then starts it again.
- **Restarting the same loop is a restart**, which the supervising agent may do. Starting a
  loop on a different prompt or queue is a launch, which stays with James.
- **Never edit a prompt under a running loop**, either copy. The reason is unchanged: a loop
  must never read a half-changed prompt.

The rule has mirrors that must change with it: `site/static/workspace.yml` (its
`legacy_note` and the `ralph-prompts/` do-not-touch reason), `docs/concepts/loops.md` ("never
edited while a loop may be running"), and the new supervising-agent page. `token-harness.md`'s
own instruction to edit and re-copy mid-run is a loop prompt and is not edited here; the
rule in `AGENTS.md` governs.

## Also in the implementation pull request

Three documents still name `4.1.2` as the latest Python release; verify `4.1.3` on PyPI
(shipped 2026-12-10 with identity-model#1286) and update `docs/roadmap.md`, `docs/ideas.md`,
`docs/oidc-certification-analysis.md` and their `last_verified`.

## Naming: "supervising agent", not "orchestrator"

The loops already run on a tool called Ralph Orchestrator, and loop prompts speak of an
"orchestrator worktree". To keep one word meaning one thing, the role James described is
called **the supervising agent** everywhere on the site (Claude's call, 2026-12-13). The new
page is `docs/concepts/supervisor.md`; its first paragraph says it is not Ralph Orchestrator,
which is what runs each loop.

## Constraints

- Every `docs/` page: four front-matter keys and a `site/sidebars.ts` entry;
  `uv run tools/check_hub.py` passes, including `site/static/llms.txt` links (add the new
  page there).
- `onBrokenLinks: 'throw'`: the diagram's step boxes render through Docusaurus `Link` so a
  broken link fails the build, as today.
- No preview deploy: verify locally with `npm run build` and `npm run serve`.
- No invented identifiers; work is referred to as `repo#N`.

## Left to the builder

- Exact wording of every page, within the content above.
- Where each of the six removed principles lands (the step page it guards), as long as none
  is lost.
- Diagram geometry, within [DESIGN.md](DESIGN.md).
