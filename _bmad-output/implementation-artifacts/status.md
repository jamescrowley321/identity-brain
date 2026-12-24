# Where Status Lives

**GitHub issues are the source of truth for what is done, in progress, or open.**
Planning artifacts in this repo are the source of truth for *why* and *how it decomposes* —
the rationale, the acceptance criteria, the architecture behind a decision. They do not carry
status.

This split replaces `task-queue.md` and `sprint-plan.md`, both retired on 2026-09-05. Those
files duplicated GitHub issue state in markdown tables and drifted from it continuously: at
retirement, 16 rows in the task queue were marked `pending` against closed issues and the
sprint plan carried 18 more. A tracker that must be hand-reconciled will always lose to the
system that updates itself.

## The rule

- Adding work → **file the GitHub issue**, then link it from the planning doc.
- Changing status → **change it on GitHub**. Never in a markdown table.
- A planning doc that wants to say "this is done" should instead say *which issue tracks it*.

The table below therefore contains **no status words** — only stable identifiers. It goes
stale only when a new epic is written, never merely because work progressed.

## Epic → GitHub tracking

### identity-model (`jamescrowley321/identity-model`) — Track 1

| Planning artifact | Tracking issue(s) |
|---|---|
| `planning-artifacts/epics/epic-20-pim-parity.md` | [identity-model#573](https://github.com/jamescrowley321/identity-model/issues/573) epic; stories identity-model#574–579 |
| `planning-artifacts/epics/epic-23-test-hardening.md` | [identity-model#614](https://github.com/jamescrowley321/identity-model/issues/614) epic; stories identity-model#607–613 |
| `planning-artifacts/epics/epic-spec-http-vector-runners.md` | [identity-model#801](https://github.com/jamescrowley321/identity-model/issues/801) epic; stories identity-model#802–813 |
| `planning-artifacts/epics/epic-25-injected-config.md` | [identity-model#751](https://github.com/jamescrowley321/identity-model/issues/751) epic; stories identity-model#752–759 |
| `planning-artifacts/epics-token-harness.md` | [identity-model#462](https://github.com/jamescrowley321/identity-model/issues/462) epic; stories identity-model#463–474 |
| `planning-artifacts/epics/epic-19-mechanical-security-gates.md` | identity-model#511, identity-model#633, identity-model#642, identity-model#643 |
| `planning-artifacts/identity-model-parity-report-2026-09-05.md` | [identity-model#639](https://github.com/jamescrowley321/identity-model/issues/639) audit |
| `docs/oidc-certification-analysis.md` | [identity-model#242](https://github.com/jamescrowley321/identity-model/issues/242) certification; [identity-model#476](https://github.com/jamescrowley321/identity-model/issues/476) FAPI 2.0 |
| `ralph-prompts/identity-model-parity-1.md` + `hats/identity-model-parity-1.yml` | identity-model#573: identity-model#868, identity-model#762, identity-model#991, identity-model#828, identity-model#791, identity-model#574, identity-model#783, identity-model#772, identity-model#768, identity-model#766, identity-model#770, identity-model#778, identity-model#901, identity-model#784, identity-model#992, identity-model#890, identity-model#575, identity-model#576, identity-model#867 |
| `ralph-prompts/identity-model-parity-2.md` + `hats/identity-model-parity-2.yml` | identity-model#573: identity-model#993–1014 |
| `ralph-prompts/pim-conformance-evidence.md` | identity-model#607, identity-model#471, identity-model#472, identity-model#473, identity-model#242, identity-model#475, identity-model#476 |
| `ralph-prompts/identity-model-stack.md` + `hats/identity-model-stack.yml` | identity-model#869, identity-model#852 (CIT), identity-model#751 (Epic 25), identity-model#867, identity-model#607, identity-model#473, identity-model#471, identity-model#242, identity-model#868, identity-model#791, identity-model#777, identity-model#574, identity-model#783, identity-model#772, identity-model#768, identity-model#769, identity-model#766, identity-model#782, identity-model#770, identity-model#778, identity-model#784, identity-model#828, identity-model#870 |
| `planning-artifacts/epics/epic-cognito-live-provider.md` | [identity-model#843](https://github.com/jamescrowley321/identity-model/issues/843) epic; stories identity-model#844–850 |
| `planning-artifacts/epics/epic-oidc-spec-citations.md` + `docs/oidc-citation-audit-2026-10-03/` | [identity-model#852](https://github.com/jamescrowley321/identity-model/issues/852) epic; stories identity-model#853–861, plus identity-model#771, identity-model#773, identity-model#774 |
| `planning-artifacts/epics/epic-cloudflare-access-provider.md` | [identity-model#1033](https://github.com/jamescrowley321/identity-model/issues/1033) epic; stories identity-model#1034–1038 |
| `planning-artifacts/epics/epic-26-full-parity.md` | [identity-model#573](https://github.com/jamescrowley321/identity-model/issues/573) epic; identity-model#958, identity-model#959, identity-model#757, identity-model#758, identity-model#578, identity-model#579, identity-model#574–576, identity-model#762, identity-model#828, identity-model#867, identity-model#868, identity-model#890, identity-model#932, identity-model#961, identity-model#963 |
| `planning-artifacts/epics/epic-rar-rich-authorization-requests.md` | [identity-model#220](https://github.com/jamescrowley321/identity-model/issues/220) |
| `planning-artifacts/epics/epic-ciba-backchannel-authentication.md` | [identity-model#217](https://github.com/jamescrowley321/identity-model/issues/217) |
| `planning-artifacts/epics/epic-identity-model-v5-release.md` | [identity-model#904](https://github.com/jamescrowley321/identity-model/issues/904) epic; Phase D2 stories identity-model#934, identity-model#930, identity-model#888, identity-model#953, identity-model#952, identity-model#949, identity-model#950, identity-model#951; FAPI completeness [identity-model#954](https://github.com/jamescrowley321/identity-model/issues/954) (identity-model#955–959, identity-model#478, identity-model#906, identity-model#975, identity-model#1021) |
| `ralph-prompts/identity-model-v5-fapi.md` + `hats/identity-model-v5-fapi.yml` | identity-model#934, identity-model#930, identity-model#888, identity-model#953, identity-model#952, identity-model#949, identity-model#950, identity-model#951, identity-model#955, identity-model#956, identity-model#975, identity-model#478, identity-model#1021, identity-model#957, identity-model#1030, identity-model#958, identity-model#959, identity-model#906 |
| `ralph-prompts/identity-model-v5-layers.md` + `hats/identity-model-v5-layers.yml` | identity-brain#186; stories under identity-model#1318: identity-model#1319, identity-model#1320, identity-model#1321 |
| `planning-artifacts/epics/epic-identity-model-v5-design-cleanup.md` | [identity-model#1057](https://github.com/jamescrowley321/identity-model/issues/1057) epic (Gate A); [identity-model#1069](https://github.com/jamescrowley321/identity-model/issues/1069) epic (Gate B, 5.x) |
| `planning-artifacts/epics/epic-identity-model-v5-conformance.md` | sub-issues of [identity-model#904](https://github.com/jamescrowley321/identity-model/issues/904), listed in the epic; first alpha identity-model#1149 |
| `planning-artifacts/epics/epic-identity-model-v5-prerelease.md` | sub-issues of [identity-model#904](https://github.com/jamescrowley321/identity-model/issues/904), listed in the epic; 5.0.0 final identity-model#915 |

### identity-stack (`jamescrowley321/identity-stack`) — Track 2

| Planning artifact | Tracking issue(s) |
|---|---|
| `planning-artifacts/epics-ory-sso-provider.md` | identity-stack#376, identity-stack#377, identity-stack#378 |
| `planning-artifacts/epics-tfc-environments.md` | [identity-stack#411](https://github.com/jamescrowley321/identity-stack/issues/411) epic; stories identity-stack#413–418 |
| — (app side of `epic-25-injected-config.md`; design lives in the issues) | identity-stack#406, identity-stack#407 |
| `docs/ory-sso-provider-context.md` | identity-stack#376–378 |
| `planning-artifacts/epics/epic-cloudflare-access-provider.md` | [identity-stack#531](https://github.com/jamescrowley321/identity-stack/issues/531) epic; stories identity-stack#532–535 |
| `planning-artifacts/epics/epic-zitadel-provider.md` | [identity-stack#563](https://github.com/jamescrowley321/identity-stack/issues/563) epic; stories identity-stack#564–570 |
| `planning-artifacts/epics/epic-provider-neutral-api.md` | [identity-stack#672](https://github.com/jamescrowley321/identity-stack/issues/672) epic; stories identity-stack#673–683 |
| `planning-artifacts/epics/epic-keycloak-provider.md` | [identity-stack#552](https://github.com/jamescrowley321/identity-stack/issues/552) epic; stories identity-stack#553–557, identity-stack#559, identity-stack#561, identity-stack#562 (authorization model superseded) |
| `planning-artifacts/epics/epic-keycloak-canonical-authorization.md` | [identity-stack#552](https://github.com/jamescrowley321/identity-stack/issues/552) epic; stories identity-stack#655–661 |
| `ralph-prompts/keycloak-zitadel.md` + `hats/keycloak-zitadel.yml` | identity-stack#584, identity-stack#566, identity-stack#557, identity-stack#559, identity-stack#554, identity-stack#561, identity-stack#562, identity-stack#586, identity-stack#613, identity-stack#617, identity-stack#618, identity-stack#606, identity-stack#607, identity-stack#587, identity-stack#588 |
| `ralph-prompts/ory-frontend-logout.md` | identity-stack#377, identity-stack#378 |

### terraform-provider-descope / oss-admin — Track 3

| Planning artifact | Tracking issue(s) |
|---|---|
| — (no planning artifact; retiring the provider fork, see the program map's Track 3) | [identity-model#1271](https://github.com/jamescrowley321/identity-model/pull/1271), [identity-stack#756](https://github.com/jamescrowley321/identity-stack/pull/756) (the two roots' move to the official `descope/descope` provider) |

The fork itself was archived on 2026-12-24, so nothing there is tracked here.

`oss-admin` is administered entirely through its Terraform roots and carries no planning
artifacts or issues here.

### Governed brain — Track 4

Gated. No issues filed, deliberately: four decisions and four blockers are unresolved.

The documents landed on `main` in identity-brain#108 — six under `docs/governed-brain-*.md` plus the
research passes under `docs/research/`. Landing them is not scheduling them;
nothing here gets an issue until the four decisions in
`docs/governed-brain-where-it-stands.md` are settled.

## Planning artifacts with no tracking issue

Naming the gap is the point — a silent absence reads identically to an oversight.

| Planning artifact | Why there is no issue |
|---|---|
| `planning-artifacts/epics/epic-24-identity-capability-gaps.md` | `status: proposed` — not yet accepted into a repo's backlog |
| `planning-artifacts/epics/epic-17-fapi-attacker-model-tests.md` | Written 2026-08-02, never filed. Distinct from identity-model#476, which tracks FAPI2 *hardening*, not the attacker-model suite |
| `planning-artifacts/epics/epic-16-audit-remediation.md` | Remediation shipped under the closed identity-model#300 umbrella; the epic doc is the record of what was decided |
| `planning-artifacts/epics/epic-18-load-soak-testing.md`, `epic-21-cross-platform-serializer.md`, `epic-22-framework-middlewares.md` | Decomposition written ahead of the work; not yet filed |
| `planning-artifacts/epics/epic-6-advanced-tier.md` | Draft from 2026-04-04, written against the pre-consolidation monorepo brief and never filed. RAR has its own epic since (identity-model#220) |
| `docs/idea-open-identity.md` | A parked idea, not work |
| `docs/ideas.md` | Recorded thinking, explicitly not scheduled |

## Issues with no planning artifact

This is the normal state, not a gap. Standalone backlog items are filed straight to GitHub
and need no decomposition here — middleware fixes, dependency bumps, flaky-test triage.

Two are epic-shaped and have carried no planning artifact since 2026-09-05:
`identity-brain#61` (tier-2 FOSS security hardening) and `identity-brain#66` (cross-repo
Security-tab triage). A third, `identity-brain#94` (Keycloak provider integration), was the
planning issue that `epic-keycloak-provider.md` was promoted from; that work is now tracked as
identity-stack#552.

## Reading current state

```bash
# Everything open in a repo, newest first
gh issue list -R jamescrowley321/identity-model --state open --limit 100

# One epic's stories
gh issue view 614 -R jamescrowley321/identity-model

# Cross-repo sweep of what is actually open right now
for r in identity-model identity-stack; do
  echo "== $r"; gh issue list -R jamescrowley321/$r --state open --limit 100
done
```

## What this file is not

It is not a priority order. Sequencing lives with whoever is driving the work — currently the
report at `planning-artifacts/identity-model-parity-report-2026-09-05.md` for identity-model,
and the epic bodies for identity-stack. Encoding an ordering here would recreate exactly the
drift this file exists to remove.
