---
title: "OIDC/OAuth 2.0 Certification Analysis for py-identity-model"
sidebar_label: "OIDC certification"
description: "Certification status, the standing decision that conformance passes on the local OIDF suite first and the hosted suite second, and the profile expansion plan."
status: current
last_verified: 2026-12-08
---

# OIDC/OAuth 2.0 Certification Analysis for py-identity-model

**Date:** 2026-03-26 · **Updated:** 2026-12-08
**Status:** ✅ **Certified (Basic + Config + Form Post Basic RP)** — expanding to next profiles

> ## ✅ Certification achieved — 2 July 2026
>
> `py-identity-model 3.1.0` is **OpenID Certified** by the OpenID Foundation as a
> Relying Party for the **Basic RP**, **Config RP**, and **Form Post Basic RP**
> profiles, published to the
> [Certified OpenID Relying Parties](https://openid.net/certification/certified-openid-relying-parties-profiles/)
> and [Certified OpenID Connect Implementations](https://openid.net/certification/certified-openid-connect-implementations/)
> lists. This makes it one of only a handful of certified Python OIDC RP libraries
> (alongside Roland Hedberg's `pyoidc` / `oidcrp`).
>
> Phases 1–3 of the plan in §6 are **complete**. The fee-waiver step
> (identity-model#331) was resolved via the OIDF Open-Source Project
> Certification Policy. Current focus is **§6 Phase 4 — expand profiles**
> (see §8, added 2026-07-07). Tracking: identity-model#242.

> ## Standing decision — local suite first, then hosted (revised 2026-12-25)
>
> The 2026-09-15 decision below made the hosted suite the gate of record. On 2026-12-24 and
> 2026-12-25 the owner revised the order for the plans not yet certified (dynamic, logout,
> FAPI 2.0):
>
> 1. Every in-scope plan passes end to end on the **local Docker suite** first.
> 2. Only then does it run on the **hosted suite**, with `publish: none`.
> 3. Certifications are submitted against the **5.0 release**, not the code before the
>    5.0 refactor.
>
> Local coverage widens before 5.0 refactor code lands, and that code merges only with every
> plan green. The issues are on identity-model's `5.0` milestone: identity-model#1328, #607,
> #1334, #1329, #1330 and #1145 (local), then #1332 and #1333 (hosted and certification).
> The three certified plans keep their existing hosted runs. The program-level gap is
> identity-brain#196.
>
> ## Original decision — the hosted suite is the conformance standard (2026-09-15)
>
> CI runs conformance against the **hosted** OIDF suite at
> `https://www.certification.openid.net`. The local Docker suite
> (`make conformance-up`) remains available for offline and fast local iteration, but
> it is no longer the gate of record. The Foundation recommends this: it publishes a
> Python runner library so implementers can wire the suite into a pipeline, and
> `conformance/run_tests.py` already drives the REST API rather than Selenium.
>
> Three things stay distinct, and a PR description should never blur them:
>
> | | What it is | Who does it |
> |---|---|---|
> | **Hosted run** | CI against the hosted suite, `publish: none` | Automated, routine |
> | **Evidence package** | A hosted run exported as a zip + RP logs, retained | Automated, deliberate |
> | **Submission** | Filing with OIDF; appearing on the public list | **The owner, by hand** |
>
> Consequences to design for: `CONFORMANCE_TOKEN` is required, so a job that cannot
> see it must fail loudly rather than skip green; and the gate now depends on an
> external service, so an outage must be reported as an outage and not as a
> conformance failure.
>
> **Known drift:** the certification names `3.1.0`; the latest stable release is `4.1.2` (PyPI, 2026-12-08), with `5.0.0a1` the first 5.0 pre-release.
> Establishing what OIDF requires to refresh a listing is open work under identity-model#242.
>
> Execution: `ralph-prompts/pim-conformance-evidence.md`.

## 1. Certification Program Overview

The **OpenID Foundation** runs a self-certification program for OpenID Connect and FAPI implementations. The process:

1. Run conformance tests against the official suite at `https://www.certification.openid.net/`
2. Collect evidence (logs/screenshots showing correct RP behavior)
3. Submit results, sign Declaration of Conformance, pay fee
4. Implementation listed on the [certified implementations page](https://openid.net/developers/certified-openid-connect-implementations/)

### Fees

| Certification Type | Member | Non-Member |
|-------------------|--------|------------|
| OpenID Connect | $700/deployment/year | $3,500/deployment/year |
| FAPI 2.0 | $1,000/deployment/year | $5,000/deployment/year |

One payment covers all profiles within a certification type for a calendar year (e.g., Basic RP + Config RP + Implicit RP all for $700 as a member).

### Market Position

Before py-identity-model, only **two Python RP libraries** were certified (both by Roland Hedberg):
- `pyoidc 0.9.4` — Basic, Implicit, Hybrid, Config, Dynamic RP
- `oidcrp/OidcRP 2.1.0` — Basic, Implicit, Hybrid, Config, Dynamic, Form Post RP

**py-identity-model 3.1.0 joined this list on 2 July 2026** (Basic + Config + Form Post Basic RP) — one of the very few certified Python OIDC RP libraries.

---

## 2. Relevant Certification Profiles

For py-identity-model as an RP/client library (state as of 2026-07-07; the three ⏳ rows re-checked against identity-model `main` on 2026-12-08). The implementation issues for those three rows (identity-model#216, #214, #442) closed on 2026-07-22; the open work is producing conformance evidence, tracked in identity-model#473 (logout) and identity-model#607 (configured but unrun plans). On 2026-12-08 `conformance/results/hosted/` held results only for the three certified plans:

| Profile | Test Plan | Current State |
|---------|-----------|---------------|
| **Basic RP** | `oidcc-client-basic-certification-test-plan` | ✅ **Certified** (2 Jul 2026, v3.1.0) |
| **Config RP** | `oidcc-client-config-certification-test-plan` | ✅ **Certified** (2 Jul 2026, v3.1.0) |
| **Form Post Basic RP** | `oidcc-client-formpost-basic-certification-test-plan` | ✅ **Certified** (2 Jul 2026, v3.1.0) |
| **Dynamic RP** | `oidcc-client-dynamic-certification-test-plan` | ⏳ Target for 5.0 (owner, 2026-12-27). `register_client` ships; the local plan still skips WebFinger discovery and the unsigned request object: identity-model#1330, then identity-model#1365 |
| **RP-Initiated Logout RP** | `oidcc-client-rp-initiated-logout-certification-test-plan` | ⏳ Implemented, not yet certified — `build_end_session_url` ships; `conformance/configs/rpinitiated-logout-rp.json` exists (#214) |
| **Back-Channel Logout RP** | `oidcc-client-backchannel-logout-certification-test-plan` | ⏳ Implemented, not yet certified — `validate_logout_token` ships; `conformance/configs/backchannel-logout-rp.json` exists (#442) |
| **Hybrid RP** | `oidcc-client-hybrid-certification-test-plan` | ⏳ Target for 5.0 (owner, 2026-12-26), all three response types: identity-model#1143 |
| **Implicit RP** | `oidcc-client-implicit-certification-test-plan` | ❌ Not a target — RFC 9700 §2.1.2 (decided 2026-12-24) |
| **Front-Channel Logout RP** | `oidcc-client-frontchannel-logout-certification-test-plan` | ❌ Dropped — browser-iframe; not applicable to a server-side library |
| **Session Management RP** | `oidcc-client-session-management-certification-test-plan` | ❌ Dropped — requires `check_session_iframe` + browser `postMessage` |

See **§8** for the detailed next-profiles plan, epic mapping, and the core-library / middleware split.

---

## 3–5. Pre-certification gap analysis (removed 2026-12-08)

Sections 3 to 5 were a March 2026 snapshot taken before certification: the per-test
conformance matrix with the gaps as they stood then, the pull requests that had to merge, and
the proposed design of the conformance harness. Certification closed those gaps and the harness
was built, so they are no longer a guide to anything. `git show 5cfb519:docs/oidc-certification-analysis.md`
prints them.

For what exists now, read identity-model directly (checked against its `main` at `071ab2d6` on
2026-12-08): per-capability status in
[`spec/capabilities.md`](https://github.com/jamescrowley321/identity-model/blob/main/spec/capabilities.md),
and the harness — `app.py`, `run_tests.py`, the plan configs in `configs/` and hosted results
in `results/` — in [`conformance/`](https://github.com/jamescrowley321/identity-model/tree/main/conformance),
with its own README and a guide to adding a profile (`conformance/adding-conformance-profiles.md`).

---

## 6. Recommended Phased Plan

### Phase 1 — Merge Foundations & Close Gaps ✅ DONE
- Review and merge PRs #224, #222, #223, #225, #211, #236
- Verify/fix missing `kid` handling in JWKS lookup
- Add explicit UserInfo `sub` vs. ID token `sub` mismatch check
- Implement JWKS cache TTL/forced refresh (issue #219 — closed)

### Phase 2 — Build Conformance Test Harness ✅ DONE
- Create `conformance/` directory in py-identity-model
- Build thin FastAPI app as RP glue layer
- Wire to local conformance suite via Docker Compose
- Automate with the suite's `run-test-plan.py` approach
- Target: **Basic RP** + **Config RP** profiles first

### Phase 3 — Run & Certify ✅ DONE (2 Jul 2026)
- Ran all tests on `certification.openid.net`; collected RP-side evidence logs
- Submitted Basic + Config + Form Post Basic; fee waived via the OIDF
  Open-Source Project Certification Policy (#331)
- **Certified `py-identity-model 3.1.0`** — published to the OIDF RP lists

### Phase 4 — Expand Profiles ⏳ IN PROGRESS
Now the active phase. Full breakdown, epic mapping, and the core-library /
middleware split are in **§8** below. Summary: pursue **Dynamic RP** (#216),
**RP-Initiated Logout** (#214), and **Back-Channel Logout** (#442); keep
**Hybrid**, **Implicit**, **Front-Channel Logout**, and **Session Management**
dropped. FAPI 2.0 remains a separate certification track (its own certification type/fee),
but its RP plans (`fapi2-rp`, `fapi2-mtls-rp`, `fapi2-message-signing-rp` in
`conformance/configs/`) run in CI since identity-model#973 merged on 2026-11-08.

---

## 7. Key References

- [OpenID Foundation Certification Program](https://openid.net/certification/)
- [How to Certify Your Implementation](https://openid.net/how-to-certify-your-implementation/)
- [RP Conformance Testing](https://openid.net/certification/connect_rp_testing/)
- [Conformance Suite (GitLab)](https://gitlab.com/openid/conformance-suite)
- [Conformance Suite (GitHub mirror)](https://github.com/openid-certification/conformance-suite)
- [Certified Implementations](https://openid.net/developers/certified-openid-connect-implementations/)
- [Certification Fee Schedule](https://openid.net/certification/fees/)
- [erlef/oidcc_conformance (reference RP harness)](https://github.com/erlef/oidcc_conformance)
- [Conformance Profiles v3.0 (PDF)](https://openid.net/wordpress-content/uploads/2018/06/OpenID-Connect-Conformance-Profiles.pdf)

---

## 8. Next Profiles Plan (Phase 4) — added 2026-07-07

With Basic + Config + Form Post Basic RP certified, the next expansion targets are
below. Each maps to an existing cross-language spec epic in this repo and to a
py-identity-model tracking issue. **Certification is version-pinned** — the current
listing is `3.1.0`; each new profile set requires a fresh hosted run + submission
against a new deployment name.

### 8.1 Core-library / middleware split

The logout profiles are **not** purely a token-library concern. We split them:

- **`py-identity-model` (core lib)** owns the protocol *primitives*: `validate_logout_token()`,
  `build_end_session_url()`, the RFC 7591/7592 dynamic-registration client, and the new
  discovery metadata fields.
- **`fastapi-identity-model` (middleware package)** owns the *HTTP surface & session lifecycle*:
  the `backchannel_logout_uri` POST receiver, the RP-initiated logout redirect, and
  session termination keyed by `sid`/`sub`. This package is on `main` at
  `py/packages/fastapi-identity-model/` (checked 2026-11-01) — the logout endpoint work
  lands there, consuming the core-lib primitives.

The OIDF RP certification itself continues to be driven by the disposable `conformance/`
harness (it exercises whichever primitives a profile needs); the middleware package is a
downstream consumer, not the certified artifact.

### 8.2 Target profiles

| Profile | Epic (this repo) | Issue | Core-lib work | Middleware work |
|---|---|---|---|---|
| **Dynamic RP** | `epic-0e-spec-dynamic-registration.md` (S.9) | #216 | RFC 7591 register + RFC 7592 read/update; WebFinger discovery; `registration_endpoint` (already parsed) | — |
| **RP-Initiated Logout RP** | `epic-0e-spec-logout.md` (S.10a) | #214 | `end_session_endpoint` discovery field + `build_end_session_url()` + `state` round-trip | trigger logout redirect |
| **Back-Channel Logout RP** | `epic-0e-spec-logout.md` (S.10b) | #442 | `validate_logout_token()` (events/sid/sub/no-nonce/`typ`); `backchannel_logout_*` discovery fields | `backchannel_logout_uri` receiver + session kill by sid/sub |

### 8.3 Dropped (documented decisions)

- **Hybrid RP** — *superseded 2026-12-26: now a 5.0 target, identity-model#1143.* Was: stays dropped (#242): deprecated in OAuth 2.1, not worth the investment;
  code + PKCE is the path forward. **Implicit RP** likewise dropped.
- **Front-Channel Logout RP** — stays dropped. It is a browser-iframe mechanism; only a
  thin `iss`/`sid` query-param validation helper is library-appropriate, and the actual
  logout is app/session-store level. Not worth a certification push.
- **Session Management RP** — stays dropped. Requires `check_session_iframe` and browser
  `postMessage` polling; a server-side Python library has no browser to run it in, so it
  is **not certifiable** here.

### 8.4 Spec readiness

> The `epic-0e-spec-*.md` files named here and in §8.2 are no longer in this repository
> (checked 2026-11-01); the primitives they specified have since shipped.

`epic-0e-spec-logout.md` (S.10a/S.10b) and `epic-0e-spec-dynamic-registration.md` (S.9)
already define the cross-language spec + conformance tests for all three active profiles —
no new spec story is needed before implementation.

### 8.5 Suggested sequence

1. **Dynamic RP** (#216) and **Back-Channel Logout** (#442) — highest fit; both add
   genuinely useful capabilities beyond certification.
2. **RP-Initiated Logout** (#214) — small, complements Back-Channel for a full logout story.

### 8.6 Out of certification scope (not a cert profile)

- **Device flow (RFC 8628)** and the **CLI product** (identity-model#333) are **not**
  certification targets — the OIDF OIDC RP suite has no device-flow test module, and no
  vendor CLI is OIDF-certified as an RP. Device flow is already implemented in the library
  (#91); the CLI inherits credibility from the library cert, not its own. (CIBA, #217, is
  separate — it has FAPI-CIBA cert; RFC 8628 does not.)
