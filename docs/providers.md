---
title: "Identity providers"
description: "Every identity provider identity-stack and identity-model are wired to or planned for, with where its code and Terraform live and the epic that tracks it."
status: current
last_verified: 2026-12-08
---

# Identity providers

One table of every identity provider the program touches: whether identity-stack supports it
today, where the code and Terraform for it live, and which issue tracks the work. It links to
identity-stack's own documentation rather than restating it. How providers model authorization
is a separate question, answered in [IdP authorization comparison](idp-rbac-comparison.md).

**Checked against identity-stack `main` at `8c985f5` and against GitHub on 2026-12-08.** Status
of the issues lives on GitHub; every issue named here was open on that date.

## identity-stack

identity-stack accepts tokens from every provider it is configured with, and pushes canonical
changes to exactly one of them, the sync provider (`SYNC_PROVIDER`). Its own overview is
[`docs/architecture.md`](https://github.com/jamescrowley321/identity-stack/blob/main/docs/architecture.md);
the credentials and Terraform roots are inventoried in
[`infra/PROVIDERS.md`](https://github.com/jamescrowley321/identity-stack/blob/main/infra/PROVIDERS.md).

| Provider | Status in identity-stack | Token registration | Sync adapter | Terraform | Provider docs | Epic |
|---|---|---|---|---|---|---|
| **Descope** | Default provider; the default sync provider | `descope_config` in `backend/app/middleware/providers.py` (always registered) | `services/adapters/descope.py`; `SYNC_PROVIDER=descope` | `infra/` (HCP Terraform), using the official [`descope/descope`](https://registry.terraform.io/providers/descope/descope/latest) provider | [Descope data model](descope-data-model.md) (hub); `docs/architecture.md` *Token model* | — (the original provider) |
| **Ory Network** | Configured alongside Descope when `ORY_ISSUER_URL` is set. Authorized from the canonical model | `ory_config` | `services/adapters/ory.py` exists, but `SYNC_PROVIDER` cannot select it yet (identity-stack#644) | `infra/ory/` (HCP Terraform) | [Ory in identity-stack](ory-sso-provider-context.md) (hub); `infra/ory/README.md` | identity-stack#377, identity-stack#378 |
| **Keycloak** | Configured when `KEYCLOAK_ISSUER_URL` is set; can be the sync provider. Local compose profile `keycloak` | `keycloak_config` | `services/adapters/keycloak.py`; `SYNC_PROVIDER=keycloak` | `infra/keycloak/` (local state, compose Keycloak only) | [`docs/keycloak.md`](https://github.com/jamescrowley321/identity-stack/blob/main/docs/keycloak.md) | identity-stack#552 |
| **Zitadel** | Configured when `ZITADEL_ISSUER_URL` is set; can be the sync provider. Local compose profile `zitadel` | `zitadel_config` | `services/adapters/zitadel.py`; `SYNC_PROVIDER=zitadel` | `infra/zitadel/` (local state, compose Zitadel only) | [`docs/zitadel.md`](https://github.com/jamescrowley321/identity-stack/blob/main/docs/zitadel.md) | identity-stack#563 |
| **Cloudflare Access** | Planned. No code on `main` | — | — | — | — | identity-stack#531 |
| **AWS Cognito** | Not supported. `cognito` is a value of the `ProviderType` enum (`backend/app/models/identity/provider.py`) and nothing else | — | — | — | — | none in identity-stack |
| **Microsoft Entra ID**, generic OIDC | Not supported. `entra` and `oidc` are enum values only, like `cognito` | — | — | — | — | none |

What the columns were checked against:

- **Token registration**: the four `_<provider>_registration` functions in
  `backend/app/middleware/providers.py`. There are exactly four: Descope, Ory, Keycloak and
  Zitadel.
- **Sync adapter**: the files in `backend/app/services/adapters/` and the `SYNC_ADAPTERS`
  mapping in `backend/app/dependencies/identity.py`, whose keys are `descope`, `keycloak` and
  `zitadel`.
- **Terraform**: the roots under `infra/`; `infra/PROVIDERS.md` lists five, the fifth being
  OpenFGA, which is the relationship store for the Keycloak, Zitadel and Ory principals rather
  than an identity provider.
- **End-to-end tests**: CI (`.github/workflows/ci.yml`) has `e2e-tests` (Descope, plus the Ory
  test against a local Hydra), `e2e-keycloak` and `e2e-zitadel`. Running the shared suite
  against Ory is identity-stack#648.

**A feature-by-feature comparison is coming in identity-stack itself.** identity-stack#650
adds `docs/providers.md` there, with a provider matrix checked by a unit test. It was open and
unmerged on 2026-12-08; once it merges, link it from this page instead of extending the table
above.

## identity-model (library test providers)

The library proves itself against live providers too, separately from identity-stack. Which
providers its conformance and integration suites run against is in identity-model's
[`spec/capabilities.md`](https://github.com/jamescrowley321/identity-model/blob/main/spec/capabilities.md)
and its integration tests; two provider epics are open there:

| Provider | What | Epic |
|---|---|---|
| AWS Cognito | Cognito as a live test provider for the library | identity-model#843 |
| Cloudflare Access | Cloudflare Access as a live provider, and Workers as a runtime | identity-model#1033 |

Cognito is planned for the library, not for identity-stack: no identity-stack issue proposes it.
