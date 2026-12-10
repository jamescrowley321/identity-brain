---
title: "What a brain is"
sidebar_label: "What a brain is"
description: "Start here: what an AI brain is, the problem it solves, what it holds and what it never holds, and how this one, identity-brain, is put together."
status: current
last_verified: 2026-12-10
---

# What a brain is

A **brain** is one repository that holds the plan, the rules and the agents' tools for work
spread across many repositories, so a person and their agents think from the same place.

The code does not move into it. Each code repository stays independent, with its own
history, pull requests and checks, and is cloned *inside* the brain so that an agent opened
there can read the plan and change the code from one folder. The brain holds the reasoning:
what the work is, why, how it decomposes, and the rules every agent follows.

## The problem it solves

Work that spans several repositories, done partly by AI agents, fails in predictable ways:

- **The plan and the code drift apart.** Documents describe a system that has moved on, and
  agents act on them with the same confidence they give the code.
- **Status gets copied.** A table of what is done is kept beside the issue tracker, and every
  merge makes it more wrong.
- **Sessions collide and forget.** Several agents work in the same checkouts, switch branches
  under each other, and leave half-finished work nobody can account for.
- **Agents grade their own work.** Review in the context that wrote the code confirms it
  instead of testing it.

A brain is a set of habits, written down where every agent reads them, that answer each of
these. The [concepts](concepts/index.md) take them one at a time.

## What a brain holds, and what it never holds

| A brain holds | A brain never holds |
|---|---|
| Decisions, research and the decomposition of work into epics | Application code: that is committed in the repository that owns it |
| A map from each plan to the issues that track it | Status: open, in progress and done live in the issue tracker only |
| The rules for agents, in one tool-neutral file | A copy of each code repository's own build and test commands |
| Skills and loop prompts: how agents do recurring work | The merge: agents open pull requests, a person merges |
| A record of what was retired, and how to get it back | Spent artifacts in the working tree |

## This brain

`identity-brain` plans a multi-repo, open-source identity platform: a certified OIDC and
OAuth 2.0 client library and the application that proves it against real providers. It is
also a worked example of the pattern, kept public so the pieces can be copied.

- **The idea, one page at a time:** [Concepts](concepts/index.md), starting with
  [the hub](concepts/the-hub.md).
- **The whole thing end to end:** [How the brain works](how-the-brain-works.md).
- **What is being planned:** the [program map](roadmap.md), four independent tracks.
- **Working links** for the tracks, issues and pull requests: the [planning desk](/desk).
- **If you are an agent:** read [`AGENTS.md`](https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md) in full before changing anything.
  [`llms.txt`](https://jamescrowley321.github.io/identity-brain/llms.txt) and
  [`workspace.yml`](https://jamescrowley321.github.io/identity-brain/workspace.yml) are the
  machine-readable mirrors.

Looking for the library itself? Installation and the API live with it, in the
[identity-model documentation](https://jamescrowley321.github.io/identity-model/).
