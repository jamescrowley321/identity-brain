---
title: "System Architecture"
description: "The cross-repository view: how the hub and its four children fit together, the one dependency between them, where each child documents its own internals, and how secrets flow."
status: current
last_verified: 2026-12-08
---

# System Architecture

The cross-repository view of the platform the hub plans: what the repositories are, how they
connect, and where each one documents its own internals. For how the hub itself works, read
[How the brain works](how-the-brain-works.md); for the tracks, the [program map](roadmap.md);
for the identity providers, [Identity providers](providers.md).

**Each child owns its own architecture.** This page deliberately carries no component diagrams,
data models or request lifecycles for a child: those drifted here while the children's own
documents stayed current. Where this page and a child disagree, the child wins.

## System Context

```mermaid
graph TB
    dev(["Developer"])
    user(["End User"])

    subgraph workspace["identity-brain hub and its children"]
        ap["identity-brain<br/>BMAD planning hub"]
        oss["oss-admin<br/>GitHub administration (Terraform)"]
        tfp["terraform-provider-descope<br/>Terraform provider"]
        is["identity-stack<br/>FastAPI + React SaaS app"]
        im["identity-model<br/>Polyglot OIDC/OAuth2 client libs (Python/Go/Rust)"]
    end

    subgraph external["External Services"]
        descope["Descope"]
        idps["Ory · Keycloak · Zitadel<br/>(see Identity providers)"]
        fga["OpenFGA"]
        pg["PostgreSQL"]
        redis["Redis"]
        tyk["Tyk Gateway"]
        varsets["HCP Terraform<br/>variable sets"]
        hcp["HCP Terraform"]
    end

    dev --> ap
    dev --> tfp
    dev --> is
    dev --> im
    user --> is

    is -->|py-identity-model| im
    is --> descope
    is --> idps
    is --> fga
    is --> pg
    dev --> oss
    oss --> hcp
    tfp --> descope
    tfp --> hcp
    varsets -.-> is
    tyk --> is
    tyk --> descope
    tyk --> redis
```

## Where each child documents itself

Checked against each child's `main` on 2026-12-08.

| Repository | Internals | Decisions |
|---|---|---|
| identity-model | Per-language, per-capability status: [`spec/capabilities.md`](https://github.com/jamescrowley321/identity-model/blob/main/spec/capabilities.md). Python is in `py/` (package `py-identity-model`), with Go in `go/` and Rust in `rust/` (crate `rs-identity-model`) built to match it | The repository's own pull requests and issues; the hub's [OIDC certification analysis](oidc-certification-analysis.md) for the certification decisions |
| identity-stack | [`docs/architecture.md`](https://github.com/jamescrowley321/identity-stack/blob/main/docs/architecture.md) (components, deployment modes, token model, sync flows), [`docs/local-development.md`](https://github.com/jamescrowley321/identity-stack/blob/main/docs/local-development.md) (compose profiles), the canonical schema in `backend/app/models/identity/`, and [`infra/PROVIDERS.md`](https://github.com/jamescrowley321/identity-stack/blob/main/infra/PROVIDERS.md) (Terraform roots and credentials) | Twelve ADRs in [`docs/adr/`](https://github.com/jamescrowley321/identity-stack/tree/main/docs/adr) |
| terraform-provider-descope | Its README and `docs/` (the resource reference published to the Terraform Registry) | Its own issues; it is a fork, so upstream's history applies |
| oss-admin *(private)* | One Terraform root per administered repository | — |

## The one dependency between repositories

`identity-stack/backend` depends on `py-identity-model` for token validation. On 2026-12-08
`backend/pyproject.toml` pinned it to identity-model commit `23cf375` (subdirectory `py`), a 5.0
pre-release; the move to a released `>=5.0.0,<6` is identity-stack#584. Nothing else couples
two repositories: terraform-provider-descope is a retiring provider fork that nothing here uses since 2026-12-24, and
oss-admin administers the others' GitHub settings.

The library's protocol coverage — discovery, JWKS, JWT validation, PKCE, DPoP, PAR, JAR, device
authorization, token exchange, introspection, revocation, dynamic registration, mTLS,
`private_key_jwt`, JARM, logout and the FAPI 2.0 Security Profile — is listed per language in
`spec/capabilities.md`, which is the place to check it rather than here.

## Secrets

Secrets are supplied by **HCP Terraform variable sets**. `oss-admin` reads
`descope_management_key` from the org-wide `descope-company` variable set, shared across
the workspaces that need it; the workspace runs in local execution mode.

```mermaid
flowchart TD
    VS["HCP Terraform<br/>org-wide variable sets"]
    VS --> WS["Workspace<br/>(local execution mode)"]
    WS --> TF["terraform apply"]
    TF --> DESC["Descope API<br/>roles, permissions, tenants"]
    TF --> ORY["Ory Network<br/>clients, project config"]
```

Terraform is the source of truth for deployment. HCP Terraform's free tier covers 500
managed resources and one concurrent run, which is the operating constraint.

**Rejected alternatives.** Infisical was evaluated and rejected. HCP Vault was planned and
abandoned on evidence: HCP Vault Secrets reached end of life on 2026-07-01, and HCP Vault
Dedicated costs roughly $1,152/month for a production Essentials cluster plus $72.92 per
client per month — against a constraint that everything must be free.

## Decisions made in the hub before identity-stack kept ADRs

identity-stack's [`docs/adr/`](https://github.com/jamescrowley321/identity-stack/tree/main/docs/adr)
is the record of its architecture decisions from 2026-10-28 on. A few earlier decisions were
made in hub documents that have since been retired (their text is in git history; see the
[archive index](https://github.com/jamescrowley321/identity-brain/blob/main/_archive/README.md))
and are recorded nowhere else. They still describe the code on 2026-12-08:

- **Gateway.** Tyk validates the JWT and FastAPI checks tenant-scoped authorization. Tyk OSS
  with file-based API definitions, no Dashboard. `DEPLOYMENT_MODE` (a plain environment
  variable, not a feature-flag service) is read once at startup, and the default is
  standalone, so `docker compose up` needs no gateway.
- **Canonical store.** PostgreSQL, SQLModel and Alembic, async-only (`AsyncSession`, asyncpg).
  Writes go to Postgres first and then to the provider; a failed provider sync is logged, never
  rolled back, and reconciliation repairs the drift. OpenTelemetry instrumentation, viewed in
  the Aspire dashboard.
- **Iterative abstraction.** Build against Descope first and extract provider interfaces from
  working code, rather than designing the abstraction up front. Capabilities fall into three
  tiers — abstract behind one interface, translate through per-provider adapters, or leave
  provider-specific (the [glossary](glossary.md) has the tiers).
- **Platform versus runtime.** Terraform owns deploy-time configuration (projects, roles,
  permissions, clients); runtime APIs own lifecycle operations (users, memberships, access
  keys).

Two others are now restated in identity-stack's ADRs: services return `Result` and routers map
errors to RFC 9457 problem details (its ADR 0001), and tenant scoping is explicit (its ADR
0009). The secrets decisions are under *Secrets* above.
