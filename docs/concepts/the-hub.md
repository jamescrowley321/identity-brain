---
title: "The hub"
description: "One repository holds the plan; the code repositories are cloned inside it, so one agent session sees both."
status: current
last_verified: 2026-12-10
---

# The hub

**One repository holds the plan; the code repositories are cloned inside it, so one agent
session sees both.**

## What it is

A brain has a centre: one repository where the decisions, the research, the decomposition of
work and the rules for agents live. Agent sessions are opened there. The repositories that
hold the code are ordinary, independent clones placed *inside* the hub, each with its own
history, remote, pull requests and checks. The hub's own history holds planning; each child's
holds its code. It is not a monorepo: nothing from a child is ever committed to the hub.

## Why it exists

Plans and code drift apart when they live in different places, and an agent that works from a
planning repository in one folder and code in another has to be handed paths into someone's
home directory. With the children inside the hub, one session reads the reasoning, works in
the code and opens the child's pull request, all from one tree.

## How identity-brain does it

- The hub is [`identity-brain`](https://github.com/jamescrowley321/identity-brain). It holds
  no application code.
- The children are cloned at `repos/<owner>/<repo>/`, git-ignored except
  [`repos/README.md`](https://github.com/jamescrowley321/identity-brain/blob/main/repos/README.md), which holds the clone loop. A child's primary
  clone stays on its default branch.
- One tracked registry names the children: the table under *Child repositories* in
  [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md#child-repositories). On 2026-12-24 it listed
  `identity-model`, `identity-stack` and the private `oss-admin`, plus the archived
  `terraform-provider-descope` and `identity-model-legacy`, which are not cloned.
- Each child's own `AGENTS.md` governs work inside it; the hub never copies a child's build
  or test commands. A child's rules cannot loosen the hub's rules on git, merging or secrets.
- The hub root carries no toolchain. The docs site lives in `site/`, so a `node_modules/`
  at the root can never hide a dependency a child forgot to declare.

## Where to look

- [Workspace layout](../workspace-layout.md): the six rules of the pattern and the commands.
- [How the brain works](../how-the-brain-works.md): the whole layout in one tree.
- [`workspace.yml`](https://jamescrowley321.github.io/identity-brain/workspace.yml): the
  registry as data, for agents.
