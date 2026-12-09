---
title: "Tracks"
description: "Independent streams of work that don't gate each other, each with its own goal and its own test of done."
status: current
last_verified: 2026-12-08
---

# Tracks

**Independent streams of work that don't gate each other.**

## What it is

A brain that plans several repositories splits the work into tracks: streams with their own
goal, their own test of "done", and their own repositories. Tracks are deliberately
independent. Where one really depends on another, the dependency is named once, as narrowly
as possible, instead of being drawn as a graph that every plan has to route through.

## Why it exists

A dependency graph across a whole program is a claim that is easy to write and hard to keep
true. When the graph says one stream waits on another and it doesn't, work stalls for no
reason, or the graph is ignored and stops meaning anything. Independent tracks can each move
at their own pace and be planned on their own.

## How identity-brain does it

- The [program map](../roadmap.md) has four tracks, re-derived on 2026-09-15 from GitHub issues
  and child source, replacing six numbered requirement documents and their dependency graph:

  | Track | Goal | Repositories |
  |---|---|---|
  | Library | A credible, certified, multi-language open-source identity library | `identity-model` |
  | Proving ground | Run the library against real providers end to end | `identity-stack` |
  | Expertise | Keep provider tooling and repository governance reproducible from Terraform | `terraform-provider-descope`, `oss-admin` |
  | Governed brain | Research: agent memory as an authorization problem. Gated, nothing built | none (research in this hub) |

- The one real coupling is that `identity-stack`'s backend depends on `py-identity-model`
  for token validation. That pin is the whole interface between the first two tracks.
- `workspace.yml` mirrors the tracks as data and states `tracks_gate_each_other: false`.

## Where to look

- [Program map](../roadmap.md): each track's goal, what done looks like, and its live work.
- [System architecture](../system-architecture.md): how the repositories connect.
- [Planning desk](/desk): each track's plan and issue search, as links.
