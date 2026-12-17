---
title: "Descope Data Model: OAuth 2.0 / OpenID Connect Mapping"
sidebar_label: "Descope data model"
description: "How Descope maps onto OAuth 2.0 and OIDC: the dct and tenants claims, supported grant types, and session management."
status: current
last_verified: 2026-12-08
---

# Descope Data Model: OAuth 2.0 / OpenID Connect Mapping

This document maps Descope platform concepts to standard OAuth 2.0 and OpenID Connect specifications. It serves as a reference for developers working across the identity-model and identity-stack repositories. The terraform-provider-descope fork is being retired in favour of the official `descope/descope` provider (2026-12-16); see the program map's Track 3.

> **Verification (2026-12-08).** The cross-repository table at the end was re-checked against the three repositories on that date. The Descope vendor facts — endpoint paths, the access-key exchange, token lifetimes, `amr` and `drn` values, JWT template limits — were re-checked on 2026-12-08 against Descope's public docs (`docs.descope.com`) and the live discovery documents of Descope's public sample project `P2OkfVnJi5Ht7mpCqHjx17nV5epH` (project-level at `https://api.descope.com/{ProjectID}/.well-known/openid-configuration`, inbound-app at `https://api.descope.com/v1/apps/{ProjectID}/.well-known/openid-configuration`). Six statements from the 2026-03-26 version were wrong or unsupported and are corrected below; anything Descope's docs do not state is marked as such. identity-stack accepts three Descope issuer forms — `https://api.descope.com/{ProjectID}`, `https://api.descope.com/v1/apps/{ProjectID}`, and the bare `{ProjectID}` on session and access-key tokens (`backend/app/middleware/providers.py`, `main` at `8c985f5`).

## Core Architecture

Descope is a CIAM (Customer Identity and Access Management) platform that implements OAuth 2.0 and OpenID Connect with B2B multi-tenancy extensions. One Descope **Project** equals one **OIDC Provider**.

```
Descope Project (= OIDC Provider / Authorization Server)
  |
  +-- Users (= OIDC End-Users / Resource Owners)
  +-- Tenants (= B2B Organizations, no direct OIDC equivalent)
  |     +-- SSO Config (= OIDC/SAML Federation per tenant)
  |     +-- Roles (= tenant-scoped authorization)
  +-- Roles & Permissions (= project-scoped authorization, delivered as JWT claims)
  +-- Authentication Methods (= how users prove identity before token issuance)
  +-- Applications
  |     +-- Inbound Apps (= OAuth2 Clients / Relying Parties authenticating through Descope)
  |     +-- Federated Apps (= Descope acting as OIDC/SAML IdP to external services)
  +-- Access Keys (= OAuth2 Client Credentials for M2M)
  +-- Management Keys (= Admin API credentials)
  +-- Flows (= visual auth orchestration at the authorization endpoint)
  +-- Connectors (= external service integrations)
  +-- JWT Templates (= token claim customization)
  +-- FGA Schema (= Fine-Grained Authorization model)
```

---

## Project = OIDC Provider

| Descope | OAuth 2.0 / OIDC | Notes |
|---------|-------------------|-------|
| Project ID | `issuer`, `aud` claim, `client_id` (for federated apps) | The Project ID is the OIDC issuer identifier |
| Discovery endpoint | `/.well-known/openid-configuration` | `https://api.descope.com/{ProjectID}/.well-known/openid-configuration` |
| JWKS endpoint | RFC 7517 JWKS | `https://api.descope.com/{ProjectID}/.well-known/jwks.json` |
| Authorization endpoint | OAuth 2.1 Authorization Endpoint | `/oauth2/v1/{ProjectID}/authorize` (project) or `/oauth2/v1/apps/authorize` (inbound apps) |
| Token endpoint | OAuth 2.1 Token Endpoint | `/oauth2/v1/{ProjectID}/token` or `/oauth2/v1/apps/token` |
| UserInfo endpoint | OIDC Core 5.3 | `/oauth2/v1/userinfo` or `/oauth2/v1/apps/userinfo` |
| End Session endpoint | OIDC RP-Initiated Logout | `/oauth2/v1/{ProjectID}/logout` (project only; the inbound-app document lists none) |
| Revocation endpoint | RFC 7009 | `/oauth2/v1/revoke` or `/oauth2/v1/apps/revoke` |
| Introspection endpoint | RFC 7662 | `/oauth2/v1/introspect` (project document) |
| Registration endpoint | RFC 7591 Dynamic Client Registration | The inbound-app document lists `/v1/mgmt/inboundapp/app/{ProjectID}/register`; Descope now configures DCR on MCP Servers rather than inbound apps (see *Inbound Apps* below) |

The paths above are verbatim from the two live discovery documents (2026-12-08). Descope's
[OIDC endpoints page](https://docs.descope.com/getting-started/oidc-endpoints) shows the
project-level authorize, token and logout paths *without* the project ID
(`/oauth2/v1/authorize`); the live document puts it in the path. Read the endpoints from
discovery rather than building them. Descope also serves the project's keys at
`/v2/keys/{ProjectID}` ([API reference](https://docs.descope.com/api/session/get-keys-v2)).

**Key distinction:** Descope has two sets of OAuth2 endpoints, each with its own discovery document and issuer:
- **Project-level** (`/oauth2/v1/{ProjectID}/*`, issuer `https://api.descope.com/{ProjectID}`) — Descope as IdP (federated apps)
- **Inbound App-level** (`/oauth2/v1/apps/*`, issuer `https://api.descope.com/v1/apps/{ProjectID}`) — registered third-party OAuth2 clients

### Supported Grant Types

| Grant Type | Spec | Descope Support |
|------------|------|-----------------|
| Authorization Code + PKCE | OAuth 2.1 Section 4.1, RFC 7636 | Primary grant type; PKCE mandatory for public clients |
| Client Credentials | OAuth 2.1 Section 4.2 | Via Access Keys at `/v1/auth/accesskey/exchange`, or `grant_type=client_credentials` at the token endpoint (both discovery documents advertise it) |
| Refresh Token | OAuth 2.1 Section 4.3 | `grant_type=refresh_token`; rotation is optional (see *Session Management*) |
| JWT Bearer | RFC 7523 | Documented without a beta label for inbound apps — "confidential clients only; off by default" ([docs](https://docs.descope.com/identity-federation/inbound-apps/grant-types/jwt-bearer)). Exchanges external tokens for Descope tokens |
| Token Exchange | RFC 8693 | Advertised in both discovery documents (`urn:ietf:params:oauth:grant-type:token-exchange`) |
| Implicit | OAuth 2.0 (removed in 2.1) | Only for custom OAuth providers as client; not recommended |

---

## Users = OIDC End-Users

| Descope | OIDC Claim | Spec Reference |
|---------|-----------|----------------|
| User ID (`userId`) | `sub` | OIDC Core Section 2 (ID Token required claim) |
| Display Name | `name` | OIDC Core Section 5.1 |
| Email | `email` | OIDC Core Section 5.1, requires `email` scope |
| Email Verified | `email_verified` | OIDC Core Section 5.1 |
| Phone | `phone_number` | OIDC Core Section 5.1, requires `phone` scope |
| Phone Verified | `phone_number_verified` | OIDC Core Section 5.1 |
| Login IDs | `preferred_username` (partially) | Users can have multiple login IDs (email, phone, username) |
| Custom Attributes | Custom claims (via JWT templates) | Not standard; Descope-specific |

---

## Tenants = B2B Organizations (Descope-Specific)

Tenants are Descope's multi-tenancy primitive. **There is no direct OIDC equivalent.** They are encoded as custom JWT claims.

| Descope | JWT Claim | Description |
|---------|-----------|-------------|
| Current Tenant | `dct` | The user's currently active tenant ID |
| All Tenants | `tenants` | Map of `{tenant_id: {roles: [...], permissions: [...]}}` |
| Tenant Roles | `tenants.{id}.roles` | Array of role names for this tenant |
| Tenant Permissions | `tenants.{id}.permissions` | Array of permission names for this tenant |

**Tenant properties:**
- `id` — Immutable identifier
- `name` — Mutable display name
- `selfProvisioningDomains` — Email domains for auto-assignment
- Custom attributes (text, numeric, boolean, single/multi select, date)
- Per-tenant SSO configuration (OIDC or SAML)
- Optional parent-child hierarchy
- Role inheritance from parent tenant

### Tenant Context Switching

The active tenant is set during authentication via the `tenant` query parameter in the authorization request. Switching tenants requires re-authentication (the frontend redirects through the OIDC authorize endpoint with a different `tenant` value).

---

## Roles & Permissions = Authorization Claims

Descope uses RBAC delivered as JWT claims, not OAuth2 scopes.

| Descope | Closest Standard | Spec Reference |
|---------|-----------------|----------------|
| Permission | OAuth2 scope (conceptually) | RFC 6749 Section 3.3 |
| Role | Collection of permissions | No direct standard |
| Project-level roles | Root `roles` claim in JWT | Descope-specific |
| Tenant-level roles | Nested `tenants.{id}.roles` | Descope-specific |

**JWT Claims Structure:**
```json
{
  "sub": "USER_ID",
  "iss": "https://api.descope.com/PROJECT_ID",
  "aud": ["PROJECT_ID"],
  "roles": ["global-admin"],
  "permissions": ["global:read"],
  "dct": "tenant-a",
  "tenants": {
    "tenant-a": {
      "roles": ["admin", "editor"],
      "permissions": ["read", "write", "delete"]
    },
    "tenant-b": {
      "roles": ["viewer"],
      "permissions": ["read"]
    }
  }
}
```

---

## Access Keys = OAuth2 Client Credentials

| Descope | OAuth2 | Spec Reference |
|---------|--------|----------------|
| Access Key ID | `client_id` | RFC 6749 Section 2.3 |
| Access Key Secret | `client_secret` | RFC 6749 Section 2.3 |
| Key Exchange | Client Credentials Grant | OAuth 2.1 Section 4.2 |
| Resulting JWT | Access Token | Short-lived JWT with roles and custom claims |
| Key Tenants | Token audience scoping | Key can be scoped to specific tenants |
| Permitted IPs | No standard | IP allowlisting for key usage |

**Exchange flow:**
1. Client sends `Authorization: Bearer {ProjectID}:{AccessKeySecret}` in a `POST` to `/v1/auth/accesskey/exchange` ([API reference](https://docs.descope.com/api/access-keys/exchange-key))
2. Descope returns a short-lived session JWT. Its lifetime is a project setting, at least 3 minutes and at most 1 month ([project settings](https://docs.descope.com/management/project-settings)); the docs state no default. identity-stack sets it to 3 minutes (`access_key_session_token_expiration` in `infra/project.tf`)
3. JWT includes the key's configured roles, permissions, and custom claims

---

## Authentication Methods = Pre-Token Authentication

Authentication methods are how users prove identity *before* tokens are issued. They run at the authorization endpoint, orchestrated by Descope Flows.

| Descope Method | Standard | `amr` Claim Value | Notes |
|----------------|----------|-------------------|-------|
| Password | Standard password auth | `pwd` | Configurable policy (length, complexity, lockout, expiration) |
| OTP (Email) | Proprietary | `email` | One-time password via email |
| OTP (SMS) | Proprietary | `sms` | One-time password via SMS |
| OTP (WhatsApp) | Proprietary | `whatsapp` | One-time password via WhatsApp |
| Magic Link | Proprietary | `email` or `sms` | Passwordless one-click link |
| Enchanted Link | Proprietary | `email` | Numbered verification (pick the right number) |
| Embedded Link | Proprietary | — | Direct link embedding |
| Passkeys | WebAuthn / FIDO2 | `webauthn` | W3C Web Authentication standard |
| TOTP | RFC 6238 | `totp` | Authenticator app (Google Auth, Authy, etc.) |
| Social Login (OAuth) | OAuth 2.0 | `oauth` | Google, GitHub, Apple, Microsoft, etc. |
| SSO (SAML) | SAML 2.0 | `fed` | Enterprise IdP federation |
| SSO (OIDC) | OpenID Connect | `fed` | Enterprise IdP federation |
| MFA (composite) | — | `mfa` | Indicates multi-factor was completed |

The `amr` values above are the ones Descope's [token reference](https://docs.descope.com/management/token) lists (checked 2026-12-08).

**Social OAuth Providers (built-in):** the Descope JS SDK's provider enum names nine — Apple, Discord, Facebook, GitHub, GitLab, Google, LinkedIn, Microsoft, Slack (`descope-js`, `packages/sdks/core-js-sdk/src/sdk/oauth/types.ts`, 2026-12-08). Descope's [provider guides](https://docs.descope.com/auth-methods/oauth/providers) cover a different set, including Ethereum Wallet, ID.me, KakaoTalk, LINE, Login.gov, Spotify and TikTok, and have no guide for Discord, GitLab, LinkedIn or Slack. Custom OIDC providers are also supported.

---

## Applications

### Inbound Apps = OAuth2 Clients (Descope as Authorization Server)

Third-party applications that authenticate users through Descope.

| Descope | OAuth2 | Spec Reference |
|---------|--------|----------------|
| Inbound App | Registered OAuth2 Client | RFC 6749 Section 2 |
| Confidential Client | OAuth2 Confidential Client | RFC 6749 Section 2.1 |
| Non-Confidential Client | OAuth2 Public Client | RFC 6749 Section 2.1; must use PKCE |
| Client ID | `client_id` | System-generated |
| Client Secret | `client_secret` | System-generated; required for confidential clients |
| Approved Callback URLs | `redirect_uris` | RFC 6749 Section 3.1.2 |
| Permission Scopes | OAuth2 scopes | Action-based permissions |
| User Information Scopes | OIDC scopes | Which user attributes the app can access |
| Dynamic Client Registration | RFC 7591 | No longer configured on inbound apps: "To allow clients to self-register (for example with MCP servers), configure an MCP Server instead" ([docs](https://docs.descope.com/identity-federation/inbound-apps/creating-inbound-apps), 2026-12-08). The inbound-app discovery document still lists a `registration_endpoint` |

### Federated Apps = Descope as IdP (Outbound OIDC/SAML)

| Descope | Standard | Notes |
|---------|----------|-------|
| OIDC Federated App | Descope as OIDC Provider | External apps authenticate via standard OIDC against Descope |
| SAML Federated App | Descope as SAML IdP | External apps receive SAML assertions from Descope |

---

## SSO = OIDC/SAML Federation (Inbound)

SSO allows tenants to delegate authentication to their own enterprise IdP.

| Descope | Standard | Spec Reference |
|---------|----------|----------------|
| OIDC SSO | OIDC RP (Descope as Relying Party) | OIDC Core Section 3.1 |
| SAML SSO | SAML 2.0 SP (Descope as Service Provider) | SAML 2.0 Core |
| SSO per tenant | Per-tenant IdP configuration | Descope-specific; each tenant gets its own IdP |
| SSO domains | Email-domain-based IdP routing | Users routed to correct IdP by email domain |
| Attribute mapping | Claim/assertion mapping | Map IdP attributes to Descope user fields |
| SCIM | SCIM 2.0 (RFC 7644) | Automated user provisioning from external IdPs |

---

## Flows = Auth Orchestration

Descope Flows are a visual, no-code workflow builder for authentication journeys. They have **no direct OAuth2/OIDC equivalent** — they are the implementation of what happens at the authorization endpoint before tokens are issued.

| Descope | Closest Standard Concept | Notes |
|---------|--------------------------|-------|
| Flow | The user-interaction portion of the Authorization Code grant | Handles screens, actions, conditions, MFA, SSO routing |
| Flow completion | Authorization Code issuance | Successful flow results in token issuance |
| Flow actions | — | Building blocks: auth steps, user creation, custom claims, MFA |
| Flow conditions | — | Branching on user attributes, device, auth state |
| Flow connectors | — | HTTP integrations during authentication |

---

## JWT Templates = Token Customization

| Descope | Standard | Notes |
|---------|----------|-------|
| User JWT Template | ID Token / Access Token claim customization | Defines which claims appear in user tokens |
| Access Key JWT Template | M2M token claim customization | Defines claims in access key exchange tokens |
| Authorization Claims Schema | — | Three modes: Default (tenant-nested), Current Tenant (flat), No Descope Claims |
| Custom claims via Flow | — | Flow actions can add/override claims at runtime |

**Constraints:** Max 60 chars per key, 500 chars per value, 100 keys per JWT ([token reference](https://docs.descope.com/management/token), checked 2026-12-08).

---

## Session Management

| Descope | OAuth2 / OIDC | Spec Reference |
|---------|---------------|----------------|
| Session Token | Access Token (short-lived JWT) | OAuth 2.1 Section 1.4 |
| Refresh Token | OAuth2 Refresh Token | OAuth 2.1 Section 4.3 |
| Token Refresh | `grant_type=refresh_token` | OAuth 2.1 Section 4.3.1 |
| Refresh Token Rotation | OAuth 2.1 recommendation | OAuth 2.1 Section 4.3.3. A pro+ tier setting, described as "when enabled"; the docs state no default. identity-stack turns it on (`refresh_token_rotation = true` in `infra/project.tf`) |
| Session Inactivity Timeout | No direct standard | Descope-specific; configurable per project or tenant |
| Logout (single session) | RP-Initiated Logout | OIDC RP-Initiated Logout Section 2 |
| Logout (all sessions) | — | Descope-specific; invalidates all refresh tokens |
| End Session | OIDC End Session endpoint | `/oauth2/v1/{ProjectID}/logout` |
| Token Revocation | RFC 7009 | `/oauth2/v1/revoke` |
| Step-up Token | — | Separate short-lived token for elevated auth |
| Trusted Device Token | — | Device trust with configurable timeout |

**Token lifetimes.** Descope's [project settings](https://docs.descope.com/management/project-settings) page states the bounds but no default for any token (checked 2026-12-08). The defaults this page used to list (10 minutes, 4 weeks, 10 minutes, 365 days, 3 minutes) could not be found in Descope's docs and are removed. What can be stated:

| Token | Bound in Descope's docs | identity-stack sets (`infra/`, `main` at `8c985f5`) |
|---|---|---|
| Session token | At least 3 minutes, no longer than the refresh token timeout | 10 minutes (`session_token_expiration`) |
| Refresh token | At most 6 months, or 3 years on the Enterprise tier; no minimum stated | 4 weeks (`refresh_token_expiration`) |
| Step-up token | Not stated | Not set |
| Trusted device token | At least 3 minutes | Not set |
| Access key session token | At least 3 minutes, at most 1 month | 3 minutes |

---

## Descope-Specific JWT Claims

These claims extend standard JWT/OIDC claims:

| Claim | Description | Standard? |
|-------|-------------|-----------|
| `sub` | User ID | Yes — OIDC Core Section 2 |
| `iss` | Issuer (`https://api.descope.com/{ProjectID}`) | Yes — RFC 7519 Section 4.1.1 |
| `aud` | Audience (Project ID) | Yes — RFC 7519 Section 4.1.3 |
| `exp`, `iat` | Expiration, Issued At | Yes — RFC 7519 Sections 4.1.4, 4.1.6 |
| `amr` | Authentication Methods References | Yes — RFC 8176 |
| `azp` | Authorized Party | Yes — OIDC Core Section 2 |
| `drn` | **Descope Resource Name** — "where the token is stored. Typically `DS` for Descope-managed sessions" ([token reference](https://docs.descope.com/management/token)). Uppercase; identity-stack accepts only `DS` on the bare issuer (`session_token_kinds` in `providers.py`). A refresh-token value is not documented | No — Descope-specific |
| `dct` | **Descope Current Tenant** — active tenant ID | No — Descope-specific |
| `tenants` | **Tenant map** — `{tenant_id: {roles, permissions}}` | No — Descope-specific |
| `roles` | **Project-level roles** — array of role names | No — Descope-specific |
| `permissions` | **Project-level permissions** — array of permission names | No — Descope-specific |
| `nsec` | **Non-secure claims** — client-specified claims (untrusted) | No — Descope-specific |

---

## Connectors = External Integrations

Connectors enable integrations with external services during authentication flows. Categories:

| Category | Examples | Use Case |
|----------|----------|----------|
| Communication | SendGrid, Twilio, SMTP, SES | OTP/magic link delivery |
| Analytics | Amplitude, Mixpanel, Segment | Authentication event tracking |
| Fraud/Risk | reCAPTCHA, hCaptcha, Arkose, Forter | Bot protection, risk scoring |
| Identity | LDAP, Ping Directory | Enterprise directory integration |
| Observability | Datadog, Splunk, New Relic | Auth event logging |
| Storage | AWS S3, Supabase, SQL | Custom data storage |
| HTTP | Generic webhook | Custom integrations |

---

## Fine-Grained Authorization (FGA)

Descope FGA extends beyond standard OAuth2/OIDC authorization:

| Descope | Model | Notes |
|---------|-------|-------|
| FGA Schema | ReBAC (Relationship-Based Access Control) | OpenFGA-compatible DSL |
| FGA Check | Authorization decision query | Real-time permission checking |
| Relations | Subject-Object relationships | e.g., "user X is editor of document Y" |

This has **no OAuth2/OIDC equivalent** — it is an authorization model that complements token-based access control.

---

## Cross-Repo Reference

The provider column was written against the fork and has not been re-checked row by row against the official `descope/descope` provider. One difference is checked: the official provider has no tenant resource (its `docs/resources/` on 2026-12-16 has `tenant_attribute` but no `tenant`).

| Concept | TF Provider Resource | identity-stack Usage | py-identity-model Feature |
|---------|---------------------|--------------------|-----------------------|
| OIDC Discovery | `descope_project` (settings) | `TokenValidationConfig` with discovery | `get_discovery_document()` |
| Token Validation | `descope_project` (JWT settings) | `validate_token()` middleware | `validate_token()` sync/async |
| Multi-Tenancy | `descope_tenant` | `dct` claim extraction | `ClaimsPrincipal` |
| RBAC | `descope_permission`, `descope_role` | `require_role()` dependency | `to_principal()` |
| Access Keys | `descope_access_key` | CRUD via Management API | Client credentials token request |
| SSO | `descope_sso`, `descope_sso_application` | No SSO router (checked 2026-12-08) | OIDC federation support |
| OAuth Apps | `descope_inbound_app` | Frontend OIDC config | Auth code + PKCE (identity-model#90) |
| Session Config | `descope_project` (settings) | Token lifetimes | Discovery cache (identity-model#219) |
| Password Policy | `descope_password_settings` | — | — |
| FGA | `descope_fga_schema` | `/api/fga/schema`, `/api/fga/relations`, `/api/fga/check` (`routers/fga.py`) and `require_fga()` | — |
