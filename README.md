# Geometal Architecture Decision Records (ADR Vault)

[![ADR Validation CI](https://github.com/nhkhangit/geometal-adr-vault/actions/workflows/adr-ci.yml/badge.svg)](https://github.com/nhkhangit/geometal-adr-vault/actions/workflows/adr-ci.yml)
[![Live Portal](https://img.shields.io/badge/Live%20Gallery-arch.geometal.store-d97706?style=flat-square)](https://arch.geometal.store)

Public **Architecture Decision Records (ADRs)**, trade-off analyses, and system topology blueprints for the **Geometal** engineering ecosystem — curated by **Khang Nguyen** (*Solution Architect*).

---

## Ecosystem High-Level Topology

```mermaid
flowchart TB
    Users["Engineers & Community"] --> Nginx["Nginx TLS + Subdomain Router"]
    Nginx --> Portal["geometal.store\n3D Topology & Unified SSO"]
    Nginx --> Docs["docs.geometal.store\nPatterns & AI Tutor"]
    Nginx --> Arch["arch.geometal.store\nVisual ADRs & Blueprints"]
    Nginx --> Tools["tools.geometal.store\n14 Local-First Rust WASM Apps"]
    Nginx --> Insight["insight.geometal.store\nEnterprise Ops + 28 MCP Tools"]

    Portal & Docs & Arch --> RustCore["Rust Axum Core (:8890)"]
    Docs & Arch & Insight --> PyAI["Python FastAPI AI & MCP (:8888)"]
    RustCore & PyAI --> PG[("PostgreSQL (Additive Contracts)")]
```

---

## Architecture Decision Records

<!-- ADR_INDEX:START -->
| ID | Title | Domain | Status | Date |
| :--- | :--- | :--- | :---: | :---: |
| `ADR-0001` | [Polyglot Modular DDD with Rust Axum & Python FastAPI](./docs/adr/0001-polyglot-modular-ddd-rust-python.md) | Core System Architecture | `Accepted` | 2026-12-16 |
| `ADR-0002` | [Unified Cookie/JWT SSO Across Five Subdomains](./docs/adr/0002-unified-jwt-sso-across-subdomains.md) | Identity & Security | `Accepted` | 2026-12-16 |
| `ADR-0003` | [Sub-1GB VPS Memory Budgeting & Process Isolation](./docs/adr/0003-sub-1gb-vps-memory-budgeting.md) | Infrastructure & FinOps | `Accepted` | 2026-12-16 |
| `ADR-0004` | [Local-First Rust WebAssembly Privacy Boundary](./docs/adr/0004-local-first-rust-wasm-privacy-boundary.md) | Security & Client-Side Architecture | `Accepted` | 2026-12-16 |
| `ADR-0005` | [Hybrid RAG Streaming & Explicit AI Consent Governance](./docs/adr/0005-hybrid-rag-and-ai-consent-governance.md) | AI Engineering & Data Governance | `Accepted` | 2026-12-17 |
| `ADR-0006` | [Idempotent Event-Driven OpenAPI & Transactional Outbox](./docs/adr/0006-idempotent-event-driven-apis-with-outbox.md) | Event-Driven Architecture & Distributed Reliability | `Accepted` | 2026-12-17 |
| `ADR-0007` | [Dual-Path Streaming & Low-Latency Online ML Serving](./docs/adr/0007-dual-path-streaming-and-low-latency-ml-serving.md) | Data Engineering & Real-Time ML Systems | `Accepted` | 2026-12-17 |
| `ADR-0008` | [Enterprise Hybrid RAG with Scalar ACLs & Reranking](./docs/adr/0008-enterprise-hybrid-rag-with-acl-and-reranking.md) | Enterprise GenAI & Information Security | `Accepted` | 2026-12-17 |
<!-- ADR_INDEX:END -->

---

## Production Evidence (Benchmarks & Post-Mortems)

- **Live Latency & Binary Footprint Benchmark (2026-12):** [`2026-12-production-latency-and-binary-footprint.md`](./docs/benchmarks/2026-12-production-latency-and-binary-footprint.md) — `p50` `35–65 ms` across 5 live subdomains, `13.20 MB` static `musl` Rust binary, `461.7 KB` 14-tool WASM bundle.
- **Post-Mortem #001:** [`0001-consolidating-multi-app-sprawl-under-1gb-ram.md`](./docs/postmortems/0001-consolidating-multi-app-sprawl-under-1gb-ram.md) — Consolidating scattered prototypes onto a 957 MB RAM VPS via Modular DDD and client-side WASM offload.

---

## Practice writing a decision

[Take the flash sale interview in Vietnamese](https://geometal.store/system-design/flash-sale), then write a short ADR using the template below. Specify which operation owns the last unit of stock, how a retry finds the existing reservation, and what happens when payment and expiry race.

## Authoring Workflow

1. Copy [`0000-template.md`](./docs/adr/0000-template.md) to `docs/adr/NNNN-short-kebab-title.md`.
2. Include `Context`, `Decision`, `Consequences`, and a Mermaid diagram when illustrating topology or data flow.
3. Run `python scripts/validate_and_index.py` to update the index table, then open a Pull Request for automated CI verification.
