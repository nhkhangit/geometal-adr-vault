# ADR-0005: Hybrid RAG Streaming & Explicit AI Consent Governance

- **Status:** Accepted
- **Date:** 2026-12-17
- **Author:** Khang Nguyen (Solution Architect, Geometal)
- **Domain:** AI Engineering & Data Governance

## Context

Geometal runs two fundamentally different classes of user interactions:
1. **Zero-Server Local Utilities (`tools.geometal.store`):** 14 Rust WebAssembly developer tools that process potentially sensitive inputs (JWTs, HMAC keys, JSON configs) strictly inside browser memory.
2. **Server-Side AI Architect Assistants (`docs.geometal.store` & `arch.geometal.store`):** Retrieval-Augmented Generation (RAG) assistants grounded on `gm_articles` that stream responses via Server-Sent Events (SSE) from Python FastAPI.

Users must never be confused about when data stays on-device versus when a prompt crosses the network boundary to an AI service.

```mermaid
flowchart LR
    User["User Browser"] -->|"14 Tools: 0 Bytes Sent"| Wasm["Rust WASM (On-Device)"]
    User -->|"AI Question"| Gate{"Explicit Consent Gate\n(gm_ai_consent_logs)"}
    Gate -->|"Declined"| Abort["Request Blocked Locally"]
    Gate -->|"Accepted + PII Warning"| FastAPI["Python FastAPI RAG (:8888)"]
    FastAPI -->|"Top-K Context"| PG[("PostgreSQL gm_articles")]
    FastAPI -->|"SSE Token Stream"| User
```

## Decision Drivers

- Clear trust boundary between client-only WASM execution and server-side AI inference.
- Auditable proof of user consent (`consent_version`, `hub`, `context_ref`, `session_id`) before persisting minimal operational logs.
- Low-latency perceived response via SSE streaming without blocking FastAPI worker threads.

## Considered Options

1. **Implicit consent via generic site footer Terms**
2. **Explicit per-session AI Consent Gate (`gm_ai_consent_logs`) + separate zero-server WASM domain**

## Decision

Enforce an **explicit AI Consent Gate** recorded in `gm_ai_consent_logs` before enabling server-side RAG streaming, paired with a prominent warning against pasting secrets, API keys, or confidential enterprise data. All local-first developer utilities remain isolated on `tools.geometal.store` with zero server telemetry payloads.

## Consequences

- **Positive:** Verifiable privacy transparency, auditability for AI data governance, and zero accidental leakage from local developer tools.
- **Negative / Risks:** One extra confirmation interaction before a user's first AI chat query.
- **Mitigation:** Persist consent per `session_id` and `consent_version` so returning users within an active session are not repeatedly prompted.
