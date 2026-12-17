# ADR-0004: Local-First Rust WebAssembly Privacy Boundary

- **Status:** Accepted
- **Date:** 2026-12-16
- **Author:** Khang Nguyen (Solution Architect, Geometal)
- **Domain:** Security & Client-Side Architecture

## Context

Developers routinely paste sensitive payloads—JWTs, HMAC keys, JSON configs, hashes, and encrypted payloads—into online utility websites. Sending user payloads to a backend server creates unnecessary privacy liability, server CPU cost, and compliance risk.

```mermaid
flowchart LR
    User["Developer Browser"] -->|"100% Local Memory"| Wasm["Rust WebAssembly Module\n(JWT · SHA-256 · HMAC · JSON Diff)"]
    Wasm -->|"Instant Result"| User
    Wasm -. "Zero Payload Sent" .- Server["Remote Server"]
```

## Decision Drivers

- **Zero payload transmission** to backend servers for all encoding, hashing, JWT inspection, and diffing tools.
- Near-native execution speed inside the browser for large JSON/text payloads.
- Explicit user consent boundary whenever an optional server-side AI feature *is* invoked.

## Considered Options

1. **Server-side REST endpoints for developer tools**
2. **Pure JavaScript browser utilities**
3. **Rust compiled to WebAssembly (`wasm-bindgen`) for pure local execution + explicit AI Consent gate**

## Decision

Compile core developer utilities from Rust into WebAssembly (`wasm32-unknown-unknown`) and execute them 100% inside the browser tab. Backend AI assistance ("AI Explain") remains strictly opt-in behind an explicit consent confirmation (`gm_ai_consent_logs`).

## Consequences

- **Positive:** Guarantees verifiable zero-server payload handling for developer tools while delivering deterministic Rust behavior and zero server compute cost.
- **Negative / Risks:** Initial `.wasm` asset download (~50–150 KB) on first visit.
- **Mitigation:** Strip debug symbols in `--release`, avoid heavy runtime dependencies in `wasm-workbench`, and cache aggressively via Nginx immutable headers.
