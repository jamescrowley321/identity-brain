---
title: "How the brain works"
description: "What identity-brain is and is not, why it exists, how the hub and its child repositories are laid out, and how a piece of work moves from an idea to a merged pull request."
status: current
last_verified: 2026-12-08
---

# How the brain works

`identity-brain` is the **planning and orchestration hub** for a multi-repo, open-source
identity platform. It holds the reasoning behind the platform: architecture decisions,
identity-domain research, epics, and the prompts that drive autonomous agents. It holds **no
application code**. The code lives in four child repositories, which are cloned *into* the
hub so one agent session can read the plan and change the code from the same folder.

This page is the overview. Each section links to the document that covers it in full.

## What it is, and what it is not

| The brain is | The brain is not |
|---|---|
| The *why* and the decomposition: decisions, research, epics | A place where code is committed. Code is committed in the child that owns it, through that child's pull request |
| A hub that agents are opened in, with the code repositories cloned under `repos/` | A monorepo. Each child is an independent repository with its own history, remote, CI and `AGENTS.md` |
| A map from planning artifacts to GitHub issues ([`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md)) | A status tracker. Whether something is open, in progress or done lives in GitHub issues and nowhere else |
| The home of the ralph loop prompts that run agents autonomously | Something that merges. Loops open pull requests; a person merges them |
| A published site plus two machine-readable files for agents | The library's documentation. That lives with [identity-model](https://jamescrowley321.github.io/identity-model/) |

## Why it exists

Three problems, each of which shaped a rule.

1. **Planning documents drift from the code.** On 2026-09-15 the whole corpus (152 files) was
   measured against source and live APIs; 86 files were retired, and the roadmap was found
   asserting that a consolidation had been deferred when it had already shipped. So the rule
   is that source and live APIs outrank every document here, and every claim about a child
   repository is checked against that repository and dated. Evidence:
   [re-grounding design](reground-2026-09-15-design.md).
2. **Hand-kept status always loses.** At retirement on 2026-09-05, `task-queue.md` and
   `sprint-plan.md` carried 34 rows marked `pending` against issues that were already closed.
   So status lives only in GitHub issues, and work is named only by issue number, written
   `repo#N`.
3. **Agents need the plan and the code in one tree.** An agent working from a planning
   repository in one folder and code in another had to be handed paths into someone's home
   directory. Cloning the children into the hub removed that. The layout and its rules:
   [workspace layout](workspace-layout.md).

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

The children, as of 2026-12-08 (the registry is the table in
[`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#child-repositories)):

| Child | What it is | Track |
|---|---|---|
| `identity-model` | Polyglot OIDC/OAuth 2.0 client library: `py/` (PyPI `py-identity-model`, OpenID Certified RP), `go/`, `rust/` (crate `rs-identity-model`), `spec/`, `conformance/` | Library |
| `identity-stack` | FastAPI + React + Terraform proving ground that runs the library against real providers | Proving ground |
| `terraform-provider-descope` | Fork of the Descope Terraform provider | Expertise |
| `oss-admin` *(private)* | Terraform roots for the repositories' GitHub settings, branch protection and CI secrets. Read-only to agents unless a person asks | Expertise |

## The four tracks

The program is four independent tracks. **They do not gate each other**; the only coupling is
that `identity-stack`'s backend depends on `py-identity-model`. What each track is for, and
what done looks like, is the [program map](roadmap.md).

| Track | Goal |
|---|---|
| Library | A credible, certified, multi-language open-source identity library |
| Proving ground | Run the library against real providers end to end |
| Expertise | Keep provider tooling and repository governance reproducible from Terraform |
| Governed brain | Research: agent memory as an authorization problem. Gated, nothing built |

## Where truth lives

When two sources disagree, the higher one wins and the lower one gets fixed.

1. **Child source and live APIs.**
2. **GitHub issues**, for status.
3. **[The program map](roadmap.md)**, for what the work is and why.
4. **Everything else in `docs/`**, for depth on one subject.
5. **[`llms.txt`](https://jamescrowley321.github.io/identity-brain/llms.txt) and
   [`workspace.yml`](https://jamescrowley321.github.io/identity-brain/workspace.yml)**,
   mirrors of the prose for agents to fetch. They carry their own verification date and
   never outrank the documents.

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

## Skills

The hub's own skills are written once, in `.agents/skills/<name>/SKILL.md`, for every agent
harness (Claude Code, Codex, pi). `tools/sync_claude_skills.py` copies them to
`.claude/skills/`, which is the only folder Claude Code reads. As of 2026-12-08:

| Skill | Does |
|---|---|
| `resume-brain` | "Where was I?": reconciles sessions, worktrees and pull requests across the hub and its children, cleans up what is safe, and starts the next item |
| `ralph-status` | Shows every running ralph loop: phase, worktree, queue and open pull requests |
| `ralph-audit` | Audits the loop prompts for token waste; see [ralph loop efficiency](ralph-loop-efficiency.md) |

The BMAD-METHOD skills (`/bmad-*`) are generated by `npx bmad-method install` into
`.claude/skills/` and are not tracked.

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

## What keeps it honest

Two checks run on every pull request to the hub (`.github/workflows/checks.yml` and
`deploy.yml`, checked 2026-12-08):

| Check | Fails when |
|---|---|
| `uv run tools/check_hub.py` | A skill's `.claude/skills/` copy is stale; a document in `docs/` lacks one of the four front-matter keys or a sidebar entry; `workspace.yml` is malformed; an `llms.txt` link points at a file that does not exist |
| `npm run build` in `site/` | Any internal link is broken (`onBrokenLinks: 'throw'`) |

Neither check can tell whether a fact is still true. That is what `last_verified` is for: it
records when a document was last checked against source, so a reader can judge how far to
trust it.
