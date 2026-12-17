# Post-Mortem #001: Consolidating Multi-App Sprawl Under a 957 MB RAM Host

- **Date:** 2026-12-16
- **Author:** Khang Nguyen (Solution Architect, Geometal)
- **Severity:** Strategic & Operational Reliability Incident (Pre-v3.0 Pivot)
- **Status:** Resolved & Verified in Production

---

## Executive Summary

Prior to the v3.0 architecture consolidation, multiple independent prototypes and legacy web applications were co-located on a single **957 MB RAM** Linux VPS alongside PostgreSQL and background automation workers. Combined with fragmented authentication and unbudgeted Python/Node runtimes, operational overhead crowded out memory headroom and diluted user focus. A full database/traffic audit triggered an architectural pivot: retiring unused prototypes, enforcing strict Modular DDD boundaries, offloading 14 developer tools to client-side Rust WebAssembly, and compiling core APIs into a **13.20 MB** static Linux `musl` Rust binary.

---

## Symptoms & Operational Signals

- **Memory pressure under 1 GB ceiling:** Multiple independent app processes + database connections competed for the same 957 MB physical RAM budget.
- **Fragmented identity & routing:** Separate deployments lacked unified SSO and shared observability, increasing maintenance time per release.
- **Traffic & usage reality check:** Database audit showed user activity concentrated heavily in `InsightManager` while legacy prototypes generated near-zero new jobs despite ongoing operational cost.

---

## Root Cause Analysis

1. **Product & Service Sprawl Without Hard Resource Ceilings:** New experiments were deployed onto the shared host without per-service `MemoryMax` quotas or retirement criteria.
2. **Heavy Server Runtimes for Stateless Utility Logic:** Simple encoding, hashing, and formatting utilities were either server-coupled or bundled inside larger web stacks instead of running locally in WASM.
3. **Lack of Bounded-Context Isolation:** Cross-cutting concerns (auth, docs, analytics, governance) lacked a unified composition root and additive database contract.

---

## Architectural Remediation (Geometal v3.0 Pivot)

```mermaid
flowchart LR
    Before["Before: Sprawl on 957 MB Host\nMultiple Unbounded Apps + Fragmented Auth"] -->|"Audit & Pivot"| After["After: 5 Subdomains · 2 Lean Backends\nNginx + 13.20 MB Rust musl + 1 Python Worker + Browser WASM"]
```

1. **Decommissioned unused prototypes** from Nginx and process supervision, consolidating active workloads onto 5 clean subdomains (`geometal.store`, `docs.`, `arch.`, `tools.`, `insight.`).
2. **Replaced heavy read-API paths with Rust Axum (`x86_64-unknown-linux-musl`):** Compiled static binary measures **13.20 MB** (`13,840,688 bytes`) with Cargo feature-flag modularity (`knowledge`, `architecture`, `telemetry`, `seo`).
3. **Offloaded 14 developer tools to Rust WebAssembly:** Compiled `wasm_workbench_bg.wasm` (**461.7 KB** + **22.6 KB** JS glue), eliminating server CPU/RAM usage for all local-first tools.
4. **Enforced explicit FinOps memory ceilings:** Capped PostgreSQL (`shared_buffers=128MB`, `max_connections=40`), systemd `MemoryMax`, and single-worker Python FastAPI for AI RAG & 28 MCP tools.

---

## Quantified Impact

- **All 5 production subdomains** serve HTTP `200` cleanly with measured `p50` HTTPS latency between **`35 ms` and `65 ms`**.
- **0 bytes of server RAM** consumed by the 14 developer tools on `tools.geometal.store`.
- **Single-command static verification** before deployment (`cargo test --workspace`, `cargo clippy -- -D warnings`, `wasm-pack`, and feature-flag matrix checks).

---

## Action Items (Preventative Guardrails)

- [x] Enforce FinOps budget verification in CI via [`sub1gb-vps-infra-kit`](https://github.com/nhkhangit/sub1gb-vps-infra-kit) (`total_compose_mb <= 757 MB`, keeping `>= 200 MB` OS headroom).
- [x] Require additive-only PostgreSQL migrations and feature-flag compilation checks before deploying core services.
- [ ] Add sustained `k6` concurrency load-test profile for `:8890` in Week 3 Roadmap.
