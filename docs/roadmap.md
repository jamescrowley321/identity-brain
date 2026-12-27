---
title: "Program map"
description: "Four independent tracks, what each is for, what done looks like, and where its work is tracked. Re-derived from GitHub issues and sibling-repo source."
status: current
last_verified: 2026-12-24
---

# Program map

**Re-derived 2026-09-15** from GitHub issues and sibling-repo source, replacing the six
numbered PRDs and their dependency graph. **Facts refreshed 2026-12-08** against the child
repositories, PyPI, crates.io and `gh`; every issue named below was open on that date unless
marked otherwise. Rationale and evidence:
[`reground-2026-09-15-design.md`](reground-2026-09-15-design.md). Retired artifacts:
[`_archive/README.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_archive/README.md).

How the hub itself runs — the children, the loops, how a piece of work goes from plan to
merged pull request — is [How the brain works](how-the-brain-works.md).

Four tracks. **They do not gate each other** — the old dependency graph was the fiction.
Each has its own goal and its own test of done.

Status lives in GitHub, never here. This file says what the work *is* and why; the issue
says where it stands. See [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md).

---

## Track 1 — identity-model (the library)

**Goal.** A credible, certified, multi-language open-source identity library.

**Done looks like.** Certification breadth grows and cross-language parity holds.
On 2026-12-24 breadth had not grown since the three certifications of 2 July 2026, although
the logout and FAPI 2.0 plans pass on the local suite (identity-brain#196).

This is the flagship and where nearly all momentum is. The repo consolidated: `py/ go/
rust/ node/ spec/ infra/ conformance/` behind one harness. Python is OpenID-certified (Basic +
Config + Form Post Basic RP, 2 July 2026). Releases are on
[PyPI](https://pypi.org/project/py-identity-model/) and
[crates.io](https://crates.io/crates/rs-identity-model): on 2026-12-08 the latest stable
Python release was `4.1.2`, `5.0.0a1` was the first 5.0 pre-release, and the Rust crate was at
`0.8.2`. The Go module had no release tag; `node/` is a placeholder.

**Cross-language parity** is the
[capability matrix](https://github.com/jamescrowley321/identity-model/blob/main/spec/capabilities.md)
in identity-model, not a copy here. On 2026-12-08 it showed Go and Rust level on the core
tier and on revocation and token exchange, with both still `planned` for the configuration contract, refresh, device
flow, dynamic registration, PAR and FAPI 2.0, and Rust DPoP `in-progress`. The 2026-09-15
copy of this table, which showed Rust without revocation or token exchange, was stale.

**Live work.** The 5.0 release `identity-model#904` (FAPI 2.0 client completeness `#954`;
5.x design follow-ups `#1069`) · parity `#573` · test hardening `#614` (`#607`–`#613`) ·
injected config `#751` · token harness `#462` · OIDC spec-citation correctness `#852`
(`#853`–`#861`) · Cognito live provider `#843` (`#844`–`#850`) · FAPI 2.0 hardening `#476` ·
RP certification `#242` (conformance for 5.0: the `5.0` milestone) · RAR `#220` · CIBA `#217` · security gates `#633`, `#642`, `#643` ·
Cloudflare Access as a live provider and Workers as a runtime `#1033` (`#1034`–`#1038`).
Which issues belong to which epic: [`status.md`](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md).

**Loops.** Several identity-model prompts exist, among them `identity-model-stack` (a
stacked-PR series off `main`), the 5.0 loops (`identity-model-v5-conformance`,
`identity-model-v5-fapi`, `identity-model-contract`, `identity-model-v5-layers`), the parity loops and the Go and Rust
certification loops. The
[runner guide](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/ralph-runner-guide.md)
lists them; the `ralph-status` skill says which are running. One loop per repository at a
time, unless it is launched with its own clone (`RALPH_CLONE=1`).

**Standing decision (revised 2026-12-25).** Conformance work goes into 5.0, local first:
every in-scope plan passes end to end on the local Docker OIDF suite, then runs on the hosted
suite, then is submitted for certification against the 5.0 release. Local coverage widens
before 5.0 refactor code lands, and that code merges only with every plan green. The issues
are on identity-model's `5.0` milestone. Hybrid RP (2026-12-26, `identity-model#1143`),
Dynamic RP (2026-12-27, `identity-model#1330`, `#1365`) and every plain FAPI 2.0 client
combination (2026-12-27, `identity-model#1329`) are targets; Implicit RP is not (RFC 9700). See [`oidc-certification-analysis.md`](oidc-certification-analysis.md).

---

## Track 2 — identity-stack (proving ground and sandbox)

**Goal.** Exercise the library against real providers, and keep Descope and Tyk skills sharp.

**Done looks like.** The library is proven against more than one real provider. On 2026-12-08 identity-stack carried sync adapters for Descope, Ory, Keycloak and Zitadel (`backend/app/services/adapters/`).

**This is not a product.** Tyk and Descope are deliberate expertise vehicles — POC-grade by
design, chosen because they are worth being fluent in, not because they are deployment
targets. That single fact retired the multi-IdP capstone and the 31-story design system,
both from the retired PRD program.

Delivered and verified in source: the canonical Postgres identity model with eight
repositories, sync adapters, inbound sync and migrations; the Tyk gateway; the Ory feeder
epics including `OrySyncAdapter` and provider-driven token validation.

**Live work.** Keycloak as a provider `identity-stack#552` · Zitadel as a provider `#563` ·
raising the library to 5.0 `#584` · Ory provider-agnostic frontend and logout `#377`, `#378` ·
Ory Terraform state migration `#376` · TFC environments `#411` (`#413`–`#418`) ·
app config `#406`, `#407` · the FastAPI rate-limit pin `#324` ·
Cloudflare Access as a configured provider `#531` (`#532`–`#535`). The provider-neutral API
epic `#672` is closed.

**Loops.** `keycloak-zitadel` and `zitadel` (hat collections) and `ory-frontend-logout`; see
the [runner guide](https://github.com/jamescrowley321/identity-brain/blob/main/_bmad-output/implementation-artifacts/ralph-runner-guide.md).

**Dead here.** The VAULT epic `identity-stack#398`–`#405` targeted HCP Vault Secrets, which
reached end of life 2026-07-01, and HCP Vault Dedicated, which costs ~$1,152/month against a
free-only constraint. All eight issues were closed on 2026-09-20.

---

## Track 3 — expertise (terraform-provider-descope, oss-admin)

**Goal.** Stay fluent in Descope, Terraform, and repository governance.

**Done looks like.** Terraform remains the source of truth for deployment, using the official
Descope provider.

**The provider fork is archived (2026-12-24).** `terraform-provider-descope` is a fork of
`descope/terraform-provider-descope`, kept as a stop-gap; the provider is the official one, `descope/descope`
on the Terraform Registry (v1.5.0, released 2026-12-07). The fork's only consumers were two
Terraform roots, and both moved to `~> 1.5` of the official provider on 2026-12-24:
identity-model#1271 (`infra/descope/`) and identity-stack#756 (`infra/`), each applied with a
clean follow-up plan. Do not ground new work on the fork; Descope Terraform work goes in those
roots.

**What stays a gap.** The official provider has no tenant resource: upstream's pull requests
adding one, descope/terraform-provider-descope#344 and descope/terraform-provider-descope#487,
were closed unmerged (2026-12-02 and 2026-11-26). identity-stack's tenants therefore left
Terraform; they still exist in Descope.

`oss-admin` holds one Terraform root per administered repo — GitHub settings, branch
protection, CI secrets — with state in HCP Terraform.

**Secrets, settled by evidence.** HCP Terraform variable sets. `oss-admin` reads
`descope_management_key` from the org-wide `descope-company` variable set, with the workspace
in local execution mode. The free tier covers 500 managed resources and one concurrent run.
Infisical was rejected; HCP Vault was planned and abandoned on cost and end-of-life.

**Live work.** None on the fork: its last open issue (terraform-provider-descope#109) and five
open pull requests were closed on 2026-12-24, just before it was archived. What remains is retiring its `oss-admin` root.

---

## Track 4 — governed brain (research, gated)

**Goal.** Test the thesis that agent memory is an authorization problem — *may this actor,
acting for this person, obtain this kind of record, for this stated reason, right now.*

**Done looks like.** The four open decisions are settled so Phase 0 can start.

**Nothing is built, by design.** Four decisions and four blockers are unresolved, and the
material says so plainly. The defensible claim is narrow: permission-aware retrieval is a
mature category for identity × document; what is unoccupied is *acting on behalf of someone
else* and *for a stated purpose*.

**Landed 2026-09-15** (identity-brain#108): the `docs/governed-brain-*.md` documents and the
research under `docs/research/`. Start at
[`governed-brain-where-it-stands.md`](governed-brain-where-it-stands.md), which carries the
four open decisions and a recommendation for each. No issues are filed, deliberately —
nothing should be scheduled until those decisions are settled.

---

## Parked ideas

Not tracks. Recorded so the thinking is not lost, and explicitly not scheduled.

- **[open-identity](idea-open-identity.md)** — a rebrand around provider-portable identity,
  planned thoroughly in September 2026 and never started. Ten locked decisions, market and
  trademark findings, and the readiness-audit lesson, condensed from seven documents.
- **[Deployment ideas](ideas.md)** — free-tier hosting, co-hosted alongside other projects.
  Narrowed to Cloudflare on 2026-10-29; the Workers CPU spike is now `identity-model#1037`.

---

## How the tracks relate

They mostly do not, and that is the point. The one real coupling: `identity-stack/backend`
depends on `py-identity-model` for token validation. On 2026-12-08 that dependency was pinned
to one identity-model commit carrying a 5.0 pre-release (`backend/pyproject.toml`), with the
move to `>=5.0.0,<6` tracked in identity-stack#584. That pin is the whole interface between
Track 1 and Track 2.
