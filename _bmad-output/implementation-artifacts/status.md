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
| `planning-artifacts/epics/epic-20-pim-parity.md` | [#573](https://github.com/jamescrowley321/identity-model/issues/573) epic; stories #574–#579 |
| `planning-artifacts/epics/epic-23-test-hardening.md` | [#614](https://github.com/jamescrowley321/identity-model/issues/614) epic; stories #607–#613 |
| `planning-artifacts/epics/epic-spec-http-vector-runners.md` | [#801](https://github.com/jamescrowley321/identity-model/issues/801) epic; stories #802–#813 |
| `planning-artifacts/epics/epic-25-injected-config.md` | [#751](https://github.com/jamescrowley321/identity-model/issues/751) epic; stories #752–#759 |
| `planning-artifacts/epics-token-harness.md` | [#462](https://github.com/jamescrowley321/identity-model/issues/462) epic; stories #463–#474 |
| `planning-artifacts/epics/epic-19-mechanical-security-gates.md` | #511, #633, #642, #643 |
| `planning-artifacts/identity-model-parity-report-2026-09-05.md` | [#639](https://github.com/jamescrowley321/identity-model/issues/639) audit |
| `docs/oidc-certification-analysis.md` | [#242](https://github.com/jamescrowley321/identity-model/issues/242) certification; [#476](https://github.com/jamescrowley321/identity-model/issues/476) FAPI 2.0 |
| `ralph-prompts/identity-model-parity-1.md` + `hats/identity-model-parity-1.yml` | #573: #868, #762, #991, #828, #791, #574, #783, #772, #768, #766, #770, #778, #901, #784, #992, #890, #575, #576, #867 |
| `ralph-prompts/identity-model-parity-2.md` + `hats/identity-model-parity-2.yml` | #573: #993–#1014 |
| `ralph-prompts/pim-conformance-evidence.md` | #607, #471, #472, #473, #242, #475, #476 |
| `ralph-prompts/identity-model-stack.md` + `hats/identity-model-stack.yml` | #869, #852 (CIT), #751 (Epic 25), #867, #607, #473, #471, #242, #868, #791, #777, #574, #783, #772, #768, #769, #766, #782, #770, #778, #784, #828, #870 |
| `planning-artifacts/epics/epic-cognito-live-provider.md` | [#843](https://github.com/jamescrowley321/identity-model/issues/843) epic; stories #844–#850 |
| `planning-artifacts/epics/epic-oidc-spec-citations.md` + `docs/oidc-citation-audit-2026-10-03/` | [#852](https://github.com/jamescrowley321/identity-model/issues/852) epic; stories #853–#861, plus #771, #773, #774 |
| `planning-artifacts/epics/epic-cloudflare-access-provider.md` | [#1033](https://github.com/jamescrowley321/identity-model/issues/1033) epic; stories #1034–#1038 |
| `planning-artifacts/epics/epic-26-full-parity.md` | [#573](https://github.com/jamescrowley321/identity-model/issues/573) epic; #958, #959, #757, #758, #578, #579, #574–#576, #762, #828, #867, #868, #890, #932, #961, #963 |
| `planning-artifacts/epics/epic-rar-rich-authorization-requests.md` | [#220](https://github.com/jamescrowley321/identity-model/issues/220) |
| `planning-artifacts/epics/epic-ciba-backchannel-authentication.md` | [#217](https://github.com/jamescrowley321/identity-model/issues/217) |
| `planning-artifacts/epics/epic-identity-model-v5-release.md` | [#904](https://github.com/jamescrowley321/identity-model/issues/904) epic; Phase D2 stories #934, #930, #888, #953, #952, #949, #950, #951; FAPI completeness [#954](https://github.com/jamescrowley321/identity-model/issues/954) (#955–#959, #478, #906, #975, #1021) |
| `ralph-prompts/identity-model-v5-fapi.md` + `hats/identity-model-v5-fapi.yml` | #934, #930, #888, #953, #952, #949, #950, #951, #955, #956, #975, #478, #1021, #957, #1030, #958, #959, #906 |
| `planning-artifacts/epics/epic-identity-model-v5-design-cleanup.md` | [#1057](https://github.com/jamescrowley321/identity-model/issues/1057) epic (Gate A); [#1069](https://github.com/jamescrowley321/identity-model/issues/1069) epic (Gate B, 5.x) |
| `planning-artifacts/epics/epic-identity-model-v5-conformance.md` | sub-issues of [#904](https://github.com/jamescrowley321/identity-model/issues/904), listed in the epic; first alpha #1149 |
| `planning-artifacts/epics/epic-identity-model-v5-prerelease.md` | sub-issues of [#904](https://github.com/jamescrowley321/identity-model/issues/904), listed in the epic; 5.0.0 final #915 |

### identity-stack (`jamescrowley321/identity-stack`) — Track 2

| Planning artifact | Tracking issue(s) |
|---|---|
| `planning-artifacts/epics-ory-sso-provider.md` | #376, #377, #378 |
| `planning-artifacts/epics-tfc-environments.md` | [#411](https://github.com/jamescrowley321/identity-stack/issues/411) epic; stories #413–#418 |
| — (app side of `epic-25-injected-config.md`; design lives in the issues) | #406, #407 |
| `docs/ory-sso-provider-context.md`, `docs/ory-iac-automation-plan.md` | #376–#378 |
| `planning-artifacts/epics/epic-cloudflare-access-provider.md` | [#531](https://github.com/jamescrowley321/identity-stack/issues/531) epic; stories #532–#535 |
| `planning-artifacts/epics/epic-zitadel-provider.md` | [#563](https://github.com/jamescrowley321/identity-stack/issues/563) epic; stories #564–#570 |
| `planning-artifacts/epics/epic-provider-neutral-api.md` | [#672](https://github.com/jamescrowley321/identity-stack/issues/672) epic; stories #673–#683 |
| `planning-artifacts/epics/epic-keycloak-provider.md` | [#552](https://github.com/jamescrowley321/identity-stack/issues/552) epic; stories #553–#557, #559, #561, #562 (authorization model superseded) |
| `planning-artifacts/epics/epic-keycloak-canonical-authorization.md` | [#552](https://github.com/jamescrowley321/identity-stack/issues/552) epic; stories #655–#661 |
| `ralph-prompts/keycloak-zitadel.md` + `hats/keycloak-zitadel.yml` | #584, #566, #557, #559, #554, #561, #562, #586, #613, #617, #618, #606, #607, #587, #588 |
| `ralph-prompts/zitadel.md` + `hats/keycloak-zitadel.yml` | #565, #567, #568, #569, #570 |
| `ralph-prompts/ory-frontend-logout.md` | #377, #378 |

### terraform-provider-descope / oss-admin — Track 3

| Planning artifact | Tracking issue(s) |
|---|---|
| — (no planning artifact; work is filed directly) | [terraform-provider-descope#109](https://github.com/jamescrowley321/terraform-provider-descope/issues/109) |

`oss-admin` is administered entirely through its Terraform roots and carries no planning
artifacts or issues here.

### Governed brain — Track 4

Gated. No issues filed, deliberately: four decisions and four blockers are unresolved.

The documents landed on `main` in #108 — six under `docs/governed-brain-*.md` plus the
research passes under `docs/research/`. Landing them is not scheduling them;
nothing here gets an issue until the four decisions in
`docs/governed-brain-where-it-stands.md` are settled.

## Planning artifacts with no tracking issue

Naming the gap is the point — a silent absence reads identically to an oversight.

| Planning artifact | Why there is no issue |
|---|---|
| `planning-artifacts/epics/epic-24-identity-capability-gaps.md` | `status: proposed` — not yet accepted into a repo's backlog |
| `planning-artifacts/epics/epic-17-fapi-attacker-model-tests.md` | Written 2026-08-02, never filed. Distinct from #476, which tracks FAPI2 *hardening*, not the attacker-model suite |
| `planning-artifacts/epics/epic-16-audit-remediation.md` | Remediation shipped under the closed #300 umbrella; the epic doc is the record of what was decided |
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
for r in identity-model identity-stack terraform-provider-descope; do
  echo "== $r"; gh issue list -R jamescrowley321/$r --state open --limit 100
done
```

## What this file is not

It is not a priority order. Sequencing lives with whoever is driving the work — currently the
report at `planning-artifacts/identity-model-parity-report-2026-09-05.md` for identity-model,
and the epic bodies for identity-stack. Encoding an ordering here would recreate exactly the
drift this file exists to remove.
