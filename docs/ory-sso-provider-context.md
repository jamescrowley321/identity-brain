---
title: "Ory in identity-stack"
sidebar_label: "Ory"
description: "Ory Network as a configured identity-stack provider: what ships, the decisions that still hold, how Ory differs from Descope, the Terraform root, and the open work."
status: current
last_verified: 2026-12-08
---

# Ory in identity-stack

Ory Network is one of the providers identity-stack can be configured with, alongside Descope
rather than instead of it. This page is the hub's one record of the Ory work: what ships, the
decisions behind it that still hold, and what is open. Every provider is compared on
[Identity providers](providers.md).

It replaces two documents: the August 2026 planning context written before any Ory code
existed, and the Terraform plan written for the Ory provisioning epic. The parts of them that
the build overtook are gone from this page; both are in git history
([archive index](https://github.com/jamescrowley321/identity-brain/blob/main/_archive/README.md)).

**Facts below were checked against identity-stack `main` at `8c985f5` on 2026-12-08** unless
a line says otherwise. Where this page and identity-stack disagree, identity-stack wins.

## What ships

| Piece | Where in identity-stack |
|---|---|
| Ory tokens accepted beside Descope's: set `ORY_ISSUER_URL` and `ORY_AUDIENCE`, and the backend adds an Ory registration | `backend/app/middleware/providers.py` (`ory_config`); variables in `docs/environment-variables.md` |
| Audience enforced: an Ory access token without the configured `aud` is refused (`ORY_REQUIRE_AUDIENCE`, on by default) | `backend/app/middleware/providers.py` |
| Logout by provider: Ory uses OIDC RP-initiated logout (`end_session_endpoint`), Descope its Management API | `backend/app/services/logout.py` (`LOGOUT_STRATEGIES`) |
| Ory principals authorized from the canonical Postgres model, not from token claims (`CANONICAL_RBAC_PROVIDERS` defaults to `ory`) | `backend/app/dependencies/rbac.py` |
| The SPA reads tenants and roles from `GET /api/identity`, not from Descope's `tenants` claim | `frontend/src/hooks/useTenants.ts` |
| `OrySyncAdapter`, the outbound canonical → Ory sync | `backend/app/services/adapters/ory.py` |
| An end-to-end test against a local Hydra (`hydra-test` in `docker-compose.test.yml`) | `backend/tests/e2e/test_ory_sso_e2e.py`, CI job `e2e-tests` |
| Terraform for the Ory Network project | `infra/ory/` (below) |

**`OrySyncAdapter` exists but cannot be selected.** `SYNC_PROVIDER` accepts `descope`,
`keycloak` and `zitadel` (`SYNC_ADAPTERS` in `backend/app/dependencies/identity.py`); adding
`ory` is identity-stack#644. Until then an Ory deployment syncs to no provider, and it must set
`RELATIONSHIP_STORE=openfga` itself for the FGA and document routes.

## Decisions that still hold

Made in August 2026, before the build, and confirmed by it.

- **Configured, not a migration.** Descope stays a configured provider. Ory is greenfield: no
  users, tenants or roles are migrated into it.
- **Ory Network (hosted), not self-hosted.** Self-hosted Hydra appears only as a test fixture —
  identity-stack's `hydra-test` container and identity-model's local integration fixture.
- **JWT access tokens, validated locally** by `py-identity-model`, the same path
  identity-model's integration tests run against an Ory Network project. The cost is weaker
  instant revocation; identity-stack#542 tracks revocation before expiry for claims-based
  providers.
- **Ory owns authentication; the canonical model owns authorization.** Ory supplies `sub`,
  email and names. Tenants, roles, permissions and memberships stay in Postgres. Ory tokens
  carry no `dct`/`tenants`-style claims, and none are needed.
- **OIDC through Hydra only.** Kratos self-service flows (login, registration, recovery) are not
  adopted; that would be a separate UX decision.
- **Standard OIDC, not FAPI 2.0.** PKCE and correct `iss`/`aud` checks apply; FAPI profiles do
  not.

## How Ory differs from Descope

| Concern | Descope | Ory Network |
|---|---|---|
| Token delivery | Session JWTs directly | Hydra: ID token is a JWT; access token is opaque unless the JWT strategy is on (it is, here) |
| Issuer | Three forms: `https://api.descope.com/{pid}`, `.../v1/apps/{pid}`, and the bare `{pid}` | One: `https://<project-slug>.projects.oryapis.com`, or a custom domain on a paid tier |
| Tenancy in the token | `dct` (current tenant) and the `tenants` map with roles and permissions | Nothing native. Organizations exist, but are a paid feature and off here |
| Roles in the token | In `tenants` | None; resolved server-side from the canonical model |
| First login | Tenant from the token | Just-in-time provisioning into the default tenant (`first_login_organization` is unset for Ory in `providers.py`) |
| Logout | Management API revokes the session | RP-initiated logout redirect |

The Ory components that matter: **Hydra** is the OpenID-certified OAuth2/OIDC server and
issues the tokens; **Kratos** is the identity store and self-service UI; **Keto** (relationship
permissions) and **Oathkeeper** (access proxy) are not used — OpenFGA and Tyk cover those roles.

## Terraform: `infra/ory/`

A root of its own, separate from the Descope root in `infra/`, so Ory's create-only resources
and apply cadence never touch Descope state. `infra/PROVIDERS.md` in identity-stack is the
authoritative inventory of every root and credential; this is the Ory slice.

- **Provider** `ory/ory` `~> 26.3`, authenticated by `ORY_WORKSPACE_API_KEY` and
  `ORY_WORKSPACE_ID` from the environment — never a tfvars file.
- **State** in HCP Terraform, organization `jamescrowley321`, workspaces selected by the tags
  `identity-stack` and `ory` (`identity-stack-ory-dev`, `-prod`) in `versions.tf`.
- **Shape**: the root instantiates one reusable module, `modules/ory-oidc-app/`, for
  `identity-stack-dev`. The module creates its own `ory_project` (rather than reusing the
  project identity-model's tests use), its `ory_project_config` (JWT access-token strategy,
  PKCE enforced for public clients), a project API key, the public SPA `ory_oauth2_client`
  (authorization code + PKCE, no secret, scopes `openid profile email offline_access`, an
  `audience` the backend enforces), an SCIM-aligned `ory_identity_schema`, and an optional
  `ory_organization`.
- **Organizations off.** The project is on Ory's Develop tier, where Organizations are not
  available (`main.tf` comment), so `enable_organizations = false` and tenancy is
  canonical-side. That settles the August open question about the tier.
- **Prod guards.** In `prod`, preconditions refuse non-HTTPS or `localhost` redirect URIs,
  PKCE not enforced, or an empty audience.
- **Create-only.** Identity schemas, API-key values and secrets cannot be imported by the
  `ory/ory` provider. Treat the schema as replace, not import-and-edit.

### Credentials

| Credential | For | Source |
|---|---|---|
| Ory workspace API key (`ORY_WORKSPACE_API_KEY`, `ORY_WORKSPACE_ID`) | Terraform's management-plane writes | Set by hand in the HCP Terraform workspace; moving it to a variable set is identity-stack#418 |
| Project API key (`ory_project_api_key`) | Intended for the backend's `OrySyncAdapter` | Terraform state only; no route to the backend yet |
| SPA client id | The frontend's `VITE_OIDC_CLIENT_ID` | Terraform output; not wired into the frontend automatically |
| `ORY_ISSUER_URL`, `ORY_AUDIENCE` | Backend token validation | Copied by hand from the outputs; the drift risk is identity-stack#477 |

## Open work

Every issue below was open on 2026-12-08.

| Issue | What |
|---|---|
| identity-stack#377 | Provider-agnostic frontend and canonical claims (the original Ory epic 4) |
| identity-stack#378 | Provider-aware logout and end-to-end Ory validation (the original Ory epic 5) |
| identity-stack#376 | Move Ory Terraform state to HCP Terraform |
| identity-stack#644 | Let `SYNC_PROVIDER=ory` select `OrySyncAdapter` |
| identity-stack#648 | Run the shared UI and API end-to-end suite against Ory |
| identity-stack#652 | The Ory root does not set the access-token lifetime |
| identity-stack#597 | `get_tenant_claims` reads the Descope `tenants` claim from an Ory token |
| identity-stack#643 | Refuse a Descope or Ory ID token presented as an access token |
| identity-stack#417 | A paid production Ory workspace and `identity-stack-ory-prod` |
| identity-stack#477 | `ORY_ISSUER_URL` and `ORY_AUDIENCE` reach the backend by hand |

Three of these look partly overtaken by the source and are worth re-reading before more work
is planned against them: `versions.tf` already declares the HCP Terraform `cloud {}` block that
identity-stack#376 asks for (and identity-stack#415, the same migration, closed on 2026-09-15); and the
frontend and logout changes identity-stack#377 and identity-stack#378 describe are in the table under *What ships*.

## Still open as questions

- **DPoP.** Whether the Ory Network plan supports DPoP-bound tokens is unconfirmed;
  identity-stack runs Ory without it.
- **A custom domain** (branded `iss`) needs a paid tier; deferred.
