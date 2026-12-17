# ADR-0002: Unified Cookie/JWT SSO Across Five Subdomains

- **Status:** Accepted
- **Date:** 2026-12-16
- **Author:** Khang Nguyen (Solution Architect, Geometal)
- **Domain:** Identity & Security

## Context

Users navigate seamlessly across `geometal.store`, `docs.geometal.store`, `arch.geometal.store`, `tools.geometal.store`, and `insight.geometal.store`. Asking users to re-authenticate per subdomain breaks continuity, while duplicating session stores per app increases latency and state drift.

```mermaid
sequenceDiagram
    participant U as Browser
    participant SSO as Python SSO (geometal.store)
    participant RS as Rust Core (docs / arch)
    U->>SSO: Google OAuth Callback
    SSO-->>U: Set-Cookie (Domain=.geometal.store, HttpOnly, Secure, SameSite=Lax)
    U->>RS: GET /api/v1/articles (Cookie attached automatically)
    RS->>RS: Stateless JWT Signature & Expiry Verify
    RS-->>U: 200 OK (Zero round-trip to SSO)
```

## Decision Drivers

- Single sign-on across all `*.geometal.store` subdomains.
- Zero inter-service network hop required by Rust APIs on every authenticated request.
- Strict separation between public zero-auth tools and authenticated editorial/governance endpoints.

## Considered Options

1. **Per-subdomain OAuth flows + localStorage tokens**
2. **Centralized OAuth Issuer + Domain-scoped `HttpOnly` JWT Cookie (`.geometal.store`)**

## Decision

Issue short-lived signed JWTs inside a `Domain=.geometal.store; HttpOnly; Secure; SameSite=Lax` cookie from the central SSO issuer. Rust services validate signatures locally using shared verification keys without calling back to Python on each request.

## Consequences

- **Positive:** Seamless cross-subdomain UX, XSS protection via `HttpOnly`, and sub-millisecond stateless auth in Rust.
- **Negative / Risks:** Immediate token revocation before expiry requires short TTLs or an optional revocation cache.
- **Mitigation:** Keep access token TTL short and enforce explicit backend RBAC checks on administrative routes.
