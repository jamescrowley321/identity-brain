---
title: "How the brain works"
description: "The end-to-end walk-through: how the hub and its child repositories are laid out, and how a piece of work moves from an idea to a merged pull request, with a link to the concept behind each step."
status: current
last_verified: 2026-12-10
---

# How the brain works

`identity-brain` is the **planning and orchestration hub** for a multi-repo, open-source
identity platform. It holds the reasoning behind the platform: architecture decisions,
identity-domain research, epics, and the prompts that drive autonomous agents. It holds **no
application code**. The code lives in four child repositories, which are cloned *into* the
hub so one agent session can read the plan and change the code from the same folder.

This page is the walk-through: the layout, then one piece of work from idea to merge. The
ideas behind each step (why status stays out of documents, why reviewers start cold, why a
person merges) each have a short page of their own under [Concepts](concepts/index.md); start
with [What a brain is](index.md) if you are new to the pattern.

## The layout

```text
identity-brain/                  the hub: agents are opened here
├── AGENTS.md                    operating rules for every agent harness (CLAUDE.md imports it)
├── docs/                        this knowledge base, published as the site
├── _bmad-output/
│   ├── planning-artifacts/      epics, architecture notes, parity reports
│   └── implementation-artifacts/
│       ├── status.md            planning artifact → GitHub issue map (no status words)
│       ├── ralph-runner-guide.md
│       └── ralph-prompts/       loop prompts, phase files, hat collections, review agents
├── .agents/skills/              the hub's own skills, for every harness
├── .claude/skills/              generated copies for Claude Code (do not edit)
├── _bmad/                       vendored BMAD-METHOD install (do not edit)
├── _archive/README.md           index of retired artifacts; the files live in git history
├── site/                        the Docusaurus toolchain, llms.txt and workspace.yml
├── tools/                       check_hub.py and sync_claude_skills.py
├── repos/<owner>/<repo>/        child clones, on their default branch   (git-ignored)
└── worktrees/<repo>/<branch>/   every branch's working tree, hub's and children's (git-ignored)
```

The children, as of 2026-12-10 (the registry is the table in
[`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#child-repositories)):

| Child | What it is | Track |
|---|---|---|
| `identity-model` | Polyglot OIDC/OAuth 2.0 client library: `py/` (PyPI `py-identity-model`, OpenID Certified RP), `go/`, `rust/` (crate `rs-identity-model`), `spec/`, `conformance/` | Library |
| `identity-stack` | FastAPI + React + Terraform proving ground that runs the library against real providers | Proving ground |
| `terraform-provider-descope` | Fork of the Descope Terraform provider | Expertise |
| `oss-admin` *(private)* | Terraform roots for the repositories' GitHub settings, branch protection and CI secrets. Read-only to agents unless a person asks | Expertise |

## The program

The work is split into four independent [tracks](concepts/tracks.md) that do not gate each
other: Library, Proving ground, Expertise and Governed brain. What each is for, and what done
looks like, is the [program map](roadmap.md).

## How a piece of work moves

```mermaid
flowchart LR
    I[Idea or finding] --> D["Decision or research<br/>docs/"]
    D --> E["Epic<br/>_bmad-output/planning-artifacts/epics/"]
    E --> G["GitHub issues<br/>in the child that does the work"]
    G --> M["status.md row<br/>artifact → issue"]
    G --> X{Executed by}
    X -->|a session| W["worktree under<br/>worktrees/&lt;repo&gt;/"]
    X -->|a ralph loop| R["ralph-prompts/&lt;loop&gt;.md<br/>launched by run.sh"]
    W --> P[Pull request in the child]
    R --> P
    P --> V["Fresh-context review<br/>blind-peer-review lenses"]
    V --> H[A person merges]
```

Each step is a concept: [from idea to issue](concepts/idea-to-issue.md),
[worktrees](concepts/worktrees.md), [loops](concepts/loops.md),
[fresh-context review](concepts/fresh-context-review.md) and
[the human merge](concepts/human-merge.md). Throughout, the documents carry the plan and the
issues carry the status ([plan, not status](concepts/plan-not-status.md)).

1. **Plan.** A decision or a piece of research is written in `docs/`. When it becomes work,
   an epic is written under `_bmad-output/planning-artifacts/epics/` with rationale,
   decomposition and acceptance criteria, usually with the BMAD-METHOD skills
   (`/bmad-create-epics-and-stories` and friends). Epics carry no status.
2. **File.** The epic and its stories become GitHub issues in the repository that will do the
   work, and `status.md` gets one row mapping the artifact to its issues.
3. **Execute.** Either a person or agent works the issue in a worktree, or a
   [ralph loop](ralph-loop-process.md) works a queue of issues autonomously. Loops come in two
   shapes: the older *phase router*, one phase per iteration with state in
   `.claude/task-state.md`, and *hat collections*, where Stacker, Builder, Critic and Shipper
   roles hand work to each other by event. Either way, the loop opens a pull request in the
   child and never merges it.
4. **Review.** Every change is reviewed by independent lenses that run in a fresh context with
   no access to the implementation: in a loop's review phase or Critic hat, and on the pull
   request by the `claude.yml` workflow. Why fresh contexts: [review process](review-process.md).
5. **Merge.** A person merges. The issue closes, and that is the only place the work is
   recorded as done.

## Using it

| You want to | Start at |
|---|---|
| Understand the program | The [program map](roadmap.md), then [what you can build](what-you-can-build.md) |
| Know what is open or in progress | GitHub issues; `status.md` says which issues belong to which epic |
| Set up the hub on a new machine | [Workspace layout → setting up](workspace-layout.md#how-this-repository-applies-it) |
| Change a child repository | Read the child's `AGENTS.md`, make a worktree under `worktrees/<repo>/`, open the pull request against the child |
| Record a decision or add an epic | *Common tasks* in [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#common-tasks) |
| Run or watch a loop | The [runner guide](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/ralph-runner-guide.md) and the `ralph-status` skill |
| Decode an old identifier like `TH-1.5` | The [glossary](glossary.md) |
| Find something that was retired | The [archive index](https://github.com/jamescrowley321/identity-brain/blob/main/_archive/README.md) |

**If you are an agent**, read
[`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md) in full
before changing anything; this page summarises it and does not replace it.

Recurring procedures, such as resuming after a break or checking on the loops, are
[skills](concepts/skills.md); the one for picking work back up is described under
[resuming](concepts/resuming.md).

## What keeps it honest

Two checks run on pull requests to the hub: `check_hub.py` on every one
(`.github/workflows/checks.yml`), and the site build on any that touches `docs/`, `site/` or
`deploy.yml` (`.github/workflows/deploy.yml`). Both checked 2026-12-10:

| Check | Fails when |
|---|---|
| `uv run tools/check_hub.py` | A skill's `.claude/skills/` copy is stale; a document in `docs/` lacks one of the four front-matter keys or a sidebar entry; `workspace.yml` is malformed or its claims disagree with the tree (and with the child clones, where they are cloned); an `llms.txt` link points at a file that does not exist; a loop prompt lacks its trust-boundary section, or `status.md` writes a bare `#N` |
| `npm run build` in `site/` | Any internal link is broken (`onBrokenLinks: 'throw'`) |

Neither check can tell whether a fact is still true. That is what `last_verified` is for: it
records when a document was last checked against source, so a reader can judge how far to
trust it. Which source wins when two disagree is [ground truth](concepts/ground-truth.md).
