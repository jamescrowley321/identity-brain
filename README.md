# identity-brain

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Planning docs](https://img.shields.io/badge/docs-planning%20hub-2d6a4f.svg)](docs/index.md)
[![Status](https://img.shields.io/badge/status-GitHub%20issues-181717?logo=github)](https://github.com/jamescrowley321/identity-brain/issues)

**[Read it as a site → jamescrowley321.github.io/identity-brain](https://jamescrowley321.github.io/identity-brain/)**

A **brain** is one repository that holds the plan, the rules and the agents' tools for work
spread across many repositories, so a person and their agents think from the same place.
This one plans a multi-repo, open-source identity platform.

The code is not here. Each code repository stays independent, with its own history, pull
requests and checks, and is cloned *inside* the brain under `repos/` so an agent opened here
can read the plan and change the code from one folder. The brain holds the reasoning: what
the work is, why, how it decomposes, and the rules every agent follows.

## Why

Work that spans several repositories, done partly by AI agents, drifts in predictable ways:
plans fall out of step with the code, status gets copied into documents and goes stale,
concurrent sessions collide and forget what they were doing, and agents review their own work
in the context that wrote it. Each idea below is a habit that answers one of those, written
where every agent reads it. **[What a brain is](docs/index.md)** is the longer version.

## The ideas

One short page each, in reading order:

| Concept | In one line |
|---|---|
| [The hub](https://jamescrowley321.github.io/identity-brain/docs/concepts/the-hub) | One repository holds the plan; the code repositories are cloned inside it |
| [Plan, not status](https://jamescrowley321.github.io/identity-brain/docs/concepts/plan-not-status) | The hub holds the *why* and the decomposition; status lives only in the issue tracker |
| [Ground truth](https://jamescrowley321.github.io/identity-brain/docs/concepts/ground-truth) | Source and live systems outrank documents; documents carry the date they were checked |
| [Tracks](https://jamescrowley321.github.io/identity-brain/docs/concepts/tracks) | Independent streams of work that don't gate each other |
| [From idea to issue](https://jamescrowley321.github.io/identity-brain/docs/concepts/idea-to-issue) | Decision, then epic, then issues in the repository that does the work, mapped once |
| [Worktrees](https://jamescrowley321.github.io/identity-brain/docs/concepts/worktrees) | Every change on its own branch in its own folder; primary checkouts stay clean |
| [Loops](https://jamescrowley321.github.io/identity-brain/docs/concepts/loops) | Autonomous agents work a queue of issues and open pull requests |
| [Fresh-context review](https://jamescrowley321.github.io/identity-brain/docs/concepts/fresh-context-review) | Reviewers that never saw the implementation |
| [The human merge](https://jamescrowley321.github.io/identity-brain/docs/concepts/human-merge) | Agents propose; a person merges |
| [Skills](https://jamescrowley321.github.io/identity-brain/docs/concepts/skills) | Reusable, harness-neutral procedures the brain carries for every agent |
| [Resuming](https://jamescrowley321.github.io/identity-brain/docs/concepts/resuming) | "Where was I" rebuilt from live state, not memory |
| [Retiring](https://jamescrowley321.github.io/identity-brain/docs/concepts/retiring) | Old artifacts leave the tree but stay recoverable from history |

How they fit together end to end: **[How the brain works](docs/how-the-brain-works.md)**.

## The program

Four independent tracks. **They do not gate each other**; the one real coupling is that
`identity-stack`'s backend depends on `py-identity-model` for token validation. What each is
for, and what done looks like: **[the program map](docs/roadmap.md)**.

| Track | Goal | Repositories |
|---|---|---|
| **Library** | A credible, certified, multi-language open-source identity library | `identity-model` |
| **Proving ground** | Run the library against real providers end to end, in a working application | `identity-stack` |
| **Expertise** | Keep provider tooling and repository governance in working order | `oss-admin`; `terraform-provider-descope` is being retired in favour of the official `descope/descope` provider |
| **Governed brain** | Research: agent memory as an authorization problem. Gated, nothing built | none |

## The repositories

Each repository documents its own capabilities and ships its own release notes. This table
links; it does not restate.

| Repository | What it is | Release |
|---|---|---|
| [identity-model](https://github.com/jamescrowley321/identity-model) | Multi-language OIDC/OAuth2 **client** library — `py/ go/ rust/ spec/ conformance/` behind one harness. Provider-agnostic: one conformance suite runs against Keycloak, IdentityServer, node-oidc-provider and Descope. OpenID Certified RP | [![PyPI](https://img.shields.io/pypi/v/py-identity-model?label=py-identity-model)](https://pypi.org/project/py-identity-model/) |
| [identity-stack](https://github.com/jamescrowley321/identity-stack) | Proving ground — FastAPI + React + Terraform, canonical Postgres identity, Tyk gateway, Descope, Ory, Keycloak and Zitadel ([providers](docs/providers.md)) | — |
| [terraform-provider-descope](https://github.com/jamescrowley321/terraform-provider-descope) | **Being retired** (2026-12-16). Fork of the Descope Terraform provider; its consumers are moving to the official [`descope/descope`](https://registry.terraform.io/providers/descope/descope/latest) provider. See [Track 3](docs/roadmap.md#track-3--expertise-terraform-provider-descope-oss-admin) | — |
| [oss-admin](https://github.com/jamescrowley321/oss-admin) *(private)* | One Terraform root per administered repo — GitHub settings, branch protection, CI secrets | — |

## Where things live

| Path | Holds |
|---|---|
| [`docs/`](docs/index.md) | The knowledge base, published as the site — program map, architecture, identity-domain analysis, governed-brain research |
| [`_bmad-output/planning-artifacts/`](_bmad-output/planning-artifacts/) | Epics, architecture notes and parity reports, each linked to its tracking issue |
| [`_bmad-output/implementation-artifacts/`](_bmad-output/implementation-artifacts/) | Ralph loop prompts, the runner guide, and the artifact → issue map |
| [`_archive/README.md`](_archive/README.md) | What was retired, why, and the `git show` that prints it back. The files live only in git history |
| [`AGENTS.md`](AGENTS.md) | Instructions for AI agents working in this repo |
| [`repos/`](repos/README.md) | The code repositories, cloned here as independent children (git-ignored). See [workspace layout](docs/workspace-layout.md) |
| `site/` | The documentation site's toolchain. `site/static/` holds `llms.txt` and `workspace.yml`, published at the site root |
| `.agents/skills/` | This repo's own skills (`ralph-audit`, `ralph-status`, `resume-brain`), for every agent harness. `.claude/skills/` holds generated copies for Claude Code |
| `_bmad/` | Vendored BMAD-METHOD v6 install — not edited by hand |

## Setup

Clone the hub, materialize the BMAD-METHOD skills, then clone the children with the loop in
[`repos/README.md`](repos/README.md). The commands, and what each needs (`git`, `gh`, Node,
`uv`), are in [workspace layout → how this repository applies it](docs/workspace-layout.md#how-this-repository-applies-it).
Planning uses [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) (`/bmad-*` skills);
loops run on [Ralph Orchestrator](https://github.com/mikeyobrien/ralph-orchestrator), launched
as the [runner guide](_bmad-output/implementation-artifacts/ralph-runner-guide.md) describes.

## For agents

Start at **[AGENTS.md](AGENTS.md)** — what is authoritative, how work is named, which child
repository to ground against, and what not to touch. Claude Code reads
[`CLAUDE.md`](CLAUDE.md), which imports it.

Two machine-readable files publish at the site root:

| File | Holds |
|---|---|
| [`llms.txt`](https://jamescrowley321.github.io/identity-brain/llms.txt) | Curated index in [llmstxt.org](https://llmstxt.org/) format — what to read, in what order, with the three governing rules stated up front |
| [`workspace.yml`](https://jamescrowley321.github.io/identity-brain/workspace.yml) | The facts that drift: the child repositories cloned into `repos/<owner>/<repo>/`, package identities, tracks, and the do-not-touch list |

`workspace.yml` is a mirror, not a source. The prose is authoritative; the manifest carries
its own verification date.

## Contributing

This is a planning repository, so a contribution is a change to a *plan*. See
[CONTRIBUTING.md](CONTRIBUTING.md). Vulnerabilities in the code these plans describe belong in
the relevant repository — see [SECURITY.md](SECURITY.md).

## History

Formerly `identity-stack-planning`, renamed to `identity-brain` on 2026-12-04; old GitHub
links redirect. Until 2026-12-08 the site and this README were titled "Identity Stack Brain".
The [open-identity rebrand](docs/idea-open-identity.md), planned in September 2026, was never
started. `task-queue.md` and `sprint-plan.md` were retired on 2026-09-05 for drifting from the
issues they duplicated, and on 2026-09-15 the planning corpus was measured against source and
86 of its 152 files were retired ([re-grounding design](docs/reground-2026-09-15-design.md)).
Everything retired is listed, with the command that prints it back, in
[`_archive/README.md`](_archive/README.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
