---
title: "Ideas"
sidebar_label: "Deployment ideas"
description: "Free-tier deployment on Cloudflare: what is planned work, what is still an idea, and the 10ms CPU ceiling that has to be measured first."
status: parked
last_verified: 2026-12-08
---

# Ideas

Recorded thinking that is **not planned work**. Nothing here is scheduled or estimated, and
only the parts that have graduated (marked below) are tracked by a GitHub issue. Things graduate out of this file by becoming a track in
[`roadmap.md`](roadmap.md), or they stay here.

---

## Free-tier deployment on Cloudflare

**The constraint.** Everything must be free, and the one deployment cloud under consideration
is **Cloudflare**, co-hosted alongside other projects rather than run as dedicated
infrastructure. Terraform is the source of truth for whatever gets deployed. On 2026-10-29 the
owner chose Cloudflare-only hosting; Supabase, the other candidate until then, was dropped, and
its reasoning is in git history (`git show 5cfb519:docs/ideas.md`).

**Part of this is planned work now; deploying identity-stack is not.** The first consumer of
Cloudflare is the owner's own app, which dogfoods identity-model against Cloudflare Access as
its OIDC provider. That work is filed — identity-model#1033 (Access as a live provider, Workers
as a runtime), its CPU spike identity-model#1037, and identity-stack#531 (Access as a
configured provider in identity-stack) — under
[`epic-cloudflare-access-provider.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/planning-artifacts/epics/epic-cloudflare-access-provider.md).
Hosting identity-stack itself on Cloudflare remains an idea; the rest of this section is about
that.

**Nothing is deployed today.** `identity-stack` is docker-compose only, and `infra/` is
provider and service configuration (Descope, Ory, Keycloak, Zitadel, OpenFGA; listed
2026-12-08) rather than hosting. So this constraint breaks nothing —
it constrains future choices.

### What the constraint implies

**The gateway has no free home.** Tyk is a Docker gateway, and Cloudflare's free tier does not
run one. Either it becomes a Cloudflare Worker, or gateway mode stays a local-only
demonstration. Given Track 2 is a sandbox, local-only is the cheap answer.

**The backend has an unmeasured ceiling.** Cloudflare Python Workers do support FastAPI now
(Pyodide, uv-first workflow), but the free tier allows **10ms CPU per invocation**. JWT
signature verification under WASM against that ceiling is the open question — RSA verification
is a few milliseconds natively, and Pyodide is slower. identity-model#1037 is the spike that
measures it: verify a realistic token in a Worker and read the CPU time.

**The database has no free home.** The canonical identity store is Postgres, and Cloudflare's
database, D1, is SQLite. Hosting the backend would mean a Postgres somewhere else, or porting
the canonical store — a question to answer only if this stops being an idea.

Free-tier figures worth re-checking before relying on them (accurate September 2026): Workers
100k requests/day, 10ms CPU per invocation; KV 1GB with 100k reads/day; D1 5GB.

### Why this is an idea and not a plan

Track 2 exists to prove the library against real providers, not to be hosted. Deploying it
would be a new goal, not a continuation of the current one. If that changes, the CPU spike
comes first — committing to a shape before measuring the ceiling would be planning on an
assumption.

---

## Certification listing refresh

The OpenID certification names `py-identity-model 3.1.0`; the latest stable release on PyPI
was `4.1.2` on 2026-12-08. Also tracked under identity-model#242. What
the Foundation requires to refresh a listing for a newer version is not established. Tracked
as task 7 of
[`pim-conformance-evidence.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/ralph-prompts/pim-conformance-evidence.md)
rather than left here, because it has a concrete owner and a concrete question.
